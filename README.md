# Humidifier Card

Self-contained Home Assistant custom card for the Xiaomi Smart Humidifier 2.
It provides the circular MIN/MAX humidity dial, active-room selector, room
readouts, automation hold/click control, fan levels 1-3, light/sound toggles
and inline alert states. No build step or external dependency is required.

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

The defaults match the entities used on this installation. Every entity,
section, label and gesture can be overridden.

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

Short aliases are accepted for the main entities: `humidifier`, `automation`,
`room`, `fan`, `light`, `sound`, `min_humidity`, `max_humidity`,
`water_shortage`, `device_fault`.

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
helper (`Sypialnia`, `Pokój` by default) so the card and automation agree on
the selected room. Removing a room from `rooms` excludes it from the card;
`rooms: []` hides the room UI.

The main humidity display and status use the selected room, not an average.
Clicking a room chip calls `input_select.select_option` on `room_entity`. The
other room remains informational and cannot change control. If the helper is
missing or its value matches no configured room, the card falls back to the
first configured room.

### Controls and sections

| Key | Default | Description |
|---|---|---|
| `show_automation` | `true` | Show the automation pill |
| `hold_to_toggle` | `true` | Require press-and-hold for automation |
| `room_hold_to_toggle` | `true` | Require press-and-hold for room selection |
| `hold_ms` | `900` | Hold duration in milliseconds (200-5000), shared by automation and rooms |
| `show_fan` | `true` | Show fan level control |
| `fan_levels` | device options minus Level4 | Custom fan levels |
| `show_light` | `true` | Show indicator light toggle |
| `show_sound` | `true` | Show sound toggle |
| `show_thresholds` | `true` | Show MIN/MAX row |
| `show_dial` | `true` | Show circular dial |
| `show_status` | `true` | Show status pill |
| `show_alerts` | `true` | Show inline alert banners |
| `show_footer` | `true` | Show footer status |
| `show_rooms` | `true` | Show room selector chips |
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
language: null        # null or "auto" = use hass.language; "pl", "en" or a custom code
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
  keyboard Space/Enter follows the same hold mode. Set
  `room_hold_to_toggle: false` to allow a simple click.
- Fan buttons call `select.select_option` and never render Level4.
- Room chips call `input_select.select_option`; the active room name replaces
  `{name}` in `dial_sub`. The main value and status use the selected room only.
- All visible card text is taken from the active language dictionary; the
  language follows `hass.language` unless `language` is configured.
- Light and sound call `homeassistant.toggle`.
- Dial drag and keyboard arrows call `input_number.set_value` for the two
  threshold helpers. MIN/MAX labels update live while dragging; the service
  call happens on release.
- Water shortage on, non-normal device fault, unavailable humidifier and
  unavailable room sensors produce stacked alert banners, a warning/red status
  pill and a footer problem count.
- The card uses container queries and works from narrow phone widths (320 px)
  through two-column desktop widths (760 px+).
