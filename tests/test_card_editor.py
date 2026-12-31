from __future__ import annotations

import pytest


def check_value(ui, sel, expected):
    actual = ui.value(sel)
    assert actual == expected, f"{sel} value {actual!r} != {expected!r}"


def last_event(ui):
    events = ui.events()
    assert events, "expected a config-changed event"
    event = events[-1]
    assert event["bubbles"] is True
    assert event["composed"] is True
    assert event["targetIsEditor"] is True
    assert event["detailKeys"] == ["config"]
    return event["config"]


@pytest.mark.parametrize(
    "config,language,hass_language,locale,heading,checks",
    [
        (
            {},
            "pl",
            None,
            None,
            "Karta",
            {
                "title": "",
                "subtitle_mode": "auto",
                "subtitle_hidden": True,
                "language": "",
                "room_none": "Nie wybrano",
                "hold_ms": "900",
                "min_value": "25",
                "max_value": "80",
                "step": "1",
                "room_rows": 2,
                "fan_rows": 0,
                "labels_json": "{}",
                "translations_json": "{}",
                "checked_flags": ["show_automation", "show_fan", "show_light", "show_sound",
                                  "show_thresholds", "show_dial", "show_status", "show_alerts",
                                  "show_footer", "show_rooms", "hold_to_toggle", "room_hold_to_toggle"],
                "unchecked_flags": ["show_timers"],
            },
        ),
        (
            {
                "title": "My title",
                "subtitle": "Sub",
                "language": "pl",
                "accent_color": "#123456",
                "room_none_option": "Brak",
                "hold_ms": 500,
                "min_value": 30,
                "max_value": 70,
                "step": 2,
                "rooms": [{"name": "R1", "entity": "sensor.r1", "visible": False}],
                "fan_levels": [{"value": "V1", "label": "L1"}, "Level2"],
                "labels": {"title": "T"},
                "translations": {"en": {"title": "X"}},
                "show_fan": False,
                "show_dial": False,
                "show_timers": True,
                "turn_on_timer": "timer.turn_on",
                "turn_off_timer": "timer.turn_off",
                "hold_to_toggle": False,
                "room_hold_to_toggle": False,
            },
            "pl",
            None,
            None,
            "Karta",
            {
                "title": "My title",
                "subtitle_mode": "custom",
                "subtitle_hidden": False,
                "subtitle": "Sub",
                "language": "pl",
                "accent": "#123456",
                "room_none": "Brak",
                "hold_ms": "500",
                "min_value": "30",
                "max_value": "70",
                "step": "2",
                "room_rows": 1,
                "fan_rows": 2,
                "labels_json": '{\n  "title": "T"\n}',
                "translations_json": '{\n  "en": {\n    "title": "X"\n  }\n}',
                "unchecked_flags": ["show_fan", "show_dial", "hold_to_toggle", "room_hold_to_toggle"],
                "checked_flags": ["show_automation", "show_light", "show_timers"],
            },
        ),
        (
            {"subtitle": False},
            "pl",
            None,
            None,
            "Karta",
            {"subtitle_mode": "hidden", "subtitle_hidden": True, "subtitle": ""},
        ),
        (
            {"subtitle": ""},
            "en",
            None,
            None,
            "Card",
            {"subtitle_mode": "hidden", "subtitle_hidden": True, "subtitle": ""},
        ),
        (
            {"subtitle": "Keep"},
            "pl",
            None,
            None,
            "Karta",
            {"subtitle_mode": "custom", "subtitle_hidden": False, "subtitle": "Keep"},
        ),
        (
            {"language": "auto"},
            "en",
            None,
            None,
            "Card",
            {"language": ""},
        ),
        (
            {"language": "de"},
            "pl",
            None,
            None,
            "Card",
            {"language": "de"},
        ),
        (
            {"language": "pl-PL"},
            "en",
            None,
            None,
            "Karta",
            {"language": "pl-PL"},
        ),
        (
            {"language": "-"},
            "pl",
            None,
            None,
            "Card",
            {"language": "-"},
        ),
        (
            {},
            "",
            "en",
            None,
            "Card",
            {"language": ""},
        ),
        (
            {},
            "",
            None,
            "en",
            "Card",
            {"language": ""},
        ),
        (
            {"rooms": "bad", "fan_levels": {"bad": 1}, "labels": "bad", "translations": 5},
            "pl",
            None,
            None,
            "Karta",
            {"room_rows": 2, "fan_rows": 0, "labels_json": "{}", "translations_json": "{}"},
        ),
        (
            {"rooms": [None], "fan_levels": [None, {"value": None, "label": None}]},
            "pl",
            None,
            None,
            "Karta",
            {"room_rows": 1, "fan_rows": 2},
        ),
    ],
)
def test_editor_render_matrix(editor, config, language, hass_language, locale, heading, checks):
    ui = editor(config=config, language=language, hass_language=hass_language, locale=locale)
    assert ui.text('[data-section="card"] h3') == heading
    assert ui.text('[data-section="entities"] h3') in ("Encje", "Entities")
    assert ui.text('[data-section="rooms"] h3') in ("Pokoje", "Rooms")
    assert ui.text('[data-section="sections"] h3') in ("Sekcje", "Sections")
    assert ui.text('[data-section="behavior"] h3') in ("Zachowanie", "Behavior")
    assert ui.text('[data-section="fan_levels"] h3') in ("Poziomy nawiewu", "Fan levels")
    assert ui.text('[data-section="advanced"] summary') in ("Zaawansowane", "Advanced")

    for key, expected in checks.items():
        if key == "title":
            check_value(ui, '[data-key="title"]', expected)
        elif key == "subtitle_mode":
            check_value(ui, "[data-subtitle-mode]", expected)
        elif key == "subtitle_hidden":
            assert ui.hidden("[data-subtitle-text]") is expected
        elif key == "subtitle":
            check_value(ui, '[data-key="subtitle"]', expected)
        elif key == "language":
            check_value(ui, '[data-key="language"]', expected)
        elif key == "accent":
            check_value(ui, '[data-key="accent_color"]', expected)
        elif key == "room_none":
            check_value(ui, '[data-key="room_none_option"]', expected)
        elif key in ("hold_ms", "min_value", "max_value", "step"):
            check_value(ui, f'[data-key="{key}"]', expected)
        elif key == "room_rows":
            assert ui.count("[data-room-row]") == expected
        elif key == "fan_rows":
            assert ui.count("[data-fan-row]") == expected
        elif key == "labels_json":
            check_value(ui, '[data-json="labels"]', expected)
        elif key == "translations_json":
            check_value(ui, '[data-json="translations"]', expected)
        elif key == "checked_flags":
            for flag in expected:
                assert ui.hidden(f'[data-bool="{flag}"]') is False
                assert ui.prop(f'[data-bool="{flag}"]', "checked") is True, flag
        elif key == "unchecked_flags":
            for flag in expected:
                assert ui.prop(f'[data-bool="{flag}"]', "checked") is False, flag
        else:
            raise AssertionError(f"unknown check {key}")

    if config.get("rooms") == [{"name": "R1", "entity": "sensor.r1", "visible": False}]:
        assert ui.value('[data-room-row] [data-room-field="name"]') == "R1"
        assert ui.value('[data-room-row] [data-room-field="entity"]') == "sensor.r1"
        assert ui.prop('[data-room-row] [data-room-field="visible"]', "checked") is False
    if config.get("fan_levels") == [{"value": "V1", "label": "L1"}, "Level2"]:
        assert ui.value('[data-fan-row] [data-fan-field="value"]') == "V1"
        assert ui.value('[data-fan-row] [data-fan-field="label"]') == "L1"
        assert ui.value('[data-fan-row][data-fan-index="1"] [data-fan-field="value"]') == "Level2"
        assert ui.value('[data-fan-row][data-fan-index="1"] [data-fan-field="label"]') == ""


def test_editor_entity_fields_and_datalists(editor):
    ui = editor(config={})
    assert ui.count("[data-section='entities'] input[data-key]") == 12
    assert ui.attr('[data-key="humidifier_entity"]', "list") == "humidifier-card-entities"
    assert ui.attr('[data-key="humidifier_entity"]', "placeholder") == "humidifier.deerma_jsq2w_2b69_humidifier"
    assert ui.count('[data-key="humidifier_entity"]') == 1
    assert ui.attr('[data-key="turn_on_timer"]', "list") == "humidifier-card-entities"
    assert ui.attr('[data-key="turn_off_timer"]', "list") == "humidifier-card-entities"
    ids = ui.attrs("#humidifier-card-entities option", "value")
    assert ids == sorted(ids)
    assert "humidifier.deerma_jsq2w_2b69_humidifier" in ids
    assert "sensor.deb170_bmehumidity" in ids
    languages = ui.attrs("#humidifier-card-languages option", "value")
    assert languages == ["pl", "en"]
    assert ui.texts("#humidifier-card-languages option") == ["Polski", "English"]
    plain = editor(config={}, set_hass=False)
    assert plain.attrs("#humidifier-card-entities option", "value") == []


def test_editor_timer_options(editor):
    ui = editor(config={})
    assert ui.prop('[data-bool="show_timers"]', "checked") is False
    assert ui.value('[data-key="turn_on_timer"]') == ""
    assert ui.value('[data-key="turn_off_timer"]') == ""
    ui.set_value('[data-bool="show_timers"]', True)
    assert last_event(ui)["show_timers"] is True
    ui.set_value('[data-key="turn_on_timer"]', "timer.turn_on")
    ui.set_value('[data-key="turn_off_timer"]', "timer.turn_off")
    event = last_event(ui)
    assert event["turn_on_timer"] == "timer.turn_on"
    assert event["turn_off_timer"] == "timer.turn_off"
    ui.set_value('[data-key="turn_on_timer"]', "")
    assert "turn_on_timer" not in last_event(ui)

    string_ui = editor(config={"show_timers": "true"})
    assert string_ui.prop('[data-bool="show_timers"]', "checked") is False


def test_editor_escaping(editor):
    ui = editor(config={
        "title": '<b>"&\'x',
        "rooms": [{"name": "<img src=x onerror=1>", "entity": 'sensor.r"1'}],
        "labels": {"k": "<script>alert(1)</script>"},
        "translations": {"en": {"title": "<i>x</i>"}},
    })
    assert ui.value('[data-key="title"]') == '<b>"&\'x'
    assert ui.value('[data-room-row] [data-room-field="name"]') == "<img src=x onerror=1>"
    assert ui.value('[data-room-row] [data-room-field="entity"]') == 'sensor.r"1'
    assert "<script>alert(1)</script>" in ui.value('[data-json="labels"]')
    assert ui.count("script") == 0
    assert ui.count("img") == 0
    assert ui.count("i") == 0


def test_editor_language_field_visibility_and_hass_lifecycle(editor):
    # hass before config: render is a no-op; hass getter still returns the object.
    ui = editor(set_config=False, set_hass=False)
    ui.push_editor_hass(language="pl")
    assert ui.h("editorHassIsSet") is True
    assert ui.h("editorBuilt") is False
    ui.set_editor_config({})
    assert ui.h("editorBuilt") is True
    assert ui.text('[data-section="card"] h3') == "Karta"

    # Same language hass update keeps the DOM; language change re-renders it.
    ui.eval_js("() => { window.__node = window.__harness.q('[data-section=\"card\"]'); }")
    ui.push_editor_hass(language="pl")
    assert ui.eval_js("() => window.__harness.q('[data-section=\"card\"]') === window.__node") is True
    ui.push_editor_hass(language="en")
    assert ui.eval_js("() => window.__harness.q('[data-section=\"card\"]') === window.__node") is False
    assert ui.text('[data-section="card"] h3') == "Card"
    # Changing hass language through hass.language (without config language).
    ui.push_editor_hass(language="", hass_language="pl")
    assert ui.text('[data-section="card"] h3') == "Karta"


def test_editor_setconfig_copy_identity_and_non_object(editor):
    ui = editor(config={})
    assert ui.text('[data-section="card"] h3') == "Karta"
    original = {"title": "A", "rooms": [{"entity": "sensor.a", "name": "A", "visible": True}]}
    ui.set_editor_config(original)
    original["title"] = "Mutated"
    original["rooms"][0]["name"] = "Mutated"
    cfg = ui.editor_config()
    assert cfg["title"] == "A"
    assert cfg["rooms"][0]["name"] == "A"

    ui.eval_js("() => { window.__node = window.__harness.q('[data-section=\"card\"]'); }")
    ui.set_editor_config({"title": "A", "rooms": [{"entity": "sensor.a", "name": "A", "visible": True}]})
    assert ui.eval_js("() => window.__harness.q('[data-section=\"card\"]') === window.__node") is True
    ui.set_editor_config({"title": "B"})
    assert ui.eval_js("() => window.__harness.q('[data-section=\"card\"]') === window.__node") is False
    assert ui.value('[data-key="title"]') == "B"

    ui.set_editor_config(None)
    assert ui.editor_config() == {}
    ui.set_editor_config("not-an-object")
    assert ui.editor_config() == {}


@pytest.mark.parametrize(
    "selector,value,config_before,expected_key,expected_value,deleted",
    [
        ('[data-key="title"]', "Hello", {}, "title", "Hello", False),
        ('[data-key="title"]', "", {"title": "Old"}, "title", None, True),
        ('[data-key="accent_color"]', "#fff", {}, "accent_color", "#fff", False),
        ('[data-key="accent_color"]', "", {"accent_color": "#000"}, "accent_color", None, True),
        ('[data-key="room_none_option"]', "None", {}, "room_none_option", "None", False),
        ('[data-key="room_none_option"]', "", {"room_none_option": "X"}, "room_none_option", None, True),
        ('[data-key="humidifier_entity"]', "humidifier.x", {}, "humidifier_entity", "humidifier.x", False),
        ('[data-key="humidifier_entity"]', "", {"humidifier_entity": "humidifier.y"}, "humidifier_entity", None, True),
        ('[data-key="subtitle"]', "Sub", {}, "subtitle", "Sub", False),
        ('[data-key="subtitle"]', "   ", {"subtitle": "Old"}, "subtitle", None, True),
        ('[data-key="hold_ms"]', "1200", {}, "hold_ms", 1200, False),
        ('[data-key="hold_ms"]', "", {"hold_ms": 500}, "hold_ms", None, True),
        ('[data-key="hold_ms"]', "abc", {"hold_ms": 500}, "hold_ms", None, True),
        ('[data-key="min_value"]', "30", {}, "min_value", 30, False),
        ('[data-key="max_value"]', "70", {}, "max_value", 70, False),
        ('[data-key="step"]', "2", {}, "step", 2, False),
        ('[data-key="step"]', "x", {"step": 1}, "step", None, True),
        ('[data-key="language"]', "en", {}, "language", "en", False),
        ('[data-key="language"]', "", {"language": "pl"}, "language", None, True),
    ],
)
def test_editor_text_and_number_changes(editor, selector, value, config_before, expected_key, expected_value, deleted):
    ui = editor(config=config_before)
    ui.set_value(selector, value)
    cfg = ui.editor_config()
    if deleted:
        assert expected_key not in cfg
    else:
        assert cfg[expected_key] == expected_value
    emitted = last_event(ui)
    assert emitted == cfg


@pytest.mark.parametrize(
    "flag,value",
    [
        ("show_fan", False),
        ("show_dial", False),
        ("show_alerts", False),
        ("hold_to_toggle", False),
        ("room_hold_to_toggle", False),
        ("show_automation", True),
    ],
)
def test_editor_bool_changes(editor, flag, value):
    ui = editor(config={})
    ui.set_value(f'[data-bool="{flag}"]', value)
    assert ui.editor_config()[flag] is value
    assert last_event(ui)[flag] is value


@pytest.mark.parametrize(
    "before,mode,expected_subtitle,text_hidden",
    [
        ({}, "hidden", False, True),
        ({"subtitle": "Existing"}, "hidden", False, True),
        ({"subtitle": False}, "auto", None, True),
        ({}, "auto", None, True),
        ({}, "custom", "", False),
        ({"subtitle": False}, "custom", "", False),
        ({"subtitle": "Keep"}, "custom", "Keep", False),
    ],
)
def test_editor_subtitle_mode_changes(editor, before, mode, expected_subtitle, text_hidden):
    ui = editor(config=before)
    ui.set_value("[data-subtitle-mode]", mode)
    cfg = ui.editor_config()
    if expected_subtitle is None:
        assert "subtitle" not in cfg
    else:
        assert cfg["subtitle"] == expected_subtitle
    assert ui.hidden("[data-subtitle-text]") == text_hidden
    assert last_event(ui) == cfg


@pytest.mark.parametrize(
    "textarea,raw,expected_config,error",
    [
        ('[data-json="labels"]', "   ", {"labels": None}, ""),
        ('[data-json="labels"]', '{"title":"X"}', {"labels": {"title": "X"}}, ""),
        ('[data-json="labels"]', "{ }", {"labels": None}, ""),
        ('[data-json="labels"]', "{bad", {"labels": {"old": 1}}, "Nieprawidłowy JSON"),
        ('[data-json="labels"]', "[1]", {"labels": {"old": 1}}, "Nieprawidłowy JSON"),
        ('[data-json="labels"]', "5", {"labels": {"old": 1}}, "Nieprawidłowy JSON"),
        ('[data-json="labels"]', "null", {"labels": {"old": 1}}, "Nieprawidłowy JSON"),
        ('[data-json="translations"]', '{"en":{"title":"T"}}', {"translations": {"en": {"title": "T"}}}, ""),
        ('[data-json="translations"]', "oops", {"translations": {"old": 1}}, "Nieprawidłowy JSON"),
    ],
)
def test_editor_json_changes(editor, textarea, raw, expected_config, error):
    key = "labels" if "labels" in textarea else "translations"
    before = {key: {"old": 1}}
    ui = editor(config=before)
    ui.set_value(textarea, raw)
    cfg = ui.editor_config()
    if expected_config[key] is None:
        assert key not in cfg
    else:
        assert cfg[key] == expected_config[key]
    assert ui.text(f'[data-error="{key}"]') == error
    if error:
        assert ui.events() == []
    else:
        assert last_event(ui) == cfg


def test_editor_json_invalid_english_and_error_clear(editor):
    ui = editor(config={"labels": {"old": 1}}, language="en")
    ui.set_value('[data-json="labels"]', "{bad")
    assert ui.text('[data-error="labels"]') == "Invalid JSON"
    assert ui.editor_config()["labels"] == {"old": 1}
    ui.set_value('[data-json="labels"]', '{"x": 1}')
    assert ui.text('[data-error="labels"]') == ""
    assert ui.editor_config()["labels"] == {"x": 1}


def test_editor_room_field_changes_initialize_defaults(editor):
    ui = editor(config={})
    assert ui.count("[data-room-row]") == 2
    ui.set_value('[data-room-row][data-room-index="0"] [data-room-field="name"]', "Changed")
    cfg = ui.editor_config()
    assert len(cfg["rooms"]) == 2
    assert cfg["rooms"][0]["name"] == "Changed"
    assert cfg["rooms"][1]["name"] == "Pokój"
    assert last_event(ui)["rooms"][0]["name"] == "Changed"

    ui.set_value('[data-room-row][data-room-index="1"] [data-room-field="entity"]', "sensor.new")
    ui.set_value('[data-room-row][data-room-index="1"] [data-room-field="visible"]', False)
    cfg = ui.editor_config()
    assert cfg["rooms"][1]["entity"] == "sensor.new"
    assert cfg["rooms"][1]["visible"] is False
    ui.set_value('[data-room-row][data-room-index="1"] [data-room-field="visible"]', True)
    assert ui.editor_config()["rooms"][1]["visible"] is True

    # The editor clones defaults instead of mutating DEFAULTS.
    ui2 = editor(config={})
    assert ui2.count("[data-room-row]") == 2
    assert ui2.value('[data-room-row][data-room-index="0"] [data-room-field="name"]') == "Sypialnia"


def test_editor_fan_field_changes_and_add_initialize(editor):
    ui = editor(config={"fan_levels": [{"value": "V1", "label": "L1"}]})
    ui.set_value('[data-fan-row][data-fan-index="0"] [data-fan-field="value"]', "V2")
    ui.set_value('[data-fan-row][data-fan-index="0"] [data-fan-field="label"]', "L2")
    assert ui.editor_config()["fan_levels"] == [{"value": "V2", "label": "L2"}]

    # Missing fan_levels: add-fan initializes the list and renders a row.
    ui = editor(config={})
    assert ui.count("[data-fan-row]") == 0
    ui.click_sel("[data-add-fan]")
    assert ui.count("[data-fan-row]") == 1
    assert ui.editor_config()["fan_levels"] == [{"value": "", "label": ""}]
    assert len(ui.events()) == 1
    ui.set_value('[data-fan-row] [data-fan-field="value"]', "V")
    ui.set_value('[data-fan-row] [data-fan-field="label"]', "L")
    assert ui.editor_config()["fan_levels"] == [{"value": "V", "label": "L"}]


def test_editor_non_button_click_is_ignored(editor):
    ui = editor(config={})
    ui.click_sel('[data-key="title"]')
    assert ui.events() == []


def test_editor_click_add_and_remove(editor):
    ui = editor(config={})
    # Add room twice: first initializes rooms from defaults, second appends.
    ui.click_sel("[data-add-room]")
    assert ui.count("[data-room-row]") == 3
    cfg = ui.editor_config()
    assert cfg["rooms"][2] == {"entity": "", "name": "", "visible": True}
    ui.click_sel("[data-add-room]")
    assert ui.count("[data-room-row]") == 4
    assert len(ui.editor_config()["rooms"]) == 4
    assert len(ui.events()) == 2

    ui.click_sel('[data-room-row][data-room-index="3"] [data-remove-room]')
    assert ui.count("[data-room-row]") == 3
    assert len(ui.editor_config()["rooms"]) == 3

    # Add fan twice and remove one.
    ui.click_sel("[data-add-fan]")
    ui.click_sel("[data-add-fan]")
    assert ui.count("[data-fan-row]") == 2
    assert len(ui.editor_config()["fan_levels"]) == 2
    ui.click_sel('[data-fan-row][data-fan-index="0"] [data-remove-fan]')
    assert ui.count("[data-fan-row]") == 1
    assert len(ui.editor_config()["fan_levels"]) == 1
