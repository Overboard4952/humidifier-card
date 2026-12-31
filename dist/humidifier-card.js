/* Humidifier card for Home Assistant.
 * Single-file custom element, no build step or external dependency.
 * Configuration is documented in README.md next to this file.
 */

const DEFAULTS = {
  humidifier_entity: 'humidifier.deerma_jsq2w_2b69_humidifier',
  automation_entity: 'input_boolean.humidifier_wlaczony_helper',
  room_entity: 'input_select.humidifier_room',
  room_none_option: 'Nie wybrano',
  fan_entity: 'select.deerma_jsq2w_2b69_fan_level',
  light_entity: 'light.deerma_jsq2w_2b69_indicator_light',
  sound_entity: 'switch.deerma_jsq2w_2b69_alarm',
  min_humidity_entity: 'input_number.min_humidity',
  max_humidity_entity: 'input_number.max_humidity',
  water_shortage_entity: 'binary_sensor.deerma_jsq2w_2b69_water_shortage_fault',
  device_fault_entity: 'sensor.deerma_jsq2w_2b69_device_fault',
  rooms: [
    { entity: 'sensor.deb170_bmehumidity', name: 'Sypialnia', visible: true },
    { entity: 'sensor.7840d0_bmehumidity', name: 'Pokój', visible: true },
  ],
  title: null,
  subtitle: null,
  language: null,
  translations: null,
  show_automation: true,
  show_fan: true,
  show_light: true,
  show_sound: true,
  show_thresholds: true,
  show_dial: true,
  show_status: true,
  show_alerts: true,
  show_footer: true,
  show_rooms: true,
  show_timers: false,
  turn_on_timer: null,
  turn_off_timer: null,
  hold_to_toggle: true,
  room_hold_to_toggle: true,
  hold_ms: 900,
  min_value: 25,
  max_value: 80,
  step: 1,
  fan_levels: null,
  accent_color: null,
  labels: {},
};

const TRANSLATIONS = {
  pl: {
    title: 'Wilgotność',
    automation: 'Automatyka',
    automation_on: 'Włączona',
    automation_off: 'Wyłączona',
    fan: 'Poziom nawiewu',
    light: 'Podświetlenie',
    sound: 'Dźwięk',
    min: 'MIN',
    max: 'MAX',
    dial_sub: 'teraz · {name}',
    status_ready: 'W gotowości',
    status_low: 'Nawilżanie',
    status_high: 'Zbyt wilgotno',
    status_off: 'Automatyka wyłączona',
    status_no_data: 'Brak danych',
    device_on: 'Nawilżacz włączony',
    device_off: 'Nawilżacz wyłączony',
    device_unavailable: 'Nawilżacz offline',
    water_ok: 'Woda i zbiornik OK',
    needs_attention: 'Wymaga uwagi',
    no_alerts: 'Brak alertów',
    subtitle_prefix: 'Nawilżacz',
    alert_water_title: 'Brak wody w zbiorniku',
    alert_water_body: 'Nawilżacz wstrzymany. Uzupełnij wodę, aby wznowić nawilżanie.',
    alert_water_status: 'Brak wody',
    alert_fault_title: 'Usterka urządzenia',
    alert_fault_body: 'Urządzenie zgłosiło błąd. Sprawdź je w aplikacji Xiaomi.',
    alert_fault_status: 'Usterka',
    alert_sensor_title: 'Czujnik wilgotności niedostępny',
    alert_sensor_body: 'Brak odczytu: {name}. Automatyka czeka na dane.',
    alert_sensor_status: 'Czujnik offline',
    alert_unavailable_title: 'Urządzenie niedostępne',
    alert_unavailable_body: 'Nawilżacz nie odpowiada. Sprawdź połączenie z urządzeniem.',
    alert_unavailable_status: 'Offline',
    problem_one: '1 problem',
    problem_many: '{count} problemy',
    problem_many_5: '{count} problemów',
    hint_auto_off: 'Włącz automatykę, aby karta znów sterowała nawilżaniem.',
    hint_no_data: 'Brak odczytu wybranego pokoju.',
    hint_no_data_all: 'Brak odczytu w pokojach.',
    hint_high: 'Wybrany pokój osiągnął MAX - nawilżacz się wyłączy.',
    hint_low: 'Wybrany pokój poniżej MIN - nawilżacz się włączy.',
    hint_ready: 'Wilgotność wybranego pokoju pomiędzy MIN i MAX - bez zmiany.',
    hint_high_all: 'Któryś pokój osiągnął MAX - nawilżacz się wyłączy.',
    hint_low_all: 'Któryś pokój poniżej MIN - nawilżacz się włączy.',
    hint_ready_all: 'Wilgotność pokoi pomiędzy MIN i MAX - bez zmiany.',
    all_rooms: 'wszystkie pokoje',
    timer_on: 'Włączy się za',
    timer_off: 'Wyłączy się za',
    room_join: ' i ',
    dial_aria: 'Zakres wilgotności',
    handle_min_aria: 'Minimalna wilgotność',
    handle_max_aria: 'Maksymalna wilgotność',
    room_aria: '{name} {value}',
  },
  en: {
    title: 'Humidity',
    automation: 'Automation',
    automation_on: 'On',
    automation_off: 'Off',
    fan: 'Fan level',
    light: 'Light',
    sound: 'Sound',
    min: 'MIN',
    max: 'MAX',
    dial_sub: 'now · {name}',
    status_ready: 'Ready',
    status_low: 'Humidifying',
    status_high: 'Too humid',
    status_off: 'Automation off',
    status_no_data: 'No data',
    device_on: 'Humidifier on',
    device_off: 'Humidifier off',
    device_unavailable: 'Humidifier offline',
    water_ok: 'Water and tank OK',
    needs_attention: 'Needs attention',
    no_alerts: 'No alerts',
    subtitle_prefix: 'Humidifier',
    alert_water_title: 'Water tank empty',
    alert_water_body: 'Humidifier paused. Refill the tank to resume humidifying.',
    alert_water_status: 'No water',
    alert_fault_title: 'Device fault',
    alert_fault_body: 'The device reported an error. Check it in the Xiaomi app.',
    alert_fault_status: 'Fault',
    alert_sensor_title: 'Humidity sensor unavailable',
    alert_sensor_body: 'No reading: {name}. Automation is waiting for data.',
    alert_sensor_status: 'Sensor offline',
    alert_unavailable_title: 'Device unavailable',
    alert_unavailable_body: 'The humidifier is not responding. Check the device connection.',
    alert_unavailable_status: 'Offline',
    problem_one: '1 problem',
    problem_many: '{count} problems',
    problem_many_5: '{count} problems',
    hint_auto_off: 'Turn automation on to control humidifying again.',
    hint_no_data: 'No reading from the selected room.',
    hint_no_data_all: 'No room readings.',
    hint_high: 'Selected room reached MAX - the humidifier will turn off.',
    hint_low: 'Selected room is below MIN - the humidifier will turn on.',
    hint_ready: 'Selected room humidity is between MIN and MAX - no change.',
    hint_high_all: 'A room reached MAX - the humidifier will turn off.',
    hint_low_all: 'A room is below MIN - the humidifier will turn on.',
    hint_ready_all: 'Room humidity is between MIN and MAX - no change.',
    all_rooms: 'all rooms',
    timer_on: 'Turns on in',
    timer_off: 'Turns off in',
    room_join: ' and ',
    dial_aria: 'Humidity range',
    handle_min_aria: 'Minimum humidity',
    handle_max_aria: 'Maximum humidity',
    room_aria: '{name} {value}',
  },
};

const LIMITS_DEFAULT = { min: 25, max: 80, step: 1, start: 135, sweep: 270 };
const LEVEL4_RE = /^(level\s*4|4)$/i;

function isDefined(value) {
  return value !== undefined && value !== null;
}

function languageBase(configured, hass) {
  const useConfigured = isDefined(configured) && String(configured).trim() !== '' && String(configured).trim().toLowerCase() !== 'auto';
  const raw = useConfigured ? String(configured).trim() : (hass?.config?.language || hass?.language || hass?.locale?.language || 'en');
  const base = String(raw || 'en').trim().toLowerCase().replace('_', '-').split('-')[0];
  return base || 'en';
}

const ENTITY_KEYS = [
  ['humidifier_entity', 'humidifier'],
  ['automation_entity', 'automation'],
  ['room_entity', 'room'],
  ['room_none_option', 'room_none'],
  ['fan_entity', 'fan'],
  ['light_entity', 'light'],
  ['sound_entity', 'sound'],
  ['min_humidity_entity', 'min_humidity'],
  ['max_humidity_entity', 'max_humidity'],
  ['water_shortage_entity', 'water_shortage'],
  ['device_fault_entity', 'device_fault'],
  ['turn_on_timer', 'timer_on'],
  ['turn_off_timer', 'timer_off'],
];

function cfgPick(config, keys, fallback) {
  for (const key of keys) {
    if (isDefined(config[key])) return config[key];
  }
  return fallback;
}

function normalizeRooms(rawRooms) {
  if (!Array.isArray(rawRooms)) return DEFAULTS.rooms.map((room) => ({ ...room }));
  return rawRooms.map((room) => {
    if (typeof room === 'string' || typeof room === 'number') {
      return { entity: String(room), name: null, visible: true };
    }
    if (!room || typeof room !== 'object' || !room.entity) return null;
    return {
      entity: String(room.entity),
      name: isDefined(room.name) ? String(room.name) : null,
      visible: room.visible !== false,
    };
  }).filter(Boolean);
}

function normalizeConfig(config) {
  const source = config && typeof config === 'object' ? config : {};
  const labels = {};
  if (source.labels && typeof source.labels === 'object') {
    for (const [key, value] of Object.entries(source.labels)) {
      if (isDefined(value) && typeof value !== 'object') labels[key] = String(value);
    }
  }
  const roomSource = isDefined(source.rooms) ? source.rooms : DEFAULTS.rooms;
  const merged = {
    ...DEFAULTS,
    ...source,
    rooms: normalizeRooms(roomSource),
    labels,
    language: isDefined(source.language) ? String(source.language) : null,
    translations: source.translations && typeof source.translations === 'object' ? source.translations : null,
  };
  for (const [key, alias] of ENTITY_KEYS) {
    merged[key] = cfgPick(source, [key, alias], DEFAULTS[key]);
  }
  const num = (value, fallback) => {
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : fallback;
  };
  merged.min_value = num(merged.min_value, LIMITS_DEFAULT.min);
  merged.max_value = num(merged.max_value, LIMITS_DEFAULT.max);
  if (merged.max_value <= merged.min_value) {
    merged.min_value = LIMITS_DEFAULT.min;
    merged.max_value = LIMITS_DEFAULT.max;
  }
  merged.step = Math.max(0.1, num(merged.step, LIMITS_DEFAULT.step));
  merged.hold_ms = Math.max(200, Math.min(5000, num(merged.hold_ms, 900)));
  merged.room_none_option = String(merged.room_none_option ?? '').trim() || DEFAULTS.room_none_option;
  for (const key of ['show_automation', 'show_fan', 'show_light', 'show_sound', 'show_thresholds',
    'show_dial', 'show_status', 'show_alerts', 'show_footer', 'show_rooms', 'hold_to_toggle',
    'room_hold_to_toggle']) {
    merged[key] = merged[key] !== false;
  }
  merged.show_timers = merged.show_timers === true;
  return merged;
}

function normalizeFanLevels(rawLevels, fallbackOptions) {
  let source = rawLevels;
  if (!Array.isArray(source) || source.length === 0) {
    source = Array.isArray(fallbackOptions) && fallbackOptions.length
      ? fallbackOptions
      : ['Level1', 'Level2', 'Level3'];
  }
  const out = [];
  const seen = new Set();
  for (const item of source) {
    let value;
    let label;
    if (item && typeof item === 'object') {
      value = isDefined(item.value) ? String(item.value) : null;
      label = isDefined(item.label) ? String(item.label) : value;
    } else {
      value = String(item);
      label = /^level\s*\d+$/i.test(value.trim()) ? value.trim().replace(/^level\s*/i, '') : value;
    }
    if (!value) continue;
    const cleanValue = value.trim();
    const cleanLabel = (label || cleanValue).trim();
    if (LEVEL4_RE.test(cleanValue) || LEVEL4_RE.test(cleanLabel)) continue;
    const key = cleanValue.toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({ value: cleanValue, label: cleanLabel });
  }
  return out;
}

function isUnavailableState(state) {
  return state === undefined || state === null || state === 'unavailable' || state === 'unknown';
}

function isNumericState(state) {
  if (isUnavailableState(state)) return false;
  if (typeof state === 'string' && state.trim() === '') return false;
  return Number.isFinite(Number(state));
}

function formatNumber(value) {
  return value.toFixed(1).replace('.', ',');
}

function parseRemainingSeconds(value) {
  if (typeof value !== 'string') return null;
  const parts = value.split(':').map((part) => Number(part));
  if (parts.length !== 3 || parts.some((part) => !Number.isFinite(part) || part < 0)) return null;
  return parts[0] * 3600 + parts[1] * 60 + parts[2];
}

function formatCountdown(seconds) {
  const total = Math.max(0, Math.round(seconds));
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const secs = total % 60;
  return hours > 0
    ? `${hours}:${String(minutes).padStart(2, '0')}:${String(secs).padStart(2, '0')}`
    : `${minutes}:${String(secs).padStart(2, '0')}`;
}

function pluralProblems(count, labels) {
  if (count === 1) return labels.problem_one;
  const mod10 = count % 10;
  const mod100 = count % 100;
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) {
    return labels.problem_many.replace('{count}', String(count));
  }
  return labels.problem_many_5.replace('{count}', String(count));
}

const ALERT_ICONS = {
  water: '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2.5C9.2 6.1 6.5 9.4 6.5 13.1a5.5 5.5 0 0 0 11 0C17.5 9.4 14.8 6.1 12 2.5Z"/></svg>',
  fault: '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2.5 22.5 20.5H1.5L12 2.5Zm0 5.6a1 1 0 0 0-1 1v4.4a1 1 0 1 0 2 0V9.1a1 1 0 0 0-1-1Zm0 8.3a1.25 1.25 0 1 0 0 2.5 1.25 1.25 0 0 0 0-2.5Z"/></svg>',
  sensor: '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm0 2a8 8 0 0 1 6.3 3.1L5.1 18.3A8 8 0 0 1 12 4Zm0 16a8 8 0 0 1-6.3-3.1L17 5.7A8 8 0 0 1 12 20Z"/></svg>',
};

const CARD_CSS = `
  :host {
    display: block;
    --ink: var(--primary-text-color, #e9eff7);
    --muted: var(--secondary-text-color, #98a3b3);
    --surface: var(--ha-card-background, var(--card-background-color, #171b22));
    --line: var(--divider-color, rgba(255,255,255,.12));
    --water: var(--primary-color, #3bb8ff);
    --water-2: color-mix(in srgb, var(--water) 62%, white);
    --warn: var(--warning-color, #ffb454);
    --good: var(--success-color, #42d6a4);
    --danger: var(--error-color, #ff6b6b);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  *, *::before, *::after { box-sizing: border-box; }
  .card {
    position: relative;
    background: var(--surface);
    border: 1px solid var(--line);
    color: var(--ink);
    box-shadow: 0 18px 50px rgba(0,0,0,.14);
    min-width: 0;
  }
  .card-v2 {
    container-type: inline-size;
    container-name: humcard;
    width: 100%;
    border-radius: var(--ha-card-border-radius, 28px);
    background:
      radial-gradient(120% 95% at 50% 0%, color-mix(in srgb, var(--water) 10%, var(--surface)) 0%, var(--surface) 46%);
  }
  .v2-inner { padding: clamp(16px, 4.4cqw, 22px); }
  .v2-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px 12px;
  }
  .v2-title {
    display: flex;
    align-items: center;
    gap: 9px;
    min-width: 0;
  }
  .v2-title > svg { width: 20px; height: 20px; color: var(--water); flex: none; }
  .v2-title-text { min-width: 0; }
  .v2-title-text .name {
    display: block;
    font-size: 15px;
    line-height: 1.1;
    font-weight: 650;
    letter-spacing: -.01em;
  }
  .v2-title-text .rooms-caption {
    display: block;
    margin-top: 3px;
    color: var(--muted);
    font-size: 11px;
    line-height: 1.1;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 100%;
  }
  .auto-wrap { display: flex; align-items: flex-end; margin-left: auto; flex: none; }
  .auto-btn {
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    overflow: hidden;
    min-height: 44px;
    padding: 8px 11px;
    border: 1px solid var(--line);
    border-radius: 999px;
    background: color-mix(in srgb, var(--ink) 4%, transparent);
    color: var(--ink);
    font: inherit;
    cursor: pointer;
    touch-action: manipulation;
    user-select: none;
    -webkit-user-select: none;
    -webkit-touch-callout: none;
    transition: border-color .16s, background .16s, color .16s, opacity .16s;
  }
  .auto-btn > *:not(.hold-fill) { position: relative; z-index: 1; }
  .auto-btn:disabled { opacity: .45; cursor: default; }
  .hold-fill {
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    z-index: 0;
    width: var(--hold, 0%);
    background: color-mix(in srgb, var(--water) 24%, transparent);
    pointer-events: none;
    transition: width .05s linear;
  }
  .auto-btn:hover { border-color: color-mix(in srgb, var(--water) 45%, var(--line)); }
  .auto-btn:focus-visible { outline: 2px solid var(--water); outline-offset: 2px; }
  .auto-btn .auto-icon { width: 22px; height: 22px; display: grid; place-items: center; color: var(--muted); flex: none; }
  .auto-btn .auto-icon svg { width: 20px; height: 20px; display: block; }
  .auto-btn.is-on { border-color: color-mix(in srgb, var(--water) 44%, var(--line)); background: color-mix(in srgb, var(--water) 16%, transparent); }
  .auto-btn.is-on .auto-icon { color: var(--water); }
  .auto-btn.is-holding { border-color: color-mix(in srgb, var(--water) 80%, white 8%); }
  .auto-btn.is-holding .auto-icon { animation: holdPulse .55s ease-in-out infinite alternate; }
  @keyframes holdPulse {
    from { transform: scale(.94); opacity: .8; }
    to { transform: scale(1.08); opacity: 1; }
  }
  .auto-copy { display: flex; flex-direction: column; align-items: flex-start; gap: 5px; line-height: .9; }
  .auto-copy .auto-k { color: var(--muted); font-size: 10px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; white-space: nowrap; }
  .auto-btn .auto-v { color: var(--muted); font-size: 11px; white-space: nowrap; }
  .auto-btn.is-on .auto-v { color: color-mix(in srgb, var(--water) 82%, white 10%); }
  .switch {
    position: relative;
    width: 30px;
    height: 17px;
    border-radius: 99px;
    background: color-mix(in srgb, var(--ink) 17%, transparent);
    flex: none;
    transition: background .16s;
  }
  .switch span {
    position: absolute;
    top: 2px;
    left: 2px;
    width: 13px;
    height: 13px;
    border-radius: 50%;
    background: var(--muted);
    transition: transform .16s, background .16s, box-shadow .16s;
  }
  .is-on > .switch { background: color-mix(in srgb, var(--water) 48%, transparent); }
  .is-on > .switch span {
    transform: translateX(13px);
    background: #fff;
    box-shadow: 0 0 0 3px color-mix(in srgb, var(--water) 16%, transparent);
  }
  .v2-body { display: block; }
  .v2-dial-panel { min-width: 0; }
  .v2-controls-panel { min-width: 0; }
  .dial-wrap {
    position: relative;
    aspect-ratio: 1;
    width: min(100%, 340px);
    margin: 8px auto calc(-1 * clamp(28px, 9cqw, 50px));
  }
  .dial-svg {
    display: block;
    width: 100%;
    height: 100%;
    overflow: visible;
    touch-action: pan-y;
    user-select: none;
  }
  .dial-track { fill: none; stroke: color-mix(in srgb, var(--ink) 16%, transparent); stroke-linecap: round; }
  .dial-range {
    fill: none;
    stroke: var(--water);
    stroke-linecap: round;
    filter: drop-shadow(0 0 7px color-mix(in srgb, var(--water) 48%, transparent));
  }
  .dial-dot {
    fill: var(--surface);
    stroke: var(--water-2);
    stroke-width: 1.8;
    pointer-events: none;
  }
  .dial-dot.is-active { fill: var(--water); stroke: var(--ink); stroke-width: 2.2; }
  .dial-center {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    pointer-events: none;
  }
  .dial-big {
    display: flex;
    align-items: baseline;
    gap: 2px;
    line-height: .95;
    font-weight: 300;
    letter-spacing: -.065em;
    font-size: clamp(38px, 11.5cqw, 58px);
  }
  .dial-big .unit { font-size: .36em; font-weight: 550; letter-spacing: 0; color: var(--muted); margin-left: 2px; }
  .dial-sub { margin-top: 8px; font-size: 12px; color: var(--muted); letter-spacing: .01em; }
  .dial-handle { cursor: grab; outline: none; touch-action: none; }
  .dial-handle:active { cursor: grabbing; }
  .handle-hit { fill: transparent; pointer-events: all; }
  .handle-progress {
    fill: none;
    stroke: var(--water);
    stroke-width: 3;
    stroke-linecap: round;
    stroke-dasharray: 100;
    stroke-dashoffset: calc(100 - (var(--hold-p, 0) * 100));
    opacity: 0;
    pointer-events: none;
  }
  .dial-handle.is-holding .handle-progress { opacity: 1; }
  .handle-halo { fill: color-mix(in srgb, var(--water) 20%, transparent); opacity: 0; transition: opacity .15s; }
  .dial-handle:hover .handle-halo,
  .dial-handle.is-active .handle-halo,
  .dial-handle.is-holding .handle-halo,
  .dial-handle:focus-visible .handle-halo { opacity: 1; }
  .handle-core { fill: #fff; stroke: var(--water); stroke-width: 4; filter: drop-shadow(0 2px 7px rgba(0,0,0,.32)); }
  .dial-handle:focus-visible .handle-core { stroke: var(--ink); }
  .card-v2.is-auto-off .dial-wrap { opacity: .56; }
  .card-v2.is-auto-off .dial-range { filter: none; }
  .status-row { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 6px; margin: 0 0 10px; }
  .device-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 7px 11px;
    border-radius: 999px;
    border: 1px solid var(--line);
    background: color-mix(in srgb, var(--ink) 4%, transparent);
    color: var(--muted);
    font-size: 12px;
    font-weight: 650;
    white-space: nowrap;
  }
  .device-pill svg { width: 13px; height: 13px; flex: none; }
  .device-pill.is-on {
    border-color: color-mix(in srgb, var(--water) 68%, var(--line));
    background: color-mix(in srgb, var(--water) 24%, transparent);
    color: var(--ink);
    box-shadow: 0 0 0 3px color-mix(in srgb, var(--water) 10%, transparent);
  }
  .device-pill.is-on svg { color: var(--water); }
  .device-pill.is-off { border-style: dashed; }
  .device-pill.is-unavailable { color: var(--warn); border-color: color-mix(in srgb, var(--warn) 42%, var(--line)); }
  .status {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 7px 11px;
    border-radius: 999px;
    border: 1px solid var(--line);
    background: color-mix(in srgb, var(--ink) 4%, transparent);
    color: var(--muted);
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
  }
  .status-dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; flex: none; }
  .status.is-ready { color: var(--muted); }
  .status.is-low { color: var(--water); border-color: color-mix(in srgb, var(--water) 38%, transparent); background: color-mix(in srgb, var(--water) 12%, transparent); }
  .status.is-low .status-dot { box-shadow: 0 0 0 4px color-mix(in srgb, var(--water) 16%, transparent); }
  .status.is-high,
  .status.is-warn { color: var(--warn); border-color: color-mix(in srgb, var(--warn) 38%, transparent); background: color-mix(in srgb, var(--warn) 12%, transparent); }
  .status.is-danger { color: var(--danger); border-color: color-mix(in srgb, var(--danger) 40%, transparent); background: color-mix(in srgb, var(--danger) 12%, transparent); }
  .status.is-off { color: var(--muted); border-style: dashed; }
  .status.is-nodata { color: var(--muted); border-style: dashed; }
  .v2-rooms { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; color: var(--muted); font-size: 12px; }
  .v2-timers { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; margin: 8px 0 0; color: var(--muted); font-size: 12px; }
  .timer-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 10px;
    border: 1px solid color-mix(in srgb, var(--water) 38%, var(--line));
    border-radius: 999px;
    background: color-mix(in srgb, var(--water) 10%, transparent);
    color: var(--muted);
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
  }
  .timer-chip b { color: var(--ink); font-weight: 650; font-variant-numeric: tabular-nums; }
  .room-chip {
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    overflow: hidden;
    min-height: 44px;
    padding: 6px 12px;
    border: 1px solid var(--line);
    border-radius: 999px;
    background: color-mix(in srgb, var(--ink) 3%, transparent);
    color: var(--muted);
    font: inherit;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    touch-action: manipulation;
    user-select: none;
    -webkit-user-select: none;
    -webkit-touch-callout: none;
    transition: border-color .15s, background .15s, color .15s;
  }
  .room-chip > *:not(.hold-fill) { position: relative; z-index: 1; }
  .room-chip.is-holding { border-color: color-mix(in srgb, var(--water) 80%, white 8%); }
  .room-chip b { color: var(--ink); font-weight: 600; }
  .room-chip.is-active {
    border-color: color-mix(in srgb, var(--water) 55%, var(--line));
    background: color-mix(in srgb, var(--water) 16%, transparent);
    color: var(--ink);
  }
  .room-chip.is-active b { color: var(--ink); }
  .room-chip:focus-visible { outline: 2px solid var(--water); outline-offset: 2px; }
  .room-chip:disabled { cursor: default; opacity: .65; }
  .v2-alert {
    display: flex;
    align-items: flex-start;
    gap: 9px;
    margin-top: 10px;
    padding: 9px 10px;
    border: 1px solid color-mix(in srgb, var(--warn) 42%, var(--line));
    border-radius: 14px;
    background: color-mix(in srgb, var(--warn) 10%, transparent);
    color: var(--ink);
    font-size: 11.5px;
    line-height: 1.35;
  }
  .v2-alert.is-danger { border-color: color-mix(in srgb, var(--danger) 44%, var(--line)); background: color-mix(in srgb, var(--danger) 10%, transparent); }
  .v2-alert .alert-icon { width: 17px; height: 17px; flex: none; margin-top: 1px; color: var(--warn); }
  .v2-alert.is-danger .alert-icon { color: var(--danger); }
  .v2-alert .alert-icon svg { width: 100%; height: 100%; display: block; }
  .v2-alert .alert-copy { display: flex; flex-direction: column; gap: 1px; min-width: 0; }
  .v2-alert .alert-copy b { font-size: 12px; font-weight: 650; }
  .v2-alert .alert-copy span { color: color-mix(in srgb, var(--ink) 72%, var(--surface)); font-size: 11px; }
  .v2-thresholds {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-top: 14px;
    padding: 13px 2px 0;
    border-top: 1px solid var(--line);
  }
  .v2-val { display: flex; align-items: center; gap: 7px; color: var(--muted); font-size: 11px; font-weight: 700; letter-spacing: .1em; }
  .v2-val .marker { width: 8px; height: 8px; border-radius: 50%; background: var(--water); flex: none; }
  .v2-val.max .marker { background: var(--surface); border: 2px solid var(--water); }
  .v2-val b { color: var(--ink); font-size: 17px; font-weight: 650; letter-spacing: -.03em; }
  .v2-controls { display: flex; flex-direction: column; gap: 11px; margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--line); }
  .control-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
  .control-label { color: var(--muted); font-size: 12px; font-weight: 650; letter-spacing: .01em; }
  .segmented {
    display: inline-flex;
    gap: 4px;
    padding: 3px;
    border: 1px solid var(--line);
    border-radius: 12px;
    background: color-mix(in srgb, var(--ink) 3%, transparent);
  }
  .segmented button {
    width: 44px;
    height: 40px;
    padding: 0;
    border: 0;
    border-radius: 9px;
    background: transparent;
    color: color-mix(in srgb, var(--ink) 62%, var(--surface));
    font: inherit;
    font-size: 12px;
    font-weight: 650;
    cursor: pointer;
    transition: background .15s, color .15s, box-shadow .15s;
  }
  .segmented button:hover { color: var(--ink); }
  .segmented button.is-active {
    background: color-mix(in srgb, var(--water) 28%, transparent);
    color: var(--ink);
    box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--water) 48%, transparent);
  }
  .segmented button:focus-visible { outline: 2px solid var(--water); outline-offset: 2px; }
  .toggle-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
  .toggle {
    display: flex;
    align-items: center;
    gap: 7px;
    min-width: 0;
    min-height: 44px;
    padding: 10px 11px;
    border: 1px solid var(--line);
    border-radius: 14px;
    background: color-mix(in srgb, var(--ink) 3%, transparent);
    color: var(--ink);
    font: inherit;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    text-align: left;
    transition: border-color .15s, background .15s;
  }
  .toggle:hover { border-color: color-mix(in srgb, var(--water) 45%, var(--line)); }
  .toggle:focus-visible { outline: 2px solid var(--water); outline-offset: 2px; }
  .toggle > svg { width: 15px; height: 15px; color: color-mix(in srgb, var(--ink) 68%, var(--surface)); flex: none; }
  .toggle.is-on > svg { color: var(--water); }
  .toggle > span.toggle-text { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .toggle > .switch { width: 28px; height: 16px; margin-left: auto; }
  .toggle > .switch span { width: 12px; height: 12px; }
  .is-on > .switch span { transform: translateX(12px); }
  .v2-foot { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding-top: 1px; color: var(--muted); font-size: 11px; }
  .foot-status { display: inline-flex; align-items: center; gap: 6px; }
  .foot-status i { width: 6px; height: 6px; border-radius: 50%; background: currentColor; flex: none; }
  .foot-status.is-ok { color: var(--good); }
  .foot-status.is-problem { color: var(--warn); }
  .foot-status.is-danger { color: var(--danger); }
  .foot-note { color: var(--muted); }
  .foot-note.is-problem { color: var(--warn); }
  .foot-note.is-danger { color: var(--danger); }
  [hidden] { display: none !important; }
  @container humcard (max-width: 400px) {
    .v2-title-text .rooms-caption { display: none; }
  }
  @container humcard (max-width: 390px) {
    .toggle-grid { grid-template-columns: 1fr; }
  }
  @container humcard (min-width: 700px) {
    .v2-body {
      display: grid;
      grid-template-columns: minmax(260px, 300px) minmax(0, 1fr);
      gap: 8px 24px;
      align-items: center;
    }
    .v2-thresholds { margin-top: 0; padding-top: 0; border-top: 0; }
    .v2-controls { margin-top: 15px; }
  }
`;

class HumidifierCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this._hass = null;
    this._config = null;
    this._built = false;
    this._limits = { ...LIMITS_DEFAULT };
    this._min = LIMITS_DEFAULT.min;
    this._max = LIMITS_DEFAULT.max;
    this._auto = true;
    this._fan = null;
    this._light = false;
    this._sound = false;
    this._drag = null;
    this._dragTouchId = null;
    this._dialHold = null;
    this._hold = null;
    this._pending = {};
    this._alertSig = '';
    this._rooms = [];
    this._selectedRoom = null;
    this._activeRoomIndex = null;
    this._timerTick = null;
    this._connected = false;
  }

  connectedCallback() {
    this._connected = true;
    if (this._built && this._config && this._hass) {
      this._renderTimers();
    }
  }

  disconnectedCallback() {
    this._connected = false;
    this._stopTimerTick();
  }

  static getConfigElement() {
    return document.createElement('humidifier-card-editor');
  }

  static getStubConfig() {
    return {
      type: 'custom:humidifier-card',
      ...DEFAULTS,
      rooms: DEFAULTS.rooms.map((room) => ({ ...room })),
    };
  }

  setConfig(config) {
    this._stopTimerTick();
    this._config = normalizeConfig(config);
    if (this._hold) this._cancelHold(this._hold.target);
    this._built = false;
    this._pending = {};
    this._drag = null;
    this._dragTouchId = null;
    this._dialHold = null;
    this._alertSig = '';
    this._selectedRoom = null;
    this._activeRoomIndex = null;
    if (this._hass) this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._config) return;
    if (!this._built) this._render();
    else this._update();
  }

  get hass() {
    return this._hass;
  }

  getCardSize() {
    return 8;
  }

  _state(entity) {
    if (!entity || !this._hass || !this._hass.states) return undefined;
    return this._hass.states[entity]?.state;
  }

  _stateObj(entity) {
    if (!entity || !this._hass || !this._hass.states) return null;
    return this._hass.states[entity] || null;
  }

  _stateNumber(entity) {
    const state = this._state(entity);
    if (!isNumericState(state)) return null;
    return Number(state);
  }

  _isOn(entity) {
    return this._state(entity) === 'on';
  }

  _language() {
    return languageBase(this._config?.language, this._hass);
  }

  _effectiveLabels() {
    const lang = this._language();
    const customRoot = this._config?.translations;
    let custom = null;
    if (customRoot && typeof customRoot === 'object') {
      const raw = customRoot[lang];
      if (raw && typeof raw === 'object') {
        custom = raw.labels && typeof raw.labels === 'object' ? { ...raw, ...raw.labels } : raw;
      }
    }
    return {
      ...TRANSLATIONS.en,
      ...(TRANSLATIONS[lang] || {}),
      ...(custom || {}),
      ...(this._config?.labels || {}),
    };
  }

  _call(domain, service, data, onError) {
    if (!this._hass || typeof this._hass.callService !== 'function') {
      if (onError) onError();
      return;
    }
    try {
      const result = this._hass.callService(domain, service, data);
      if (result && typeof result.catch === 'function') {
        result.catch(() => { if (onError) onError(); });
      }
    } catch (_) {
      if (onError) onError();
      // Service failures are reported by Home Assistant; keep the card interactive.
    }
  }

  _render() {
    const cfg = this._config;
    this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style>${this._template()}`;
    this._root = this.shadowRoot.querySelector('.card-v2');
    if (cfg.accent_color) this._root.style.setProperty('--water', String(cfg.accent_color));
    this._buildDial();
    this._buildRooms();
    this._buildFan();
    this._attachEvents();
    this._built = true;
    this._alertSig = '';
    this._update();
  }

  _template() {
    return `
      <div class="card card-v2">
        <div class="v2-inner">
          <header class="v2-head">
            <div class="v2-title">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2.5C9.2 6.1 6.5 9.4 6.5 13.1a5.5 5.5 0 0 0 11 0C17.5 9.4 14.8 6.1 12 2.5Z"/></svg>
              <div class="v2-title-text">
                <span class="name" data-title></span>
                <span class="rooms-caption" data-caption></span>
              </div>
            </div>
            <div class="auto-wrap" data-auto-wrap>
              <button class="auto-btn" type="button" data-auto aria-pressed="false">
                <span class="hold-fill" aria-hidden="true"></span>
                <span class="auto-icon" aria-hidden="true">
                  <svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2a1 1 0 0 1 1 1v8a1 1 0 1 1-2 0V3a1 1 0 0 1 1-1Zm6.36 3.64a1 1 0 0 1 0 1.42 7 7 0 1 1-9.9 0 1 1 0 1 1 1.42-1.42 5 5 0 1 0 7.06 0 1 1 0 0 1 1.42-1.42Z"/></svg>
                </span>
                <span class="auto-copy">
                  <span class="auto-k" data-auto-label></span>
                  <span class="auto-v" data-auto-text></span>
                </span>
                <span class="switch" aria-hidden="true"><span></span></span>
              </button>
            </div>
          </header>
          <div class="v2-alerts" data-alerts aria-live="polite"></div>
          <div class="v2-body">
            <div class="v2-dial-panel" data-dial-panel>
              <div class="dial-wrap" data-dial-wrap>
                <svg class="dial-svg" aria-label="" viewBox="0 0 300 300"></svg>
                <div class="dial-center">
                  <div class="dial-big"><span data-humidity>--</span><span class="unit">%</span></div>
                  <div class="dial-sub" data-dial-sub></div>
                </div>
              </div>
              <div class="status-row" data-status-row>
                <span class="device-pill" data-device>
                  <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a1 1 0 0 1 1 1v8a1 1 0 1 1-2 0V3a1 1 0 0 1 1-1Zm6.36 3.64a1 1 0 0 1 0 1.42 7 7 0 1 1-9.9 0 1 1 0 1 1 1.42-1.42 5 5 0 1 0 7.06 0 1 1 0 0 1 1.42-1.42Z"/></svg>
                  <span data-device-text></span>
                </span>
                <div class="status" data-status>
                  <span class="status-dot"></span>
                  <span data-status-text></span>
                </div>
              </div>
              <div class="v2-rooms" data-rooms></div>
              <div class="v2-timers" data-timers hidden>
                <span class="timer-chip" role="group" data-timer="on"><span data-timer-label></span><b data-timer-value></b></span>
                <span class="timer-chip" role="group" data-timer="off"><span data-timer-label></span><b data-timer-value></b></span>
              </div>
            </div>
            <div class="v2-controls-panel">
              <div class="v2-thresholds" data-thresholds>
                <div class="v2-val min"><span class="marker"></span><span data-min-label></span><b data-min></b></div>
                <div class="v2-val max"><span class="marker"></span><span data-max-label></span><b data-max></b></div>
              </div>
              <div class="v2-controls">
                <div class="control-row" data-fan-row>
                  <span class="control-label" data-fan-label></span>
                  <div class="segmented" data-fan-group role="group"></div>
                </div>
                <div class="toggle-grid" data-toggle-grid>
                  <button class="toggle" type="button" data-light aria-pressed="false">
                    <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a7 7 0 0 0-4 12.74V17a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1v-2.26A7 7 0 0 0 12 2Zm-2 18h4v1a1 1 0 0 1-1 1h-2a1 1 0 0 1-1-1v-1Z"/></svg>
                    <span class="toggle-text" data-light-label></span>
                    <span class="switch" aria-hidden="true"><span></span></span>
                  </button>
                  <button class="toggle" type="button" data-sound aria-pressed="false">
                    <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4 9v6h4l5 4V5L8 9H4Zm12.5 3a3.5 3.5 0 0 0-2-3.15v6.3A3.5 3.5 0 0 0 16.5 12Zm-2-7.2v2.06a5.5 5.5 0 0 1 0 10.28v2.06a7.5 7.5 0 0 0 0-14.4Z"/></svg>
                    <span class="toggle-text" data-sound-label></span>
                    <span class="switch" aria-hidden="true"><span></span></span>
                  </button>
                </div>
                <div class="v2-foot" data-footer>
                  <span class="foot-status" data-foot-status><i></i><span data-foot-status-text></span></span>
                  <span class="foot-note" data-foot-note></span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>`;
  }

  _cfgLimits() {
    const cfg = this._config;
    const min = cfg.min_value;
    const max = cfg.max_value;
    return { min, max, step: cfg.step, start: LIMITS_DEFAULT.start, sweep: LIMITS_DEFAULT.sweep };
  }

  _valueToAngle(value) {
    const limits = this._limits;
    return limits.start + ((value - limits.min) / (limits.max - limits.min)) * limits.sweep;
  }

  _polar(cx, cy, r, deg) {
    const rad = (deg * Math.PI) / 180;
    return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
  }

  _arcPath(cx, cy, r, start, end) {
    const [x1, y1] = this._polar(cx, cy, r, start);
    const [x2, y2] = this._polar(cx, cy, r, end);
    const large = end - start > 180 ? 1 : 0;
    return `M ${x1.toFixed(2)} ${y1.toFixed(2)} A ${r} ${r} 0 ${large} 1 ${x2.toFixed(2)} ${y2.toFixed(2)}`;
  }

  _buildDial() {
    this._limits = this._cfgLimits();
    const labels = this._effectiveLabels();
    const cfg = { cx: 150, cy: 150, r: 104, stroke: 12, core: 9.5, halo: 19 };
    this._dialCfg = cfg;
    const svg = this.shadowRoot.querySelector('.dial-svg');
    svg.setAttribute('viewBox', `0 0 ${cfg.cx * 2} ${cfg.cy * 2}`);
    svg.setAttribute('aria-label', labels.dial_aria);
    svg.innerHTML = `
      <defs>
        <linearGradient id="dial-grad" x1="0%" y1="100%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="var(--water)"></stop>
          <stop offset="100%" stop-color="var(--water-2)"></stop>
        </linearGradient>
      </defs>
      <path class="dial-track" stroke-width="${cfg.stroke}"></path>
      <path class="dial-range" stroke-width="${cfg.stroke}" stroke="url(#dial-grad)"></path>
      ${this._config.rooms.map((_, i) => `<circle class="dial-dot" data-reading="${i}" r="3.3"></circle>`).join('')}
      ${['min', 'max'].map((h) => `
        <g class="dial-handle" data-handle="${h}" tabindex="0" role="slider"
           aria-label="${h === 'min' ? labels.handle_min_aria : labels.handle_max_aria}">
          <circle class="handle-hit" r="26"></circle>
          <circle class="handle-halo" r="${cfg.halo}"></circle>
          <circle class="handle-progress" r="15" pathLength="100"></circle>
          <circle class="handle-core" r="${cfg.core}"></circle>
        </g>`).join('')}
    `;
    const track = svg.querySelector('.dial-track');
    track.setAttribute('d', this._arcPath(cfg.cx, cfg.cy, cfg.r, this._limits.start, this._limits.start + this._limits.sweep));
    this._svg = svg;
    this._handleEls = {
      min: svg.querySelector('[data-handle="min"]'),
      max: svg.querySelector('[data-handle="max"]'),
    };
  }

  _buildRooms() {
    const holder = this.shadowRoot.querySelector('[data-rooms]');
    holder.textContent = '';
    this._rooms = this._config.rooms.map((room, index) => {
      const el = document.createElement('button');
      el.type = 'button';
      el.className = 'room-chip';
      el.dataset.room = String(index);
      const holdFill = document.createElement('span');
      holdFill.className = 'hold-fill';
      holdFill.setAttribute('aria-hidden', 'true');
      const nameSpan = document.createElement('span');
      nameSpan.className = 'room-name';
      const nameNode = document.createTextNode('');
      nameSpan.append(nameNode);
      const valueSpan = document.createElement('b');
      valueSpan.dataset.roomValue = String(index);
      el.append(holdFill, nameSpan, valueSpan);
      this._bindHoldButton(el, this._config.room_hold_to_toggle, () => this._selectRoom(index));
      holder.append(el);
      return { ...room, index, el, nameNode, valueSpan };
    });
  }

  _selectRoom(index) {
    const room = this._roomState?.[index];
    const cfg = this._config;
    if (!room || !cfg || !cfg.room_entity) return;
    const current = String(this._selectedRoom || '').trim().toLowerCase();
    const name = String(room.name || '').trim();
    const option = name && current === name.toLowerCase() ? cfg.room_none_option : room.name;
    const options = this._stateObj(cfg.room_entity)?.attributes?.options;
    if (Array.isArray(options) && !options.includes(option)) {
      this._update();
      return;
    }
    this._selectedRoom = option;
    this._pending.room = { value: option, until: Date.now() + 2500 };
    this._call('input_select', 'select_option', { entity_id: cfg.room_entity, option }, () => {
      if (this._pending.room && this._pending.room.value === option) {
        delete this._pending.room;
        this._update();
      }
    });
    this._update();
  }

  _buildFan() {
    const group = this.shadowRoot.querySelector('[data-fan-group]');
    const stateObj = this._stateObj(this._config.fan_entity);
    const levels = normalizeFanLevels(this._config.fan_levels, stateObj?.attributes?.options);
    this._fanLevels = levels;
    group.textContent = '';
    for (const level of levels) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.dataset.fan = level.value;
      btn.textContent = level.label;
      btn.setAttribute('aria-pressed', 'false');
      btn.addEventListener('click', () => {
        this._fan = level.value;
        this._pending.fan = { value: level.value, until: Date.now() + 2500 };
        this._call('select', 'select_option', { entity_id: this._config.fan_entity, option: level.value });
        this._update();
      });
      group.append(btn);
    }
  }

  _bindHoldButton(el, holdMode, action) {
    if (!holdMode) {
      el.addEventListener('click', action);
      return;
    }
    el.addEventListener('pointerdown', (ev) => {
      if (ev.pointerType === 'mouse' && ev.button !== 0) return;
      ev.preventDefault();
      el.focus({ preventScroll: true });
      if (el.setPointerCapture) {
        try { el.setPointerCapture(ev.pointerId); } catch (_) {}
      }
      this._startHold(el, action);
    });
    const endPointer = (ev) => {
      this._cancelHold(el);
      if (ev && el.hasPointerCapture && el.hasPointerCapture(ev.pointerId)) {
        try { el.releasePointerCapture(ev.pointerId); } catch (_) {}
      }
    };
    el.addEventListener('pointerup', endPointer);
    el.addEventListener('pointercancel', endPointer);
    el.addEventListener('lostpointercapture', () => this._cancelHold(el));
    el.addEventListener('contextmenu', (ev) => ev.preventDefault());
    el.addEventListener('click', (ev) => ev.preventDefault());
    el.addEventListener('keydown', (ev) => {
      if (ev.key !== ' ' && ev.key !== 'Enter') return;
      if (ev.repeat) {
        ev.preventDefault();
        return;
      }
      ev.preventDefault();
      this._startHold(el, action);
    });
    el.addEventListener('keyup', (ev) => {
      if (ev.key !== ' ' && ev.key !== 'Enter') return;
      ev.preventDefault();
      this._cancelHold(el);
    });
    el.addEventListener('blur', () => this._cancelHold(el));
  }

  _attachEvents() {
    const root = this._root;
    const autoBtn = root.querySelector('[data-auto]');
    const dialSvg = this._svg;

    this._bindHoldButton(autoBtn, this._config.hold_to_toggle, () => this._toggleAuto());

    for (const key of ['light', 'sound']) {
      const btn = root.querySelector(`[data-${key}]`);
      btn.addEventListener('click', () => {
        const next = !this[`_${key}`];
        this[`_${key}`] = next;
        this._pending[key] = { value: next, until: Date.now() + 2500 };
        const entity = this._config[`${key}_entity`];
        this._call('homeassistant', 'toggle', { entity_id: entity });
        this._update();
      });
    }

    const toSvgPoint = (ev) => {
      const pt = dialSvg.createSVGPoint();
      pt.x = ev.clientX;
      pt.y = ev.clientY;
      return pt.matrixTransform(dialSvg.getScreenCTM().inverse());
    };
    const angleFromPoint = (p) => {
      let a = (Math.atan2(p.y - this._dialCfg.cy, p.x - this._dialCfg.cx) * 180) / Math.PI;
      if (a < 0) a += 360;
      let rel = (a - this._limits.start + 360) % 360;
      if (rel > this._limits.sweep) {
        rel = a >= 90 && a < this._limits.start ? 0 : this._limits.sweep;
      }
      return rel;
    };
    const applyPoint = (ev) => {
      const rel = angleFromPoint(toSvgPoint(ev));
      let value = this._limits.min + (rel / this._limits.sweep) * (this._limits.max - this._limits.min);
      value = Math.round(value / this._limits.step) * this._limits.step;
      value = Math.min(this._limits.max, Math.max(this._limits.min, value));
      if (this._drag === 'min') this._min = Math.min(value, this._max - this._limits.step);
      else this._max = Math.max(value, this._min + this._limits.step);
      this._renderDial();
      this._renderThresholdLabels();
    };
    const HANDLE_HIT_RADIUS = 26;
    const HOLD_CANCEL_PX = 8;
    const handleAtPoint = (p) => {
      const [xMin, yMin] = this._polar(this._dialCfg.cx, this._dialCfg.cy, this._dialCfg.r, this._valueToAngle(this._min));
      const [xMax, yMax] = this._polar(this._dialCfg.cx, this._dialCfg.cy, this._dialCfg.r, this._valueToAngle(this._max));
      const dMin = Math.hypot(p.x - xMin, p.y - yMin);
      const dMax = Math.hypot(p.x - xMax, p.y - yMax);
      const nearest = dMin <= dMax ? 'min' : 'max';
      return Math.min(dMin, dMax) <= HANDLE_HIT_RADIUS ? nearest : null;
    };
    const endDrag = (ev) => {
      if (!this._drag) return;
      const handle = this._drag;
      this._drag = null;
      this._dragTouchId = null;
      this._handleEls[handle].classList.remove('is-active');
      if (ev && dialSvg.hasPointerCapture && dialSvg.hasPointerCapture(ev.pointerId)) {
        try { dialSvg.releasePointerCapture(ev.pointerId); } catch (_) {}
      }
      this._commitThresholds();
    };
    const endPointer = (ev) => {
      if (ev.pointerType === 'touch') return;
      if (this._dialHold) {
        this._cancelHold(this._dialHold.el);
        this._dialHold = null;
        return;
      }
      endDrag(ev);
    };
    dialSvg.addEventListener('pointerdown', (ev) => {
      if (ev.pointerType === 'touch') return;
      if (ev.button !== undefined && ev.button !== 0) return;
      if (this._drag || this._dialHold || this._hold) return;
      const handle = handleAtPoint(toSvgPoint(ev));
      if (!handle) return;
      ev.preventDefault();
      const el = this._handleEls[handle];
      const pending = { pointerId: ev.pointerId, x: ev.clientX, y: ev.clientY, handle, el };
      this._dialHold = pending;
      this._startHold(el, () => {
        this._dialHold = null;
        this._drag = pending.handle;
        pending.el.classList.add('is-active');
        if (dialSvg.setPointerCapture) {
          try { dialSvg.setPointerCapture(pending.pointerId); } catch (_) {}
        }
      });
    });
    dialSvg.addEventListener('pointermove', (ev) => {
      if (ev.pointerType === 'touch') return;
      if (this._dialHold) {
        const pending = this._dialHold;
        if (ev.pointerId !== pending.pointerId) return;
        if (Math.hypot(ev.clientX - pending.x, ev.clientY - pending.y) > HOLD_CANCEL_PX) {
          this._cancelHold(pending.el);
          this._dialHold = null;
        }
        return;
      }
      if (this._drag) {
        applyPoint(ev);
        ev.preventDefault();
      }
    });
    dialSvg.addEventListener('pointerup', endPointer);
    dialSvg.addEventListener('pointercancel', endPointer);
    dialSvg.addEventListener('lostpointercapture', endPointer);

    const findTouch = (list, id) => {
      for (let i = 0; i < list.length; i += 1) {
        if (list[i].identifier === id) return list[i];
      }
      return null;
    };
    const startTouchHold = (touch, handle) => {
      const el = this._handleEls[handle];
      const pending = { id: touch.identifier, x: touch.clientX, y: touch.clientY, handle, el };
      this._dialHold = pending;
      this._startHold(el, () => {
        this._dialHold = null;
        this._drag = pending.handle;
        this._dragTouchId = pending.id;
        pending.el.classList.add('is-active');
      });
    };
    dialSvg.addEventListener('touchstart', (ev) => {
      if (this._drag || this._dialHold || this._hold) return;
      for (let i = 0; i < ev.changedTouches.length; i += 1) {
        const touch = ev.changedTouches[i];
        const handle = handleAtPoint(toSvgPoint(touch));
        if (!handle) continue;
        ev.preventDefault();
        startTouchHold(touch, handle);
        break;
      }
    }, { passive: false });
    dialSvg.addEventListener('touchmove', (ev) => {
      if (this._dialHold) {
        const pending = this._dialHold;
        const touch = findTouch(ev.changedTouches, pending.id) || findTouch(ev.touches, pending.id);
        if (!touch) return;
        if (Math.hypot(touch.clientX - pending.x, touch.clientY - pending.y) > HOLD_CANCEL_PX) {
          this._cancelHold(pending.el);
          this._dialHold = null;
        }
        ev.preventDefault();
        return;
      }
      if (this._drag) {
        const touch = findTouch(ev.changedTouches, this._dragTouchId) || findTouch(ev.touches, this._dragTouchId);
        if (!touch) return;
        applyPoint(touch);
        ev.preventDefault();
      }
    }, { passive: false });
    const endTouch = (ev) => {
      if (this._dialHold) {
        const pending = this._dialHold;
        if (ev.type === 'touchcancel' || findTouch(ev.changedTouches, pending.id)) {
          this._cancelHold(pending.el);
          this._dialHold = null;
        }
        return;
      }
      if (this._drag) {
        if (ev.type === 'touchcancel' || findTouch(ev.changedTouches, this._dragTouchId)) {
          endDrag(null);
        }
      }
    };
    dialSvg.addEventListener('touchend', endTouch, { passive: false });
    dialSvg.addEventListener('touchcancel', endTouch, { passive: false });

    for (const h of ['min', 'max']) {
      this._handleEls[h].addEventListener('keydown', (ev) => {
        let next = h === 'min' ? this._min : this._max;
        if (ev.key === 'ArrowLeft' || ev.key === 'ArrowDown') next -= this._limits.step;
        else if (ev.key === 'ArrowRight' || ev.key === 'ArrowUp') next += this._limits.step;
        else if (ev.key === 'Home') next = h === 'min' ? this._limits.min : this._min + this._limits.step;
        else if (ev.key === 'End') next = h === 'min' ? this._max - this._limits.step : this._limits.max;
        else return;
        ev.preventDefault();
        if (h === 'min') this._min = Math.min(this._limits.max - this._limits.step, Math.max(this._limits.min, next));
        else this._max = Math.max(this._limits.min + this._limits.step, Math.min(this._limits.max, next));
        this._renderDial();
        this._commitThresholds();
      });
    }
  }

  _toggleAuto() {
    const next = !this._auto;
    this._auto = next;
    this._pending.auto = { value: next, until: Date.now() + 2500 };
    this._call('input_boolean', next ? 'turn_on' : 'turn_off', {
      entity_id: this._config.automation_entity,
    });
    this._update();
  }

  _startHold(target, action) {
    if (this._hold) return;
    target.classList.add('is-holding');
    target.style.setProperty('--hold', '0%');
    target.style.setProperty('--hold-p', '0');
    this._hold = { start: performance.now(), raf: 0, target };
    const tick = (now) => {
      const p = Math.min(1, (now - this._hold.start) / this._config.hold_ms);
      target.style.setProperty('--hold', `${(p * 100).toFixed(1)}%`);
      target.style.setProperty('--hold-p', p.toFixed(3));
      if (p >= 1) {
        this._hold = null;
        target.classList.remove('is-holding');
        target.style.setProperty('--hold', '0%');
        target.style.setProperty('--hold-p', '0');
        action();
        return;
      }
      this._hold.raf = requestAnimationFrame(tick);
    };
    this._hold.raf = requestAnimationFrame(tick);
  }

  _cancelHold(target) {
    if (!this._hold) return;
    if (this._hold.target !== target) return;
    cancelAnimationFrame(this._hold.raf);
    const el = this._hold.target;
    this._hold = null;
    if (el) {
      el.classList.remove('is-holding');
      el.style.setProperty('--hold', '0%');
      el.style.setProperty('--hold-p', '0');
    }
  }

  _commitThresholds() {
    const cfg = this._config;
    const commit = (key, entity) => {
      if (!entity) return;
      const value = this[`_${key}`];
      const actual = this._stateNumber(entity);
      const last = this._pending[`_${key}`];
      if (last && last.value === value && Date.now() < last.until) return;
      if (actual !== null && Math.abs(actual - value) < 1e-9) {
        delete this._pending[`_${key}`];
        return;
      }
      this._pending[`_${key}`] = { value, until: Date.now() + 2500 };
      this._call('input_number', 'set_value', { entity_id: entity, value });
    };
    commit('min', cfg.min_humidity_entity);
    commit('max', cfg.max_humidity_entity);
    this._update();
  }

  _syncPending(key, actual, fallback) {
    const pending = this._pending[key];
    if (pending) {
      if (actual === pending.value || Date.now() > pending.until) {
        delete this._pending[key];
      } else {
        return fallback;
      }
    }
    return actual;
  }

  _syncFromHass() {
    const cfg = this._config;
    const limits = this._limits;

    const autoRaw = this._state(cfg.automation_entity);
    const autoActual = autoRaw === 'on';
    this._auto = this._syncPending('auto', autoActual, this._auto);

    let roomActual = null;
    if (cfg.room_entity) {
      const roomRaw = this._state(cfg.room_entity);
      if (isDefined(roomRaw) && roomRaw !== 'unknown' && roomRaw !== 'unavailable' && roomRaw !== '') {
        roomActual = String(roomRaw).trim();
      }
    }
    this._selectedRoom = this._syncPending('room', roomActual, this._selectedRoom);

    const fanRaw = this._state(cfg.fan_entity);
    if (fanRaw !== undefined) {
      this._fan = this._syncPending('fan', fanRaw, this._fan);
    }

    const lightRaw = this._state(cfg.light_entity);
    if (lightRaw !== undefined) {
      this._light = this._syncPending('light', lightRaw === 'on', this._light);
    }
    const soundRaw = this._state(cfg.sound_entity);
    if (soundRaw !== undefined) {
      this._sound = this._syncPending('sound', soundRaw === 'on', this._sound);
    }

    if (!this._drag) {
      const minVal = this._stateNumber(cfg.min_humidity_entity);
      const maxVal = this._stateNumber(cfg.max_humidity_entity);
      const minActual = minVal === null ? limits.min : Math.min(limits.max - limits.step, Math.max(limits.min, minVal));
      const maxActual = maxVal === null ? limits.max : Math.max(limits.min + limits.step, Math.min(limits.max, maxVal));
      this._min = this._syncPending('_min', minActual, this._min);
      this._max = this._syncPending('_max', maxActual, this._max);
      if (this._max <= this._min) {
        this._max = Math.min(limits.max, this._min + limits.step);
      }
    }
  }

  _roomModel() {
    return this._config.rooms.map((room, index) => {
      const state = this._state(room.entity);
      const stateObj = this._stateObj(room.entity);
      const name = room.name || stateObj?.attributes?.friendly_name || room.entity;
      return {
        ...room,
        index,
        name,
        state,
        value: isNumericState(state) ? Number(state) : null,
        visible: this._config.show_rooms !== false && room.visible !== false,
      };
    });
  }

  _resolveActiveRoom(rooms) {
    const selected = (this._selectedRoom || '').trim().toLowerCase();
    if (selected) {
      const match = rooms.find((room) => room.name.trim().toLowerCase() === selected);
      if (match) return match;
    }
    return null;
  }

  _buildAlerts(rooms, labels) {
    const cfg = this._config;
    const alerts = [];
    const add = (alert) => alerts.push(alert);

    if (cfg.water_shortage_entity && this._isOn(cfg.water_shortage_entity)) {
      add({
        type: 'water',
        title: labels.alert_water_title,
        body: labels.alert_water_body,
        status: labels.alert_water_status,
        danger: false,
      });
    }

    if (cfg.device_fault_entity) {
      const raw = this._state(cfg.device_fault_entity);
      if (isDefined(raw)) {
        const normalized = String(raw).trim().toLowerCase();
        const normal = ['no faults', 'no_faults', 'none', 'ok', 'off', 'unknown', 'unavailable'].includes(normalized);
        if (!normal && normalized !== '') {
          add({
            type: 'fault',
            title: labels.alert_fault_title,
            body: labels.alert_fault_body,
            status: labels.alert_fault_status,
            danger: true,
          });
        }
      }
    }

    if (cfg.humidifier_entity && isUnavailableState(this._state(cfg.humidifier_entity))) {
      add({
        type: 'fault',
        title: labels.alert_unavailable_title,
        body: labels.alert_unavailable_body,
        status: labels.alert_unavailable_status,
        danger: true,
      });
    }

    for (const room of rooms) {
      if (!isNumericState(room.state)) {
        add({
          type: 'sensor',
          title: labels.alert_sensor_title,
          body: labels.alert_sensor_body.replace('{name}', room.name),
          status: labels.alert_sensor_status,
          danger: false,
        });
      }
    }
    return alerts;
  }

  _computeStatus(activeRoom, rooms, alerts, labels) {
    const cfg = this._config;
    if (alerts.length) {
      const status = alerts.length === 1 ? alerts[0].status : pluralProblems(alerts.length, labels);
      return {
        key: alerts.some((alert) => alert.danger) ? 'danger' : 'warn',
        label: status,
        hint: alerts.map((alert) => `${alert.title}: ${alert.body}`).join(' '),
      };
    }
    if (!this._auto && cfg.automation_entity) {
      return {
        key: 'off',
        label: labels.status_off,
        hint: labels.hint_auto_off,
      };
    }
    const values = rooms.map((room) => room.value).filter((value) => value !== null);
    if (!activeRoom) {
      if (!values.length) {
        return { key: 'nodata', label: labels.status_no_data, hint: labels.hint_no_data_all };
      }
      if (values.some((value) => value >= this._max)) {
        return { key: 'high', label: labels.status_high, hint: labels.hint_high_all };
      }
      if (values.some((value) => value < this._min)) {
        return { key: 'low', label: labels.status_low, hint: labels.hint_low_all };
      }
      return { key: 'ready', label: labels.status_ready, hint: labels.hint_ready_all };
    }
    if (activeRoom.value >= this._max) {
      return {
        key: 'high',
        label: labels.status_high,
        hint: labels.hint_high,
      };
    }
    if (activeRoom.value < this._min) {
      return {
        key: 'low',
        label: labels.status_low,
        hint: labels.hint_low,
      };
    }
    return {
      key: 'ready',
      label: labels.status_ready,
      hint: labels.hint_ready,
    };
  }

  _renderThresholdLabels() {
    this._root.querySelector('[data-min]').textContent = `${this._min}%`;
    this._root.querySelector('[data-max]').textContent = `${this._max}%`;
  }

  _renderDial() {
    const cfg = this._dialCfg;
    const labels = this._labels;
    this._svg.setAttribute('aria-label', labels.dial_aria);
    this._handleEls.min?.setAttribute('aria-label', labels.handle_min_aria);
    this._handleEls.max?.setAttribute('aria-label', labels.handle_max_aria);
    const range = this._svg.querySelector('.dial-range');
    range.setAttribute('d', this._arcPath(cfg.cx, cfg.cy, cfg.r, this._valueToAngle(this._min), this._valueToAngle(this._max)));
    for (const h of ['min', 'max']) {
      const el = this._handleEls[h];
      const current = h === 'min' ? this._min : this._max;
      const [x, y] = this._polar(cfg.cx, cfg.cy, cfg.r, this._valueToAngle(current));
      el.setAttribute('transform', `translate(${x.toFixed(2)} ${y.toFixed(2)})`);
      el.setAttribute('aria-valuemin', String(this._limits.min));
      el.setAttribute('aria-valuemax', String(this._limits.max));
      el.setAttribute('aria-valuenow', String(current));
      el.setAttribute('aria-valuetext', `${current}%`);
    }
    this._svg.querySelectorAll('.dial-dot').forEach((dot) => {
      const index = Number(dot.dataset.reading);
      const room = this._roomState?.[index];
      const active = this._activeRoomIndex === null ? true : index === this._activeRoomIndex;
      dot.classList.toggle('is-active', active);
      if (!room || !room.visible || room.value === null) {
        dot.setAttribute('hidden', '');
        return;
      }
      dot.removeAttribute('hidden');
      const [x, y] = this._polar(cfg.cx, cfg.cy, cfg.r, this._valueToAngle(room.value));
      dot.setAttribute('cx', x.toFixed(2));
      dot.setAttribute('cy', y.toFixed(2));
    });
  }

  _update() {
    if (!this._built || !this._config || !this._hass) return;
    const cfg = this._config;
    const labels = this._effectiveLabels();
    this._labels = labels;
    const root = this._root;

    this._syncFromHass();
    const rooms = this._roomModel();
    this._roomState = rooms;
    const activeRoom = this._resolveActiveRoom(rooms);
    this._activeRoomIndex = activeRoom ? activeRoom.index : null;
    const numericValues = rooms.map((room) => room.value).filter((value) => value !== null);
    const averageValue = numericValues.length
      ? numericValues.reduce((sum, value) => sum + value, 0) / numericValues.length
      : null;
    const activeValue = activeRoom ? activeRoom.value : averageValue;
    const alerts = this._buildAlerts(rooms, labels);
    const status = this._computeStatus(activeRoom, rooms, alerts, labels);

    root.querySelector('[data-title]').textContent = isDefined(cfg.title) && String(cfg.title) !== '' ? String(cfg.title) : labels.title;
    const visibleRooms = rooms.filter((room) => room.visible);
    let subtitle = cfg.subtitle;
    if (subtitle === undefined || subtitle === null) {
      subtitle = visibleRooms.length
        ? `${labels.subtitle_prefix} · ${visibleRooms.map((room) => room.name).join(labels.room_join || ' and ')}`
        : labels.subtitle_prefix;
    }
    const caption = root.querySelector('[data-caption]');
    if (subtitle === false || subtitle === '') {
      caption.hidden = true;
    } else {
      caption.hidden = false;
      caption.textContent = String(subtitle);
    }

    const autoWrap = root.querySelector('[data-auto-wrap]');
    autoWrap.hidden = !cfg.show_automation;
    const autoBtn = root.querySelector('[data-auto]');
    autoBtn.disabled = !cfg.automation_entity;
    autoBtn.classList.toggle('is-on', this._auto);
    autoBtn.setAttribute('aria-pressed', String(this._auto));
    root.querySelector('[data-auto-label]').textContent = labels.automation;
    root.querySelector('[data-auto-text]').textContent = this._auto ? labels.automation_on : labels.automation_off;
    root.classList.toggle('is-auto-off', !this._auto);
    root.querySelector('[data-humidity]').textContent = activeValue === null ? '--' : formatNumber(activeValue);
    root.querySelector('[data-dial-sub]').textContent = labels.dial_sub.replace('{name}', activeRoom ? activeRoom.name : labels.all_rooms);
    root.querySelector('[data-dial-wrap]').hidden = !cfg.show_dial;

    const statusRow = root.querySelector('[data-status-row]');
    statusRow.hidden = !cfg.show_status;
    const badge = root.querySelector('[data-status]');
    badge.className = `status is-${status.key}`;
    badge.setAttribute('title', status.hint);
    root.querySelector('[data-status-text]').textContent = status.label;

    const devicePill = root.querySelector('[data-device]');
    const deviceRaw = cfg.humidifier_entity ? this._state(cfg.humidifier_entity) : undefined;
    const deviceKey = deviceRaw === 'on' ? 'on' : deviceRaw === 'off' ? 'off' : 'unavailable';
    devicePill.hidden = !cfg.humidifier_entity;
    devicePill.className = `device-pill is-${deviceKey}`;
    root.querySelector('[data-device-text]').textContent = labels[`device_${deviceKey}`];

    for (const room of this._rooms) {
      const model = rooms[room.index];
      const visible = Boolean(model && model.visible);
      const active = Boolean(model && activeRoom && model.index === activeRoom.index);
      room.el.hidden = !visible;
      if (model) {
        room.nameNode.nodeValue = model.name;
        const roomValue = model.value === null ? '--' : `${formatNumber(model.value)}%`;
        room.valueSpan.textContent = roomValue;
        room.el.classList.toggle('is-active', active);
        room.el.setAttribute('aria-pressed', String(active));
        room.el.setAttribute('aria-label', labels.room_aria.replace('{name}', model.name).replace('{value}', roomValue));
      }
      room.el.disabled = !cfg.room_entity;
    }
    root.querySelector('[data-rooms]').hidden = !visibleRooms.length;

    const alertZone = root.querySelector('[data-alerts]');
    const alertSig = JSON.stringify(alerts.map((alert) => [alert.type, alert.title, alert.body, alert.danger]));
    alertZone.hidden = !cfg.show_alerts || alerts.length === 0;
    if (alertSig !== this._alertSig) {
      this._alertSig = alertSig;
      alertZone.textContent = '';
      for (const alert of alerts) {
        const box = document.createElement('div');
        box.className = `v2-alert${alert.danger ? ' is-danger' : ''}`;
        box.setAttribute('role', 'alert');
        const icon = document.createElement('span');
        icon.className = 'alert-icon';
        icon.setAttribute('aria-hidden', 'true');
        icon.innerHTML = ALERT_ICONS[alert.type];
        const copy = document.createElement('div');
        copy.className = 'alert-copy';
        const title = document.createElement('b');
        title.textContent = alert.title;
        const body = document.createElement('span');
        body.textContent = alert.body;
        copy.append(title, body);
        box.append(icon, copy);
        alertZone.append(box);
      }
    }

    const thresholds = root.querySelector('[data-thresholds]');
    thresholds.hidden = !cfg.show_thresholds;
    root.querySelector('[data-min-label]').textContent = labels.min;
    root.querySelector('[data-max-label]').textContent = labels.max;
    this._renderThresholdLabels();

    const fanRow = root.querySelector('[data-fan-row]');
    const hasFan = Boolean(cfg.show_fan && cfg.fan_entity && this._fanLevels && this._fanLevels.length);
    fanRow.hidden = !hasFan;
    root.querySelector('[data-fan-label]').textContent = labels.fan;
    for (const btn of root.querySelectorAll('[data-fan]')) {
      const active = btn.dataset.fan === this._fan;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', String(active));
    }

    const lightBtn = root.querySelector('[data-light]');
    const soundBtn = root.querySelector('[data-sound]');
    const hasLight = Boolean(cfg.show_light && cfg.light_entity);
    const hasSound = Boolean(cfg.show_sound && cfg.sound_entity);
    lightBtn.hidden = !hasLight;
    soundBtn.hidden = !hasSound;
    root.querySelector('[data-toggle-grid]').hidden = !hasLight && !hasSound;
    lightBtn.classList.toggle('is-on', this._light);
    lightBtn.setAttribute('aria-pressed', String(this._light));
    soundBtn.classList.toggle('is-on', this._sound);
    soundBtn.setAttribute('aria-pressed', String(this._sound));
    root.querySelector('[data-light-label]').textContent = labels.light;
    root.querySelector('[data-sound-label]').textContent = labels.sound;

    const footer = root.querySelector('[data-footer]');
    footer.hidden = !cfg.show_footer;
    const footStatus = root.querySelector('[data-foot-status]');
    const footStatusText = root.querySelector('[data-foot-status-text]');
    const footNote = root.querySelector('[data-foot-note]');
    footStatus.className = 'foot-status';
    footNote.className = 'foot-note';
    if (alerts.length) {
      const danger = alerts.some((alert) => alert.danger);
      footStatus.classList.add(danger ? 'is-danger' : 'is-problem');
      footNote.classList.add(danger ? 'is-danger' : 'is-problem');
      footStatusText.textContent = labels.needs_attention;
      footNote.textContent = pluralProblems(alerts.length, labels);
      footStatus.hidden = false;
      footNote.hidden = false;
    } else {
      if (cfg.water_shortage_entity) {
        footStatus.classList.add('is-ok');
        footStatusText.textContent = labels.water_ok;
        footStatus.hidden = false;
      } else {
        footStatus.hidden = true;
      }
      footNote.textContent = labels.no_alerts;
      footNote.hidden = !cfg.show_alerts;
    }

    this._renderDial();
    this._renderTimers();
  }

  _timerModel() {
    const cfg = this._config;
    if (!cfg || cfg.show_timers !== true) return [];
    const labels = this._labels || this._effectiveLabels();
    const now = Date.now();
    const defs = [
      { key: 'on', entity: cfg.turn_on_timer, label: labels.timer_on },
      { key: 'off', entity: cfg.turn_off_timer, label: labels.timer_off },
    ];
    const out = [];
    for (const def of defs) {
      if (!def.entity) continue;
      const obj = this._stateObj(def.entity);
      if (!obj || (obj.state !== 'active' && obj.state !== 'paused')) continue;
      let seconds = null;
      if (obj.state === 'active') {
        const end = Date.parse(obj.attributes?.finishes_at || '');
        if (!Number.isFinite(end)) continue;
        seconds = Math.ceil((end - now) / 1000);
      } else {
        seconds = parseRemainingSeconds(obj.attributes?.remaining);
      }
      if (seconds === null || seconds <= 0) continue;
      out.push({ ...def, state: obj.state, seconds, text: formatCountdown(seconds) });
    }
    return out;
  }

  _renderTimers() {
    if (!this._built || !this._root) return;
    const wrap = this._root.querySelector('[data-timers]');
    if (!wrap) return;
    const items = this._timerModel();
    const byKey = Object.fromEntries(items.map((item) => [item.key, item]));
    for (const key of ['on', 'off']) {
      const chip = wrap.querySelector(`[data-timer="${key}"]`);
      const item = byKey[key];
      chip.hidden = !item;
      if (!item) continue;
      chip.querySelector('[data-timer-label]').textContent = item.label;
      chip.querySelector('[data-timer-value]').textContent = item.text;
      chip.setAttribute('aria-label', `${item.label} ${item.text}`);
    }
    wrap.hidden = items.length === 0;
    this._syncTimerTick();
  }

  _syncTimerTick() {
    const active = this._connected && this._config?.show_timers === true
      && this._timerModel().some((item) => item.state === 'active');
    if (active && this._timerTick === null) {
      this._timerTick = window.setInterval(() => this._renderTimers(), 1000);
    } else if (!active) {
      this._stopTimerTick();
    }
  }

  _stopTimerTick() {
    if (this._timerTick !== null) {
      window.clearInterval(this._timerTick);
      this._timerTick = null;
    }
  }
}

const EDITOR_TRANSLATIONS = {
  pl: {
    card: 'Karta',
    title: 'Tytuł',
    title_placeholder: 'Domyślnie z języka HA',
    subtitle: 'Podtytuł',
    subtitle_auto: 'Automatyczny',
    subtitle_custom: 'Własny',
    subtitle_hidden: 'Ukryty',
    language: 'Język',
    language_auto: 'Automatyczny (HA)',
    accent_placeholder: 'Kolor z motywu HA',
    language_hint: 'Puste = język Home Assistant. Wpisz kod języka, np. de, aby użyć własnych tłumaczeń.',
    accent_color: 'Kolor akcentu',
    entities: 'Encje',
    entity_humidifier: 'Nawilżacz',
    entity_automation: 'Helper automatyki',
    entity_room: 'Helper pokoju',
    entity_fan: 'Poziom nawiewu',
    entity_light: 'Podświetlenie',
    entity_sound: 'Dźwięk',
    entity_min: 'Helper MIN',
    entity_max: 'Helper MAX',
    entity_water: 'Brak wody',
    entity_fault: 'Usterka',
    entity_timer_on: 'Timer włączenia',
    entity_timer_off: 'Timer wyłączenia',
    rooms: 'Pokoje',
    room_name: 'Nazwa',
    room_entity: 'Encja czujnika',
    room_visible: 'Widoczny',
    add_room: 'Dodaj pokój',
    remove: 'Usuń',
    rooms_hint: 'Nazwy pokoi muszą odpowiadać opcjom input_select.humidifier_room. Przytrzymanie aktywnego pokoju wybiera opcję braku pokoju.',
    room_none_option: 'Opcja braku pokoju',
    sections: 'Sekcje',
    show_automation: 'Automatyka',
    show_fan: 'Poziom nawiewu',
    show_light: 'Podświetlenie',
    show_sound: 'Dźwięk',
    show_thresholds: 'MIN/MAX',
    show_dial: 'Tarcza',
    show_status: 'Status',
    show_alerts: 'Alerty',
    show_footer: 'Stopka',
    show_rooms: 'Pokoje',
    show_timers: 'Timery',
    behavior: 'Zachowanie',
    hold_to_toggle: 'Automatyka wymaga przytrzymania',
    room_hold_to_toggle: 'Zmiana pokoju wymaga przytrzymania',
    hold_ms: 'Czas przytrzymania (ms)',
    min_value: 'Minimum skali',
    max_value: 'Maksimum skali',
    step: 'Krok',
    fan_levels: 'Poziomy nawiewu',
    fan_value: 'Wartość',
    fan_label: 'Etykieta',
    add_fan: 'Dodaj poziom',
    fan_hint: 'Poziom 4 jest zawsze ukryty.',
    advanced: 'Zaawansowane',
    labels_json: 'Nadpisania etykiet (JSON)',
    translations_json: 'Tłumaczenia (JSON)',
    invalid_json: 'Nieprawidłowy JSON',
    labels_hint: 'Obiekt JSON z nadpisaniami etykiet, np. {"title": "Wilgotność"}.',
    translations_hint: 'Obiekt JSON według kodu języka, np. {"de": {"title": "Luftfeuchtigkeit", ...}}.',
  },
  en: {
    card: 'Card',
    title: 'Title',
    title_placeholder: 'Default from HA language',
    subtitle: 'Subtitle',
    subtitle_auto: 'Automatic',
    subtitle_custom: 'Custom',
    subtitle_hidden: 'Hidden',
    language: 'Language',
    language_auto: 'Automatic (HA)',
    accent_placeholder: 'HA theme color',
    language_hint: 'Empty = Home Assistant language. Enter a code such as de to use custom translations.',
    accent_color: 'Accent color',
    entities: 'Entities',
    entity_humidifier: 'Humidifier',
    entity_automation: 'Automation helper',
    entity_room: 'Room helper',
    entity_fan: 'Fan level',
    entity_light: 'Indicator light',
    entity_sound: 'Sound',
    entity_min: 'MIN helper',
    entity_max: 'MAX helper',
    entity_water: 'Water shortage',
    entity_fault: 'Device fault',
    entity_timer_on: 'Turn-on timer',
    entity_timer_off: 'Turn-off timer',
    rooms: 'Rooms',
    room_name: 'Name',
    room_entity: 'Sensor entity',
    room_visible: 'Visible',
    add_room: 'Add room',
    remove: 'Remove',
    rooms_hint: 'Room names must match the options of input_select.humidifier_room. Holding the active room selects the no-room option.',
    room_none_option: 'No-room option',
    sections: 'Sections',
    show_automation: 'Automation',
    show_fan: 'Fan level',
    show_light: 'Indicator light',
    show_sound: 'Sound',
    show_thresholds: 'MIN/MAX',
    show_dial: 'Dial',
    show_status: 'Status',
    show_alerts: 'Alerts',
    show_footer: 'Footer',
    show_rooms: 'Rooms',
    show_timers: 'Timers',
    behavior: 'Behavior',
    hold_to_toggle: 'Automation requires holding',
    room_hold_to_toggle: 'Room change requires holding',
    hold_ms: 'Hold duration (ms)',
    min_value: 'Scale minimum',
    max_value: 'Scale maximum',
    step: 'Step',
    fan_levels: 'Fan levels',
    fan_value: 'Value',
    fan_label: 'Label',
    add_fan: 'Add level',
    fan_hint: 'Level 4 is always hidden.',
    advanced: 'Advanced',
    labels_json: 'Label overrides (JSON)',
    translations_json: 'Translations (JSON)',
    invalid_json: 'Invalid JSON',
    labels_hint: 'JSON object of label overrides, e.g. {"title": "Humidity"}.',
    translations_hint: 'JSON object keyed by language code, e.g. {"de": {"title": "Luftfeuchtigkeit", ...}}.',
  },
};

const EDITOR_ENTITY_FIELDS = [
  ['humidifier_entity', 'entity_humidifier'],
  ['automation_entity', 'entity_automation'],
  ['room_entity', 'entity_room'],
  ['fan_entity', 'entity_fan'],
  ['light_entity', 'entity_light'],
  ['sound_entity', 'entity_sound'],
  ['min_humidity_entity', 'entity_min'],
  ['max_humidity_entity', 'entity_max'],
  ['water_shortage_entity', 'entity_water'],
  ['device_fault_entity', 'entity_fault'],
  ['turn_on_timer', 'entity_timer_on'],
  ['turn_off_timer', 'entity_timer_off'],
];

const EDITOR_SECTION_FLAGS = [
  'show_automation', 'show_fan', 'show_light', 'show_sound', 'show_thresholds',
  'show_dial', 'show_status', 'show_alerts', 'show_footer', 'show_rooms', 'show_timers',
];

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (ch) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[ch]));
}

class HumidifierCardEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this._config = null;
    this._hass = null;
    this._built = false;
    this._lastLang = null;
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._built) {
      this._render();
    } else if (this._language() !== this._lastLang) {
      this._render();
    }
  }

  get hass() {
    return this._hass;
  }

  setConfig(config) {
    const next = config && typeof config === 'object' ? JSON.parse(JSON.stringify(config)) : {};
    if (this._config && JSON.stringify(this._config) === JSON.stringify(next)) return;
    this._config = next;
    this._render();
  }

  _language() {
    const base = languageBase(this._config?.language, this._hass);
    return TRANSLATIONS[base] ? base : 'en';
  }

  _t() {
    const lang = this._language();
    return { ...EDITOR_TRANSLATIONS.en, ...EDITOR_TRANSLATIONS[lang] };
  }

  _rooms() {
    const raw = this._config?.rooms;
    if (Array.isArray(raw)) return raw;
    return DEFAULTS.rooms.map((room) => ({ ...room }));
  }

  _fanLevels() {
    const raw = this._config?.fan_levels;
    if (!Array.isArray(raw)) return [];
    return raw.map((item) => {
      if (item && typeof item === 'object') return { value: String(item.value ?? ''), label: String(item.label ?? '') };
      return { value: String(item), label: '' };
    });
  }

  _entityOptions() {
    const states = this._hass?.states || {};
    return Object.keys(states).sort().map((id) => `<option value="${escapeHtml(id)}"></option>`).join('');
  }

  _field(labelKey, key, value, type, placeholder, t) {
    return `<label class="field"><span data-field="${escapeHtml(key)}">${escapeHtml(t[labelKey])}</span><input data-key="${escapeHtml(key)}" type="${type}" value="${escapeHtml(value)}" placeholder="${escapeHtml(placeholder || '')}" autocomplete="off"></label>`;
  }

  _render() {
    if (!this._config) return;
    const t = this._t();
    const cfg = this._config;
    const rooms = this._rooms();
    const fanLevels = this._fanLevels();
    const subtitleMode = cfg.subtitle === false || cfg.subtitle === '' ? 'hidden' : (typeof cfg.subtitle === 'string' ? 'custom' : 'auto');
    const subtitleValue = typeof cfg.subtitle === 'string' ? cfg.subtitle : '';
    const currentLanguage = isDefined(cfg.language) && String(cfg.language).toLowerCase() !== 'auto' ? String(cfg.language) : '';
    const languageOptions = [['pl', 'Polski'], ['en', 'English']]
      .map(([code, label]) => `<option value="${escapeHtml(code)}">${escapeHtml(label)}</option>`).join('');
    const entities = EDITOR_ENTITY_FIELDS.map(([key, labelKey]) => {
      const value = isDefined(cfg[key]) ? String(cfg[key]) : '';
      const field = this._field(labelKey, key, value, 'text', DEFAULTS[key] || '', t);
      return field.replace('<input ', '<input list="humidifier-card-entities" ');
    }).join('');
    const roomRows = rooms.map((room, index) => `
      <div class="row" data-room-row data-room-index="${index}">
        <input class="grow" data-room-field="name" aria-label="${escapeHtml(t.room_name)}" value="${escapeHtml(room?.name ?? '')}" placeholder="${escapeHtml(t.room_name)}" autocomplete="off">
        <input class="grow" data-room-field="entity" aria-label="${escapeHtml(t.room_entity)}" list="humidifier-card-entities" value="${escapeHtml(room?.entity ?? '')}" placeholder="${escapeHtml(t.room_entity)}" autocomplete="off">
        <label class="check"><input type="checkbox" data-room-field="visible"${room?.visible !== false ? ' checked' : ''}> ${escapeHtml(t.room_visible)}</label>
        <button type="button" class="small" data-remove-room>${escapeHtml(t.remove)}</button>
      </div>`).join('');
    const fanRows = fanLevels.map((level, index) => `
      <div class="row" data-fan-row data-fan-index="${index}">
        <input class="grow" data-fan-field="value" value="${escapeHtml(level.value)}" placeholder="${escapeHtml(t.fan_value)}" autocomplete="off">
        <input class="grow" data-fan-field="label" value="${escapeHtml(level.label)}" placeholder="${escapeHtml(t.fan_label)}" autocomplete="off">
        <button type="button" class="small" data-remove-fan>${escapeHtml(t.remove)}</button>
      </div>`).join('');
    const checkbox = (key, labelKey, defaultChecked = true) => {
      const checked = key === 'show_timers'
        ? cfg[key] === true
        : (isDefined(cfg[key]) ? cfg[key] !== false : defaultChecked);
      return `<label class="check"><input type="checkbox" data-bool="${key}"${checked ? ' checked' : ''}> ${escapeHtml(t[labelKey])}</label>`;
    };
    const sectionChecks = EDITOR_SECTION_FLAGS.map((key) => checkbox(key, key, key !== 'show_timers')).join('');
    const labelsJson = JSON.stringify(cfg.labels && typeof cfg.labels === 'object' ? cfg.labels : {}, null, 2);
    const translationsJson = JSON.stringify(cfg.translations && typeof cfg.translations === 'object' ? cfg.translations : {}, null, 2);
    const num = (key, fallback) => isDefined(cfg[key]) ? cfg[key] : fallback;

    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; color: var(--primary-text-color, #212121); font: inherit; }
        .editor { display: flex; flex-direction: column; gap: 4px; }
        .section { padding: 12px 0; border-top: 1px solid var(--divider-color, #e0e0e0); }
        .section:first-child { border-top: 0; padding-top: 0; }
        .entities-grid { grid-template-columns: 1fr; }
        h3 { margin: 0 0 10px; font-size: 14px; font-weight: 600; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; }
        .field { display: flex; flex-direction: column; gap: 4px; min-width: 0; font-size: 12px; color: var(--secondary-text-color, #616161); }
        input[type="text"], input[type="number"], select, textarea {
          box-sizing: border-box; width: 100%; min-height: 36px; padding: 8px 9px;
          border: 1px solid var(--divider-color, #bdbdbd); border-radius: 8px;
          background: var(--card-background-color, #fff); color: var(--primary-text-color, #212121); font: inherit;
        }
        textarea { min-height: 110px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; resize: vertical; }
        input:focus-visible, select:focus-visible, textarea:focus-visible, button:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 1px; }
        .row { display: flex; align-items: center; gap: 6px; margin-bottom: 6px; flex-wrap: wrap; }
        .row .grow { flex: 1 1 150px; width: auto; }
        .check { display: inline-flex; align-items: center; gap: 6px; min-height: 32px; font-size: 12px; color: var(--primary-text-color, #212121); }
        .checks { display: flex; flex-wrap: wrap; gap: 4px 16px; }
        button.small { min-height: 34px; padding: 6px 10px; border: 1px solid var(--divider-color, #bdbdbd); border-radius: 8px; background: transparent; color: var(--primary-text-color, #212121); font: inherit; font-size: 12px; cursor: pointer; }
        button.small:hover { border-color: var(--primary-color, #03a9f4); }
        .hint { margin: 4px 0 0; color: var(--secondary-text-color, #757575); font-size: 11px; line-height: 1.35; }
        .error { min-height: 16px; color: var(--error-color, #c62828); font-size: 11px; }
        details > summary { cursor: pointer; font-size: 14px; font-weight: 600; margin-bottom: 10px; }
        .subtitle-text[hidden] { display: none; }
      </style>
      <div class="editor">
        <datalist id="humidifier-card-entities">${this._entityOptions()}</datalist>
        <datalist id="humidifier-card-languages">${languageOptions}</datalist>
        <section class="section" data-section="card">
          <h3>${escapeHtml(t.card)}</h3>
          <div class="grid">
            ${this._field('title', 'title', isDefined(cfg.title) ? cfg.title : '', 'text', t.title_placeholder, t)}
            <label class="field"><span data-field="subtitle_mode">${escapeHtml(t.subtitle)}</span>
              <select data-subtitle-mode>
                <option value="auto"${subtitleMode === 'auto' ? ' selected' : ''}>${escapeHtml(t.subtitle_auto)}</option>
                <option value="custom"${subtitleMode === 'custom' ? ' selected' : ''}>${escapeHtml(t.subtitle_custom)}</option>
                <option value="hidden"${subtitleMode === 'hidden' ? ' selected' : ''}>${escapeHtml(t.subtitle_hidden)}</option>
              </select>
            </label>
            <label class="field subtitle-text" data-subtitle-text${subtitleMode === 'custom' ? '' : ' hidden'}><span data-field="subtitle">${escapeHtml(t.subtitle)}</span>
              <input data-key="subtitle" type="text" value="${escapeHtml(subtitleValue)}" placeholder="" autocomplete="off">
            </label>
            <label class="field"><span data-field="language">${escapeHtml(t.language)}</span>
              <input data-key="language" list="humidifier-card-languages" value="${escapeHtml(currentLanguage)}" placeholder="${escapeHtml(t.language_auto)}" autocomplete="off">
            </label>
            ${this._field('accent_color', 'accent_color', isDefined(cfg.accent_color) ? cfg.accent_color : '', 'text', t.accent_placeholder, t)}
          </div>
          <p class="hint">${escapeHtml(t.language_hint)}</p>
        </section>
        <section class="section" data-section="entities">
          <h3>${escapeHtml(t.entities)}</h3>
          <div class="grid entities-grid">${entities}</div>
        </section>
        <section class="section" data-section="rooms">
          <h3>${escapeHtml(t.rooms)}</h3>
          <div class="grid" style="margin-bottom:10px">
            ${this._field('room_none_option', 'room_none_option', isDefined(cfg.room_none_option) ? cfg.room_none_option : DEFAULTS.room_none_option, 'text', DEFAULTS.room_none_option, t)}
          </div>
          <div data-rooms-list>${roomRows}</div>
          <button type="button" class="small" data-add-room>${escapeHtml(t.add_room)}</button>
          <p class="hint">${escapeHtml(t.rooms_hint)}</p>
        </section>
        <section class="section" data-section="sections">
          <h3>${escapeHtml(t.sections)}</h3>
          <div class="checks">${sectionChecks}</div>
        </section>
        <section class="section" data-section="behavior">
          <h3>${escapeHtml(t.behavior)}</h3>
          <div class="checks">${checkbox('hold_to_toggle', 'hold_to_toggle')}${checkbox('room_hold_to_toggle', 'room_hold_to_toggle')}</div>
          <div class="grid" style="margin-top:10px">
            ${this._field('hold_ms', 'hold_ms', num('hold_ms', DEFAULTS.hold_ms), 'number', '900', t)}
            ${this._field('min_value', 'min_value', num('min_value', DEFAULTS.min_value), 'number', '25', t)}
            ${this._field('max_value', 'max_value', num('max_value', DEFAULTS.max_value), 'number', '80', t)}
            ${this._field('step', 'step', num('step', DEFAULTS.step), 'number', '1', t)}
          </div>
        </section>
        <section class="section" data-section="fan_levels">
          <h3>${escapeHtml(t.fan_levels)}</h3>
          <div data-fan-list>${fanRows}</div>
          <button type="button" class="small" data-add-fan>${escapeHtml(t.add_fan)}</button>
          <p class="hint">${escapeHtml(t.fan_hint)}</p>
        </section>
        <details class="section" data-section="advanced">
          <summary>${escapeHtml(t.advanced)}</summary>
          <label class="field"><span>${escapeHtml(t.labels_json)}</span><textarea data-json="labels">${escapeHtml(labelsJson)}</textarea></label>
          <div class="error" data-error="labels"></div>
          <p class="hint">${escapeHtml(t.labels_hint)}</p>
          <label class="field"><span>${escapeHtml(t.translations_json)}</span><textarea data-json="translations">${escapeHtml(translationsJson)}</textarea></label>
          <div class="error" data-error="translations"></div>
          <p class="hint">${escapeHtml(t.translations_hint)}</p>
        </details>
      </div>`;
    this._lastLang = this._language();
    this._built = true;
    if (!this._eventsBound) {
      this._eventsBound = true;
      this.shadowRoot.addEventListener('change', (ev) => this._onChange(ev));
      this.shadowRoot.addEventListener('click', (ev) => this._onClick(ev));
    }
  }

  _parseJson(target) {
    const key = target.dataset.json;
    const error = this.shadowRoot.querySelector(`[data-error="${key}"]`);
    const raw = target.value.trim();
    try {
      const parsed = raw ? JSON.parse(raw) : {};
      if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) throw new Error('object required');
      error.textContent = '';
      return { key, parsed };
    } catch (_) {
      error.textContent = this._t().invalid_json;
      return null;
    }
  }

  _ensureRooms() {
    if (!Array.isArray(this._config.rooms)) this._config.rooms = this._rooms();
    return this._config.rooms;
  }

  _ensureFanLevels() {
    if (!Array.isArray(this._config.fan_levels)) this._config.fan_levels = [];
    return this._config.fan_levels;
  }

  _onChange(ev) {
    const target = ev.target;
    if (target.dataset.key) {
      const key = target.dataset.key;
      if (key === 'subtitle') {
        if (target.value.trim() === '') delete this._config.subtitle;
        else this._config.subtitle = target.value;
      } else if (['hold_ms', 'min_value', 'max_value', 'step'].includes(key)) {
        const value = Number(target.value);
        if (target.value.trim() === '') delete this._config[key];
        else this._config[key] = value;
      } else if (target.value === '') {
        delete this._config[key];
      } else {
        this._config[key] = target.value;
      }
      this._emit();
      return;
    }
    if (target.dataset.subtitleMode !== undefined) {
      const mode = target.value;
      if (mode === 'hidden') this._config.subtitle = false;
      else if (mode === 'auto') delete this._config.subtitle;
      else if (typeof this._config.subtitle !== 'string') this._config.subtitle = '';
      this.shadowRoot.querySelector('[data-subtitle-text]').hidden = mode !== 'custom';
      this._emit();
      return;
    }
    if (target.dataset.bool) {
      this._config[target.dataset.bool] = Boolean(target.checked);
      this._emit();
      return;
    }
    if (target.dataset.json) {
      const parsed = this._parseJson(target);
      if (!parsed) return;
      if (Object.keys(parsed.parsed).length === 0) delete this._config[parsed.key];
      else this._config[parsed.key] = parsed.parsed;
      this._emit();
      return;
    }
    if (target.dataset.roomField) {
      const index = Number(target.closest('[data-room-row]').dataset.roomIndex);
      const rooms = this._ensureRooms();
      if (target.dataset.roomField === 'visible') rooms[index].visible = Boolean(target.checked);
      else rooms[index][target.dataset.roomField] = target.value;
      this._emit();
      return;
    }
    if (target.dataset.fanField) {
      const index = Number(target.closest('[data-fan-row]').dataset.fanIndex);
      const levels = this._ensureFanLevels();
      levels[index][target.dataset.fanField] = target.value;
      this._emit();
    }
  }

  _onClick(ev) {
    const target = ev.target.closest('button');
    if (!target) return;
    if (target.hasAttribute('data-add-room')) {
      const rooms = this._ensureRooms();
      rooms.push({ entity: '', name: '', visible: true });
      this._render();
      this._emit();
      return;
    }
    if (target.hasAttribute('data-remove-room')) {
      const index = Number(target.closest('[data-room-row]').dataset.roomIndex);
      this._ensureRooms().splice(index, 1);
      this._render();
      this._emit();
      return;
    }
    if (target.hasAttribute('data-add-fan')) {
      const levels = this._ensureFanLevels();
      levels.push({ value: '', label: '' });
      this._render();
      this._emit();
      return;
    }
    if (target.hasAttribute('data-remove-fan')) {
      const index = Number(target.closest('[data-fan-row]').dataset.fanIndex);
      this._ensureFanLevels().splice(index, 1);
      this._render();
      this._emit();
    }
  }

  _emit() {
    const config = JSON.parse(JSON.stringify(this._config));
    this._config = config;
    this.dispatchEvent(new CustomEvent('config-changed', {
      detail: { config },
      bubbles: true,
      composed: true,
    }));
  }
}

if (!customElements.get('humidifier-card-editor')) {
  customElements.define('humidifier-card-editor', HumidifierCardEditor);
}

if (!customElements.get('humidifier-card')) {
  customElements.define('humidifier-card', HumidifierCard);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === 'humidifier-card')) {
  window.customCards.push({
    type: 'humidifier-card',
    name: 'Humidifier Card',
    description: 'Responsive humidifier card with active room selector or all-room mode, translations, visual editor, MIN/MAX dial, automation hold/click control, fan levels 1-3 and alert states.',
    preview: true,
  });
}

export { HumidifierCard };
