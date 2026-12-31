from __future__ import annotations

from pathlib import Path

import pytest

from ha_template import (
    BlueprintRun,
    collect_input_refs,
    load_raw_blueprint,
)

ROOT = Path(__file__).resolve().parents[1]
CONTROLLER = ROOT / "blueprints" / "automation" / "humidifier_controller.yaml"
PRIORITY = ROOT / "blueprints" / "automation" / "humidifier_ventilation_priority.yaml"


# ---------------------------------------------------------------------------
# Structure
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "path,mode,max_value,required_trigger_ids",
    [
        (
            CONTROLLER,
            "queued",
            3,
            {
                "low_humidity", "high_humidity", "low_cleared", "high_cleared",
                "sensors_unavailable", "room_changed", "window_changed", "home_changed",
                "auto_disabled", "auto_enabled", "min_threshold_changed",
                "max_threshold_changed", "humidifier_changed", "timer_finished",
                "ha_started", "periodic",
            },
        ),
        (
            PRIORITY,
            "single",
            None,
            {"humidifier_on", "ventilation_on", "ha_started", "periodic"},
        ),
    ],
)
def test_blueprint_structure(path, mode, max_value, required_trigger_ids):
    raw = load_raw_blueprint(path)
    blueprint = raw["blueprint"]
    assert blueprint["domain"] == "automation"
    declared = set(blueprint["input"].keys())
    refs = collect_input_refs(raw)
    assert refs <= declared, f"undeclared !input refs: {sorted(refs - declared)}"
    assert refs == declared, f"unused declared inputs: {sorted(declared - refs)}"

    triggers = raw["triggers"]
    ids = [trigger.get("id") for trigger in triggers]
    assert all(isinstance(trigger_id, str) and trigger_id for trigger_id in ids)
    assert len(ids) == len(set(ids))
    assert required_trigger_ids <= set(ids)

    assert raw.get("mode") == mode
    assert raw.get("max") == max_value

    stop_reasons = []

    def walk_actions(actions):
        for action in actions:
            if "stop" in action:
                stop_reasons.append(action["stop"])
            if "if" in action:
                walk_actions(action.get("then", []))
                walk_actions(action.get("else", []))

    walk_actions(raw.get("actions", []))
    assert all(isinstance(reason, str) and reason.strip() for reason in stop_reasons)
    assert len(stop_reasons) == len(set(stop_reasons))

    if path == CONTROLLER:
        assert isinstance(raw.get("conditions"), list) and raw["conditions"] == []
        assert "trigger_variables" in raw
        assert "variables" not in raw
        template_triggers = {t["id"] for t in triggers if t.get("trigger") == "template"}
        assert template_triggers == {
            "low_humidity", "high_humidity", "low_cleared", "high_cleared", "sensors_unavailable",
        }
    else:
        assert "trigger_variables" not in raw
        assert "variables" in raw
        assert len(raw.get("conditions", [])) == 1
        assert raw["actions"][0]["action"] == "switch.turn_off"


# ---------------------------------------------------------------------------
# Controller trigger templates
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "inputs,states,expected",
    [
        pytest.param(None, None, (True, False, False), id="selected-low"),
        pytest.param(None, {"sensor.r1": "50"}, (False, True, False), id="selected-high"),
        pytest.param(None, {"sensor.r1": "40"}, (False, False, False), id="selected-at-min"),
        pytest.param(None, {"sensor.r1": "45"}, (False, True, False), id="selected-at-max"),
        pytest.param(None, {"sensor.r1": "39.99"}, (True, False, False), id="selected-just-below-min"),
        pytest.param(None, {"sensor.r1": "44.99"}, (False, False, False), id="selected-just-below-max"),
        pytest.param(None, {"sensor.r1": "unavailable"}, (False, False, True), id="selected-unavailable"),
        pytest.param(None, {"sensor.r1": ""}, (False, False, True), id="selected-empty-string"),
        pytest.param(None, {"sensor.r1": " 39.0 "}, (True, False, False), id="selected-whitespace-number"),
        pytest.param(None, {"input_select.room": "Nie wybrano", "sensor.r1": "39", "sensor.r2": "50"},
                     (True, True, False), id="all-room-both"),
        pytest.param(None, {"input_select.room": "Nie wybrano", "sensor.r1": "39", "sensor.r2": "41"},
                     (True, False, False), id="all-room-low"),
        pytest.param(None, {"input_select.room": "Nie wybrano", "sensor.r1": "41", "sensor.r2": "46"},
                     (False, True, False), id="all-room-high"),
        pytest.param(None, {"input_select.room": "Nie wybrano", "sensor.r1": "40", "sensor.r2": "44"},
                     (False, False, False), id="all-room-ready"),
        pytest.param(None, {"input_select.room": "Nie wybrano", "sensor.r1": "unavailable", "sensor.r2": "41"},
                     (False, False, True), id="all-room-unavailable"),
        pytest.param(
            {"room_1_name": "", "room_1_sensor": "", "room_2_name": "", "room_2_sensor": ""},
            {"sensor.r1": "39", "sensor.r2": "50"},
            (False, False, True),
            id="all-room-no-configured-rooms",
        ),
        pytest.param(None, {"input_number.min": "unavailable"}, (False, False, False), id="invalid-min-missing"),
        pytest.param(None, {"input_number.min": "50", "input_number.max": "45", "sensor.r1": "30"},
                     (False, False, False), id="invalid-thresholds-reversed"),
        pytest.param(None, {"input_number.max": "abc"}, (False, False, False), id="invalid-max-nonnumeric"),
        pytest.param(
            {"room_2_name": "Sypialnia", "room_2_sensor": "sensor.r2"},
            {"sensor.r1": "39", "sensor.r2": "50"},
            (True, False, False),
            id="duplicate-room-first-match",
        ),
        pytest.param(
            {"room_1_sensor": "", "room_2_name": "Sypialnia", "room_2_sensor": "sensor.r2"},
            {"sensor.r1": "39", "sensor.r2": "50"},
            (False, True, False),
            id="duplicate-room-first-blank-sensor",
        ),
        pytest.param(
            {"room_1_name": "  Sypialnia "},
            {"input_select.room": " sypialnia ", "sensor.r1": "39"},
            (True, False, False),
            id="room-name-case-whitespace",
        ),
        pytest.param(
            None,
            {"input_number.min": "45", "input_number.max": "45", "sensor.r1": "45"},
            (False, False, False),
            id="equal-thresholds-no-trigger",
        ),
        pytest.param(
            {"room_1_sensor": " sensor.r1 "},
            {"sensor.r1": "39"},
            (True, False, False),
            id="selected-whitespace-sensor",
        ),
        pytest.param(
            {"room_1_sensor": " sensor.r1 ", "room_2_sensor": " sensor.r2 "},
            {"input_select.room": "Nie wybrano", "sensor.r1": "39", "sensor.r2": "42"},
            (True, False, False),
            id="all-room-whitespace-sensors",
        ),
        pytest.param(
            None,
            {"input_select.room": "unknown", "sensor.r1": "39", "sensor.r2": "50"},
            (True, True, False),
            id="selector-unknown-uses-all-room",
        ),
        pytest.param(
            {
                "room_3_name": "Łazienka", "room_3_sensor": "sensor.r3",
                "room_4_name": "Kuchnia", "room_4_sensor": "sensor.r4",
            },
            {"input_select.room": "Nie wybrano", "sensor.r1": "41", "sensor.r2": "42",
             "sensor.r3": "43", "sensor.r4": "30"},
            (True, False, False),
            id="four-rooms-room4-low",
        ),
        pytest.param(
            {
                "room_3_name": "Łazienka", "room_3_sensor": "sensor.r3",
                "room_4_name": "Kuchnia", "room_4_sensor": "sensor.r4",
            },
            {"input_select.room": "Nie wybrano", "sensor.r1": "41", "sensor.r2": "42",
             "sensor.r3": "unavailable", "sensor.r4": "43"},
            (False, False, True),
            id="four-rooms-room3-unavailable",
        ),
        pytest.param(
            {"room_2_sensor": ""},
            {"sensor.r1": "39"},
            (True, False, False),
            id="blank-room-sensor-ignored",
        ),
    ],
)
def test_controller_trigger_templates(controller_factory, inputs, states, expected):
    run = controller_factory(inputs=inputs, states=states)
    low, high, unavailable = expected
    actual = (
        run.trigger_template("low_humidity"),
        run.trigger_template("high_humidity"),
        run.trigger_template("low_cleared"),
        run.trigger_template("high_cleared"),
        run.trigger_template("sensors_unavailable"),
    )
    assert actual == (low, high, not low, not high, unavailable)


def test_controller_trigger_template_lookup_errors(controller_factory):
    run = controller_factory()
    with pytest.raises(KeyError):
        run.trigger_template("missing_trigger")
    trigger = next(item for item in run.triggers if item.get("id") == "room_changed")
    assert "value_template" not in trigger


# ---------------------------------------------------------------------------
# Controller action scenarios
# ---------------------------------------------------------------------------

TURN_OFF = ("humidifier.turn_off", "humidifier.test")
TURN_ON = ("humidifier.turn_on", "humidifier.test")
VENT_OFF = ("switch.turn_off", "switch.vent")


@pytest.mark.parametrize(
    "inputs,states,trigger_id,hum_ago,expected_calls,expected_stopped",
    [
        pytest.param(None, {"humidifier.test": "unavailable"}, "periodic", None, [], "Humidifier unavailable", id="unavailable-stops"),
        pytest.param(None, {"humidifier.test": "unknown"}, "periodic", None, [], "Humidifier unavailable", id="unknown-stops"),
        pytest.param(None, {"input_boolean.helper": "off", "humidifier.test": "on"}, "auto_disabled", None,
                     [TURN_OFF], "Automation helper off", id="auto-disabled-turns-off"),
        pytest.param(None, {"input_boolean.helper": "off", "humidifier.test": "off"}, "auto_disabled", None,
                     [], "Automation helper off", id="auto-disabled-off-no-call"),
        pytest.param(None, {"input_boolean.helper": "off", "humidifier.test": "on"}, "periodic", None,
                     [], "Automation helper off", id="auto-off-periodic-no-call"),
        pytest.param(None, {"input_boolean.helper": "off", "humidifier.test": "on"}, None, None,
                     [], "Automation helper off", id="auto-off-trigger-none"),
        pytest.param(None, {"input_number.min": "50", "input_number.max": "45", "sensor.r1": "30", "humidifier.test": "on"},
                     "periodic", None, [TURN_OFF], "Invalid humidity thresholds", id="invalid-reversed-turns-off"),
        pytest.param(None, {"input_number.min": "45", "input_number.max": "45", "sensor.r1": "45", "humidifier.test": "on"},
                     "periodic", None, [TURN_OFF], "Invalid humidity thresholds", id="invalid-equal-turns-off"),
        pytest.param(None, {"input_number.min": "unavailable", "humidifier.test": "off"}, "periodic", None,
                     [], "Invalid humidity thresholds", id="invalid-missing-min-off-no-call"),
        pytest.param(None, {"input_number.max": "abc", "humidifier.test": "on"}, "periodic", None,
                     [TURN_OFF], "Invalid humidity thresholds", id="invalid-nonnumeric-max-turns-off"),
        pytest.param(None, {"zone.home": "0", "humidifier.test": "on"}, "periodic", None,
                     [TURN_OFF], "Away or window open", id="away-turns-off"),
        pytest.param(None, {"zone.home": "0", "humidifier.test": "off"}, "periodic", None,
                     [], "Away or window open", id="away-off-no-call"),
        pytest.param(None, {"binary_sensor.window": "on", "humidifier.test": "on"}, "periodic", None,
                     [TURN_OFF], "Away or window open", id="window-open-turns-off"),
        pytest.param(None, {"binary_sensor.window": "unknown", "humidifier.test": "on"}, "periodic", None,
                     [TURN_OFF], "Away or window open", id="window-unknown-blocks"),
        pytest.param(
            {"window_sensors": ["binary_sensor.window", "binary_sensor.window2"]},
            {"binary_sensor.window": "off", "binary_sensor.window2": "on", "humidifier.test": "on"},
            "periodic", None, [TURN_OFF], "Away or window open", id="multiple-windows-one-open",
        ),
        pytest.param(None, {"sensor.r1": "unavailable", "humidifier.test": "on"}, "periodic", None,
                     [TURN_OFF], "Room sensors unavailable", id="selected-sensor-unavailable-turns-off"),
        pytest.param(None, {"sensor.r1": "unavailable", "humidifier.test": "off"}, "periodic", None,
                     [], "Room sensors unavailable", id="selected-sensor-unavailable-off-no-call"),
        pytest.param(None, {"input_select.room": "Nie wybrano", "sensor.r1": "unavailable", "sensor.r2": "41",
                            "humidifier.test": "on"},
                     "periodic", None, [TURN_OFF], "Room sensors unavailable", id="all-room-one-sensor-unavailable"),
        pytest.param(
            {"room_1_name": "", "room_1_sensor": "", "room_2_name": "", "room_2_sensor": ""},
            {"input_select.room": "Nie wybrano", "humidifier.test": "on"},
            "periodic", None, [TURN_OFF], "Room sensors unavailable", id="all-room-zero-configured",
        ),
        pytest.param(
            {"room_1_sensor": "", "room_2_name": "", "room_2_sensor": ""},
            {"humidifier.test": "on"},
            "periodic", None, [TURN_OFF], "Room sensors unavailable", id="selected-name-with-blank-sensor-falls-all-room",
        ),
        pytest.param(None, {"sensor.r1": "50", "humidifier.test": "on"}, "periodic", 200,
                     [TURN_OFF], None, id="on-high-allowed-turns-off"),
        pytest.param(None, {"sensor.r1": "50", "humidifier.test": "on"}, "periodic", 10,
                     [], None, id="on-high-blocked-debounce"),
        pytest.param(None, {"sensor.r1": "50", "humidifier.test": "on"}, "periodic", 180,
                     [TURN_OFF], None, id="on-high-debounce-boundary-allowed"),
        pytest.param(None, {"sensor.r1": "50", "humidifier.test": "on"}, "periodic", 179,
                     [], None, id="on-high-debounce-just-blocked"),
        pytest.param(None, {"sensor.r1": "39", "humidifier.test": "on"}, "periodic", 200,
                     [], None, id="on-low-only-no-action"),
        pytest.param(None, {"sensor.r1": "42", "humidifier.test": "on"}, "periodic", 200,
                     [], None, id="on-ready-no-action"),
        pytest.param(None, {"sensor.r1": "39", "humidifier.test": "off", "switch.vent": "off"}, "periodic", 200,
                     [TURN_ON], None, id="off-low-turn-on"),
        pytest.param(None, {"sensor.r1": "39", "humidifier.test": "off", "switch.vent": "on"}, "periodic", 200,
                     [VENT_OFF, TURN_ON], None, id="off-low-turn-on-vent-off-first"),
        pytest.param({"ventilation_switch": ""}, {"sensor.r1": "39", "humidifier.test": "off"}, "periodic", 200,
                     [TURN_ON], None, id="off-low-vent-empty"),
        pytest.param(None, {"sensor.r1": "39", "humidifier.test": "off"}, "periodic", 10,
                     [], None, id="off-low-blocked-debounce"),
        pytest.param(None, {"input_select.room": "Nie wybrano", "sensor.r1": "39", "sensor.r2": "50",
                            "humidifier.test": "off"},
                     "periodic", 200, [], None, id="off-high-and-low-high-wins"),
        pytest.param(None, {"sensor.r1": "42", "humidifier.test": "off"}, "periodic", 200,
                     [], None, id="off-ready-no-action"),
        pytest.param(None, {"sensor.r1": "50", "humidifier.test": "off"}, "periodic", 200,
                     [], None, id="off-high-no-low-no-action"),
        pytest.param({"debounce_seconds": 0}, {"sensor.r1": "39", "humidifier.test": "off"}, "periodic", 0,
                     [TURN_ON], None, id="off-low-debounce-zero"),
        pytest.param(None, {"sensor.r1": "39", "humidifier.test": "off"}, "periodic", 180,
                     [TURN_ON], None, id="off-low-debounce-boundary-allowed"),
        pytest.param(None, {"input_select.room": "Nie wybrano", "sensor.r1": "42", "sensor.r2": "39",
                            "humidifier.test": "off"},
                     "periodic", 200, [TURN_ON], None, id="all-room-room2-low-turns-on"),
        pytest.param({"room_1_sensor": " sensor.r1 ", "room_2_sensor": " sensor.r2 "},
                     {"input_select.room": "Nie wybrano", "sensor.r1": "39", "sensor.r2": "42",
                      "humidifier.test": "off"},
                     "periodic", 200, [TURN_ON], None, id="all-room-whitespace-sensors-turns-on"),
        pytest.param(None, {"input_select.room": "Nie wybrano", "sensor.r1": "41", "sensor.r2": "50",
                            "humidifier.test": "on"},
                     "periodic", 200, [TURN_OFF], None, id="all-room-room2-high-turns-off"),
        pytest.param(None, {"sensor.r1": "50", "humidifier.test": "on", "switch.vent": "on"}, "periodic", 200,
                     [TURN_OFF], None, id="high-does-not-touch-ventilation"),
        pytest.param(None, {"sensor.r1": "50", "humidifier.test": "on"}, "auto_disabled", 200,
                     [TURN_OFF], None, id="normal-high-with-auto-disabled-id"),
        pytest.param(None, {"input_boolean.helper": "on", "sensor.r1": "39", "humidifier.test": "off"},
                     "periodic", 200, [TURN_ON], None, id="variables-rendered"),
    ],
)
def test_controller_action_scenarios(controller_factory, inputs, states, trigger_id, hum_ago, expected_calls, expected_stopped):
    run = controller_factory(inputs=inputs)
    for entity_id, value in (states or {}).items():
        run.harness.set_state(entity_id, value)
    if hum_ago is not None:
        state = run.harness.states_map["humidifier.test"].state
        run.harness.set_state("humidifier.test", state, ago=hum_ago)
    result = run.run(trigger_id)
    actual_calls = [(call.action, call.entity_id) for call in result.calls]
    assert actual_calls == expected_calls
    assert result.stopped == expected_stopped
    assert result.conditions_passed is True


CONFIRM_ON = {"confirm_seconds": 60}
TIMER_ON = "timer.turn_on"
TIMER_OFF = "timer.turn_off"
TIMER_START_ON_60 = ("timer.start", TIMER_ON, "00:01:00")
TIMER_START_OFF_60 = ("timer.start", TIMER_OFF, "00:01:00")
TIMER_CANCEL_ON = ("timer.cancel", TIMER_ON, None)
TIMER_CANCEL_OFF = ("timer.cancel", TIMER_OFF, None)


def timer_event(entity_id):
    return {
        "trigger": {
            "id": "timer_finished",
            "platform": "event",
            "event": {"event_type": "timer.finished", "data": {"entity_id": entity_id}},
        }
    }


def call_rows(result):
    return [(call.action, call.entity_id, call.data.get("duration")) for call in result.calls]


@pytest.mark.parametrize(
    "inputs,states,trigger_id,trigger_vars,hum_ago,expected_calls,expected_stopped",
    [
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39"}, "periodic", None, 200,
                     [TIMER_START_ON_60], None, id="off-low-starts-turn-on-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39"}, "periodic", None, 10,
                     [("timer.start", TIMER_ON, "00:02:50")], None, id="off-low-includes-debounce-remaining"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39", "timer.turn_on": "active"}, "periodic", None, 200,
                     [], None, id="off-low-active-timer-keeps-running"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39", "timer.turn_on": "paused"}, "periodic", None, 200,
                     [TIMER_CANCEL_ON, TIMER_START_ON_60], None, id="off-low-paused-timer-restarts-fresh"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "42", "timer.turn_on": "active"}, "periodic", None, 200,
                     [TIMER_CANCEL_ON], None, id="off-ready-cancels-turn-on-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "42", "timer.turn_on": "paused"}, "periodic", None, 200,
                     [TIMER_CANCEL_ON], None, id="off-ready-cancels-paused-turn-on-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "50", "timer.turn_off": "active"}, "periodic", None, 200,
                     [TIMER_CANCEL_OFF], None, id="off-high-cancels-turn-off-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "50"}, "periodic", None, 200,
                     [TIMER_START_OFF_60], None, id="on-high-starts-turn-off-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "50"}, "periodic", None, 10,
                     [("timer.start", TIMER_OFF, "00:02:50")], None, id="on-high-includes-debounce-remaining"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "50", "timer.turn_off": "active"}, "periodic", None, 200,
                     [], None, id="on-high-active-timer-keeps-running"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "50", "timer.turn_off": "paused"}, "periodic", None, 200,
                     [TIMER_CANCEL_OFF, TIMER_START_OFF_60], None, id="on-high-paused-timer-restarts-fresh"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "42", "timer.turn_off": "active"}, "periodic", None, 200,
                     [TIMER_CANCEL_OFF], None, id="on-ready-cancels-turn-off-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "39", "timer.turn_on": "active"}, "periodic", None, 200,
                     [TIMER_CANCEL_ON], None, id="on-low-cancels-turn-on-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "50", "timer.turn_on": "active"}, "periodic", None, 200,
                     [TIMER_CANCEL_ON, TIMER_START_OFF_60], None, id="on-high-cancels-turn-on-and-starts-turn-off"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39"}, "timer_finished", timer_event(TIMER_ON), 200,
                     [("humidifier.turn_on", "humidifier.test", None)], "Turn-on confirmed", id="turn-on-confirmed"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39", "switch.vent": "on"}, "timer_finished", timer_event(TIMER_ON), 200,
                     [("switch.turn_off", "switch.vent", None), ("humidifier.turn_on", "humidifier.test", None)],
                     "Turn-on confirmed", id="turn-on-confirmed-vent-off-first"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "input_select.room": "Nie wybrano", "sensor.r1": "39",
                                  "sensor.r2": "50"}, "timer_finished", timer_event(TIMER_ON), 200,
                     [], "Turn-on not confirmed", id="turn-on-high-wins"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39"}, "timer_finished", timer_event(TIMER_ON), 10,
                     [], "Turn-on not confirmed", id="turn-on-debounce-blocked"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "39"}, "timer_finished", timer_event(TIMER_ON), 200,
                     [], "Turn-on not confirmed", id="turn-on-when-already-on"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "50"}, "timer_finished", timer_event(TIMER_OFF), 200,
                     [("humidifier.turn_off", "humidifier.test", None)], "Turn-off confirmed", id="turn-off-confirmed"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "42"}, "timer_finished", timer_event(TIMER_OFF), 200,
                     [], "Turn-off not confirmed", id="turn-off-no-high"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "50"}, "timer_finished", timer_event(TIMER_OFF), 10,
                     [], "Turn-off not confirmed", id="turn-off-debounce-blocked"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "50"}, "timer_finished", timer_event(TIMER_OFF), 200,
                     [], "Turn-off not confirmed", id="turn-off-when-off"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39"}, "timer_finished",
                     timer_event("timer.other"), 200, [], "Unrelated timer", id="unrelated-timer-ignored"),
        pytest.param({"confirm_seconds": 0}, {"humidifier.test": "off", "sensor.r1": "39"}, "timer_finished",
                     timer_event(TIMER_ON), 200, [], "Confirmation disabled", id="timer-finished-confirmation-disabled"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39", "timer.turn_on": "unavailable"}, "periodic", None, 200,
                     [], "Confirmation timer unavailable", id="timer-unavailable-stops"),
        pytest.param({"confirm_seconds": 60, "turn_on_timer": ""},
                     {"humidifier.test": "off", "sensor.r1": "39"}, "periodic", None, 200,
                     [], "Confirmation timer unavailable", id="timer-input-empty-stops"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39", "binary_sensor.window": "on",
                                  "timer.turn_on": "active", "timer.turn_off": "active"}, "periodic", None, 200,
                     [TIMER_CANCEL_ON, TIMER_CANCEL_OFF], "Away or window open", id="hard-gate-cancels-timers"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "42", "timer.turn_on": "active"},
                     "room_changed", None, 200, [TIMER_CANCEL_ON], None, id="room-switch-false-cancels-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39", "timer.turn_on": "active"},
                     "room_changed", None, 200, [TIMER_CANCEL_ON, TIMER_START_ON_60], None,
                     id="room-switch-true-cancels-and-restarts-fresh"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "50", "timer.turn_off": "active"},
                     "room_changed", None, 200, [TIMER_CANCEL_OFF, TIMER_START_OFF_60], None,
                     id="room-switch-on-high-restarts-fresh"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39", "sensor.r2": "50",
                                  "timer.turn_on": "active"},
                     "room_changed", None, 200, [TIMER_CANCEL_ON, TIMER_START_ON_60], None,
                     id="selected-room-switch-ignores-other-room-high"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39", "sensor.r2": "50"},
                     "timer_finished", timer_event(TIMER_ON), 200,
                     [("humidifier.turn_on", "humidifier.test", None)], "Turn-on confirmed",
                     id="selected-room-confirm-ignores-other-room-high"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "sensor.r1": "39", "sensor.r2": "unavailable"},
                     "periodic", None, 200, [TIMER_START_ON_60], None,
                     id="selected-room-ignores-other-room-unavailable"),
        pytest.param({"confirm_seconds": 60, "room_2_name": "", "room_2_sensor": ""},
                     {"humidifier.test": "off", "input_select.room": "Nie wybrano", "sensor.r1": "39",
                      "sensor.r2": "50"}, "periodic", None, 200, [TIMER_START_ON_60], None,
                     id="single-configured-room-all-room-starts-timer"),
        pytest.param({"confirm_seconds": 60, "room_2_name": "", "room_2_sensor": ""},
                     {"humidifier.test": "off", "input_select.room": "Nie wybrano", "sensor.r1": "39",
                      "sensor.r2": "50"}, "timer_finished", timer_event(TIMER_ON), 200,
                     [("humidifier.turn_on", "humidifier.test", None)], "Turn-on confirmed",
                     id="single-configured-room-all-room-confirms"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "input_select.room": "Nie wybrano",
                                  "sensor.r1": "39", "sensor.r2": "50"}, "periodic", None, 200,
                     [], None, id="off-low-high-wins-no-turn-on-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "input_select.room": "Nie wybrano",
                                  "sensor.r1": "39", "sensor.r2": "50", "timer.turn_on": "active"}, "periodic", None, 200,
                     [], None, id="off-low-high-wins-keeps-active-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "input_select.room": "Nie wybrano",
                                  "sensor.r1": "39", "sensor.r2": "50", "timer.turn_on": "paused"}, "periodic", None, 200,
                     [TIMER_CANCEL_ON], None, id="off-low-high-wins-clears-paused-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "off", "input_select.room": "Nie wybrano",
                                  "sensor.r1": "39", "sensor.r2": "50", "timer.turn_on": "active"}, "room_changed", None, 200,
                     [TIMER_CANCEL_ON], None, id="room-switch-low-high-clears-active-timer"),
        pytest.param(CONFIRM_ON, {"humidifier.test": "on", "sensor.r1": "50",
                                  "timer.turn_on": "unavailable", "timer.turn_off": "active"}, "periodic", None, 200,
                     [TIMER_CANCEL_OFF, ("humidifier.turn_off", "humidifier.test", None)],
                     "Confirmation timer unavailable", id="timer-unavailable-turns-off-running"),
        pytest.param({"confirm_seconds": 60, "turn_on_timer": "timer.same", "turn_off_timer": "timer.same"},
                     {"humidifier.test": "off", "sensor.r1": "39"}, "periodic", None, 200,
                     [], "Confirmation timer unavailable", id="duplicate-timer-entities-stop"),
        pytest.param({"confirm_seconds": 0}, {"humidifier.test": "off", "sensor.r1": "39",
                                              "timer.turn_on": "active", "timer.turn_off": "active"}, "periodic", None, 200,
                     [TIMER_CANCEL_ON, TIMER_CANCEL_OFF, ("humidifier.turn_on", "humidifier.test", None)],
                     None, id="confirmation-disabled-cancels-stale-timers"),
    ],
)
def test_controller_confirmation_scenarios(
    controller_factory, inputs, states, trigger_id, trigger_vars, hum_ago, expected_calls, expected_stopped
):
    run = controller_factory(inputs=inputs, states=states)
    run.harness.set_state("humidifier.test", run.harness.states_map["humidifier.test"].state, ago=hum_ago)
    result = run.run(trigger_id, variables=trigger_vars)
    assert call_rows(result) == expected_calls
    assert result.stopped == expected_stopped
    assert result.conditions_passed is True


def test_controller_confirmation_rounds_debounce_up(controller_factory):
    run = controller_factory(inputs=CONFIRM_ON, states={"humidifier.test": "off", "sensor.r1": "39"})
    run.harness.set_state("humidifier.test", "off", ago=10.4)
    started = run.run("periodic")
    assert call_rows(started) == [("timer.start", TIMER_ON, "00:02:50")]
    run.harness.calls.clear()
    run.harness.clock.advance(170)
    finished = run.run("timer_finished", variables=timer_event(TIMER_ON))
    assert call_rows(finished) == [("humidifier.turn_on", "humidifier.test", None)]
    assert finished.stopped == "Turn-on confirmed"

    run = controller_factory(inputs=CONFIRM_ON, states={"humidifier.test": "on", "sensor.r1": "50"})
    run.harness.set_state("humidifier.test", "on", ago=30.7)
    started = run.run("periodic")
    assert call_rows(started) == [("timer.start", TIMER_OFF, "00:02:30")]
    run.harness.calls.clear()
    run.harness.clock.advance(150)
    finished = run.run("timer_finished", variables=timer_event(TIMER_OFF))
    assert call_rows(finished) == [("humidifier.turn_off", "humidifier.test", None)]
    assert finished.stopped == "Turn-off confirmed"


def test_controller_variables_are_rendered_sequentially(controller_factory):
    run = controller_factory(states={"sensor.r1": "39", "humidifier.test": "off"})
    run.harness.set_state("humidifier.test", "off", ago=200)
    result = run.run("periodic")
    assert result.variables["selected_sensor"] == "sensor.r1"
    assert result.variables["configured_count"] == 2
    assert result.variables["numeric_count"] == 2
    assert result.variables["selected_numeric"] == "yes"
    assert result.variables["any_low"] == "yes"
    assert result.variables["any_high"] == "no"
    assert result.stopped is None
    assert [(c.action, c.entity_id) for c in result.calls] == [TURN_ON]


def test_controller_all_room_variables(controller_factory):
    run = controller_factory(states={"input_select.room": "Nie wybrano", "sensor.r1": "42", "sensor.r2": "50",
                                     "humidifier.test": "on"})
    run.harness.set_state("humidifier.test", "on", ago=200)
    result = run.run("periodic")
    assert result.variables["selected_sensor"] == ""
    assert result.variables["selected_numeric"] == "no"
    assert result.variables["any_low"] == "no"
    assert result.variables["any_high"] == "yes"
    assert [(c.action, c.entity_id) for c in result.calls] == [TURN_OFF]


def test_controller_room_inputs_are_trimmed(controller_factory):
    run = controller_factory(
        inputs={"room_1_name": " Sypialnia ", "room_1_sensor": " sensor.r1 "},
        states={"sensor.r1": "39", "humidifier.test": "off"},
    )
    run.harness.set_state("humidifier.test", "off", ago=200)
    result = run.run("periodic")
    assert result.variables["selected_sensor"] == "sensor.r1"
    assert result.variables["configured_count"] == 2
    assert result.variables["numeric_count"] == 2
    assert result.variables["any_low"] == "yes"
    assert [(c.action, c.entity_id) for c in result.calls] == [TURN_ON]


def test_controller_missing_window_sensor_blocks(controller_factory):
    run = controller_factory()
    run.harness.remove_state("binary_sensor.window")
    run.harness.set_state("humidifier.test", "on", ago=200)
    result = run.run("periodic")
    assert result.stopped == "Away or window open"
    assert [(call.action, call.entity_id) for call in result.calls] == [TURN_OFF]


def test_controller_trigger_variables_inputs_apply_to_all_templates(controller_factory):
    run = controller_factory(inputs={"humidifier_entity": "humidifier.other", "ventilation_switch": "switch.other"})
    run.harness.set_state("humidifier.other", "off")
    run.harness.set_state("sensor.r1", "39")
    run.harness.set_state("switch.other", "on")
    result = run.run("periodic")
    assert [(c.action, c.entity_id) for c in result.calls] == [
        ("switch.turn_off", "switch.other"),
        ("humidifier.turn_on", "humidifier.other"),
    ]


def test_blueprint_rejects_undeclared_input_reference(tmp_path):
    path = tmp_path / "bad_blueprint.yaml"
    path.write_text(
        "blueprint:\n  name: Bad\n  domain: automation\n  input:\n    known:\n      default: x\n"
        "triggers:\n  - trigger: state\n    entity_id: !input unknown\n"
        "actions: []\n",
        encoding="utf-8",
    )
    with pytest.raises(KeyError, match="undeclared"):
        BlueprintRun(path, {"known": "x"})


# ---------------------------------------------------------------------------
# Priority blueprint
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "states,expected_calls",
    [
        ({"humidifier.test": "on", "switch.vent": "on"}, [("switch.turn_off", "switch.vent")]),
        ({"humidifier.test": "on", "switch.vent": "off"}, []),
        ({"humidifier.test": "off", "switch.vent": "on"}, []),
        ({"humidifier.test": "off", "switch.vent": "off"}, []),
        ({"humidifier.test": "on", "switch.vent": "unavailable"}, []),
        ({"humidifier.test": "unavailable", "switch.vent": "on"}, []),
    ],
)
def test_priority_blueprint_condition_matrix(priority_factory, states, expected_calls):
    run = priority_factory(states=states)
    result = run.run("periodic")
    assert [(call.action, call.entity_id) for call in result.calls] == expected_calls
    assert result.stopped is None
    assert result.conditions_passed is (expected_calls == [("switch.turn_off", "switch.vent")])
    assert result.variables["humidifier_entity"] == "humidifier.test"
    assert result.variables["ventilation_switch"] == "switch.vent"


def test_priority_blueprint_triggers_and_inputs(priority_factory):
    run = priority_factory(inputs={"humidifier_entity": "humidifier.other", "ventilation_switch": "switch.other"})
    run.harness.set_state("humidifier.other", "on")
    run.harness.set_state("switch.other", "off")
    result = run.run("ha_started")
    assert result.conditions_passed is False
    assert result.calls == []
