# Humidifier Card

Self-contained Home Assistant custom card for the Xiaomi Smart Humidifier 2.
It provides the circular MIN/MAX humidity dial, selected-room or all-room
mode, room readouts, automation hold/click control, fan levels 1-3,
light/sound toggles and inline alert states. No build step or external
dependency is required.

<!-- ha-marketplace:exclude-start -->
## Installation

### Home Assistant Marketplace

1. Open Settings > Marketplace > Add from link.
2. Enter `https://github.com/Overboard4952/humidifier-card` and choose the
   Dashboard type.
3. Install the repository, reload the browser, then add the card:

```yaml
type: custom:humidifier-card
```

### Manual

1. Copy `dist/humidifier-card.js` to `/config/www/community/humidifier-card/humidifier-card.js`.
2. Add the module resource in Home Assistant (Settings > Dashboards > Resources
   or YAML):
   `/local/community/humidifier-card/humidifier-card.js?v=1`
3. Add the card:

```yaml
type: custom:humidifier-card
```

<!-- ha-marketplace:exclude-end -->

## Automation blueprints

The repository also ships two Home Assistant automation blueprints. Import
them from Settings > Automations & scenes > Blueprints > Import blueprint:

- `https://github.com/Overboard4952/humidifier-card/blob/main/blueprints/automation/humidifier_controller.yaml`
- `https://github.com/Overboard4952/humidifier-card/blob/main/blueprints/automation/humidifier_ventilation_priority.yaml`

Raw URLs (if your Home Assistant version asks for one):
`https://raw.githubusercontent.com/Overboard4952/humidifier-card/main/blueprints/automation/humidifier_controller.yaml`
and
`https://raw.githubusercontent.com/Overboard4952/humidifier-card/main/blueprints/automation/humidifier_ventilation_priority.yaml`.

Blueprints are manual imports; the Marketplace plugin installation only
installs the card JavaScript.

### Humidifier humidity controller

Create these helpers first:

- `input_select.humidifier_room` with one option per room name plus the
  no-room option (`Sypialnia`, `Pokój`, `Nie wybrano` by default).
- `input_boolean` for the automation enable switch.
- `input_number` helpers for MIN and MAX humidity.
- Optional: window binary sensors, `zone.home`, and the ventilation switch.
- When Threshold confirmation is above 0: two distinct timer helpers (for
  example `timer.nawilzacz_wlaczenie` and `timer.nawilzacz_wylaczenie`, each
  60 s duration, restore enabled).

Blueprint inputs:

| Input | Purpose |
|---|---|
| Humidifier | Humidifier entity |
| Automation helper | Input boolean that enables automatic control |
| Room selector helper | Input select; a matching room name selects one room, any other value selects all-room mode |
| Minimum/Maximum humidity helper | Threshold helpers |
| Home zone | Humidifier runs only when this zone has people |
| Room 1-4 name/sensor | Up to four room name/sensor pairs; blank slots are ignored |
| Window sensors | Any sensor not equal to `off` blocks and turns off the humidifier |
| Ventilation switch | Optional switch turned off before the humidifier starts |
| Toggle debounce (seconds) | Minimum time after any on/off change before humidity-driven toggles; safety actions are immediate; default `180` (3 minutes) |
| Threshold confirmation (seconds) | How long the threshold condition must stay true before a humidity-driven toggle; default `0` (off, immediate behavior) |
| Turn-on countdown timer | Timer helper started while waiting to confirm a turn on; required when confirmation is above 0 |
| Turn-off countdown timer | Timer helper started while waiting to confirm a turn off; required when confirmation is above 0 |

Behavior:

- Selected-room mode controls only the selected room. All-room mode (room
  helper does not match a configured room name) starts when any room is below
  MIN and stops when any room is at or above MAX. Only the selected sensor is
  used in selected-room mode; other room sensors (including unavailable ones)
  are ignored for control.
- If one room is below MIN and another is at or above MAX, the high limit
  wins (no start when off; stop when on).
- With Threshold confirmation above 0, a humidity-driven toggle happens only
  after its threshold condition has been continuously true for that long. The
  turn-on timer follows the low condition while the humidifier is off; the
  turn-off timer follows the high condition while it is on. A single noisy
  sample on the other room cannot cancel a running countdown; high-wins is
  re-checked when the turn-on timer finishes. When high-wins currently blocks
  a start (one room low, another high), no turn-on timer is started; an
  already running timer is kept until it expires. A paused timer is treated
  as an interrupted confirmation and restarts with a full duration if the
  condition is still true.
- Switching the room selector discards any pending confirmation and starts a
  fresh full window for the new selection. With only one configured room,
  all-room mode uses that room for every check.
- If confirmation is above 0 and either timer is missing, empty, the same
  entity, unknown or unavailable, pending timers are cancelled, a running
  humidifier is turned off, and the automation stops with
  `Confirmation timer unavailable`.
- The confirmation timer's duration is the larger of the confirmation time and
  the remaining post-toggle debounce, so the countdown shows the earliest
  allowed toggle. Humidity-driven turns on/off are blocked for the debounce
  interval after any humidifier on/off change. The controller re-checks every
  minute and acts on the first tick after the interval expires.
- Safety actions bypass confirmation and debounce and are immediate: automation
  helper off (its on-to-off transition turns the humidifier off), away from home
  (`zone.home <= 0`), any window not closed, invalid thresholds, or
  unavailable configured room sensor. These cancel pending timers and turn the
  humidifier off when it is running. An unavailable humidifier stops the
  automation without a humidifier service call; pending timer helpers are
  still cancelled. Selected-room mode checks only the selected room sensor;
  all-room mode checks every configured room sensor.
- `humidifier_ventilation_priority` turns the ventilation switch off while
  the humidifier is on.

The card's `rooms` names and `room_none_option` should match the helper options;
the blueprint treats any helper value not matching a configured room name as
all-room mode. `all_rooms` and `hint_*_all` are card display translations, not
blueprint inputs. Room names and sensor entity IDs are trimmed before matching.
Use distinct room names; if duplicates exist, the first configured match wins
in both the card and blueprint.

## Configuration

The card can be configured through the Home Assistant visual card editor
(Edit dashboard > Edit card). The editor covers card text, entities, rooms,
visible sections, hold behavior, thresholds, fan levels, labels overrides and
custom translations. YAML remains available for the same options.

### Entities

Every entity key is optional and defaults to the entities below. Pass
`show_*: false` to hide a section that is not needed.

| Key | Default | Purpose |
|---|---|---|
| `humidifier_entity` | `humidifier.deerma_jsq2w_2b69_humidifier` | Humidifier state and availability |
| `automation_entity` | `input_boolean.humidifier_wlaczony_helper` | Automation on/off helper |
| `room_entity` | `input_select.humidifier_room` | Active-room selector helper |
| `fan_entity` | `select.deerma_jsq2w_2b69_fan_level` | Manual fan level select |
| `light_entity` | `light.deerma_jsq2w_2b69_indicator_light` | Indicator light toggle |
| `sound_entity` | `switch.deerma_jsq2w_2b69_alarm` | Sound toggle |
| `min_humidity_entity` | `input_number.min_humidity` | MIN threshold helper |
| `max_humidity_entity` | `input_number.max_humidity` | MAX threshold helper |
| `water_shortage_entity` | `binary_sensor.deerma_jsq2w_2b69_water_shortage_fault` | Water shortage alert |
| `device_fault_entity` | `sensor.deerma_jsq2w_2b69_device_fault` | Device fault text (`no faults` is normal) |
| `turn_on_timer` | none | Timer helper shown as the pending turn-on countdown |
| `turn_off_timer` | none | Timer helper shown as the pending turn-off countdown |

Short aliases are accepted for the main entities: `humidifier`, `automation`,
`room`, `fan`, `light`, `sound`, `min_humidity`, `max_humidity`,
`water_shortage`, `device_fault`, `timer_on`, `timer_off`.

### Rooms

```yaml
rooms:
  - entity: sensor.deb170_bmehumidity
    name: Sypialnia
    visible: true
  - entity: sensor.7840d0_bmehumidity
    name: Pokój
    visible: false
show_rooms: true
```

`show_rooms: false` hides all room chips and dial markers; the selected room
from `room_entity` still drives the dial and status. Per-room `visible: false`
hides only that room. Room names must match the options of the active-room
helper (`Sypialnia`, `Pokój` by default). Add the no-room option to the helper
too (`Nie wybrano` by default; configurable with `room_none_option`).
Removing a room from `rooms` excludes it from the card; `rooms: []` hides the
room UI.

The main humidity display and status use the selected room when one is active;
in all-room mode the display is the average and status uses any-room extremes.
Holding a room chip calls `input_select.select_option` on `room_entity`;
holding the already active chip again selects `room_none_option` and clears
the active room. In all-room mode no room chip is active, the dial value is
the average of numeric configured rooms (labeled `teraz · wszystkie pokoje`),
and status uses all-room rules: any room at or above MAX is high, else any
room below MIN is low. If the helper is missing or its value matches no
configured room, the card uses all-room mode; it no longer falls back to the
first room.

### Timers

```yaml
show_timers: true
turn_on_timer: timer.nawilzacz_wlaczenie
turn_off_timer: timer.nawilzacz_wylaczenie
```

`show_timers` defaults to `false`; only literal `true` enables the countdown
row. When enabled, the card shows `Włączy się za` / `Wyłączy się za` (or
`Turns on in` / `Turns off in`) with the remaining time for each timer that is
`active` or `paused`. The row is hidden when no configured timer is counting.
Active countdowns are computed from the timer's `finishes_at` attribute and
refreshed once per second while the card is connected; paused timers show the
frozen `remaining` attribute. Idle, unknown, unavailable, missing or expired
timers are not shown. The visual editor exposes `show_timers` under Sections
and both timer entities under Entities.

### Controls and sections

| Key | Default | Description |
|---|---|---|
| `show_automation` | `true` | Show the automation pill |
| `hold_to_toggle` | `true` | Require press-and-hold for automation |
| `room_hold_to_toggle` | `true` | Require press-and-hold for room selection |
| `room_none_option` | `Nie wybrano` | Option sent when holding the active room chip again |
| `hold_ms` | `900` | Hold duration in milliseconds (200-5000), shared by automation, room selection and MIN/MAX drag |
| `show_fan` | `true` | Show fan level control |
| `fan_levels` | device options minus Level4 | Custom fan levels |
| `show_light` | `true` | Show indicator light toggle |
| `show_sound` | `true` | Show sound toggle |
| `show_thresholds` | `true` | Show MIN/MAX row |
| `show_dial` | `true` | Show circular dial |
| `show_status` | `true` | Show device and humidity status pills |
| `show_alerts` | `true` | Show inline alert banners |
| `show_footer` | `true` | Show footer status |
| `show_rooms` | `true` | Show room selector chips |
| `show_timers` | `false` | Show confirmation countdown row when a timer is active or paused |
| `min_value` | `25` | Dial scale minimum |
| `max_value` | `80` | Dial scale maximum |
| `step` | `1` | Dial/helper step |
| `accent_color` | HA primary color | Override accent color (CSS color) |

`fan_levels` accepts strings or objects:

```yaml
fan_levels:
  - value: Level1
    label: "1"
  - value: Level2
    label: "2"
  - value: Level3
    label: "3"
```

`Level4` (automatic mode) is always filtered out, including if the device
reports it or it is accidentally added to `fan_levels`.

### Language and translations

The card uses the Home Assistant instance language automatically. Built-in
translations are Polish (`pl`) and English (`en`); other languages fall back
to English until custom translations are supplied.

```yaml
language: null        # null or "auto" = use hass.config.language (fallback hass.language); "pl", "en" or custom code
translations:
  de:
    title: Luftfeuchtigkeit
    automation: Automatik
    status_ready: Bereit
    dial_sub: "jetzt · {name}"
labels:
  title: Eigener Titel   # legacy per-key overrides always win
```

Every key shown in the labels list below can be overridden in `translations`
for a language or in `labels` for the current config.

### Text and labels

```yaml
title: null           # null = translated title from HA language
subtitle: null        # null = auto from visible rooms; false or "" hides it
labels:
  automation: Automatyka
  automation_on: Włączona
  automation_off: Wyłączona
  fan: Poziom nawiewu
  light: Podświetlenie
  sound: Dźwięk
  min: MIN
  max: MAX
  dial_sub: "teraz · {name}"   # en default: "now · {name}"
  status_ready: W gotowości
  status_low: Nawilżanie
  status_high: Zbyt wilgotno
  status_off: Automatyka wyłączona
  status_no_data: Brak danych
  device_on: Nawilżacz włączony
  device_off: Nawilżacz wyłączony
  device_unavailable: Nawilżacz offline
  water_ok: Woda i zbiornik OK
  needs_attention: Wymaga uwagi
  no_alerts: Brak alertów
  subtitle_prefix: Nawilżacz
  alert_water_title: Brak wody w zbiorniku
  alert_water_body: Nawilżacz wstrzymany. Uzupełnij wodę, aby wznowić nawilżanie.
  alert_water_status: Brak wody
  alert_fault_title: Usterka urządzenia
  alert_fault_body: Urządzenie zgłosiło błąd. Sprawdź je w aplikacji Xiaomi.
  alert_fault_status: Usterka
  alert_sensor_title: Czujnik wilgotności niedostępny
  alert_sensor_body: "Brak odczytu: {name}. Automatyka czeka na dane."
  alert_sensor_status: Czujnik offline
  alert_unavailable_title: Urządzenie niedostępne
  alert_unavailable_body: Nawilżacz nie odpowiada. Sprawdź połączenie z urządzeniem.
  alert_unavailable_status: Offline
  problem_one: 1 problem
  problem_many: "{count} problemy"
  problem_many_5: "{count} problemów"
  hint_auto_off: Włącz automatykę, aby karta znów sterowała nawilżaniem.
  hint_no_data: Brak odczytu wybranego pokoju.
  hint_high: Wybrany pokój osiągnął MAX - nawilżacz się wyłączy.
  hint_low: Wybrany pokój poniżej MIN - nawilżacz się włączy.
  hint_ready: Wilgotność wybranego pokoju pomiędzy MIN i MAX - bez zmiany.
  hint_high_all: Któryś pokój osiągnął MAX - nawilżacz się wyłączy.
  hint_low_all: Któryś pokój poniżej MIN - nawilżacz się włączy.
  hint_ready_all: Wilgotność pokoi pomiędzy MIN i MAX - bez zmiany.
  hint_no_data_all: Brak odczytu w pokojach.
  all_rooms: wszystkie pokoje
  timer_on: Włączy się za
  timer_off: Wyłączy się za
  room_join: " i "
  dial_aria: Zakres wilgotności
  handle_min_aria: Minimalna wilgotność
  handle_max_aria: Maksymalna wilgotność
  room_aria: "{name} {value}"
```

## Behavior

- Simple click toggles automation only when `hold_to_toggle: false`.
- Holding the automation pill for `hold_ms` toggles it; keyboard Space/Enter
  follows the same hold mode.
- Room chips change the active room only after holding for `hold_ms`;
  keyboard Space/Enter follows the same hold mode. Holding the active room
  chip again selects `room_none_option` and enters all-room mode. Set
  `room_hold_to_toggle: false` to allow a simple click. Only the active room
  chip has selected styling; inactive chips do not gain a hover highlight, so
  all-room mode never looks like a room is selected.
- Fan buttons call `select.select_option` and never render Level4.
- Room chips call `input_select.select_option`; the active room name replaces
  `{name}` in `dial_sub`. In all-room mode `{name}` becomes `all_rooms`
  (`wszystkie pokoje` in Polish). The main value and status use the selected
  room in selected-room mode. In all-room mode the main value is the average of
  numeric configured rooms, while status uses any-room extremes. The automatic
  subtitle joins room names with `room_join` (` i ` in Polish, ` and ` in
  English).
- All visible card text is taken from the active language dictionary; the
  language follows `hass.config.language` with `hass.language` fallback unless
  `language` is configured.
- Light and sound call `homeassistant.toggle`.
- The device pill in the status row shows the actual `humidifier_entity` state:
  `on` is a prominent water-filled `Nawilżacz włączony` pill, `off` is a muted
  dashed `Nawilżacz wyłączony` pill, and unavailable/unknown shows
  `Nawilżacz offline`. It is read-only and independent of the humidity-demand
  status pill; both hide when `show_status: false`.
- Changing MIN/MAX by pointer requires holding a dial handle for `hold_ms`
  first. Before the hold completes, pointer movement over 8 px cancels the
  hold and no threshold changes. After activation, dragging updates MIN/MAX
  labels live and release calls `input_number.set_value`; keyboard arrows
  adjust immediately. The dial allows vertical page scrolling
  (`touch-action: pan-y`) outside the handle, which has an expanded touch
  target and a hold progress ring. Touch gestures use direct touch listeners on
  the dial so mobile WebViews that ignore SVG `touch-action` or SVG pointer
  capture still keep the drag after the hold; touches outside the handle hit
  area still scroll the page.
- Water shortage on, non-normal device fault, unavailable humidifier and
  unavailable room sensors produce stacked alert banners, a warning/red status
  pill and a footer problem count.
- With `show_timers: true`, the card shows a countdown chip under the room
  chips for each active or paused timer, refreshed every second from
  `finishes_at` (paused shows frozen `remaining`); the row hides when no timer
  is counting.
- The card uses container queries and works from narrow phone widths (320 px)
  through two-column desktop widths (760 px+).

## Tests

The repository ships an offline pytest suite covering card rendering and config
normalization, holds and pending states, thresholds dial pointer/touch/keyboard
interactions, the visual editor, responsive layout, and both automation
blueprints.

Requirements: Python 3.11+ and Chromium. The fixtures use Playwright's bundled
Chromium when installed (`playwright install chromium`); otherwise set
`CHROMIUM_PATH` or provide a system `chromium`/`chromium-browser`.

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements-test.txt
pytest
```

Isolation: the card module is injected inline into headless Chromium with the
browser context offline, every request route aborted, and `fetch`,
`XMLHttpRequest`, `WebSocket`, `EventSource` and `sendBeacon` blocked in page
script. No Home Assistant instance, local server or page-initiated network
traffic is used; the fixture fails if any request is observed or if the page
raises an uncaught error. Blueprint tests parse the repository YAML and render
real Jinja templates with a local interpreter that approximates the Home
Assistant template constructs used by the blueprints (`strip()` +
literal/numeric parsing, `states()`, `is_state()`, `as_timestamp()`, sequential
variables, recorded undefined names). Home Assistant's trigger-transition
arming and queued-mode execution are not modeled, and "offline" refers to
page-initiated traffic only.

Full test runs enforce 100% card statement/function coverage (V8 precise
coverage via CDP, including every executable breakpoint) and require every
blueprint `if`/inline-conditional test to be observed both true and false.
Card coverage is statement-level, so sub-expression branches (`&&`, `||`, `?:`)
are not measured separately. Partial test selections print a notice and skip
the gates, so CI must run the bare full suite; set `CARD_COVERAGE_MIN` only for
local coverage experiments. Tests exercise public DOM and UI behavior; defensive
guards unreachable through the public API were removed rather than kept alive by
private-method probes. Card tests cover widths from 320 px to 900 px,
container-query breakpoints, touch target sizes, section collapse and long-text
overflow.

