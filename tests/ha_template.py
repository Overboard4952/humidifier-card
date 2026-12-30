"""Offline evaluator for the humidifier-card automation blueprints.

Semantics follow Home Assistant 2026.12.4: template rendering strips output and
parses literals/numbers, states() returns 'unknown' for missing entities,
variables render sequentially with run variables taking precedence, and the
number test rejects non-finite values. HA's trigger-transition arming and
queued execution are intentionally not modeled.
"""

from __future__ import annotations

import ast
import math
import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import jinja2
import yaml
from jinja2 import nodes
from jinja2.compiler import CodeGenerator

# ---------------------------------------------------------------------------
# Template branch coverage (shared across a pytest session)
# ---------------------------------------------------------------------------

BRANCH_KEYS: set[str] = set()
BRANCH_OUTCOMES: dict[str, set[bool]] = defaultdict(set)
UNDEFINED_USED: set[str] = set()


def reset_branch_coverage() -> None:
    BRANCH_KEYS.clear()
    BRANCH_OUTCOMES.clear()
    UNDEFINED_USED.clear()


def _record_branch(key: str, value: Any) -> Any:
    BRANCH_OUTCOMES[key].add(bool(value))
    return value


def missing_branch_polarities() -> dict[str, set[bool]]:
    return {key: BRANCH_OUTCOMES.get(key, set()) for key in sorted(BRANCH_KEYS) if BRANCH_OUTCOMES.get(key, set()) != {True, False}}


class _CovCodeGenerator(CodeGenerator):
    """Injects cov_test(key, value) around every Jinja if and inline-conditional test."""

    def __init__(self, environment, name, filename, stream=None, defer_init=False, optimized=True):
        super().__init__(environment, name, filename, stream, defer_init, optimized)
        self._cov_counts: dict[str, int] = defaultdict(int)

    def _cov_key(self, kind: str, node: nodes.Node) -> str:
        base = f"{self.name}:{kind}:{node.lineno}"
        seq = self._cov_counts[base]
        self._cov_counts[base] = seq + 1
        key = base if seq == 0 else f"{base}:{seq}"
        BRANCH_KEYS.add(key)
        return key

    def visit_If(self, node: nodes.If, frame) -> None:
        if_frame = frame.soft()
        self.writeline("if ", node)
        self.write(f"environment.globals['cov_test']({self._cov_key('if', node)!r}, (")
        self.visit(node.test, if_frame)
        self.write(")):")
        self.indent()
        self.blockvisit(node.body, if_frame)
        self.outdent()
        for elif_ in node.elif_:
            self.writeline("elif ", elif_)
            self.write(f"environment.globals['cov_test']({self._cov_key('elif', elif_)!r}, (")
            self.visit(elif_.test, if_frame)
            self.write(")):")
            self.indent()
            self.blockvisit(elif_.body, if_frame)
            self.outdent()
        if node.else_:
            self.writeline("else:")
            self.indent()
            self.blockvisit(node.else_, if_frame)
            self.outdent()

    def visit_CondExpr(self, node: nodes.CondExpr, frame) -> None:
        frame = frame.soft()
        key = self._cov_key("cond", node)
        self.write("(")
        self.visit(node.expr1, frame)
        self.write(f" if environment.globals['cov_test']({key!r}, (")
        self.visit(node.test, frame)
        self.write(")) else ")
        if node.expr2 is not None:
            self.visit(node.expr2, frame)
        else:
            self.write(
                f'cond_expr_undefined("the inline if-expression on'
                f" {self.position(node)} evaluated to false and no else"
                f' section was defined.")'
            )
        self.write(")")


# ---------------------------------------------------------------------------
# HA-like primitives
# ---------------------------------------------------------------------------


def is_number(value: Any) -> bool:
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def result_as_boolean(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in ("true", "on", "yes", "1")
    return bool(value)


def parse_result(text: str) -> Any:
    if not text:
        return ""
    try:
        value = ast.literal_eval(text)
    except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
        return text
    if isinstance(value, str):
        return text
    return value


class RecordedUndefined(jinja2.Undefined):
    def _record(self) -> None:
        if self._undefined_name:
            UNDEFINED_USED.add(str(self._undefined_name))

    def __str__(self) -> str:
        self._record()
        return ""

    def __html__(self) -> str:
        self._record()
        return ""

    def __iter__(self):
        self._record()
        return iter(())

    def __bool__(self) -> bool:
        self._record()
        return False

    def __len__(self) -> int:
        self._record()
        return 0

    def __repr__(self) -> str:
        self._record()
        return ""


@dataclass
class State:
    state: str
    attributes: dict[str, Any] = field(default_factory=dict)
    last_changed: datetime = field(default_factory=lambda: datetime.now(UTC))


class Clock:
    def __init__(self, now_ts: float = 1_800_000_000.0):
        self.now_ts = now_ts

    def now(self) -> datetime:
        return datetime.fromtimestamp(self.now_ts, UTC)

    def advance(self, seconds: float) -> None:
        self.now_ts += seconds


class StatesView:
    def __init__(self, harness: "Harness"):
        self._harness = harness

    def __call__(self, entity_id: Any, rounded: bool = False, with_unit: bool = False) -> str:
        state = self._harness.states_map.get(entity_id)
        return "unknown" if state is None else state.state

    def __getitem__(self, entity_id: Any):
        return self._harness.states_map.get(entity_id)


# ---------------------------------------------------------------------------
# YAML loading
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class InputRef:
    name: str


class _Loader(yaml.SafeLoader):
    pass


def _input_constructor(loader: yaml.SafeLoader, node: yaml.Node) -> InputRef:
    return InputRef(loader.construct_scalar(node))


_Loader.add_constructor("!input", _input_constructor)


def load_raw_blueprint(path: Path) -> dict[str, Any]:
    return yaml.load(path.read_text(encoding="utf-8"), Loader=_Loader)


def collect_input_refs(value: Any) -> set[str]:
    if isinstance(value, InputRef):
        return {value.name}
    if isinstance(value, dict):
        out: set[str] = set()
        for item in value.values():
            out |= collect_input_refs(item)
        return out
    if isinstance(value, list):
        out = set()
        for item in value:
            out |= collect_input_refs(item)
        return out
    return set()


def resolve_inputs(value: Any, inputs: dict[str, Any]) -> Any:
    if isinstance(value, InputRef):
        if value.name not in inputs:
            raise KeyError(f"unresolved !input {value.name}")
        return inputs[value.name]
    if isinstance(value, dict):
        return {key: resolve_inputs(item, inputs) for key, item in value.items()}
    if isinstance(value, list):
        return [resolve_inputs(item, inputs) for item in value]
    return value


def blueprint_default_inputs(raw: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, spec in (raw.get("blueprint", {}).get("input") or {}).items():
        out[key] = spec.get("default", "") if isinstance(spec, dict) else ""
    return out


# ---------------------------------------------------------------------------
# Run result types
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Call:
    action: str
    entity_id: Any
    data: dict[str, Any]


@dataclass
class RunResult:
    calls: list[Call]
    stopped: str | None
    variables: dict[str, Any]
    conditions_passed: bool = True


class _Stop(Exception):
    def __init__(self, reason: str):
        self.reason = reason


class BlueprintRun:
    def __init__(self, path: Path, inputs: dict[str, Any] | None = None, *, label: str | None = None, clock: Clock | None = None):
        self.path = Path(path)
        self.label = label or self.path.name
        self.clock = clock or Clock()
        self.raw = load_raw_blueprint(self.path)
        declared = set((self.raw.get("blueprint", {}).get("input") or {}).keys())
        refs = collect_input_refs(self.raw)
        unknown = refs - declared
        if unknown:
            raise KeyError(f"{self.label}: !input references undeclared inputs {sorted(unknown)}")
        merged_inputs = blueprint_default_inputs(self.raw)
        merged_inputs.update(inputs or {})
        self.inputs = merged_inputs
        self.doc = resolve_inputs(self.raw, merged_inputs)
        self.blueprint = self.doc.get("blueprint", {})
        self.trigger_variables = self.doc.get("trigger_variables") or {}
        self.variables = self.doc.get("variables") or {}
        self.triggers = self.doc.get("triggers") or []
        self.conditions = self.doc.get("conditions") or []
        self.actions = self.doc.get("actions") or []
        self.harness = Harness(self.clock)
        self._templates: dict[tuple[str, str], jinja2.Template] = {}
        self._precompile_templates()

    def _precompile_templates(self) -> None:
        def walk_templates(value: Any, name: str) -> None:
            if isinstance(value, str):
                if "{{" in value or "{%" in value:
                    self._compile(value, name)
            elif isinstance(value, list):
                for index, item in enumerate(value):
                    walk_templates(item, f"{name}[{index}]")
            elif isinstance(value, dict):
                for key, item in value.items():
                    walk_templates(item, f"{name}.{key}")

        def walk_conditions(conditions: list[Any], name: str) -> None:
            for index, condition in enumerate(conditions):
                if isinstance(condition, dict) and condition.get("condition") == "template":
                    walk_templates(condition["value_template"], f"{name}:condition:{index}:template")

        def walk_actions(actions: list[Any], name: str) -> None:
            for index, action in enumerate(actions):
                if not isinstance(action, dict):
                    continue
                step = f"{name}:action:{index}"
                if "variables" in action:
                    for key, value in (action.get("variables") or {}).items():
                        walk_templates(value, f"{step}.variables.{key}")
                if "if" in action:
                    walk_conditions(action.get("if") or [], f"{step}:if")
                    walk_actions(action.get("then") or [], f"{step}:then")
                    walk_actions(action.get("else") or [], f"{step}:else")
                if "stop" in action:
                    walk_templates(action["stop"], f"{step}:stop")
                if action.get("action") or action.get("service"):
                    walk_templates(action.get("data") or {}, f"{step}:data")
                    walk_templates(action.get("target") or {}, f"{step}:target")

        for key, value in self.trigger_variables.items():
            walk_templates(value, f"{self.label}:trigger_variables.{key}")
        for key, value in self.variables.items():
            walk_templates(value, f"{self.label}:variables.{key}")
        for trigger in self.triggers:
            if isinstance(trigger, dict) and trigger.get("value_template") is not None:
                walk_templates(trigger["value_template"], f"{self.label}:trigger:{trigger.get('id')}")
        walk_conditions(self.conditions, f"{self.label}:conditions")
        walk_actions(self.actions, f"{self.label}:actions")

    def _compile(self, source: str, name: str) -> jinja2.Template:
        key = (name, source)
        cached = self._templates.get(key)
        if cached is not None:
            return cached
        env = self.harness.env
        # Compile with an explicit name so branch coverage keys are stable.
        code = env.compile(source, name=name)
        template = env.template_class.from_code(env, code, env.make_globals(None), None)
        self._templates[key] = template
        return template

    def render(self, source: str, name: str, context: dict[str, Any], *, parse: bool = True) -> Any:
        template = self._compile(source, name)
        before = set(UNDEFINED_USED)
        text = template.render(dict(context))
        new_undefined = UNDEFINED_USED - before
        if new_undefined:
            raise AssertionError(f"{name}: undefined template names used: {sorted(new_undefined)}")
        stripped = text.strip()
        return parse_result(stripped) if parse else stripped

    def render_bool(self, source: str, name: str, context: dict[str, Any]) -> bool:
        return result_as_boolean(self.render(source, name, context, parse=True))

    def render_value(self, value: Any, name: str, context: dict[str, Any], *, parse: bool = True) -> Any:
        if isinstance(value, str):
            if "{{" in value or "{%" in value:
                return self.render(value, name, context, parse=parse)
            return value
        if isinstance(value, list):
            return [self.render_value(item, f"{name}[{index}]", context, parse=parse) for index, item in enumerate(value)]
        if isinstance(value, dict):
            return {
                key: self.render_value(item, f"{name}.{key}", context, parse=parse)
                for key, item in value.items()
            }
        return value

    def render_complex_dict(self, mapping: dict[str, Any], base_name: str, context: dict[str, Any], *, parse: bool = True) -> dict[str, Any]:
        rendered = dict(context)
        for key, value in mapping.items():
            if key in rendered:
                continue
            rendered[key] = self.render_value(value, f"{base_name}.{key}", rendered, parse=parse)
        return rendered

    def _base_context(self, run_variables: dict[str, Any] | None = None) -> dict[str, Any]:
        context: dict[str, Any] = {"this": None, "trigger": {"id": None, "platform": None}}
        if run_variables:
            context.update(run_variables)
        for key, value in self.trigger_variables.items():
            if key in context:
                continue
            context[key] = self.render_value(value, f"{self.label}:trigger_variables.{key}", context)
        for key, value in self.variables.items():
            if key in context:
                continue
            context[key] = self.render_value(value, f"{self.label}:variables.{key}", context)
        return context

    def trigger_template(self, trigger_id: str) -> bool:
        trigger = next((item for item in self.triggers if isinstance(item, dict) and item.get("id") == trigger_id), None)
        if trigger is None:
            raise KeyError(f"{self.label}: no trigger id {trigger_id}")
        template = trigger.get("value_template")
        if template is None:
            raise ValueError(f"{self.label}: trigger {trigger_id} has no value_template")
        context = {"this": None, "trigger": {"id": trigger_id, "platform": trigger.get("trigger")}}
        for key, value in self.trigger_variables.items():
            context[key] = self.render_value(value, f"{self.label}:trigger_variables.{key}", context)
        value = self.render(template, f"{self.label}:trigger:{trigger_id}", context, parse=True)
        return result_as_boolean(value)

    def _check_condition(self, condition: Any, context: dict[str, Any], name: str) -> bool:
        if not isinstance(condition, dict):
            raise ValueError(f"{name}: unsupported condition {condition!r}")
        kind = condition.get("condition")
        if kind == "template":
            return self.render_bool(condition["value_template"], f"{name}:template", context)
        if kind == "state":
            entity_id = self.render_value(condition.get("entity_id"), f"{name}:entity_id", context)
            expected = condition.get("state")
            return self.harness.is_state(entity_id, expected)
        raise ValueError(f"{name}: unsupported condition kind {kind!r}")

    def _check_conditions(self, conditions: list[Any], context: dict[str, Any], name: str) -> bool:
        for index, condition in enumerate(conditions):
            if not self._check_condition(condition, context, f"{name}:condition:{index}"):
                return False
        return True

    def _execute_actions(self, actions: list[Any], context: dict[str, Any], name: str) -> None:
        for index, action in enumerate(actions):
            step_name = f"{name}:action:{index}"
            if not isinstance(action, dict):
                raise ValueError(f"{step_name}: unsupported action {action!r}")
            if "variables" in action:
                mapping = action["variables"] or {}
                for key, value in mapping.items():
                    if key in context:
                        continue
                    context[key] = self.render_value(value, f"{step_name}.variables.{key}", context)
                continue
            if "if" in action:
                passed = self._check_conditions(action.get("if") or [], context, f"{step_name}:if")
                branch = action.get("then", []) if passed else action.get("else", [])
                self._execute_actions(branch, context, f"{step_name}:{'then' if passed else 'else'}")
                continue
            if "stop" in action:
                reason = self.render_value(action["stop"], f"{step_name}:stop", context, parse=False)
                raise _Stop(str(reason))
            action_name = action.get("action") or action.get("service")
            if action_name:
                data = self.render_value(action.get("data") or {}, f"{step_name}:data", context)
                target = self.render_value(action.get("target") or {}, f"{step_name}:target", context)
                entity_id = target.get("entity_id") if isinstance(target, dict) else None
                self.harness.calls.append(Call(action=str(action_name), entity_id=entity_id, data=data))
                continue
            raise ValueError(f"{step_name}: unsupported action keys {sorted(action.keys())}")

    def run(self, trigger_id: str | None = None, variables: dict[str, Any] | None = None) -> RunResult:
        context = self._base_context({"trigger": {"id": trigger_id, "platform": None}, **(variables or {})})
        conditions_passed = self._check_conditions(self.conditions, context, f"{self.label}:conditions")
        if not conditions_passed:
            return RunResult(calls=[], stopped=None, variables=context, conditions_passed=False)
        try:
            self._execute_actions(self.actions, context, f"{self.label}:actions")
            stopped = None
        except _Stop as stop:
            stopped = stop.reason
        return RunResult(calls=list(self.harness.calls), stopped=stopped, variables=context)


class Harness:
    def __init__(self, clock: Clock | None = None):
        self.clock = clock or Clock()
        self.states_map: dict[str, State] = {}
        self.calls: list[Call] = []
        self.states = StatesView(self)
        self.env = jinja2.Environment(undefined=RecordedUndefined)
        self.env.code_generator_class = _CovCodeGenerator
        self.env.globals.update({
            "states": self.states,
            "is_state": self.is_state,
            "state_attr": self.state_attr,
            "as_timestamp": self.as_timestamp,
            "now": self.clock.now,
            "utcnow": self.clock.now,
            "cov_test": _record_branch,
        })
        self.env.tests["number"] = is_number

    def set_state(self, entity_id: str, state: Any, attributes: dict[str, Any] | None = None, *, ago: float = 1000.0) -> None:
        self.states_map[entity_id] = State(
            state=str(state),
            attributes=dict(attributes or {}),
            last_changed=datetime.fromtimestamp(self.clock.now_ts - ago, UTC),
        )

    def remove_state(self, entity_id: str) -> None:
        self.states_map.pop(entity_id, None)

    def is_state(self, entity_id: Any, expected: Any) -> bool:
        state = self.states(entity_id)
        if isinstance(expected, (list, tuple)):
            return state in expected
        return state == expected

    def state_attr(self, entity_id: Any, attr: str) -> Any:
        state = self.states_map.get(entity_id)
        return None if state is None else state.attributes.get(attr)

    def as_timestamp(self, value: Any, default: Any = None) -> float:
        try:
            if isinstance(value, datetime):
                return value.timestamp()
            if isinstance(value, State):
                return value.last_changed.timestamp()
            if isinstance(value, bool):
                raise ValueError("boolean is not a timestamp")
            if isinstance(value, (int, float)):
                return float(value)
            if isinstance(value, str):
                text = value.strip()
                try:
                    return float(text)
                except ValueError:
                    return datetime.fromisoformat(text).timestamp()
            raise ValueError(f"unsupported timestamp value {value!r}")
        except (TypeError, ValueError):
            if default is not None:
                return default
            raise
