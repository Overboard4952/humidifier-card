from __future__ import annotations

import math
import os
import shutil
import sys
from bisect import bisect_right
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import sync_playwright

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

import ha_template  # noqa: E402
from ha_template import BlueprintRun, Clock  # noqa: E402

HARNESS_JS = (TESTS_DIR / "card_harness.js").read_text(encoding="utf-8")

NET_BLOCK_JS = """
(() => {
  window.fetch = () => Promise.reject(new Error('network blocked: fetch'));
  window.XMLHttpRequest = function () { throw new Error('network blocked: XMLHttpRequest'); };
  window.WebSocket = function () { throw new Error('network blocked: WebSocket'); };
  window.EventSource = function () { throw new Error('network blocked: EventSource'); };
  if (navigator.sendBeacon) {
    navigator.sendBeacon = function () { throw new Error('network blocked: sendBeacon'); };
  }
})();
"""


# ---------------------------------------------------------------------------
# Card JS coverage (CDP precise coverage)
# ---------------------------------------------------------------------------


class CardCoverage:
    min_functions = 20

    def __init__(self) -> None:
        self.source: str | None = None
        self.line_offsets: list[int] | None = None
        self.locations: list[tuple[int, int, int]] | None = None
        self.location_keys: list[tuple[int, int]] = []
        self.covered: set[tuple[int, int]] = set()
        self.functions: dict[str, tuple[str, int]] = {}
        self.executed_functions: set[str] = set()
        self.takes = 0

    def _line_of(self, offset: int) -> int:
        assert self.line_offsets is not None
        return bisect_right(self.line_offsets, offset)

    def add_take(self, cdp, cov: dict[str, Any], source: str) -> None:
        if self.source is None:
            self.source = source
            offsets = [0]
            for index, char in enumerate(source):
                if char == "\n":
                    offsets.append(index + 1)
            self.line_offsets = offsets

        matched_entries = []
        for entry in cov.get("result", []):
            try:
                script_source = cdp.send(
                    "Debugger.getScriptSource", {"scriptId": entry["scriptId"]}
                )["scriptSource"]
            except Exception:
                continue
            if script_source == source:
                matched_entries.append(entry)
        if not matched_entries:
            raise AssertionError(
                "card coverage: exact module script was not found in precise coverage"
            )
        matched = max(matched_entries, key=lambda entry: len(entry["functions"]))
        if len(matched["functions"]) < self.min_functions:
            raise AssertionError(
                f"card coverage: only {len(matched['functions'])} functions found; expected at least {self.min_functions}"
            )

        if self.locations is None:
            last_line = source.count("\n")
            last_col = len(source.rsplit("\n", 1)[-1])
            raw = cdp.send(
                "Debugger.getPossibleBreakpoints",
                {
                    "start": {"scriptId": matched["scriptId"], "lineNumber": 0, "columnNumber": 0},
                    "end": {
                        "scriptId": matched["scriptId"],
                        "lineNumber": last_line,
                        "columnNumber": last_col,
                    },
                    "restrictToFunction": False,
                },
            )
            locations: list[tuple[int, int, int]] = []
            seen: set[tuple[int, int]] = set()
            for loc in raw.get("locations", []):
                line0 = int(loc["lineNumber"])
                col = int(loc["columnNumber"])
                if (line0, col) in seen:
                    continue
                seen.add((line0, col))
                offset = self.line_offsets[line0] + col
                locations.append((line0 + 1, col, offset))
            if not locations:
                raise AssertionError("card coverage: Debugger.getPossibleBreakpoints returned nothing")
            self.locations = locations
            self.location_keys = [(line, col) for line, col, _ in locations]
            self.source = source

        ranges: list[tuple[int, int, int]] = []
        for entry in matched_entries:
            for func in entry["functions"]:
                franges = func.get("ranges") or []
                if not franges:
                    continue
                first = franges[0]
                key = f"{func.get('functionName') or '<anon>'}@{first['startOffset']}"
                if key not in self.functions:
                    self.functions[key] = (
                        func.get("functionName") or "<anon>",
                        self._line_of(first["startOffset"]),
                    )
                if first["count"] > 0:
                    self.executed_functions.add(key)
                for r in franges:
                    ranges.append((int(r["startOffset"]), int(r["endOffset"]), int(r["count"])))

        for line, col, offset in self.locations:
            best_width = None
            best_count = 0
            for start, end, count in ranges:
                if start <= offset < end:
                    width = end - start
                    if best_width is None or width < best_width or (width == best_width and count > best_count):
                        best_width = width
                        best_count = count
            if best_count > 0:
                self.covered.add((line, col))
        self.takes += 1

    def report(self) -> tuple[float, float, dict[str, set[bool]]]:
        total_locations = len(self.locations or [])
        covered_locations = len(self.covered)
        location_pct = 100.0 if total_locations == 0 else covered_locations * 100.0 / total_locations
        total_functions = len(self.functions)
        covered_functions = len(self.executed_functions)
        function_pct = 100.0 if total_functions == 0 else covered_functions * 100.0 / total_functions
        return location_pct, function_pct, {}


def find_chromium(pw) -> str:
    candidates: list[str] = []
    env_path = os.environ.get("CHROMIUM_PATH")
    if env_path:
        candidates.append(env_path)
    try:
        bundled = pw.chromium.executable_path
        if bundled:
            candidates.append(bundled)
    except Exception:
        pass
    for name in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable"):
        found = shutil.which(name)
        if found:
            candidates.append(found)
    candidates.extend(["/usr/local/bin/chromium", "/usr/bin/chromium", "/usr/bin/chromium-browser"])
    for path in candidates:
        if path and Path(path).exists() and os.access(path, os.X_OK):
            return path
    pytest.fail(
        "No Chromium executable found. Install one with `playwright install chromium` "
        "or set CHROMIUM_PATH to a Chromium 120+ binary."
    )
    raise AssertionError  # pragma: no cover


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as pw:
        executable = find_chromium(pw)
        browser = pw.chromium.launch(
            executable_path=executable,
            headless=True,
            args=["--no-sandbox", "--host-resolver-rules=MAP * ~NOTFOUND"],
        )
        yield browser
        browser.close()


@pytest.fixture(scope="session")
def coverage_collector(request):
    collector = CardCoverage()
    request.config._card_coverage = collector
    return collector


@pytest.fixture(scope="session", autouse=True)
def _reset_template_coverage():
    ha_template.reset_branch_coverage()
    yield


@pytest.fixture(scope="session")
def card_source():
    return (ROOT / "dist" / "humidifier-card.js").read_text(encoding="utf-8")


class Ui:
    def __init__(self, page):
        self.page = page

    # -- generic JS bridge -------------------------------------------------
    def h(self, name: str, *args: Any) -> Any:
        return self.page.evaluate(
            "([name, args]) => { const H = window.__harness; return H[name](...args); }",
            [name, list(args)],
        )

    def eval_js(self, expr: str, arg: Any = None) -> Any:
        return self.page.evaluate(expr, arg)

    # -- card/editor creation ---------------------------------------------
    @classmethod
    def create_card(cls, page, **kwargs) -> "Ui":
        ui = cls(page)
        opts = {
            "width": kwargs.pop("width", 360),
            "fakeClock": kwargs.pop("fake_clock", True),
            "language": kwargs.pop("language", "pl"),
            "callMode": kwargs.pop("call_mode", "resolve"),
        }
        states = kwargs.pop("states", None)
        overrides = kwargs.pop("state_overrides", None)
        if states is not None:
            opts["states"] = states
        if overrides is not None:
            opts["stateOverrides"] = overrides
        if kwargs:
            raise TypeError(f"unexpected card options: {sorted(kwargs)}")
        ui.h("newCard", opts)
        return ui

    def build(self, *, config: Any = None, set_config: bool = True, set_hass: bool = True, config_after_hass: bool = False, **hass_opts: Any) -> "Ui":
        if set_config and not config_after_hass:
            self.h("setConfig", {} if config is None else config)
        if set_hass:
            self.h("setHass", self._camel_opts(hass_opts))
        if set_config and config_after_hass:
            self.h("setConfig", {} if config is None else config)
        return self

    @staticmethod
    def _camel_opts(opts: dict[str, Any]) -> dict[str, Any]:
        mapping = {
            "hass_language": "hassLanguage",
            "call_mode": "callMode",
            "state_overrides": "stateOverrides",
        }
        out: dict[str, Any] = {}
        for key, value in opts.items():
            if value is not None:
                out[mapping.get(key, key)] = value
        return out

    @classmethod
    def create_editor(cls, page, **kwargs) -> "Ui":
        ui = cls(page)
        opts = {
            "width": kwargs.pop("width", 480),
            "language": kwargs.pop("language", "pl"),
        }
        for key in ("states", "hassLanguage", "locale"):
            if key in kwargs:
                opts[key] = kwargs.pop(key)
        if kwargs:
            raise TypeError(f"unexpected editor options: {sorted(kwargs)}")
        ui.h("newEditor", opts)
        return ui

    def editor_build(self, config: Any = None, *, set_config: bool = True, set_hass: bool = True, **hass_opts: Any) -> "Ui":
        if set_config:
            self.h("setEditorConfig", config if config is not None else {})
        if set_hass:
            self.h("pushEditorHass", self._camel_opts(hass_opts))
        return self

    # -- state/action helpers ---------------------------------------------
    def set_config(self, config: Any) -> None:
        self.h("setConfig", config)

    def set_editor_config(self, config: Any) -> None:
        self.h("setEditorConfig", config)

    def set_hass(self, **opts: Any) -> None:
        self.h("setHass", self._camel_opts(opts))

    def push_editor_hass(self, **opts: Any) -> None:
        self.h("pushEditorHass", self._camel_opts(opts))

    def set_states(self, patch: dict[str, Any]) -> None:
        self.h("updateStates", patch)

    def remove_entity(self, entity: str) -> None:
        self.h("removeEntity", entity)
        self.h("setHass", {})

    def set_call_mode(self, mode: str) -> None:
        self.h("setCallMode", mode)

    def calls(self) -> list[dict[str, Any]]:
        return self.h("callsList")

    def clear_calls(self) -> None:
        self.h("clearCalls")

    def settle(self) -> None:
        """Flush pending microtasks (rejected service promises)."""
        self.page.evaluate("() => new Promise((resolve) => { let done = false; const finish = () => { if (!done) { done = true; resolve(); } }; queueMicrotask(finish); setTimeout(finish, 0); })")

    def events(self) -> list[dict[str, Any]]:
        return self.h("eventsList")

    def clear_events(self) -> None:
        self.h("clearEvents")

    def advance(self, ms: int) -> None:
        self.h("advance", ms)

    def pending(self) -> dict[str, Any]:
        return self.h("pending")

    def room_state(self) -> list[dict[str, Any]]:
        return self.h("roomState")

    def fan_levels(self) -> list[dict[str, Any]] | None:
        return self.h("fanLevels")

    def el_prop(self, name: str) -> Any:
        return self.h("elProp", name)

    def el_has(self, name: str) -> bool:
        return self.h("elHas", name)

    def editor_config(self) -> dict[str, Any]:
        return self.h("editorConfig")

    def editor_events(self) -> list[dict[str, Any]]:
        return self.h("eventsList")

    # -- queries -----------------------------------------------------------
    def text(self, sel: str) -> str | None:
        return self.h("qText", sel)

    def texts(self, sel: str) -> list[str]:
        return self.h("qTexts", sel)

    def attr(self, sel: str, name: str) -> str | None:
        return self.h("qAttr", sel, name)

    def attrs(self, sel: str, name: str) -> list[str | None]:
        return self.h("qAttrs", sel, name)

    def classes(self, sel: str) -> list[str]:
        return self.h("qClass", sel) or []

    def has_class(self, sel: str, cls: str) -> bool:
        return bool(self.h("qHasClass", sel, cls))

    def hidden(self, sel: str) -> bool | None:
        return self.h("qHidden", sel)

    def rect(self, sel: str) -> dict[str, float] | None:
        return self.h("qRect", sel)

    def style(self, sel: str, prop: str) -> Any:
        return self.h("qStyle", sel, prop)

    def prop(self, sel: str, name: str) -> Any:
        return self.h("qProp", sel, name)

    def dataset(self, sel: str, key: str) -> Any:
        return self.h("qDataset", sel, key)

    def value(self, sel: str) -> str | None:
        return self.h("qValue", sel)

    def count(self, sel: str) -> int:
        return self.h("qCount", sel)

    def exists(self, sel: str) -> bool:
        return self.count(sel) > 0

    def set_value(self, sel: str, value: Any) -> None:
        self.h("setValue", sel, value)

    def click_sel(self, sel: str) -> None:
        self.h("clickSel", sel)

    # -- input dispatch ----------------------------------------------------
    def pointer(self, sel: str, kind: str, **opts: Any) -> bool:
        return self.h("pointer", sel, kind, opts)

    def key(self, sel: str, kind: str, key: str, **opts: Any) -> bool:
        return self.h("key", sel, kind, key, opts)

    def touch(self, sel: str, kind: str, **opts: Any) -> bool:
        return self.h("touch", sel, kind, opts)

    def dial_point(self, value: float) -> dict[str, float]:
        return self.h("dialPoint", value)

    def dial_point_angle(self, deg: float) -> dict[str, float]:
        return self.h("dialPointAngle", deg)

    @staticmethod
    def frames(ms: int) -> int:
        return math.ceil(ms / 16) * 16

    def hold_button(self, sel: str, ms: int = 900) -> None:
        self.pointer(sel, "pointerdown", pointerType="mouse", button=0, pointerId=1)
        self.advance(self.frames(ms))
        self.pointer(sel, "pointerup", pointerType="mouse", button=0, pointerId=1)

    def hold_key(self, sel: str, ms: int = 900, key: str = " ") -> None:
        self.key(sel, "keydown", key)
        self.advance(self.frames(ms))
        self.key(sel, "keyup", key)

    def real_click(self, sel: str, *, button: str = "left") -> None:
        self.page.locator(sel).first.click(button=button)

    def real_pointer_hold(self, sel: str, ms: int, *, then_move: tuple[float, float] | None = None) -> None:
        loc = self.page.locator(sel).first
        box = loc.bounding_box()
        assert box is not None, f"no box for {sel}"
        x = box["x"] + box["width"] / 2
        y = box["y"] + box["height"] / 2
        self.page.mouse.move(x, y)
        self.page.mouse.down()
        self.page.wait_for_function(
            "(sel) => { const el = window.__harness.q(sel); return !!el && !el.classList.contains('is-holding'); }",
            arg=sel,
            timeout=max(2000, ms * 5),
        )
        if then_move:
            self.page.mouse.move(*then_move, steps=3)
        self.page.mouse.up()

    # -- layout ------------------------------------------------------------
    def set_width(self, px: int) -> None:
        self.h("setHostWidth", px)

    def doc_widths(self) -> dict[str, int]:
        return self.h("docWidths")

    def overflowing(self, sel: str = ".card-v2") -> list[dict[str, Any]]:
        return self.h("overflowing", sel)


@pytest.fixture
def card_page(browser, card_source, coverage_collector):
    context = browser.new_context(viewport={"width": 480, "height": 900}, has_touch=True)
    context.set_offline(True)
    requests: list[str] = []
    page_errors: list[str] = []
    context.route("**/*", lambda route: (requests.append(route.request.url), route.abort()))
    context.add_init_script(NET_BLOCK_JS)
    page = context.new_page()
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.set_content(
        "<!doctype html><html><head><style>"
        "html,body{margin:0;padding:0}#host{display:block;}"
        "</style></head><body><div id='host'></div></body></html>"
    )
    page.add_script_tag(content=HARNESS_JS)
    cdp = context.new_cdp_session(page)
    cdp.send("Debugger.enable")
    cdp.send("Profiler.enable")
    cdp.send("Profiler.startPreciseCoverage", {"callCount": True, "detailed": True})
    page.add_script_tag(type="module", content=card_source)
    page.wait_for_function("() => !!customElements.get('humidifier-card')")
    try:
        yield page
    finally:
        cov = cdp.send("Profiler.takePreciseCoverage")
        coverage_collector.add_take(cdp, cov, card_source)
        assert requests == [], f"page attempted network: {requests}"
        assert page_errors == [], f"uncaught page errors: {page_errors}"
        context.close()


@pytest.fixture
def make_ui(card_page):
    def factory(**kwargs) -> Ui:
        ui = Ui.create_card(card_page, **kwargs)
        return ui
    return factory


@pytest.fixture
def card(make_ui):
    def factory(
        config: Any = None,
        *,
        states: Any = None,
        state_overrides: Any = None,
        language: str = "pl",
        call_mode: str = "resolve",
        width: int = 360,
        fake_clock: bool = True,
        set_config: bool = True,
        set_hass: bool = True,
        config_after_hass: bool = False,
        **hass_opts: Any,
    ) -> Ui:
        ui = make_ui(
            states=states,
            state_overrides=state_overrides,
            language=language,
            call_mode=call_mode,
            width=width,
            fake_clock=fake_clock,
        )
        ui.build(
            config=config,
            set_config=set_config,
            set_hass=set_hass,
            config_after_hass=config_after_hass,
            **hass_opts,
        )
        return ui
    return factory


@pytest.fixture
def editor(card_page):
    def factory(
        config: Any = None,
        *,
        states: Any = None,
        language: str = "pl",
        width: int = 480,
        set_config: bool = True,
        set_hass: bool = True,
        **hass_opts: Any,
    ) -> Ui:
        ui = Ui.create_editor(card_page, states=states, language=language, width=width)
        ui.editor_build(config=config, set_config=set_config, set_hass=set_hass, **hass_opts)
        return ui
    return factory


# ---------------------------------------------------------------------------
# Blueprint fixtures
# ---------------------------------------------------------------------------

CONTROLLER_DEFAULT_INPUTS = {
    "humidifier_entity": "humidifier.test",
    "automation_helper": "input_boolean.helper",
    "room_selector": "input_select.room",
    "min_humidity": "input_number.min",
    "max_humidity": "input_number.max",
    "home_zone": "zone.home",
    "room_1_name": "Sypialnia",
    "room_1_sensor": "sensor.r1",
    "room_2_name": "Pokój",
    "room_2_sensor": "sensor.r2",
    "room_3_name": "",
    "room_3_sensor": "",
    "room_4_name": "",
    "room_4_sensor": "",
    "window_sensors": ["binary_sensor.window"],
    "ventilation_switch": "switch.vent",
    "debounce_seconds": 180,
    "confirm_seconds": 0,
    "turn_on_timer": "timer.turn_on",
    "turn_off_timer": "timer.turn_off",
}

CONTROLLER_DEFAULT_STATES = {
    "humidifier.test": "on",
    "input_boolean.helper": "on",
    "input_select.room": "Sypialnia",
    "input_number.min": "40",
    "input_number.max": "45",
    "zone.home": "1",
    "binary_sensor.window": "off",
    "switch.vent": "off",
    "sensor.r1": "39.0",
    "sensor.r2": "50.0",
    "timer.turn_on": "idle",
    "timer.turn_off": "idle",
}


@pytest.fixture
def controller_factory():
    def factory(
        inputs: dict[str, Any] | None = None,
        states: dict[str, Any] | None = None,
        *,
        clock: Clock | None = None,
        label: str = "controller.yaml",
    ) -> BlueprintRun:
        merged_inputs = dict(CONTROLLER_DEFAULT_INPUTS)
        merged_inputs.update(inputs or {})
        run = BlueprintRun(
            ROOT / "blueprints" / "automation" / "humidifier_controller.yaml",
            merged_inputs,
            label=label,
            clock=clock or Clock(),
        )
        merged_states = dict(CONTROLLER_DEFAULT_STATES)
        merged_states.update(states or {})
        for entity_id, value in merged_states.items():
            if value is None:
                continue
            run.harness.set_state(entity_id, value)
        return run
    return factory


@pytest.fixture
def priority_factory():
    def factory(
        inputs: dict[str, Any] | None = None,
        states: dict[str, Any] | None = None,
        *,
        clock: Clock | None = None,
        label: str = "priority.yaml",
    ) -> BlueprintRun:
        merged_inputs = {
            "humidifier_entity": "humidifier.test",
            "ventilation_switch": "switch.vent",
        }
        merged_inputs.update(inputs or {})
        run = BlueprintRun(
            ROOT / "blueprints" / "automation" / "humidifier_ventilation_priority.yaml",
            merged_inputs,
            label=label,
            clock=clock or Clock(),
        )
        merged_states = {"humidifier.test": "on", "switch.vent": "on"}
        merged_states.update(states or {})
        for entity_id, value in merged_states.items():
            run.harness.set_state(entity_id, value)
        return run
    return factory


# ---------------------------------------------------------------------------
# Full-run coverage gates
# ---------------------------------------------------------------------------


def _is_full_run(session) -> bool:
    test_dir = TESTS_DIR
    expected = {p.resolve() for p in test_dir.glob("test_*.py")}
    collected = {Path(item.path).resolve() for item in session.items}
    if not expected or not expected.issubset(collected):
        return False
    if session.config.option.collectonly:
        return False
    if session.config.getoption("keyword"):
        return False
    if session.config.getoption("markexpr"):
        return False
    return True


def pytest_sessionfinish(session, exitstatus):
    terminal = session.config.pluginmanager.get_plugin("terminalreporter")

    def line(message: str) -> None:
        if terminal is not None:
            terminal.write_line(message)
        else:
            print(message)

    full = _is_full_run(session)
    if not full:
        line("[coverage] partial test selection: coverage gates skipped")
        return

    collector: CardCoverage | None = getattr(session.config, "_card_coverage", None)
    failed = False
    if collector is None or collector.takes == 0:
        line("[coverage] FAIL: no card coverage was collected")
        failed = True
    else:
        location_pct, function_pct, _ = collector.report()
        total_locations = len(collector.locations or [])
        covered_locations = len(collector.covered)
        uncovered = sorted(set(collector.location_keys) - collector.covered)
        uncovered_functions = sorted(set(collector.functions) - collector.executed_functions)
        minimum = float(os.environ.get("CARD_COVERAGE_MIN") or "100")
        line(
            f"[coverage] card statements: {covered_locations}/{total_locations} ({location_pct:.2f}%), "
            f"functions: {len(collector.executed_functions)}/{len(collector.functions)} ({function_pct:.2f}%), "
            f"takes: {collector.takes}"
        )
        if uncovered:
            by_line: dict[int, list[int]] = {}
            for line_no, col in uncovered:
                by_line.setdefault(line_no, []).append(col)
            source_lines = (collector.source or "").split("\n")
            for line_no in sorted(by_line)[:80]:
                snippet = source_lines[line_no - 1].strip() if 0 < line_no <= len(source_lines) else ""
                line(f"[coverage] uncovered line {line_no} cols {by_line[line_no]}: {snippet[:100]}")
            if len(by_line) > 80:
                line(f"[coverage] ... {len(by_line) - 80} more uncovered lines")
        if uncovered_functions:
            line("[coverage] uncovered functions:")
            for key in uncovered_functions[:60]:
                name, func_line = collector.functions[key]
                line(f"[coverage]   {name} (line {func_line}, {key})")
        if location_pct < minimum or function_pct < minimum:
            line(f"[coverage] FAIL: below required {minimum:.0f}% card coverage")
            failed = True

    missing = ha_template.missing_branch_polarities()
    if missing:
        line(f"[coverage] FAIL: {len(missing)} blueprint conditions saw only one outcome:")
        for key, outcomes in missing.items():
            line(f"[coverage]   {key}: observed {sorted(outcomes)}")
        failed = True
    else:
        line(f"[coverage] blueprint conditions: {len(ha_template.BRANCH_KEYS)}/{len(ha_template.BRANCH_KEYS)} observed both true and false")

    if failed:
        session.exitstatus = 1
