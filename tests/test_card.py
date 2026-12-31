from __future__ import annotations

import pytest


def apply_checks(ui, checks):
    for entry in checks:
        kind = entry[0]
        if kind == "text":
            actual = (ui.text(entry[1]) or "").strip()
            assert actual == entry[2], f"{entry[1]} text {actual!r} != {entry[2]!r}"
        elif kind == "texts":
            actual = ui.texts(entry[1])
            assert actual == entry[2], f"{entry[1]} texts {actual!r} != {entry[2]!r}"
        elif kind == "attr":
            actual = ui.attr(entry[1], entry[2])
            assert actual == entry[3], f"{entry[1]}@{entry[2]} {actual!r} != {entry[3]!r}"
        elif kind == "attrs":
            actual = ui.attrs(entry[1], entry[2])
            assert actual == entry[3], f"{entry[1]}@{entry[2]} attrs {actual!r} != {entry[3]!r}"
        elif kind == "hidden":
            actual = ui.hidden(entry[1])
            assert actual == entry[2], f"{entry[1]} hidden {actual!r} != {entry[2]!r}"
        elif kind == "has_class":
            actual = ui.has_class(entry[1], entry[2])
            assert actual == entry[3], f"{entry[1]} class {entry[2]} {actual!r} != {entry[3]!r}"
        elif kind == "prop":
            actual = ui.prop(entry[1], entry[2])
            assert actual == entry[3], f"{entry[1]}.{entry[2]} {actual!r} != {entry[3]!r}"
        elif kind == "count":
            actual = ui.count(entry[1])
            assert actual == entry[2], f"count {entry[1]} {actual!r} != {entry[2]!r}"
        elif kind == "js":
            actual = ui.eval_js(entry[1], entry[2] if len(entry) > 3 else None)
            assert actual == entry[-1], f"js {entry[1]} {actual!r} != {entry[-1]!r}"
        else:
            raise AssertionError(f"unknown check kind {kind}")


def p(name, config, overrides, checks, **meta):
    meta.setdefault("language", "pl")
    meta.setdefault("hass_language", None)
    meta.setdefault("locale", None)
    return pytest.param(config, overrides, checks, meta, id=name)


def test_module_bootstrap(card_page, card_source):
    result = card_page.evaluate(
        """() => {
          const H = window.__harness;
          const cardClass = customElements.get('humidifier-card');
          const editorClass = customElements.get('humidifier-card-editor');
          const stub = cardClass.getStubConfig();
          const editor = cardClass.getConfigElement();
          const el = document.createElement('humidifier-card');
          return {
            cardDefined: Boolean(cardClass),
            editorDefined: Boolean(editorClass),
            cardName: cardClass && cardClass.name,
            editorName: editorClass && editorClass.name,
            stubType: stub.type,
            stubRooms: stub.rooms,
            stubDefaultRooms: H.defaultStates()['sensor.deb170_bmehumidity'].state,
            editorTag: editor.tagName.toLowerCase(),
            customCards: window.customCards.map((c) => ({type: c.type, preview: c.preview})),
            cardSize: el.getCardSize(),
            hassInitially: el.hass,
          };
        }"""
    )
    assert result["cardDefined"] is True
    assert result["editorDefined"] is True
    assert result["cardName"] == "HumidifierCard"
    assert result["editorName"] == "HumidifierCardEditor"
    assert result["stubType"] == "custom:humidifier-card"
    assert result["stubRooms"] == [
        {"entity": "sensor.deb170_bmehumidity", "name": "Sypialnia", "visible": True},
        {"entity": "sensor.7840d0_bmehumidity", "name": "Pokój", "visible": True},
    ]
    assert result["editorTag"] == "humidifier-card-editor"
    assert result["customCards"] == [{"type": "humidifier-card", "preview": True}]
    assert result["cardSize"] == 8
    assert result["hassInitially"] is None

    # A second module evaluation must not redefine elements or duplicate the registry entry.
    card_page.add_script_tag(type="module", content=card_source)
    reload_result = card_page.evaluate(
        """() => ({
          cards: window.customCards.filter((c) => c.type === 'humidifier-card').length,
          cardName: customElements.get('humidifier-card').name,
          editorName: customElements.get('humidifier-card-editor').name,
        })"""
    )
    assert reload_result == {"cards": 1, "cardName": "HumidifierCard", "editorName": "HumidifierCardEditor"}


def test_initialization_order(card):
    # hass before config stores hass, does not render; setConfig then renders.
    ui = card(set_config=False, set_hass=False)
    assert ui.el_prop("hass") is None
    assert ui.eval_js("() => window.__harness.el._built") is False
    ui.h("setHass", {})
    assert ui.eval_js("() => window.__harness.el._built") is False
    ui.set_config({})
    assert ui.eval_js("() => window.__harness.el._built") is True
    assert ui.eval_js("() => window.__harness.el.hass !== null") is True


SCENARIOS = [
        p(
            "default-healthy",
            {},
            None,
            [
                ("text", "[data-title]", "Wilgotność"),
                ("text", "[data-caption]", "Nawilżacz · Sypialnia i Pokój"),
                ("text", "[data-humidity]", "39,2"),
                ("text", "[data-dial-sub]", "teraz · Sypialnia"),
                ("text", "[data-status-text]", "Nawilżanie"),
                ("has_class", "[data-status]", "is-low", True),
                ("attr", "[data-status]", "title", "Wybrany pokój poniżej MIN - nawilżacz się włączy."),
                ("text", "[data-device-text]", "Nawilżacz włączony"),
                ("has_class", "[data-device]", "is-on", True),
                ("texts", ".room-name", ["Sypialnia", "Pokój"]),
                ("text", '[data-room-value="0"]', "39,2%"),
                ("text", '[data-room-value="1"]', "41,5%"),
                ("attr", '[data-room="0"]', "aria-pressed", "true"),
                ("attr", '[data-room="1"]', "aria-pressed", "false"),
                ("text", "[data-min]", "40%"),
                ("text", "[data-max]", "45%"),
                ("text", "[data-min-label]", "MIN"),
                ("text", "[data-max-label]", "MAX"),
                ("attr", '[data-handle="min"]', "aria-valuenow", "40"),
                ("attr", '[data-handle="min"]', "aria-valuetext", "40%"),
                ("attr", '[data-handle="min"]', "aria-valuemin", "25"),
                ("attr", '[data-handle="min"]', "aria-valuemax", "80"),
                ("attr", '[data-handle="min"]', "aria-label", "Minimalna wilgotność"),
                ("attr", '[data-handle="max"]', "aria-valuenow", "45"),
                ("attr", '[data-handle="max"]', "aria-label", "Maksymalna wilgotność"),
                ("attr", ".dial-svg", "aria-label", "Zakres wilgotności"),
                ("texts", "[data-fan]", ["1", "2", "3"]),
                ("attr", '[data-fan="Level2"]', "aria-pressed", "true"),
                ("attr", '[data-fan="Level1"]', "aria-pressed", "false"),
                ("has_class", '.room-chip[data-room="0"]', "is-active", True),
                ("count", ".dial-dot.is-active", 1),
                ("count", ".dial-dot[hidden]", 0),
                ("text", "[data-auto-label]", "Automatyka"),
                ("text", "[data-auto-text]", "Włączona"),
                ("attr", "[data-auto]", "aria-pressed", "true"),
                ("has_class", "[data-auto]", "is-on", True),
                ("has_class", ".card-v2", "is-auto-off", False),
                ("text", "[data-light-label]", "Podświetlenie"),
                ("text", "[data-sound-label]", "Dźwięk"),
                ("attr", "[data-light]", "aria-pressed", "false"),
                ("attr", "[data-sound]", "aria-pressed", "false"),
                ("text", "[data-foot-status-text]", "Woda i zbiornik OK"),
                ("has_class", "[data-foot-status]", "is-ok", True),
                ("text", "[data-foot-note]", "Brak alertów"),
                ("hidden", "[data-alerts]", True),
                ("count", ".v2-alert", 0),
            ],
        ),
        p(
            "all-room-ready-average",
            {},
            {"input_select.humidifier_room": {"state": "Nie wybrano", "attributes": {"options": ["Sypialnia", "Pokój", "Nie wybrano"]}},
             "sensor.deb170_bmehumidity": "40.0",
             "sensor.7840d0_bmehumidity": "41.0"},
            [
                ("text", "[data-humidity]", "40,5"),
                ("text", "[data-dial-sub]", "teraz · wszystkie pokoje"),
                ("text", "[data-status-text]", "W gotowości"),
                ("has_class", "[data-status]", "is-ready", True),
                ("attr", "[data-status]", "title", "Wilgotność pokoi pomiędzy MIN i MAX - bez zmiany."),
                ("count", ".dial-dot.is-active", 2),
                ("attr", '[data-room="0"]', "aria-pressed", "false"),
                ("attr", '[data-room="1"]', "aria-pressed", "false"),
            ],
        ),
        p(
            "all-room-low",
            {},
            {"input_select.humidifier_room": "Nie wybrano", "sensor.deb170_bmehumidity": "39.0",
             "sensor.7840d0_bmehumidity": "41.0"},
            [
                ("text", "[data-status-text]", "Nawilżanie"),
                ("attr", "[data-status]", "title", "Któryś pokój poniżej MIN - nawilżacz się włączy."),
                ("text", "[data-dial-sub]", "teraz · wszystkie pokoje"),
            ],
        ),
        p(
            "all-room-at-max",
            {},
            {"input_select.humidifier_room": "Nie wybrano", "sensor.deb170_bmehumidity": "45",
             "sensor.7840d0_bmehumidity": "42"},
            [
                ("text", "[data-status-text]", "Zbyt wilgotno"),
                ("has_class", "[data-status]", "is-high", True),
            ],
        ),
        p(
            "all-room-high-wins-over-low",
            {},
            {"input_select.humidifier_room": "Nie wybrano", "sensor.deb170_bmehumidity": "39.0",
             "sensor.7840d0_bmehumidity": "46.0"},
            [
                ("text", "[data-status-text]", "Zbyt wilgotno"),
                ("attr", "[data-status]", "title", "Któryś pokój osiągnął MAX - nawilżacz się wyłączy."),
                ("text", "[data-humidity]", "42,5"),
            ],
        ),
        p(
            "all-room-no-data",
            {},
            {"input_select.humidifier_room": "Nie wybrano", "sensor.deb170_bmehumidity": "unavailable",
             "sensor.7840d0_bmehumidity": "unknown"},
            [
                ("text", "[data-humidity]", "--"),
                ("text", "[data-status-text]", "2 problemy"),
                ("has_class", "[data-status]", "is-warn", True),
                ("count", ".v2-alert", 2),
                ("count", ".dial-dot[hidden]", 2),
                ("text", '[data-room-value="0"]', "--"),
                ("text", '[data-room-value="1"]', "--"),
                ("text", "[data-foot-note]", "2 problemy"),
            ],
        ),
        p(
            "selected-room-high",
            {},
            {"sensor.deb170_bmehumidity": "45"},
            [
                ("text", "[data-status-text]", "Zbyt wilgotno"),
                ("has_class", "[data-status]", "is-high", True),
                ("attr", "[data-status]", "title", "Wybrany pokój osiągnął MAX - nawilżacz się wyłączy."),
            ],
        ),
        p(
            "selected-room-at-min",
            {},
            {"sensor.deb170_bmehumidity": "40"},
            [
                ("text", "[data-status-text]", "W gotowości"),
                ("has_class", "[data-status]", "is-ready", True),
            ],
        ),
        p(
            "selected-room-ready",
            {},
            {"sensor.deb170_bmehumidity": "42"},
            [
                ("text", "[data-status-text]", "W gotowości"),
                ("has_class", "[data-status]", "is-ready", True),
                ("attr", "[data-status]", "title", "Wilgotność wybranego pokoju pomiędzy MIN i MAX - bez zmiany."),
            ],
        ),
        p(
            "selected-room-no-data-alert",
            {},
            {"sensor.deb170_bmehumidity": "unavailable"},
            [
                ("text", "[data-humidity]", "--"),
                ("text", "[data-status-text]", "Czujnik offline"),
                ("has_class", "[data-status]", "is-warn", True),
                ("attr", "[data-status]", "title",
                 "Czujnik wilgotności niedostępny: Brak odczytu: Sypialnia. Automatyka czeka na dane."),
                ("text", '[data-room-value="0"]', "--"),
                ("text", "[data-foot-status-text]", "Wymaga uwagi"),
                ("has_class", "[data-foot-status]", "is-problem", True),
                ("text", "[data-foot-note]", "1 problem"),
                ("count", ".v2-alert", 1),
                ("count", ".v2-alert.is-danger", 0),
            ],
        ),
        p(
            "auto-off",
            {},
            {"input_boolean.humidifier_wlaczony_helper": "off"},
            [
                ("text", "[data-auto-text]", "Wyłączona"),
                ("attr", "[data-auto]", "aria-pressed", "false"),
                ("has_class", "[data-auto]", "is-on", False),
                ("has_class", ".card-v2", "is-auto-off", True),
                ("text", "[data-status-text]", "Automatyka wyłączona"),
                ("has_class", "[data-status]", "is-off", True),
                ("attr", "[data-status]", "title", "Włącz automatykę, aby karta znów sterowała nawilżaniem."),
            ],
        ),
        p(
            "five-alerts-danger-high-wins",
            {},
            {
                "binary_sensor.deerma_jsq2w_2b69_water_shortage_fault": "on",
                "sensor.deerma_jsq2w_2b69_device_fault": "error",
                "humidifier.deerma_jsq2w_2b69_humidifier": "unavailable",
                "sensor.deb170_bmehumidity": "unknown",
                "sensor.7840d0_bmehumidity": "unknown",
            },
            [
                ("count", ".v2-alert", 5),
                ("count", ".v2-alert.is-danger", 2),
                ("text", "[data-status-text]", "5 problemów"),
                ("has_class", "[data-status]", "is-danger", True),
                ("text", "[data-foot-note]", "5 problemów"),
                ("has_class", "[data-foot-status]", "is-danger", True),
                ("has_class", "[data-foot-note]", "is-danger", True),
                ("text", "[data-device-text]", "Nawilżacz offline"),
                ("has_class", "[data-device]", "is-unavailable", True),
            ],
        ),
        p(
            "single-device-fault-danger",
            {},
            {"sensor.deerma_jsq2w_2b69_device_fault": "error"},
            [
                ("count", ".v2-alert", 1),
                ("count", ".v2-alert.is-danger", 1),
                ("text", "[data-status-text]", "Usterka"),
                ("has_class", "[data-status]", "is-danger", True),
                ("attr", "[data-status]", "title",
                 "Usterka urządzenia: Urządzenie zgłosiło błąd. Sprawdź je w aplikacji Xiaomi."),
                ("text", "[data-foot-note]", "1 problem"),
                ("text", "[data-foot-status-text]", "Wymaga uwagi"),
            ],
        ),
        p(
            "device-off",
            {},
            {"humidifier.deerma_jsq2w_2b69_humidifier": "off"},
            [
                ("text", "[data-device-text]", "Nawilżacz wyłączony"),
                ("has_class", "[data-device]", "is-off", True),
                ("count", ".v2-alert", 0),
            ],
        ),
        p(
            "device-unavailable-alert",
            {},
            {"humidifier.deerma_jsq2w_2b69_humidifier": "unavailable"},
            [
                ("text", "[data-device-text]", "Nawilżacz offline"),
                ("has_class", "[data-device]", "is-unavailable", True),
                ("text", "[data-status-text]", "Offline"),
                ("has_class", "[data-status]", "is-danger", True),
                ("count", ".v2-alert", 1),
                ("count", ".v2-alert.is-danger", 1),
            ],
        ),
        p(
            "device-fault-normal-values-ignored",
            {},
            {"sensor.deerma_jsq2w_2b69_device_fault": "  NO_FAULTS  "},
            [("count", ".v2-alert", 0), ("hidden", "[data-alerts]", True)],
        ),
        p(
            "all-alerts-normals-ignored",
            {},
            {"sensor.deerma_jsq2w_2b69_device_fault": "ok"},
            [("count", ".v2-alert", 0)],
        ),
        p(
            "optional-entities-empty",
            {
                "humidifier_entity": "",
                "automation_entity": "",
                "room_entity": "",
                "fan_entity": "",
                "light_entity": "",
                "sound_entity": "",
                "min_humidity_entity": "",
                "max_humidity_entity": "",
                "water_shortage_entity": "",
                "device_fault_entity": "",
            },
            {"sensor.deb170_bmehumidity": "42"},
            [
                ("hidden", "[data-device]", True),
                ("hidden", "[data-auto-wrap]", False),
                ("prop", "[data-auto]", "disabled", True),
                ("hidden", "[data-fan-row]", True),
                ("hidden", "[data-light]", True),
                ("hidden", "[data-sound]", True),
                ("hidden", "[data-toggle-grid]", True),
                ("hidden", "[data-foot-status]", True),
                ("text", "[data-foot-note]", "Brak alertów"),
                ("count", ".v2-alert", 0),
                ("text", "[data-status-text]", "W gotowości"),
                ("text", "[data-min]", "25%"),
                ("text", "[data-max]", "80%"),
                ("prop", '[data-room="0"]', "disabled", True),
                ("prop", '[data-room="1"]', "disabled", True),
            ],
        ),
        p(
            "show-alerts-false-keeps-status",
            {"show_alerts": False},
            {"binary_sensor.deerma_jsq2w_2b69_water_shortage_fault": "on"},
            [
                ("hidden", "[data-alerts]", True),
                ("text", "[data-status-text]", "Brak wody"),
                ("has_class", "[data-status]", "is-warn", True),
                ("text", "[data-foot-note]", "1 problem"),
                ("hidden", "[data-foot-note]", False),
            ],
        ),
        p(
            "show-alerts-false-no-alerts-hides-note",
            {"show_alerts": False},
            None,
            [
                ("hidden", "[data-alerts]", True),
                ("hidden", "[data-foot-note]", True),
                ("text", "[data-foot-status-text]", "Woda i zbiornik OK"),
            ],
        ),
        p(
            "show-flags-hide-all",
            {
                "show_automation": False,
                "show_fan": False,
                "show_light": False,
                "show_sound": False,
                "show_thresholds": False,
                "show_dial": False,
                "show_status": False,
                "show_alerts": False,
                "show_footer": False,
                "show_rooms": False,
            },
            None,
            [
                ("hidden", "[data-auto-wrap]", True),
                ("hidden", "[data-fan-row]", True),
                ("hidden", "[data-light]", True),
                ("hidden", "[data-sound]", True),
                ("hidden", "[data-toggle-grid]", True),
                ("hidden", "[data-thresholds]", True),
                ("hidden", "[data-dial-wrap]", True),
                ("hidden", "[data-status-row]", True),
                ("hidden", "[data-alerts]", True),
                ("hidden", "[data-footer]", True),
                ("hidden", "[data-rooms]", True),
                ("text", "[data-caption]", "Nawilżacz"),
                ("text", "[data-humidity]", "39,2"),
            ],
        ),
        p(
            "subtitle-custom",
            {"subtitle": "My subtitle"},
            None,
            [("text", "[data-caption]", "My subtitle")],
        ),
        p(
            "subtitle-empty-hidden",
            {"subtitle": ""},
            None,
            [("hidden", "[data-caption]", True)],
        ),
        p(
            "subtitle-false-hidden",
            {"subtitle": False},
            None,
            [("hidden", "[data-caption]", True)],
        ),
        p(
            "subtitle-no-visible-rooms",
            {"show_rooms": False},
            None,
            [
                ("text", "[data-caption]", "Nawilżacz"),
                ("hidden", "[data-rooms]", True),
                ("prop", '.room-chip[data-room="0"]', "hidden", True),
                ("count", ".dial-dot[hidden]", 2),
                ("text", "[data-humidity]", "39,2"),
            ],
        ),
        p(
            "subtitle-room-join-custom",
            {"labels": {"room_join": " + "}},
            None,
            [("text", "[data-caption]", "Nawilżacz · Sypialnia + Pokój")],
        ),
        p(
            "subtitle-room-join-empty-fallback",
            {"labels": {"room_join": ""}},
            None,
            [("text", "[data-caption]", "Nawilżacz · Sypialnia and Pokój")],
        ),
        p(
            "title-custom",
            {"title": "My humidity"},
            None,
            [("text", "[data-title]", "My humidity")],
        ),
        p(
            "title-empty-fallback",
            {"title": ""},
            None,
            [("text", "[data-title]", "Wilgotność")],
        ),
        p(
            "accent-color",
            {"accent_color": "#ff8800"},
            None,
            [
                ("js", "() => getComputedStyle(window.__harness.q('.card-v2')).getPropertyValue('--water').trim()", "#ff8800"),
            ],
        ),
        p(
            "limits-invalid-and-reset",
            {"min_value": "abc", "max_value": "xyz", "step": "nope", "hold_ms": "bad"},
            None,
            [
                ("attr", '[data-handle="min"]', "aria-valuemin", "25"),
                ("attr", '[data-handle="max"]', "aria-valuemax", "80"),
                ("attr", '[data-handle="min"]', "aria-valuenow", "40"),
            ],
        ),
        p(
            "limits-equal-reset-to-defaults",
            {"min_value": 40, "max_value": 40},
            None,
            [
                ("attr", '[data-handle="min"]', "aria-valuemin", "25"),
                ("attr", '[data-handle="max"]', "aria-valuemax", "80"),
                ("text", "[data-min]", "40%"),
                ("text", "[data-max]", "45%"),
            ],
        ),
        p(
            "limits-swapped-reset-to-defaults",
            {"min_value": 60, "max_value": 50},
            None,
            [
                ("attr", '[data-handle="min"]', "aria-valuemin", "25"),
                ("attr", '[data-handle="max"]', "aria-valuemax", "80"),
                ("text", "[data-min]", "40%"),
                ("text", "[data-max]", "45%"),
            ],
        ),
        p(
            "limits-clamp-and-max-correction",
            {},
            {"input_number.min_humidity": "40", "input_number.max_humidity": "40"},
            [
                ("text", "[data-min]", "40%"),
                ("text", "[data-max]", "41%"),
            ],
        ),
        p(
            "limits-clamp-high-min-low-max",
            {},
            {"input_number.min_humidity": "500", "input_number.max_humidity": "-50"},
            [
                ("text", "[data-min]", "79%"),
                ("text", "[data-max]", "80%"),
            ],
        ),
        p(
            "fan-fallback-options-from-entity",
            {"fan_levels": None},
            {"select.deerma_jsq2w_2b69_fan_level": {"state": "Low", "attributes": {"options": ["Low", "High", "Level4"]}}},
            [
                ("texts", "[data-fan]", ["Low", "High"]),
                ("attrs", "[data-fan]", "data-fan", ["Low", "High"]),
                ("attr", '[data-fan="Low"]', "aria-pressed", "true"),
            ],
        ),
        p(
            "fan-default-when-no-options",
            {"fan_levels": []},
            {"select.deerma_jsq2w_2b69_fan_level": {"state": "Level1", "attributes": {"options": []}}},
            [("texts", "[data-fan]", ["1", "2", "3"])],
        ),
        p(
            "fan-custom-strings-and-dedupe",
            {"fan_levels": ["Level3", " Level2 ", "level2", "Custom", ""]},
            None,
            [
                ("texts", "[data-fan]", ["3", "2", "Custom"]),
                ("attrs", "[data-fan]", "data-fan", ["Level3", "Level2", "Custom"]),
            ],
        ),
        p(
            "fan-custom-objects-filter-level4",
            {
                "fan_levels": [
                    {"value": "Low", "label": "Cichy"},
                    {"value": "Level4"},
                    {"label": "No value"},
                    {"value": ""},
                    {"value": "HIGH", "label": "level 4"},
                    {"value": "Mid", "label": ""},
                ]
            },
            None,
            [
                ("texts", "[data-fan]", ["Cichy", "Mid"]),
                ("attrs", "[data-fan]", "data-fan", ["Low", "Mid"]),
            ],
        ),
        p(
            "fan-all-level4-empty-hides-row",
            {"fan_levels": [{"value": "Level4"}]},
            None,
            [("hidden", "[data-fan-row]", True), ("count", "[data-fan]", 0)],
        ),
        p(
            "rooms-normalization-mixed",
            {
                "rooms": [
                    "sensor.a",
                    123,
                    {"entity": "sensor.b"},
                    {"name": "No entity"},
                    None,
                    {"entity": "sensor.c", "name": "C", "visible": False},
                    {"entity": "sensor.d", "name": "D", "visible": True},
                ]
            },
            {
                "sensor.a": "40",
                "123": "40",
                "sensor.b": {"state": "40", "attributes": {"friendly_name": "FriendlyB"}},
                "sensor.c": "40",
                "sensor.d": "40",
            },
            [
                ("count", ".room-chip", 5),
                ("texts", ".room-name", ["sensor.a", "123", "FriendlyB", "C", "D"]),
                ("prop", '.room-chip[data-room="3"]', "hidden", True),
                ("prop", '.room-chip[data-room="4"]', "hidden", False),
                ("text", "[data-caption]", "Nawilżacz · sensor.a i 123 i FriendlyB i D"),
                ("text", "[data-humidity]", "40,0"),
                ("count", ".dial-dot[hidden]", 1),
            ],
        ),
        p(
            "rooms-non-array-uses-defaults",
            {"rooms": "broken"},
            None,
            [("count", ".room-chip", 2), ("texts", ".room-name", ["Sypialnia", "Pokój"])],
        ),
        p(
            "rooms-empty-all-room-nodata",
            {"rooms": []},
            None,
            [
                ("count", ".room-chip", 0),
                ("hidden", "[data-rooms]", True),
                ("text", "[data-caption]", "Nawilżacz"),
                ("text", "[data-humidity]", "--"),
                ("text", "[data-status-text]", "Brak danych"),
                ("has_class", "[data-status]", "is-nodata", True),
                ("attr", "[data-status]", "title", "Brak odczytu w pokojach."),
                ("text", "[data-dial-sub]", "teraz · wszystkie pokoje"),
                ("count", ".dial-dot", 0),
            ],
        ),
        p(
            "labels-normalization",
            {"labels": {"title": 123, "skip": {"a": 1}, "nil": None}},
            None,
            [("text", "[data-title]", "123")],
        ),
        p(
            "translations-non-object-ignored",
            {"language": "de", "translations": "nope"},
            None,
            [("text", "[data-title]", "Humidity")],
        ),
        p(
            "language-en",
            {"language": "en"},
            {"sensor.deb170_bmehumidity": "42"},
            [
                ("text", "[data-title]", "Humidity"),
                ("text", "[data-caption]", "Humidifier · Sypialnia and Pokój"),
                ("text", "[data-dial-sub]", "now · Sypialnia"),
                ("text", "[data-status-text]", "Ready"),
                ("text", "[data-device-text]", "Humidifier on"),
                ("text", "[data-fan-label]", "Fan level"),
                ("text", "[data-light-label]", "Light"),
                ("text", "[data-sound-label]", "Sound"),
                ("text", "[data-min-label]", "MIN"),
                ("text", "[data-foot-status-text]", "Water and tank OK"),
                ("text", "[data-foot-note]", "No alerts"),
                ("text", "[data-auto-label]", "Automation"),
            ],
        ),
        p(
            "language-configured-base-normalized",
            {"language": "PL-pl"},
            None,
            [("text", "[data-title]", "Wilgotność")],
        ),
        p(
            "language-configured-underscore-normalized",
            {"language": "pl_PL"},
            None,
            [("text", "[data-title]", "Wilgotność")],
        ),
        p(
            "language-configured-dash-falls-back-en",
            {"language": "-"},
            None,
            [("text", "[data-title]", "Humidity")],
        ),
        p(
            "language-auto-uses-hass",
            {"language": "auto"},
            None,
            [("text", "[data-title]", "Humidity")],
            language="en",
        ),
        p(
            "language-custom-de-translations",
            {
                "language": "de",
                "translations": {
                    "de": {
                        "title": "Luftfeuchtigkeit",
                        "labels": {"fan": "Lüfter"},
                        "device_on": "Gerät an",
                    }
                },
            },
            None,
            [
                ("text", "[data-title]", "Luftfeuchtigkeit"),
                ("text", "[data-fan-label]", "Lüfter"),
                ("text", "[data-device-text]", "Gerät an"),
            ],
        ),
        p(
            "language-custom-other-lang-only-falls-back-en",
            {"language": "de", "translations": {"en": {"title": "Custom EN"}}},
            None,
            [("text", "[data-title]", "Humidity")],
        ),
        p(
            "language-labels-override-translations",
            {"language": "de", "translations": {"de": {"title": "Luft"}}, "labels": {"title": "Override"}},
            None,
            [("text", "[data-title]", "Override")],
        ),
        p(
            "language-hass-language-fallback",
            {},
            None,
            [("text", "[data-title]", "Humidity")],
            language="",
            hass_language="en",
        ),
        p(
            "language-hass-locale-fallback",
            {},
            None,
            [("text", "[data-title]", "Humidity")],
            language="",
            locale="en",
        ),
        p(
            "water-shortage-alert",
            {},
            {"binary_sensor.deerma_jsq2w_2b69_water_shortage_fault": "on"},
            [
                ("text", "[data-status-text]", "Brak wody"),
                ("has_class", "[data-status]", "is-warn", True),
                ("count", ".v2-alert", 1),
                ("count", ".v2-alert.is-danger", 0),
                ("text", ".v2-alert b", "Brak wody w zbiorniku"),
            ],
        ),
    ]


@pytest.mark.parametrize("config,state_overrides,checks,meta", SCENARIOS)
def test_render_scenarios(card, config, state_overrides, checks, meta):
    ui = card(
        config=config,
        state_overrides=state_overrides,
        language=meta["language"],
        hass_language=meta["hass_language"],
        locale=meta["locale"],
    )
    apply_checks(ui, checks)


def test_render_alert_signature_preserved_and_show_rooms_holder(card):
    ui = card()
    ui.set_states({"sensor.deerma_jsq2w_2b69_device_fault": "error"})
    node_same = ui.eval_js(
        """() => {
          const H = window.__harness;
          window.__node = H.q('.v2-alert');
          H.updateStates({'sensor.deerma_jsq2w_2b69_device_fault': 'fault'});
          return H.q('.v2-alert') === window.__node;
        }"""
    )
    assert node_same is True
    assert ui.text(".v2-alert b") == "Usterka urządzenia"
    assert ui.count(".v2-alert") == 1


def test_config_aliases_drive_entities_and_calls(card):
    config = {
        "humidifier": "humidifier.alias",
        "automation": "input_boolean.alias_helper",
        "room": "input_select.alias_room",
        "room_none": "Brak",
        "fan": "select.alias_fan",
        "light": "light.alias_light",
        "sound": "switch.alias_sound",
        "min_humidity": "input_number.alias_min",
        "max_humidity": "input_number.alias_max",
        "water_shortage": "binary_sensor.alias_water",
        "device_fault": "sensor.alias_fault",
        "hold_ms": 200,
        "hold_to_toggle": False,
        "room_hold_to_toggle": False,
    }
    states = {
        "humidifier.alias": {"state": "on", "attributes": {}},
        "input_boolean.alias_helper": "on",
        "input_select.alias_room": {"state": "Sypialnia", "attributes": {"options": ["Sypialnia", "Pokój", "Brak"]}},
        "select.alias_fan": {"state": "Level1", "attributes": {"options": ["Level1", "Level2", "Level3"]}},
        "light.alias_light": "on",
        "switch.alias_sound": "on",
        "input_number.alias_min": "40",
        "input_number.alias_max": "45",
        "binary_sensor.alias_water": "on",
        "sensor.alias_fault": "error",
        "sensor.deb170_bmehumidity": "40",
        "sensor.7840d0_bmehumidity": "41",
    }
    ui = card(config=config, state_overrides=states)
    assert ui.text("[data-device-text]") == "Nawilżacz włączony"
    assert ui.count(".v2-alert") == 2
    assert ui.has_class("[data-device]", "is-on") is True
    assert ui.prop("[data-light]", "className") == "toggle is-on"
    assert ui.has_class("[data-light]", "is-on") is True
    assert ui.has_class("[data-sound]", "is-on") is True
    # Click-mode toggles use aliased entities.
    ui.click_sel("[data-auto]")
    ui.click_sel("[data-light]")
    ui.click_sel("[data-sound]")
    ui.click_sel('[data-fan="Level2"]')
    ui.click_sel('[data-room="1"]')
    calls = ui.calls()
    assert {"domain": "input_boolean", "service": "turn_off", "data": {"entity_id": "input_boolean.alias_helper"}} in calls
    assert {"domain": "homeassistant", "service": "toggle", "data": {"entity_id": "light.alias_light"}} in calls
    assert {"domain": "homeassistant", "service": "toggle", "data": {"entity_id": "switch.alias_sound"}} in calls
    assert {"domain": "select", "service": "select_option", "data": {"entity_id": "select.alias_fan", "option": "Level2"}} in calls
    assert {"domain": "input_select", "service": "select_option", "data": {"entity_id": "input_select.alias_room", "option": "Pokój"}} in calls
    # Threshold keyboard commit uses aliased entities.
    ui.clear_calls()
    ui.key('[data-handle="min"]', "keydown", "ArrowRight")
    assert ui.calls() == [{"domain": "input_number", "service": "set_value", "data": {"entity_id": "input_number.alias_min", "value": 41}}]


def test_config_alias_precedence_canonical_wins(card):
    config = {
        "humidifier_entity": "humidifier.canonical",
        "humidifier": "humidifier.alias",
        "room_none_option": "   ",
    }
    ui = card(config=config, state_overrides={
        "humidifier.canonical": "on",
        "humidifier.alias": "off",
    })
    assert ui.text("[data-device-text]") == "Nawilżacz włączony"
    assert ui.has_class("[data-device]", "is-on") is True
    # Blank room_none_option falls back to the default Polish label.
    ui.hold_button('[data-room="0"]', 900)
    assert ui.calls()[-1] == {
        "domain": "input_select",
        "service": "select_option",
        "data": {"entity_id": "input_select.humidifier_room", "option": "Nie wybrano"},
    }


def test_config_non_object_and_null_fallbacks(card):
    ui = card(set_config=False, set_hass=False)
    ui.set_config(None)
    assert ui.eval_js("() => window.__harness.el._built") is False
    ui.set_hass()
    assert ui.text("[data-title]") == "Wilgotność"
    ui.set_config("not-an-object")
    assert ui.text("[data-title]") == "Wilgotność"


# ---------------------------------------------------------------------------
# Room selection, holds, keyboard and pointer controls
# ---------------------------------------------------------------------------


def test_room_selection_hold_and_options(card):
    # Hold inactive room selects it, protects the pending value, then settles.
    ui = card()
    ui.hold_button('[data-room="1"]', 900)
    assert ui.calls() == [
        {"domain": "input_select", "service": "select_option",
         "data": {"entity_id": "input_select.humidifier_room", "option": "Pokój"}}
    ]
    assert ui.el_prop("_selectedRoom") == "Pokój"
    assert ui.pending()["room"]["value"] == "Pokój"
    assert ui.has_class('[data-room="1"]', "is-active") is True
    assert ui.attr('[data-room="1"]', "aria-pressed") == "true"
    assert ui.text("[data-dial-sub]") == "teraz · Pokój"

    # Unrelated update before expiry keeps the pending fallback selection.
    ui.set_states({"sensor.deb170_bmehumidity": "42"})
    assert ui.pending()["room"]["value"] == "Pokój"
    assert ui.text("[data-dial-sub]") == "teraz · Pokój"

    # Matching hass update clears the pending entry.
    ui.set_states({"input_select.humidifier_room": {"state": "Pokój", "attributes": {"options": ["Sypialnia", "Pokój", "Nie wybrano"]}}})
    assert "room" not in ui.pending()
    assert ui.has_class('[data-room="1"]', "is-active") is True

    # Expired pending entry falls back to the real hass state.
    ui.hold_button('[data-room="0"]', 900)
    assert ui.el_prop("_selectedRoom") == "Sypialnia"
    ui.advance(2600)
    ui.set_states({})
    assert "room" not in ui.pending()
    assert ui.el_prop("_selectedRoom") == "Pokój"

    # Holding the active room selects the no-room option and enters all-room mode.
    ui.hold_button('[data-room="1"]', 900)
    assert ui.calls()[-1]["data"]["option"] == "Nie wybrano"
    assert ui.el_prop("_selectedRoom") == "Nie wybrano"
    assert ui.text("[data-dial-sub]") == "teraz · wszystkie pokoje"
    assert ui.count(".room-chip.is-active") == 0
    assert ui.count(".dial-dot.is-active") == 2


def test_room_selection_click_mode_and_custom_none(card):
    ui = card(config={"room_hold_to_toggle": False, "room_none_option": "Brak"},
              state_overrides={"input_select.humidifier_room": {"state": "Sypialnia", "attributes": {"options": ["Sypialnia", "Pokój", "Brak"]}}})
    ui.click_sel('[data-room="0"]')
    assert ui.calls() == [
        {"domain": "input_select", "service": "select_option",
         "data": {"entity_id": "input_select.humidifier_room", "option": "Brak"}}
    ]
    ui.click_sel('[data-room="1"]')
    assert ui.calls()[-1]["data"]["option"] == "Pokój"


def test_room_selection_missing_option_and_no_entity(card):
    ui = card(state_overrides={"input_select.humidifier_room": {"state": "Sypialnia", "attributes": {"options": ["Sypialnia", "Pokój"]}}})
    ui.hold_button('[data-room="0"]', 900)
    assert ui.calls() == []
    assert ui.el_prop("_selectedRoom") == "Sypialnia"
    assert "room" not in ui.pending()

    # Options attribute absent: the option check is skipped.
    ui = card(state_overrides={"input_select.humidifier_room": "Sypialnia"})
    ui.hold_button('[data-room="0"]', 900)
    assert ui.calls()[-1]["data"]["option"] == "Nie wybrano"

    # Empty room_entity disables chips and blocks selection calls.
    ui = card(config={"room_entity": ""})
    assert ui.prop('[data-room="0"]', "disabled") is True
    assert ui.prop('[data-room="1"]', "disabled") is True
    ui.pointer('[data-room="1"]', "pointerdown", pointerType="mouse")
    ui.advance(900)
    assert ui.calls() == []
    assert ui.el_prop("_selectedRoom") is None


def test_room_selection_rejection_reverts_and_stale_callback(card):
    ui = card(call_mode="manual")
    ui.hold_button('[data-room="1"]', 900)
    assert ui.el_prop("_selectedRoom") == "Pokój"
    ui.h("rejectCall")
    ui.settle()
    assert "room" not in ui.pending()
    assert ui.el_prop("_selectedRoom") == "Sypialnia"
    assert ui.text("[data-dial-sub]") == "teraz · Sypialnia"
    assert ui.has_class('[data-room="0"]', "is-active") is True

    # Stale rejection after pending expiry is ignored.
    ui = card(call_mode="manual")
    ui.hold_button('[data-room="1"]', 900)
    ui.advance(2600)
    ui.set_states({})
    assert ui.el_prop("_selectedRoom") == "Sypialnia"
    ui.h("rejectCall")
    ui.settle()
    assert "room" not in ui.pending()
    assert ui.el_prop("_selectedRoom") == "Sypialnia"


@pytest.mark.parametrize("selector", ["[data-auto]", '[data-room="1"]'])
def test_set_config_cancels_active_hold(card, selector):
    ui = card()
    ui.pointer(selector, "pointerdown", pointerType="mouse", button=0, pointerId=1)
    ui.advance(100)
    assert ui.el_has("_hold") is True
    ui.set_config({})
    assert ui.el_prop("_hold") is None
    assert ui.has_class(selector, "is-holding") is False
    ui.advance(1200)
    assert ui.calls() == []


@pytest.mark.parametrize("key", [" ", "Enter"])
def test_hold_keyboard_completes_and_cancels(card, key):
    ui = card()
    ui.key("[data-auto]", "keydown", key)
    assert ui.eval_js("() => window.__harness.el._hold !== null") is True
    ui.advance(100)
    ui.key("[data-auto]", "keyup", key)
    ui.advance(900)
    assert ui.calls() == []
    assert ui.eval_js("() => window.__harness.el._hold") is None

    ui.hold_key("[data-auto]", 900, key)
    assert ui.calls() == [
        {"domain": "input_boolean", "service": "turn_off",
         "data": {"entity_id": "input_boolean.humidifier_wlaczony_helper"}}
    ]


def test_hold_keyboard_other_keys_repeat_and_blur(card):
    ui = card()
    assert ui.key("[data-auto]", "keydown", "Tab") is False
    assert ui.eval_js("() => window.__harness.el._hold") is None
    assert ui.key("[data-auto]", "keyup", "Tab") is False
    assert ui.key("[data-auto]", "keydown", " ", repeat=True) is True
    assert ui.eval_js("() => window.__harness.el._hold") is None

    # blur cancels the hold without activating the action.
    ui.key("[data-auto]", "keydown", " ")
    ui.advance(100)
    ui.key("[data-auto]", "blur", "")
    ui.advance(900)
    assert ui.calls() == []

    # blur with no hold is a no-op; a mismatched target cancels nothing.
    ui.eval_js("() => window.__harness.q('[data-auto]').dispatchEvent(new FocusEvent('blur'))")
    ui.key("[data-auto]", "keydown", " ")
    ui.advance(100)
    ui.eval_js("() => window.__harness.q('[data-room=\"0\"]').dispatchEvent(new FocusEvent('blur'))")
    assert ui.eval_js("() => window.__harness.el._hold !== null") is True
    ui.advance(900)
    assert len(ui.calls()) == 1


def test_hold_pointer_edges_and_preventions(card):
    ui = card()
    prevented = ui.eval_js(
        """() => {
          const H = window.__harness;
          const el = H.q('[data-auto]');
          const ctx = new MouseEvent('contextmenu', {bubbles: true, cancelable: true});
          el.dispatchEvent(ctx);
          const click = new MouseEvent('click', {bubbles: true, cancelable: true});
          el.dispatchEvent(click);
          return [ctx.defaultPrevented, click.defaultPrevented];
        }"""
    )
    assert prevented == [True, True]
    assert ui.calls() == []

    # Right mouse button is ignored.
    ui.pointer("[data-auto]", "pointerdown", pointerType="mouse", button=2)
    assert ui.eval_js("() => window.__harness.el._hold") is None

    # Early pointerup cancels; lostpointercapture cancels; pointercancel cancels.
    ui.pointer("[data-auto]", "pointerdown", pointerType="mouse", button=0, pointerId=1)
    ui.advance(100)
    ui.pointer("[data-auto]", "pointerup", pointerType="mouse", button=0, pointerId=1)
    ui.advance(900)
    assert ui.calls() == []

    ui.pointer("[data-auto]", "pointerdown", pointerType="mouse", button=0, pointerId=1)
    ui.advance(100)
    ui.eval_js("() => window.__harness.q('[data-auto]').dispatchEvent(new PointerEvent('lostpointercapture', {bubbles: true, pointerId: 1}))")
    ui.advance(900)
    assert ui.calls() == []

    ui.pointer("[data-auto]", "pointerdown", pointerType="mouse", button=0, pointerId=1)
    ui.advance(100)
    ui.pointer("[data-auto]", "pointercancel", pointerType="mouse", pointerId=1)
    ui.advance(900)
    assert ui.calls() == []

    # A second pointerdown on the same button cannot start another hold.
    ui.pointer("[data-auto]", "pointerdown", pointerType="mouse", button=0, pointerId=1)
    ui.advance(100)
    ui.pointer("[data-auto]", "pointerdown", pointerType="mouse", button=0, pointerId=2)
    ui.advance(812)
    assert ui.calls() == [
        {"domain": "input_boolean", "service": "turn_off",
         "data": {"entity_id": "input_boolean.humidifier_wlaczony_helper"}}
    ]
    ui.pointer("[data-auto]", "pointerup", pointerType="mouse", button=0, pointerId=1)

    # Touch pointerdown on a hold button works through the same handler.
    ui = card()
    ui.pointer("[data-auto]", "pointerdown", pointerType="touch", pointerId=5)
    ui.advance(912)
    assert ui.calls()[-1]["service"] == "turn_off"


def test_hold_ms_clamped_both_bounds(card):
    ui = card(config={"hold_ms": 50})
    ui.pointer("[data-auto]", "pointerdown", pointerType="mouse", button=0)
    ui.advance(192)
    assert ui.calls() == []
    ui.advance(16)
    assert len(ui.calls()) == 1

    ui = card(config={"hold_ms": 99999})
    ui.pointer("[data-auto]", "pointerdown", pointerType="mouse", button=0)
    ui.advance(4992)
    assert ui.calls() == []
    ui.advance(16)
    assert len(ui.calls()) == 1


def test_auto_click_toggle_pending_and_reject(card):
    ui = card(config={"hold_to_toggle": False})
    ui.click_sel("[data-auto]")
    assert ui.calls() == [
        {"domain": "input_boolean", "service": "turn_off",
         "data": {"entity_id": "input_boolean.humidifier_wlaczony_helper"}}
    ]
    assert ui.pending()["auto"]["value"] is False
    assert ui.el_prop("_auto") is False
    assert ui.text("[data-auto-text]") == "Wyłączona"

    # Pending fallback while hass still reports the old value.
    ui.set_states({"sensor.deb170_bmehumidity": "42"})
    assert ui.el_prop("_auto") is False
    assert ui.text("[data-auto-text]") == "Wyłączona"

    # Matching hass state clears pending.
    ui.set_states({"input_boolean.humidifier_wlaczony_helper": "off"})
    assert "auto" not in ui.pending()
    assert ui.el_prop("_auto") is False
    assert ui.text("[data-auto-text]") == "Wyłączona"

    ui.click_sel("[data-auto]")
    assert ui.calls()[-1]["service"] == "turn_on"
    assert ui.pending()["auto"]["value"] is True

    # Pending window lower bound: still active at 2400 ms, expired at 2600 ms.
    ui.advance(2400)
    ui.set_states({})
    assert "auto" in ui.pending()
    assert ui.el_prop("_auto") is True

    # Expired pending reverts to actual hass state.
    ui.advance(200)
    ui.set_states({})
    assert "auto" not in ui.pending()
    assert ui.el_prop("_auto") is False

    # Rejected auto call has no onError revert; pending expiry clears it.
    ui = card(call_mode="reject")
    ui.hold_button("[data-auto]", 900)
    ui.settle()
    assert "auto" in ui.pending()
    ui.advance(2600)
    ui.set_states({})
    assert "auto" not in ui.pending()
    assert ui.el_prop("_auto") is True


@pytest.mark.parametrize(
    "selector,pending_key,entity_id,internal",
    [
        ("[data-light]", "light", "light.deerma_jsq2w_2b69_indicator_light", "_light"),
        ("[data-sound]", "sound", "switch.deerma_jsq2w_2b69_alarm", "_sound"),
    ],
)
def test_light_and_sound_toggle_pending_cycle(card, selector, pending_key, entity_id, internal):
    ui = card()
    ui.click_sel(selector)
    assert ui.calls() == [
        {"domain": "homeassistant", "service": "toggle", "data": {"entity_id": entity_id}}
    ]
    assert ui.pending()[pending_key]["value"] is True
    assert ui.el_prop(internal) is True
    assert ui.has_class(selector, "is-on") is True
    assert ui.attr(selector, "aria-pressed") == "true"

    # Unrelated update before expiry keeps the pending visual value.
    ui.set_states({"sensor.deb170_bmehumidity": "42"})
    assert ui.el_prop(internal) is True
    assert ui.has_class(selector, "is-on") is True

    # Matching actual state clears pending.
    ui.set_states({entity_id: "on"})
    assert pending_key not in ui.pending()
    assert ui.el_prop(internal) is True

    # Second toggle off; expired pending reverts to the actual on-state.
    ui.click_sel(selector)
    assert ui.el_prop(internal) is False
    assert ui.pending()[pending_key]["value"] is False
    ui.advance(2600)
    ui.set_states({})
    assert pending_key not in ui.pending()
    assert ui.el_prop(internal) is True
    assert ui.has_class(selector, "is-on") is True
    assert len(ui.calls()) == 2


def test_fan_selection_pending_and_stale_options(card):
    ui = card()
    ui.click_sel('[data-fan="Level3"]')
    assert ui.calls() == [
        {"domain": "select", "service": "select_option",
         "data": {"entity_id": "select.deerma_jsq2w_2b69_fan_level", "option": "Level3"}}
    ]
    assert ui.el_prop("_fan") == "Level3"
    assert ui.pending()["fan"]["value"] == "Level3"
    assert ui.has_class('[data-fan="Level3"]', "is-active") is True
    assert ui.attr('[data-fan="Level2"]', "aria-pressed") == "false"

    # Pending fallback on unrelated update.
    ui.set_states({"sensor.deb170_bmehumidity": "42"})
    assert ui.el_prop("_fan") == "Level3"
    assert ui.has_class('[data-fan="Level3"]', "is-active") is True

    # Matching hass option clears pending.
    ui.set_states({"select.deerma_jsq2w_2b69_fan_level": {"state": "Level3", "attributes": {"options": ["Level1", "Level2", "Level3", "Level4"]}}})
    assert "fan" not in ui.pending()
    assert ui.el_prop("_fan") == "Level3"

    # Expired pending reverts to actual state.
    ui.click_sel('[data-fan="Level1"]')
    assert ui.el_prop("_fan") == "Level1"
    ui.advance(2600)
    ui.set_states({})
    assert "fan" not in ui.pending()
    assert ui.el_prop("_fan") == "Level3"

    # Fan option fallback is read at render time; later hass option changes do
    # not rebuild buttons until the next render (pinned current behavior).
    ui = card(config={"fan_levels": None})
    assert ui.texts("[data-fan]") == ["1", "2", "3"]
    ui.set_states({"select.deerma_jsq2w_2b69_fan_level": {"state": "Low", "attributes": {"options": ["Low", "Mid"]}}})
    assert ui.texts("[data-fan]") == ["1", "2", "3"]
    ui.set_config({})
    assert ui.texts("[data-fan]") == ["Low", "Mid"]


# ---------------------------------------------------------------------------
# Threshold dial: keyboard, pointer, touch, real pointer capture
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "handle,key,state_overrides,expected_attr,expected_call,expected_internal",
    [
        ("min", "ArrowLeft", None, "39%", ("input_number.min_humidity", 39), 39),
        ("min", "ArrowDown", None, "39%", ("input_number.min_humidity", 39), 39),
        ("min", "ArrowRight", None, "41%", ("input_number.min_humidity", 41), 41),
        ("min", "ArrowUp", None, "41%", ("input_number.min_humidity", 41), 41),
        ("min", "Home", None, "25%", ("input_number.min_humidity", 25), 25),
        ("min", "End", None, "44%", ("input_number.min_humidity", 44), 44),
        ("max", "ArrowLeft", None, "44%", ("input_number.max_humidity", 44), 44),
        ("max", "ArrowDown", None, "44%", ("input_number.max_humidity", 44), 44),
        ("max", "ArrowRight", None, "46%", ("input_number.max_humidity", 46), 46),
        ("max", "ArrowUp", None, "46%", ("input_number.max_humidity", 46), 46),
        ("max", "Home", None, "41%", ("input_number.max_humidity", 41), 41),
        ("max", "End", None, "80%", ("input_number.max_humidity", 80), 80),
        ("min", "ArrowRight", {"input_number.min_humidity": "79", "input_number.max_humidity": "80"}, "79%", None, 79),
        ("max", "ArrowLeft", {"input_number.min_humidity": "25", "input_number.max_humidity": "26"}, "26%", None, 26),
    ],
)
def test_threshold_keyboard_matrix(card, handle, key, state_overrides, expected_attr, expected_call, expected_internal):
    ui = card(state_overrides=state_overrides)
    prevented = ui.key(f'[data-handle="{handle}"]', "keydown", key)
    assert prevented is True
    assert ui.el_prop(f"_{handle}") == expected_internal
    label_sel = "[data-min]" if handle == "min" else "[data-max]"
    assert ui.text(label_sel) == expected_attr
    if expected_call is None:
        assert ui.calls() == []
    else:
        assert ui.calls() == [
            {"domain": "input_number", "service": "set_value",
             "data": {"entity_id": expected_call[0], "value": expected_call[1]}}
        ]


def test_threshold_keyboard_commit_branches(card):
    ui = card(state_overrides={"input_number.min_humidity": "78", "input_number.max_humidity": "80"})
    assert ui.key('[data-handle="min"]', "keydown", "Tab") is False
    assert ui.calls() == []

    # Pending same value within window suppresses a duplicate commit.
    ui.key('[data-handle="min"]', "keydown", "ArrowRight")
    assert ui.calls() == [
        {"domain": "input_number", "service": "set_value",
         "data": {"entity_id": "input_number.min_humidity", "value": 79}}
    ]
    ui.clear_calls()
    ui.key('[data-handle="min"]', "keydown", "ArrowRight")
    assert ui.calls() == []

    # After expiry the commit is sent again.
    ui.advance(2600)
    ui.key('[data-handle="min"]', "keydown", "ArrowRight")
    assert ui.calls() == [
        {"domain": "input_number", "service": "set_value",
         "data": {"entity_id": "input_number.min_humidity", "value": 79}}
    ]

    # Actual state matching the internal value clears pending without a call.
    ui.set_states({"input_number.min_humidity": "79"})
    assert "_min" not in ui.pending()
    ui.clear_calls()
    ui.key('[data-handle="min"]', "keydown", "ArrowRight")
    assert ui.calls() == []

    # Step is clamped to at least 0.1.
    ui = card(config={"step": 0})
    ui.key('[data-handle="min"]', "keydown", "ArrowRight")
    assert ui.calls()[-1]["data"]["value"] == pytest.approx(40.1)


def test_threshold_commit_without_entities(card):
    ui = card(config={"min_humidity_entity": "", "max_humidity_entity": ""})
    ui.key('[data-handle="min"]', "keydown", "ArrowRight")
    ui.key('[data-handle="max"]', "keydown", "ArrowLeft")
    assert ui.calls() == []
    # Without helper entities _syncFromHass resets bounds to the scale limits.
    assert ui.text("[data-min]") == "25%"
    assert ui.text("[data-max]") == "80%"


def _dial_pointer(ui, value, kind="pointerdown", pointer_id=1, pointer_type="mouse", button=0, **extra):
    if value == "center":
        rect = ui.rect(".dial-svg")
        point = {"clientX": rect["x"] + rect["width"] / 2, "clientY": rect["y"] + rect["height"] / 2}
    elif value == "angle":
        point = ui.dial_point_angle(extra.pop("deg"))
    else:
        point = ui.dial_point(value)
    return ui.pointer(
        ".dial-svg", kind, pointerType=pointer_type, pointerId=pointer_id, button=button,
        clientX=point["clientX"], clientY=point["clientY"], **extra,
    )


def test_dial_drag_min_commit_and_hass_ignored(card):
    ui = card()
    _dial_pointer(ui, 40, "pointerdown")
    assert ui.el_has("_dialHold") is True
    ui.advance(896)
    assert ui.el_prop("_drag") is None
    ui.advance(16)
    assert ui.el_prop("_drag") == "min"
    assert ui.has_class('[data-handle="min"]', "is-active") is True
    assert ui.el_has("_dialHold") is False

    _dial_pointer(ui, 42, "pointermove")
    assert ui.el_prop("_min") == 42
    assert ui.text("[data-min]") == "42%"
    assert ui.calls() == []

    # Hass threshold updates are ignored while dragging.
    ui.set_states({"input_number.min_humidity": "30", "input_number.max_humidity": "50"})
    assert ui.el_prop("_min") == 42
    assert ui.el_prop("_max") == 45
    assert ui.text("[data-min]") == "42%"
    assert ui.text("[data-max]") == "45%"

    _dial_pointer(ui, 42, "pointerup")
    assert ui.el_prop("_drag") is None
    assert ui.has_class('[data-handle="min"]', "is-active") is False
    assert ui.calls() == [
        {"domain": "input_number", "service": "set_value",
         "data": {"entity_id": "input_number.min_humidity", "value": 42}},
        {"domain": "input_number", "service": "set_value",
         "data": {"entity_id": "input_number.max_humidity", "value": 45}},
    ]


def test_dial_drag_max_and_clamps(card):
    # Max handle normal drag.
    ui = card()
    _dial_pointer(ui, 45, "pointerdown")
    ui.advance(912)
    assert ui.el_prop("_drag") == "max"
    _dial_pointer(ui, 43, "pointermove")
    assert ui.el_prop("_max") == 43
    _dial_pointer(ui, 43, "pointerup")
    assert ui.calls()[-1]["data"] == {"entity_id": "input_number.max_humidity", "value": 43}

    # Min cannot pass max - step.
    ui = card()
    _dial_pointer(ui, 40, "pointerdown")
    ui.advance(912)
    _dial_pointer(ui, 70, "pointermove")
    assert ui.el_prop("_min") == 44
    _dial_pointer(ui, 70, "pointerup")
    assert ui.calls()[-1]["data"] == {"entity_id": "input_number.min_humidity", "value": 44}

    # Max cannot go below min + step.
    ui = card()
    _dial_pointer(ui, 45, "pointerdown")
    ui.advance(912)
    _dial_pointer(ui, 25, "pointermove")
    assert ui.el_prop("_max") == 41
    _dial_pointer(ui, 25, "pointerup")
    assert ui.calls()[-1]["data"] == {"entity_id": "input_number.max_humidity", "value": 41}

    # Rounded drag value lands on a step multiple.
    ui = card()
    _dial_pointer(ui, 40, "pointerdown")
    ui.advance(912)
    _dial_pointer(ui, 41.6, "pointermove")
    assert ui.el_prop("_min") == 42


def test_dial_angle_gaps_and_upper_half(card):
    ui = card()
    _dial_pointer(ui, 40, "pointerdown")
    ui.advance(912)
    # Angle below zero is normalized (upper-right point).
    _dial_pointer(ui, "angle", "pointermove", deg=-30)
    assert ui.el_prop("_min") == 44
    # Bottom-left gap maps to the range start.
    _dial_pointer(ui, "angle", "pointermove", deg=110)
    assert ui.el_prop("_min") == 25
    # Bottom-right gap maps to the range end, clamped by max - step.
    _dial_pointer(ui, "angle", "pointermove", deg=70)
    assert ui.el_prop("_min") == 44


def test_dial_pointer_guards_and_cancel_paths(card):
    ui = card()
    # No handle near the center.
    _dial_pointer(ui, "center", "pointerdown")
    assert ui.el_has("_dialHold") is False
    ui.advance(912)
    assert ui.el_prop("_drag") is None

    # Right mouse button ignored.
    _dial_pointer(ui, 40, "pointerdown", button=2)
    assert ui.el_has("_dialHold") is False

    # Touch pointer events are ignored by the mouse handler.
    _dial_pointer(ui, 40, "pointerdown", pointer_type="touch", pointer_id=5)
    assert ui.el_has("_dialHold") is False

    # Holding auto blocks dial interaction.
    ui.pointer("[data-auto]", "pointerdown", pointerType="mouse", button=0, pointerId=9)
    _dial_pointer(ui, 40, "pointerdown", pointer_id=1)
    assert ui.el_has("_dialHold") is False
    ui.advance(912)
    ui.pointer("[data-auto]", "pointerup", pointerType="mouse", button=0, pointerId=9)
    ui.clear_calls()

    # Pointerup without drag ends nothing.
    _dial_pointer(ui, 40, "pointerup", pointer_id=1)
    assert ui.el_prop("_drag") is None

    # Moving beyond 8px cancels the pending dial hold.
    _dial_pointer(ui, 40, "pointerdown", pointer_id=1)
    _dial_pointer(ui, 60, "pointermove", pointer_id=1)
    assert ui.el_has("_dialHold") is False
    assert ui.el_has("_hold") is False
    ui.advance(912)
    assert ui.el_prop("_drag") is None
    assert ui.calls() == []

    # Other pointer id and small movements do not cancel.
    _dial_pointer(ui, 40, "pointerdown", pointer_id=1)
    _dial_pointer(ui, 60, "pointermove", pointer_id=2)
    assert ui.el_has("_dialHold") is True
    pt = ui.dial_point(40)
    ui.pointer(".dial-svg", "pointermove", pointerType="mouse", pointerId=1,
               clientX=pt["clientX"] + 2, clientY=pt["clientY"] + 2)
    assert ui.el_has("_dialHold") is True
    # Second pointerdown while dial hold is active is ignored.
    _dial_pointer(ui, 45, "pointerdown", pointer_id=3)
    # Pointerup before hold completion cancels the hold.
    _dial_pointer(ui, 40, "pointerup", pointer_id=1)
    assert ui.el_has("_dialHold") is False
    assert ui.el_has("_hold") is False
    ui.advance(912)
    assert ui.el_prop("_drag") is None
    assert ui.calls() == []

    # Pointerdown while a drag is active is ignored.
    _dial_pointer(ui, 40, "pointerdown", pointer_id=1)
    ui.advance(912)
    _dial_pointer(ui, 45, "pointerdown", pointer_id=3)
    _dial_pointer(ui, 42, "pointermove", pointer_id=1)
    assert ui.el_prop("_drag") == "min"
    # lostpointercapture ends the drag and commits.
    ui.eval_js("() => window.__harness.q('.dial-svg').dispatchEvent(new Event('lostpointercapture', {bubbles: true}))")
    assert ui.el_prop("_drag") is None
    assert ui.calls()[-1]["data"] == {"entity_id": "input_number.min_humidity", "value": 42}


def test_dial_pointercancel_commits(card):
    ui = card()
    _dial_pointer(ui, 45, "pointerdown")
    ui.advance(912)
    _dial_pointer(ui, 43, "pointermove")
    _dial_pointer(ui, 43, "pointercancel")
    assert ui.el_prop("_drag") is None
    assert ui.calls()[-1]["data"] == {"entity_id": "input_number.max_humidity", "value": 43}


def test_touch_drag_and_cancel(card):
    ui = card()
    start = ui.dial_point(40)
    ui.touch(".dial-svg", "touchstart",
             changed=[{"id": 7, "x": start["clientX"], "y": start["clientY"]}],
             touches=[{"id": 7, "x": start["clientX"], "y": start["clientY"]}])
    assert ui.el_has("_dialHold") is True
    ui.advance(912)
    assert ui.el_prop("_drag") == "min"
    assert ui.el_prop("_dragTouchId") == 7
    assert ui.has_class('[data-handle="min"]', "is-active") is True

    target = ui.dial_point(42)
    ui.touch(".dial-svg", "touchmove",
             changed=[{"id": 7, "x": target["clientX"], "y": target["clientY"]}],
             touches=[{"id": 7, "x": target["clientX"], "y": target["clientY"]}])
    assert ui.el_prop("_min") == 42
    assert ui.text("[data-min]") == "42%"

    ui.touch(".dial-svg", "touchend",
             changed=[{"id": 7, "x": target["clientX"], "y": target["clientY"]}],
             touches=[])
    assert ui.el_prop("_drag") is None
    assert ui.el_prop("_dragTouchId") is None
    assert ui.calls()[-1]["data"] == {"entity_id": "input_number.min_humidity", "value": 42}


def test_touch_start_guards_and_multiple_touches(card):
    ui = card()
    # During the global hold, touchstart returns immediately.
    ui.pointer("[data-auto]", "pointerdown", pointerType="mouse", button=0, pointerId=9)
    start = ui.dial_point(40)
    ui.touch(".dial-svg", "touchstart",
             changed=[{"id": 1, "x": start["clientX"], "y": start["clientY"]}],
             touches=[{"id": 1, "x": start["clientX"], "y": start["clientY"]}])
    assert ui.el_has("_dialHold") is False
    ui.advance(912)
    ui.pointer("[data-auto]", "pointerup", pointerType="mouse", button=0, pointerId=9)

    # First touch misses handles; second starts the dial hold.
    ui = card()
    rect = ui.rect(".dial-svg")
    center = {"x": rect["x"] + rect["width"] / 2, "y": rect["y"] + rect["height"] / 2}
    max_pt = ui.dial_point(45)
    ui.touch(".dial-svg", "touchstart",
             changed=[{"id": 1, "x": center["x"], "y": center["y"]},
                      {"id": 2, "x": max_pt["clientX"], "y": max_pt["clientY"]}],
             touches=[{"id": 1, "x": center["x"], "y": center["y"]},
                      {"id": 2, "x": max_pt["clientX"], "y": max_pt["clientY"]}])
    assert ui.el_prop("_dialHold") is not None
    # touchstart while dial hold is active is ignored.
    ui.touch(".dial-svg", "touchstart",
             changed=[{"id": 3, "x": max_pt["clientX"], "y": max_pt["clientY"]}],
             touches=[{"id": 3, "x": max_pt["clientX"], "y": max_pt["clientY"]}])
    ui.advance(912)
    assert ui.el_prop("_drag") == "max"
    assert ui.el_prop("_dragTouchId") == 2

    # touchstart while drag is active is ignored.
    ui.touch(".dial-svg", "touchstart",
             changed=[{"id": 4, "x": max_pt["clientX"], "y": max_pt["clientY"]}],
             touches=[{"id": 4, "x": max_pt["clientX"], "y": max_pt["clientY"]}])
    assert ui.el_prop("_dragTouchId") == 2

    # Move via touches list only, then touchcancel ends and commits.
    target = ui.dial_point(43)
    ui.touch(".dial-svg", "touchmove",
             changed=[{"id": 99, "x": 0, "y": 0}],
             touches=[{"id": 2, "x": target["clientX"], "y": target["clientY"]}])
    assert ui.el_prop("_max") == 43
    # touchmove without a matching touch returns.
    ui.touch(".dial-svg", "touchmove",
             changed=[{"id": 99, "x": 0, "y": 0}],
             touches=[{"id": 98, "x": 0, "y": 0}])
    assert ui.el_prop("_max") == 43
    # Non-matching touchend leaves the drag active.
    ui.touch(".dial-svg", "touchend",
             changed=[{"id": 99, "x": 0, "y": 0}],
             touches=[])
    assert ui.el_prop("_drag") == "max"
    ui.touch(".dial-svg", "touchcancel",
             changed=[{"id": 2, "x": target["clientX"], "y": target["clientY"]}],
             touches=[])
    assert ui.el_prop("_drag") is None
    assert ui.calls()[-1]["data"] == {"entity_id": "input_number.max_humidity", "value": 43}


def test_touch_hold_move_cancel_and_end(card):
    ui = card()
    start = ui.dial_point(40)
    # Hold cancels when touch moves beyond 8 px (found in touches only).
    ui.touch(".dial-svg", "touchstart",
             changed=[{"id": 7, "x": start["clientX"], "y": start["clientY"]}],
             touches=[{"id": 7, "x": start["clientX"], "y": start["clientY"]}])
    assert ui.el_has("_dialHold") is True
    ui.touch(".dial-svg", "touchmove",
             changed=[{"id": 99, "x": 0, "y": 0}],
             touches=[{"id": 7, "x": start["clientX"] + 20, "y": start["clientY"]}])
    assert ui.el_has("_dialHold") is False
    assert ui.el_has("_hold") is False
    ui.advance(912)
    assert ui.el_prop("_drag") is None
    assert ui.calls() == []

    # Small movement prevents default but keeps hold; unmatched move returns.
    ui.touch(".dial-svg", "touchstart",
             changed=[{"id": 8, "x": start["clientX"], "y": start["clientY"]}],
             touches=[{"id": 8, "x": start["clientX"], "y": start["clientY"]}])
    prevented = ui.touch(".dial-svg", "touchmove",
                         changed=[{"id": 8, "x": start["clientX"] + 2, "y": start["clientY"]}],
                         touches=[{"id": 8, "x": start["clientX"] + 2, "y": start["clientY"]}])
    assert prevented is True
    assert ui.el_has("_dialHold") is True
    ui.touch(".dial-svg", "touchmove",
             changed=[{"id": 99, "x": 0, "y": 0}],
             touches=[{"id": 98, "x": 0, "y": 0}])
    assert ui.el_has("_dialHold") is True

    # Non-matching touchend leaves hold; matching touchend cancels it.
    ui.touch(".dial-svg", "touchend",
             changed=[{"id": 99, "x": 0, "y": 0}],
             touches=[])
    assert ui.el_has("_dialHold") is True
    ui.touch(".dial-svg", "touchend",
             changed=[{"id": 8, "x": start["clientX"], "y": start["clientY"]}],
             touches=[])
    assert ui.el_has("_dialHold") is False
    assert ui.el_has("_hold") is False

    # touchcancel cancels a pending hold.
    ui.touch(".dial-svg", "touchstart",
             changed=[{"id": 9, "x": start["clientX"], "y": start["clientY"]}],
             touches=[{"id": 9, "x": start["clientX"], "y": start["clientY"]}])
    ui.touch(".dial-svg", "touchcancel", changed=[], touches=[])
    assert ui.el_has("_dialHold") is False
    assert ui.el_has("_hold") is False


def test_real_pointer_button_hold_releases_capture(card):
    ui = card(config={"hold_ms": 200}, fake_clock=False)
    ui.real_pointer_hold("[data-auto]", 280)
    assert ui.calls() == [
        {"domain": "input_boolean", "service": "turn_off",
         "data": {"entity_id": "input_boolean.humidifier_wlaczony_helper"}}
    ]
    assert ui.el_prop("_auto") is False


def test_real_pointer_dial_hold_drag_releases_capture(card):
    ui = card(config={"hold_ms": 200}, fake_clock=False)
    start = ui.dial_point(40)
    ui.page.mouse.move(start["clientX"], start["clientY"])
    ui.page.mouse.down()
    ui.page.wait_for_function("() => window.__harness.elProp('_drag') === 'min'", timeout=2000)
    assert ui.el_prop("_drag") == "min"
    target = ui.dial_point(42)
    ui.page.mouse.move(target["clientX"], target["clientY"], steps=5)
    ui.page.mouse.up()
    assert ui.el_prop("_drag") is None
    assert ui.calls()[-1]["data"] == {"entity_id": "input_number.min_humidity", "value": 42}


def test_sync_from_hass_empty_values(card):
    ui = card()
    ui.set_states({"sensor.deb170_bmehumidity": ""})
    assert ui.text('[data-room-value="0"]') == "--"
    assert ui.count(".v2-alert") == 1

    ui = card(state_overrides={
        "input_number.min_humidity": "0",
        "input_number.max_humidity": "200",
    })
    assert ui.text("[data-min]") == "25%"
    assert ui.text("[data-max]") == "80%"


def test_service_call_result_modes(card):
    # A synchronous non-promise callService result is accepted.
    ui = card(call_mode="sync")
    ui.click_sel("[data-light]")
    assert len(ui.calls()) == 1

    # Absent callService invokes the room onError callback and reverts.
    ui = card()
    ui.set_call_mode("absent")
    ui.hold_button('[data-room="1"]', 900)
    assert ui.calls() == []
    assert ui.el_prop("_selectedRoom") == "Sypialnia"
    assert "room" not in ui.pending()

    # Throw mode is caught and runs the callback.
    ui = card(call_mode="throw")
    ui.hold_button('[data-room="1"]', 900)
    assert len(ui.calls()) == 1
    assert ui.el_prop("_selectedRoom") == "Sypialnia"
    assert "room" not in ui.pending()


def test_toggle_auto_without_entity_guard(card):
    ui = card(config={"automation_entity": ""})
    assert ui.prop("[data-auto]", "disabled") is True
    assert ui.calls() == []


def test_dial_ignores_touch_pointer_events_while_dragging(card):
    ui = card()
    _dial_pointer(ui, 40, "pointerdown")
    ui.advance(912)
    _dial_pointer(ui, 42, "pointermove")
    assert ui.el_prop("_min") == 42
    # Touch-typed pointermove/pointerup are ignored; drag stays active.
    ui.pointer(".dial-svg", "pointermove", pointerType="touch", pointerId=1,
               clientX=0, clientY=0)
    ui.pointer(".dial-svg", "pointerup", pointerType="touch", pointerId=1,
               clientX=0, clientY=0)
    assert ui.el_prop("_drag") == "min"
    assert ui.el_prop("_min") == 42
    ui.pointer(".dial-svg", "pointerup", pointerType="mouse", pointerId=1,
               clientX=0, clientY=0)
    assert ui.el_prop("_drag") is None
    assert ui.calls()[-1]["data"] == {"entity_id": "input_number.min_humidity", "value": 42}


TIMER_CONFIG = {
    "show_timers": True,
    "turn_on_timer": "timer.turn_on",
    "turn_off_timer": "timer.turn_off",
}


def timer_iso(ui, seconds):
    return ui.eval_js("(s) => new Date(Date.now() + s * 1000).toISOString()", seconds)


def set_timers(ui, on=None, off=None):
    patch = {"timer.turn_on": on if on is not None else "idle", "timer.turn_off": off if off is not None else "idle"}
    ui.set_states(patch)


def test_card_timers_hidden_by_default_with_active_timer(card):
    ui = card(config={})
    set_timers(ui, on={"state": "active", "attributes": {"finishes_at": timer_iso(ui, 45)}})
    assert ui.hidden("[data-timers]") is True
    assert ui.hidden('[data-timer="on"]') is True
    assert ui.eval_js("() => window.__harness.intervalCount()") == 0
    assert ui.el_prop("_timerTick") is None


def test_card_timers_countdown_ticks_and_hides_on_expiry(card):
    ui = card(config=TIMER_CONFIG)
    set_timers(ui, on={"state": "active", "attributes": {"finishes_at": timer_iso(ui, 45)}})
    assert ui.hidden("[data-timers]") is False
    assert ui.hidden('[data-timer="on"]') is False
    assert ui.hidden('[data-timer="off"]') is True
    assert ui.text('[data-timer="on"] [data-timer-label]') == "Włączy się za"
    assert ui.text('[data-timer="on"] [data-timer-value]') == "0:45"
    assert ui.attr('[data-timer="on"]', "aria-label") == "Włączy się za 0:45"
    assert ui.attr('[data-timer="on"]', "role") == "group"
    assert ui.eval_js("() => window.__harness.intervalCount()") == 1
    ui.set_states({"sensor.deb170_bmehumidity": "39.3"})
    ui.set_states({"sensor.deb170_bmehumidity": "39.4"})
    assert ui.eval_js("() => window.__harness.intervalCount()") == 1
    ui.advance(1000)
    assert ui.text('[data-timer="on"] [data-timer-value]') == "0:44"
    ui.advance(2000)
    assert ui.text('[data-timer="on"] [data-timer-value]') == "0:42"
    ui.advance(42000)
    assert ui.hidden("[data-timers]") is True
    assert ui.hidden('[data-timer="on"]') is True
    assert ui.eval_js("() => window.__harness.intervalCount()") == 0
    assert ui.el_prop("_timerTick") is None


def test_card_timers_paused_shows_frozen_remaining_without_tick(card):
    ui = card(config=TIMER_CONFIG)
    set_timers(ui, on={"state": "paused", "attributes": {"remaining": "00:00:30"}})
    assert ui.hidden("[data-timers]") is False
    assert ui.text('[data-timer="on"] [data-timer-value]') == "0:30"
    assert ui.eval_js("() => window.__harness.intervalCount()") == 0
    ui.advance(2000)
    assert ui.text('[data-timer="on"] [data-timer-value]') == "0:30"
    assert ui.hidden("[data-timers]") is False


def test_card_timers_show_both_directions_and_hour_format(card):
    ui = card(config=TIMER_CONFIG)
    set_timers(
        ui,
        on={"state": "active", "attributes": {"finishes_at": timer_iso(ui, 45)}},
        off={"state": "active", "attributes": {"finishes_at": timer_iso(ui, 3600)}},
    )
    assert ui.hidden("[data-timers]") is False
    assert ui.hidden('[data-timer="on"]') is False
    assert ui.hidden('[data-timer="off"]') is False
    assert ui.text('[data-timer="on"] [data-timer-label]') == "Włączy się za"
    assert ui.text('[data-timer="on"] [data-timer-value]') == "0:45"
    assert ui.text('[data-timer="off"] [data-timer-label]') == "Wyłączy się za"
    assert ui.text('[data-timer="off"] [data-timer-value]') == "1:00:00"
    assert ui.eval_js("() => window.__harness.intervalCount()") == 1
    set_timers(ui)
    assert ui.hidden("[data-timers]") is True
    assert ui.eval_js("() => window.__harness.intervalCount()") == 0


def test_card_timers_invalid_or_missing_states_hidden(card):
    ui = card(config=TIMER_CONFIG)
    set_timers(ui, on={"state": "active", "attributes": {"finishes_at": timer_iso(ui, -1)}})
    assert ui.hidden("[data-timers]") is True
    set_timers(ui, on={"state": "active"})
    assert ui.hidden("[data-timers]") is True
    set_timers(ui, on={"state": "paused", "attributes": {"remaining": "bad"}})
    assert ui.hidden("[data-timers]") is True
    set_timers(ui, on={"state": "paused", "attributes": {"remaining": 30}})
    assert ui.hidden("[data-timers]") is True
    set_timers(ui, on={"state": "unknown", "attributes": {}})
    assert ui.hidden("[data-timers]") is True
    ui.set_states({"timer.turn_on": None})
    assert ui.hidden("[data-timers]") is True
    assert ui.eval_js("() => window.__harness.intervalCount()") == 0


def test_card_timers_english_and_custom_labels(card):
    config = {**TIMER_CONFIG, "labels": {"timer_off": "Off in"}}
    ui = card(config=config, language="en")
    set_timers(
        ui,
        on={"state": "active", "attributes": {"finishes_at": timer_iso(ui, 10)}},
        off={"state": "active", "attributes": {"finishes_at": timer_iso(ui, 20)}},
    )
    assert ui.text('[data-timer="on"] [data-timer-label]') == "Turns on in"
    assert ui.text('[data-timer="on"] [data-timer-value]') == "0:10"
    assert ui.text('[data-timer="off"] [data-timer-label]') == "Off in"
    assert ui.text('[data-timer="off"] [data-timer-value]') == "0:20"


def test_card_timers_reconnect_and_config_toggle(card):
    ui = card(config=TIMER_CONFIG)
    set_timers(ui, on={"state": "active", "attributes": {"finishes_at": timer_iso(ui, 45)}})
    assert ui.eval_js("() => window.__harness.intervalCount()") == 1
    ui.h("detachCard")
    assert ui.eval_js("() => window.__harness.intervalCount()") == 0
    assert ui.el_prop("_timerTick") is None
    ui.advance(5000)
    ui.h("attachCard")
    assert ui.eval_js("() => window.__harness.intervalCount()") == 1
    assert ui.text('[data-timer="on"] [data-timer-value]') == "0:40"
    ui.advance(1000)
    assert ui.text('[data-timer="on"] [data-timer-value]') == "0:39"
    ui.set_config({"show_timers": False})
    assert ui.hidden("[data-timers]") is True
    assert ui.eval_js("() => window.__harness.intervalCount()") == 0
    ui.set_config(TIMER_CONFIG)
    assert ui.hidden("[data-timers]") is False
    assert ui.eval_js("() => window.__harness.intervalCount()") == 1
    assert ui.text('[data-timer="on"] [data-timer-value]') == "0:39"


def test_card_timers_require_literal_true_and_configured_entities(card):
    ui = card(config={"show_timers": "true", "turn_on_timer": "timer.turn_on", "turn_off_timer": "timer.turn_off"})
    set_timers(ui, on={"state": "active", "attributes": {"finishes_at": timer_iso(ui, 45)}})
    assert ui.hidden("[data-timers]") is True
    assert ui.eval_js("() => window.__harness.intervalCount()") == 0

    ui = card(config={"show_timers": True, "turn_on_timer": "timer.turn_on"})
    set_timers(
        ui,
        on={"state": "active", "attributes": {"finishes_at": timer_iso(ui, 45)}},
        off={"state": "active", "attributes": {"finishes_at": timer_iso(ui, 60)}},
    )
    assert ui.hidden("[data-timers]") is False
    assert ui.hidden('[data-timer="on"]') is False
    assert ui.hidden('[data-timer="off"]') is True
    assert ui.eval_js("() => window.__harness.intervalCount()") == 1

    ui = card(config={"show_timers": True, "turn_on_timer": "timer.missing", "turn_off_timer": "timer.other"})
    assert ui.hidden("[data-timers]") is True
    assert ui.eval_js("() => window.__harness.intervalCount()") == 0
