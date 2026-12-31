/* Test harness injected before the card module. It replaces time, network-free
 * hass state, call recording and input dispatch so pytest drives real DOM code. */
(() => {
  'use strict';

  const native = {
    perfNow: performance.now.bind(performance),
    dateNow: Date.now.bind(Date),
    raf: window.requestAnimationFrame.bind(window),
    caf: window.cancelAnimationFrame.bind(window),
    si: window.setInterval.bind(window),
    ci: window.clearInterval.bind(window),
  };
  let fakeClock = true;
  let nowMs = 1000000;
  let rafQueue = new Map();
  let rafNext = 1;
  let intervalQueue = new Map();
  let intervalNext = 1;

  function applyClock() {
    Object.defineProperty(performance, 'now', {
      value: fakeClock ? () => nowMs : native.perfNow,
      configurable: true,
      writable: true,
    });
    Date.now = fakeClock ? () => nowMs : native.dateNow;
    window.requestAnimationFrame = fakeClock
      ? (cb) => { const id = rafNext++; rafQueue.set(id, cb); return id; }
      : native.raf;
    window.cancelAnimationFrame = fakeClock
      ? (id) => { rafQueue.delete(id); }
      : native.caf;
    window.setInterval = fakeClock
      ? (cb, delay, ...args) => {
          const id = intervalNext++;
          const delayMs = Math.max(1, Number(delay) || 0);
          intervalQueue.set(id, { cb, args, delayMs, nextMs: nowMs + delayMs });
          return id;
        }
      : native.si;
    window.clearInterval = fakeClock
      ? (id) => { intervalQueue.delete(id); }
      : native.ci;
  }

  function resetClock(useFake) {
    fakeClock = useFake !== false;
    nowMs = 1000000;
    rafQueue = new Map();
    rafNext = 1;
    intervalQueue = new Map();
    intervalNext = 1;
    applyClock();
  }

  const H = {
    el: null,
    editor: null,
    calls: [],
    events: [],
    states: {},
    language: 'pl',
    hassLanguage: null,
    locale: null,
    callMode: 'resolve',
  };

  H.state = (value, attributes) => ({
    state: String(value),
    attributes: attributes ? { ...attributes } : {},
  });

  H.defaultStates = () => ({
    'humidifier.deerma_jsq2w_2b69_humidifier': H.state('on', { friendly_name: 'Nawilżacz' }),
    'input_boolean.humidifier_wlaczony_helper': H.state('on'),
    'input_select.humidifier_room': H.state('Sypialnia', { options: ['Sypialnia', 'Pokój', 'Nie wybrano'] }),
    'input_number.min_humidity': H.state('40'),
    'input_number.max_humidity': H.state('45'),
    'sensor.deb170_bmehumidity': H.state('39.2', { friendly_name: 'Sypialnia' }),
    'sensor.7840d0_bmehumidity': H.state('41.5', { friendly_name: 'Pokój' }),
    'select.deerma_jsq2w_2b69_fan_level': H.state('Level2', { options: ['Level1', 'Level2', 'Level3', 'Level4'] }),
    'light.deerma_jsq2w_2b69_indicator_light': H.state('off'),
    'switch.deerma_jsq2w_2b69_alarm': H.state('off'),
    'binary_sensor.deerma_jsq2w_2b69_water_shortage_fault': H.state('off'),
    'sensor.deerma_jsq2w_2b69_device_fault': H.state('No faults'),
  });

  H.normState = (value, prev) => {
    if (value && typeof value === 'object' && !Array.isArray(value)) {
      const attributes = value.attributes === undefined
        ? (prev && prev.attributes ? { ...prev.attributes } : {})
        : { ...value.attributes };
      return {
        state: String(value.state === undefined ? '' : value.state),
        attributes,
        ...(value.last_changed !== undefined ? { last_changed: value.last_changed } : {}),
      };
    }
    return {
      state: String(value),
      attributes: prev && prev.attributes ? { ...prev.attributes } : {},
    };
  };

  H.mergeStates = (base, patch) => {
    const out = {};
    for (const [key, value] of Object.entries(base || {})) out[key] = H.normState(value);
    for (const [key, value] of Object.entries(patch || {})) {
      if (value === null) {
        delete out[key];
        continue;
      }
      out[key] = H.normState(value, out[key]);
    }
    return out;
  };

  H.buildHass = () => {
    const hass = {
      config: { language: H.language },
      states: H.states,
    };
    if (H.hassLanguage !== null) hass.language = H.hassLanguage;
    if (H.locale !== null) hass.locale = { language: H.locale };
    if (H.callMode === 'absent') {
      hass.callService = null;
    } else {
      hass.callService = (domain, service, data) => {
        H.calls.push({
          domain,
          service,
          data: data === undefined ? undefined : JSON.parse(JSON.stringify(data)),
        });
        if (H.callMode === 'throw') throw new Error('service failed');
        if (H.callMode === 'reject') return Promise.reject(new Error('service failed'));
        if (H.callMode === 'manual') {
          return new Promise((resolve, reject) => { H.manual = { resolve, reject }; });
        }
        if (H.callMode === 'sync') return undefined;
        return Promise.resolve();
      };
    }
    return hass;
  };

  H.setClock = (useFake) => {
    resetClock(useFake);
    return true;
  };

  H.advance = (ms) => {
    if (!fakeClock) throw new Error('advance requires fake clock');
    const target = nowMs + ms;
    while (nowMs < target) {
      nowMs = Math.min(target, nowMs + 16);
      const due = Array.from(rafQueue.values());
      rafQueue.clear();
      for (const cb of due) cb(nowMs);
      const intervals = Array.from(intervalQueue.entries())
        .filter(([, item]) => item.nextMs <= nowMs)
        .sort((a, b) => a[1].nextMs - b[1].nextMs || a[0] - b[0]);
      for (const [id, item] of intervals) {
        if (!intervalQueue.has(id)) continue;
        item.nextMs += item.delayMs;
        item.cb(nowMs, ...item.args);
      }
    }
    return nowMs;
  };

  H.now = () => nowMs;

  H.newCard = (opts = {}) => {
    const host = document.getElementById('host');
    host.innerHTML = '';
    host.style.width = `${opts.width === undefined ? 360 : opts.width}px`;
    H.el = null;
    H.editor = null;
    H.calls = [];
    H.events = [];
    H.callMode = opts.callMode || 'resolve';
    H.language = opts.language === undefined ? 'pl' : opts.language;
    H.hassLanguage = opts.hassLanguage || null;
    H.locale = opts.locale || null;
    resetClock(opts.fakeClock !== false);
    H.states = opts.states
      ? H.mergeStates({}, opts.states)
      : H.defaultStates();
    if (opts.stateOverrides) H.states = H.mergeStates(H.states, opts.stateOverrides);
    const el = document.createElement('humidifier-card');
    host.appendChild(el);
    H.el = el;
    return true;
  };

  H.setConfig = (config) => {
    H.el.setConfig(config);
    return true;
  };

  H.intervalCount = () => intervalQueue.size;

  H.detachCard = () => {
    if (H.el && H.el.parentNode) H.el.remove();
    return true;
  };

  H.attachCard = () => {
    const host = document.getElementById('host');
    if (H.el && host && H.el.parentNode !== host) host.appendChild(H.el);
    return true;
  };

  H.setHass = (opts = {}) => {
    if (opts.states !== undefined) H.states = H.mergeStates({}, opts.states);
    if (opts.patch !== undefined) H.states = H.mergeStates(H.states, opts.patch);
    if (opts.updatePatch !== undefined) H.states = H.mergeStates(H.states, opts.updatePatch);
    if (opts.language !== undefined) H.language = opts.language;
    if (opts.hassLanguage !== undefined) H.hassLanguage = opts.hassLanguage;
    if (opts.locale !== undefined) H.locale = opts.locale;
    if (opts.callMode !== undefined) H.callMode = opts.callMode;
    H.el.hass = H.buildHass();
    return true;
  };

  H.updateStates = (patch) => {
    H.states = H.mergeStates(H.states, patch);
    H.el.hass = H.buildHass();
    return true;
  };

  H.setCallMode = (mode) => {
    H.callMode = mode;
    if (mode === 'absent') H.el.hass = H.buildHass();
    return true;
  };

  H.resolveCall = () => {
    if (H.manual) {
      const pending = H.manual;
      H.manual = null;
      pending.resolve();
    }
    return true;
  };

  H.rejectCall = () => {
    if (H.manual) {
      const pending = H.manual;
      H.manual = null;
      pending.reject(new Error('manual reject'));
    }
    return true;
  };

  H.removeEntity = (entity) => {
    const next = { ...H.states };
    delete next[entity];
    H.states = next;
    return true;
  };

  H.newEditor = (opts = {}) => {
    const host = document.getElementById('host');
    host.innerHTML = '';
    host.style.width = `${opts.width === undefined ? 480 : opts.width}px`;
    H.el = null;
    H.editor = null;
    H.calls = [];
    H.events = [];
    H.language = opts.language === undefined ? 'pl' : opts.language;
    H.hassLanguage = opts.hassLanguage || null;
    H.locale = opts.locale || null;
    H.states = opts.states ? H.mergeStates({}, opts.states) : H.defaultStates();
    const el = document.createElement('humidifier-card-editor');
    el.addEventListener('config-changed', (ev) => {
      H.events.push({
        config: ev.detail && ev.detail.config !== undefined
          ? JSON.parse(JSON.stringify(ev.detail.config))
          : null,
        detailKeys: ev.detail ? Object.keys(ev.detail) : [],
        bubbles: ev.bubbles,
        composed: ev.composed,
        targetIsEditor: ev.target === el,
      });
    });
    host.appendChild(el);
    H.editor = el;
    return true;
  };

  H.setEditorConfig = (config) => {
    H.editor.setConfig(config);
    return true;
  };

  H.pushEditorHass = (opts = {}) => {
    if (opts.states !== undefined) H.states = H.mergeStates({}, opts.states);
    if (opts.patch !== undefined) H.states = H.mergeStates(H.states, opts.patch);
    if (opts.language !== undefined) H.language = opts.language;
    if (opts.hassLanguage !== undefined) H.hassLanguage = opts.hassLanguage;
    if (opts.locale !== undefined) H.locale = opts.locale;
    H.editor.hass = H.buildHass();
    return true;
  };

  H.shadow = () => (H.editor ? H.editor.shadowRoot : (H.el ? H.el.shadowRoot : null));
  H.q = (sel) => H.shadow().querySelector(sel);
  H.qa = (sel) => Array.from(H.shadow().querySelectorAll(sel));
  H.qCount = (sel) => (H.shadow() ? H.shadow().querySelectorAll(sel).length : 0);
  H.qText = (sel) => { const e = H.q(sel); return e ? e.textContent : null; };
  H.qTexts = (sel) => H.qa(sel).map((e) => e.textContent.trim());
  H.qAttr = (sel, name) => { const e = H.q(sel); return e ? e.getAttribute(name) : null; };
  H.qAttrs = (sel, name) => H.qa(sel).map((e) => e.getAttribute(name));
  H.qClass = (sel) => {
    const e = H.q(sel);
    if (!e) return null;
    if (e.classList) return Array.from(e.classList);
    return String(e.className.baseVal || e.className || '').split(/\s+/).filter(Boolean);
  };
  H.qHasClass = (sel, cls) => {
    const e = H.q(sel);
    if (!e) return null;
    return e.classList ? e.classList.contains(cls) : String(e.className.baseVal || e.className || '').split(/\s+/).includes(cls);
  };
  H.qHidden = (sel) => {
    const e = H.q(sel);
    if (!e) return null;
    return e.hidden === true || e.hasAttribute('hidden') || getComputedStyle(e).display === 'none';
  };
  H.qRect = (sel) => {
    const e = H.q(sel);
    if (!e) return null;
    const r = e.getBoundingClientRect();
    return { x: r.x, y: r.y, width: r.width, height: r.height, top: r.top, right: r.right, bottom: r.bottom, left: r.left };
  };
  H.qStyle = (sel, prop) => {
    const e = H.q(sel);
    return e ? getComputedStyle(e)[prop] : null;
  };
  H.qProp = (sel, name) => {
    const e = H.q(sel);
    return e ? e[name] : null;
  };
  H.qDataset = (sel, key) => {
    const e = H.q(sel);
    return e ? e.dataset[key] : null;
  };
  H.qValue = (sel) => { const e = H.q(sel); return e ? e.value : null; };
  H.qChecked = (sel) => { const e = H.q(sel); return e ? e.checked : null; };
  H.setValue = (sel, value) => {
    const e = H.q(sel);
    if (!e) throw new Error(`missing ${sel}`);
    if (e.type === 'checkbox') e.checked = Boolean(value);
    else e.value = String(value);
    e.dispatchEvent(new Event('change', { bubbles: true, composed: true }));
    return true;
  };
  H.clickSel = (sel) => {
    const e = H.q(sel);
    if (!e) throw new Error(`missing ${sel}`);
    e.click();
    return true;
  };
  H.dispatchEventOn = (sel, ev) => {
    const e = H.q(sel);
    if (!e) throw new Error(`missing ${sel}`);
    e.dispatchEvent(ev);
    return true;
  };

  H.elProp = (name) => (H.el ? H.el[name] : null);
  H.elHas = (name) => Boolean(H.el && H.el[name]);
  H.roomState = () => (H.el && H.el._roomState
    ? H.el._roomState.map((room) => ({
      index: room.index, name: room.name, value: room.value, visible: room.visible, state: room.state,
    }))
    : null);
  H.pending = () => (H.el && H.el._pending ? JSON.parse(JSON.stringify(H.el._pending)) : {});
  H.fanLevels = () => (H.el && H.el._fanLevels ? H.el._fanLevels.map((x) => ({ ...x })) : null);
  H.callsList = () => H.calls.slice();
  H.clearCalls = () => { H.calls = []; return true; };
  H.eventsList = () => H.events.slice();
  H.clearEvents = () => { H.events = []; return true; };
  H.editorConfig = () => (H.editor ? JSON.parse(JSON.stringify(H.editor._config)) : null);
  H.editorHassIsSet = () => Boolean(H.editor && H.editor.hass);
  H.editorBuilt = () => Boolean(H.editor && H.editor._built);

  H.pointer = (sel, type, opts = {}) => {
    const e = H.q(sel);
    if (!e) throw new Error(`missing ${sel}`);
    const ev = new PointerEvent(type, {
      bubbles: true,
      cancelable: true,
      composed: true,
      pointerId: opts.pointerId === undefined ? 1 : opts.pointerId,
      pointerType: opts.pointerType || 'mouse',
      isPrimary: opts.isPrimary === undefined ? true : opts.isPrimary,
      button: opts.button === undefined ? 0 : opts.button,
      buttons: opts.buttons === undefined ? ((type === 'pointerup' || type === 'pointercancel') ? 0 : 1) : opts.buttons,
      clientX: opts.clientX || 0,
      clientY: opts.clientY || 0,
    });
    e.dispatchEvent(ev);
    return ev.defaultPrevented;
  };

  H.click = (sel) => {
    const e = H.q(sel);
    if (!e) throw new Error(`missing ${sel}`);
    e.click();
    return true;
  };

  H.key = (sel, type, key, opts = {}) => {
    const e = H.q(sel);
    if (!e) throw new Error(`missing ${sel}`);
    const ev = new KeyboardEvent(type, {
      key,
      bubbles: true,
      cancelable: true,
      composed: true,
      repeat: Boolean(opts.repeat),
    });
    e.dispatchEvent(ev);
    return ev.defaultPrevented;
  };

  H.touch = (sel, type, opts = {}) => {
    const e = H.q(sel);
    if (!e) throw new Error(`missing ${sel}`);
    const mk = (t) => new Touch({
      identifier: t.id,
      target: e,
      clientX: t.x,
      clientY: t.y,
      pageX: t.x,
      pageY: t.y,
      screenX: t.x,
      screenY: t.y,
    });
    const changed = (opts.changed || []).map(mk);
    const touches = (opts.touches || []).map(mk);
    let ev;
    try {
      ev = new TouchEvent(type, {
        bubbles: true, cancelable: true, composed: true,
        changedTouches: changed, touches, targetTouches: touches,
      });
    } catch (_) {
      ev = new Event(type, { bubbles: true, cancelable: true, composed: true });
      Object.defineProperty(ev, 'changedTouches', { value: changed });
      Object.defineProperty(ev, 'touches', { value: touches });
      Object.defineProperty(ev, 'targetTouches', { value: touches });
    }
    e.dispatchEvent(ev);
    return ev.defaultPrevented;
  };

  H.dialPoint = (value) => {
    const el = H.el;
    const cfg = el._dialCfg;
    if (!cfg) throw new Error('dial not built');
    const [x, y] = el._polar(cfg.cx, cfg.cy, cfg.r, el._valueToAngle(value));
    const pt = el._svg.createSVGPoint();
    pt.x = x;
    pt.y = y;
    const out = pt.matrixTransform(el._svg.getScreenCTM());
    return { clientX: out.x, clientY: out.y };
  };

  H.dialPointAngle = (deg) => {
    const el = H.el;
    const cfg = el._dialCfg;
    if (!cfg) throw new Error('dial not built');
    const [x, y] = el._polar(cfg.cx, cfg.cy, cfg.r, deg);
    const pt = el._svg.createSVGPoint();
    pt.x = x;
    pt.y = y;
    const out = pt.matrixTransform(el._svg.getScreenCTM());
    return { clientX: out.x, clientY: out.y };
  };

  H.setHostWidth = (px) => {
    const host = document.getElementById('host');
    host.style.width = `${px}px`;
    return host.getBoundingClientRect().width;
  };

  H.docWidths = () => ({
    inner: window.innerWidth,
    docScroll: document.documentElement.scrollWidth,
    docClient: document.documentElement.clientWidth,
    bodyScroll: document.body.scrollWidth,
  });

  H.overflowing = (sel) => {
    const root = H.q(sel);
    if (!root) return [];
    const box = root.getBoundingClientRect();
    const out = [];
    for (const e of root.querySelectorAll('*')) {
      if (e.closest('[hidden]')) continue;
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const r = e.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) continue;
      if (r.right > box.right + 1 || r.left < box.left - 1) {
        out.push({
          tag: e.tagName.toLowerCase(),
          cls: e.getAttribute('class') || '',
          left: r.left, right: r.right,
          cardLeft: box.left, cardRight: box.right,
        });
      }
    }
    return out;
  };


  window.__harness = H;
})();
