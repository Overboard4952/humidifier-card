from __future__ import annotations

import pytest


def center_x(rect):
    return rect["x"] + rect["width"] / 2


def boxes_overlap(a, b):
    return not (
        a["right"] <= b["left"] + 0.5
        or b["right"] <= a["left"] + 0.5
        or a["bottom"] <= b["top"] + 0.5
        or b["bottom"] <= a["top"] + 0.5
    )


@pytest.mark.parametrize("width", [320, 360, 390, 394, 402, 420, 700, 704, 900])
def test_card_layout_widths_container_queries_and_controls(card, width):
    ui = card()
    ui.page.set_viewport_size({"width": max(1000, width + 80), "height": 1400})
    ui.set_width(width)

    card_rect = ui.rect(".card-v2")
    assert card_rect is not None
    assert abs(card_rect["width"] - width) <= 0.6
    container = ui.prop(".card-v2", "clientWidth")
    assert abs(container - (width - 2)) <= 1

    assert ui.overflowing(".card-v2") == []
    assert ui.prop(".card-v2", "scrollWidth") <= ui.prop(".card-v2", "clientWidth") + 1
    doc = ui.doc_widths()
    assert doc["docScroll"] <= doc["inner"]
    assert doc["bodyScroll"] <= doc["inner"]

    dial_wrap = ui.rect(".dial-wrap")
    dial_panel = ui.rect(".v2-dial-panel")
    controls = ui.rect(".v2-controls-panel")
    svg = ui.rect(".dial-svg")
    assert dial_wrap["width"] <= 340.5
    assert abs(dial_wrap["width"] - dial_wrap["height"]) <= 0.6
    assert dial_wrap["width"] <= dial_panel["width"] + 0.6
    assert abs(center_x(dial_wrap) - center_x(dial_panel)) <= 0.75
    assert abs(svg["width"] - dial_wrap["width"]) <= 0.6
    assert abs(svg["height"] - dial_wrap["height"]) <= 0.6

    caption_display = ui.style("[data-caption]", "display")
    assert caption_display == ("none" if container <= 400 else "block")
    columns = ui.style("[data-toggle-grid]", "gridTemplateColumns").split()
    assert len(columns) == (1 if container <= 390 else 2)
    columns_width = [float(value.removesuffix("px")) for value in columns]
    assert all(value > 0 for value in columns_width)

    body_display = ui.style(".v2-body", "display")
    assert body_display == ("grid" if container >= 700 else "block")
    if body_display == "grid":
        assert 260 <= dial_panel["width"] <= 300.5
        gap = controls["left"] - dial_panel["right"]
        assert 20 <= gap <= 30
        assert controls["top"] < dial_panel["bottom"]
    else:
        assert abs(controls["left"] - dial_panel["left"]) <= 0.6
        assert controls["top"] >= dial_panel["bottom"] - 1

    title = ui.rect(".v2-title")
    auto_btn = ui.rect("[data-auto]")
    assert not boxes_overlap(title, auto_btn)

    assert ui.rect("[data-auto]")["height"] >= 44
    assert ui.rect('[data-room="0"]')["height"] >= 44
    assert ui.rect('[data-room="0"]')["width"] >= 44
    assert ui.rect("[data-light]")["height"] >= 44
    assert ui.rect("[data-sound]")["height"] >= 44
    fan_btn = ui.rect("[data-fan]")
    assert fan_btn["width"] >= 44 - 0.6
    assert fan_btn["height"] >= 40 - 0.6


@pytest.mark.parametrize(
    "flag,selector,state,visible_selector",
    [
        ("show_automation", "[data-auto-wrap]", None, ".v2-title"),
        ("show_dial", "[data-dial-wrap]", None, "[data-status-row]"),
        ("show_status", "[data-status-row]", None, "[data-dial-wrap]"),
        ("show_thresholds", "[data-thresholds]", None, "[data-fan-row]"),
        ("show_fan", "[data-fan-row]", None, "[data-thresholds]"),
        ("show_light", "[data-light]", None, "[data-sound]"),
        ("show_sound", "[data-sound]", None, "[data-light]"),
        ("show_footer", "[data-footer]", None, "[data-toggle-grid]"),
        ("show_rooms", "[data-rooms]", None, "[data-dial-wrap]"),
        ("show_alerts", "[data-alerts]", {"sensor.deerma_jsq2w_2b69_device_fault": "error"}, "[data-status-row]"),
    ],
)
def test_card_layout_hidden_sections_collapse(card, flag, selector, state, visible_selector):
    ui = card(config={flag: False}, state_overrides=state)
    ui_height = ui.rect(".card-v2")["height"]

    assert ui.hidden(selector) is True
    rect = ui.rect(selector)
    assert rect["width"] == 0 and rect["height"] == 0

    visible = ui.rect(visible_selector)
    assert ui.hidden(visible_selector) is False
    assert visible["height"] > 0 and visible["width"] > 0

    reference = card(config={}, state_overrides=state)
    assert ui_height < reference.rect(".card-v2")["height"] - 5


def test_card_layout_show_rooms_false_hides_chips(card):
    ui = card(config={"show_rooms": False})
    assert ui.hidden("[data-rooms]") is True
    assert ui.prop(".room-chip", "hidden") is True
    assert ui.hidden(".dial-dot") is True


@pytest.mark.parametrize("width", [320, 360, 900])
def test_card_layout_with_visible_timers(card, width):
    ui = card(config={
        "show_timers": True,
        "turn_on_timer": "timer.turn_on",
        "turn_off_timer": "timer.turn_off",
    })
    finishes = ui.eval_js("() => new Date(Date.now() + 45000).toISOString()")
    ui.set_states({"timer.turn_on": {"state": "active", "attributes": {"finishes_at": finishes}}})
    ui.page.set_viewport_size({"width": max(1000, width + 80), "height": 1400})
    ui.set_width(width)
    assert ui.hidden("[data-timers]") is False
    assert ui.overflowing(".card-v2") == []
    assert ui.prop(".card-v2", "scrollWidth") <= ui.prop(".card-v2", "clientWidth") + 1
    chip = ui.rect('[data-timer="on"]')
    assert chip is not None and chip["width"] > 0 and chip["height"] > 0


@pytest.mark.parametrize("width", [320, 360, 600])
def test_editor_layout_widths(editor, width):
    ui = editor(
        config={
            "rooms": [
                {"name": "Sypialnia", "entity": "sensor.deb170_bmehumidity"},
                {"name": "Pokój", "entity": "sensor.7840d0_bmehumidity"},
            ],
            "fan_levels": ["Level1", "Level2"],
        },
        width=width,
    )
    ui.page.set_viewport_size({"width": 1000, "height": 1200})
    ui.set_width(width)

    assert ui.overflowing(".editor") == []
    doc = ui.doc_widths()
    assert doc["docScroll"] <= doc["inner"]
    assert ui.prop(".editor", "scrollWidth") <= ui.prop(".editor", "clientWidth") + 1

    assert ui.rect('[data-key="title"]')["height"] >= 36 - 0.6
    assert ui.rect('[data-add-room]')["height"] >= 34 - 0.6
    assert ui.rect(".check")["height"] >= 32 - 0.6

    name_field = ui.rect('[data-room-row] [data-room-field="name"]')
    entity_field = ui.rect('[data-room-row] [data-room-field="entity"]')
    if width <= 360:
        assert entity_field["top"] > name_field["top"] + 1
    else:
        assert abs(entity_field["top"] - name_field["top"]) <= 1

    sections = [
        '[data-section="card"]',
        '[data-section="entities"]',
        '[data-section="rooms"]',
        '[data-section="sections"]',
        '[data-section="behavior"]',
        '[data-section="fan_levels"]',
        '[data-section="advanced"]',
    ]
    tops = [ui.rect(selector)["top"] for selector in sections]
    assert tops == sorted(tops)
    assert len(set(tops)) == len(tops)


def test_card_layout_long_text_truncates_without_painting_overflow(card):
    ui = card(
        config={
            "title": "Bardzo długi tytuł karty nawilżacza który powinien się zmieścić",
            "subtitle": "Nawilżacz · Sypialnia główna i Pokój gościnny i Łazienka i Kuchnia",
            "rooms": [
                {"entity": "sensor.a", "name": "Bardzo długa nazwa pokoju pierwszego"},
                {"entity": "sensor.b", "name": "Drugi bardzo długi pokój"},
                {"entity": "sensor.c", "name": "Trzeci pokój"},
                {"entity": "sensor.d", "name": "Czwarty pokój"},
            ],
            "labels": {
                "hint_low": "Bardzo długi hint tekst który może zawijać się na wiele linii w karcie i nie powinien niczego rozsadzać"
            },
        },
        state_overrides={
            "sensor.a": "39",
            "sensor.b": "41",
            "sensor.c": "42",
            "sensor.d": "43",
        },
    )
    ui.page.set_viewport_size({"width": 1000, "height": 1400})
    for width in [320, 360, 420, 600]:
        ui.set_width(width)
        assert ui.overflowing(".card-v2") == []
        doc = ui.doc_widths()
        assert doc["docScroll"] <= doc["inner"]
        title = ui.rect(".v2-title")
        auto_btn = ui.rect("[data-auto]")
        assert not boxes_overlap(title, auto_btn)
        if width <= 360:
            chip_tops = [ui.rect(f'[data-room="{index}"]')["top"] for index in range(4)]
            assert len(set(round(top) for top in chip_tops)) >= 2

        # Long text may clip only when the CSS clips it with an ellipsis.
        for selector in ["[data-caption]", "[data-title]", ".status", ".device-pill"]:
            if ui.hidden(selector):
                continue
            scroll_width = ui.prop(selector, "scrollWidth")
            client_width = ui.prop(selector, "clientWidth")
            if scroll_width > client_width + 1:
                assert ui.style(selector, "overflow") == "hidden", selector
                assert ui.style(selector, "textOverflow") == "ellipsis", selector
