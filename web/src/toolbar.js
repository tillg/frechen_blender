// The one toolbar of every page (house and sub-models), top right: three drop-downs, Modell /
// Darstellung / Standpunkt, then the light switch Tag | Abend (house only; the current one pressed, so it
// reads as the state, not as the action; an empty slot of its width elsewhere,
// so the drop-downs sit at the same place on every page), the on/off switches (viewstate.js FLAGS: Maße, Fotos; Aus | An,
// the same), the layers (viewstate.js LAYERS: Haus, Einbauten, Möbel, Wasser; one toggle each, pressed = shown) and Reset. The drop-downs are our own (button +
// listbox) so they always open below the box; a native macOS <select> opens over the chosen entry,
// i.e. upwards when that entry is far down the list.
// Relative URLs: they work under the Pages base (/frechen_blender/) too.
import { FLAGS, LAYERS } from './viewstate.js';
import './ui.css';

// the model entries: the house entries switch the cutaway in place, the sub-models are pages, listed by storey
export const HOUSE = [['haus', 'Ganzes Haus', 'all'], ['eg', 'Erdgeschoss', 'eg'], ['og', '1. Stock', 'noroof']];
export const PAGES = [['ofen', 'Ofen', 'ofen.html', 'eg'], ['desk', 'Schreibtisch', 'desk.html', 'eg'], ['bad', 'Bad Oma & Opa', 'bad.html', 'eg'],
  ['kueche', 'Küche', 'kueche.html', 'eg'], ['gaeste_wc', 'Gäste-WC', 'gaeste_wc.html', 'eg'],
  ['regal', 'Schrank im Büro', 'regal.html', 'eg'], ['schrankbett', 'Schrankbett', 'schrankbett.html', 'og'],
  ['gaestebad', 'Gästebad', 'gaestebad.html', 'og'], ['elternbad', 'Bad Nadine & Till', 'elternbad.html', 'og']];
const STOREYS = [['eg', 'Erdgeschoss'], ['og', '1. Stock']];

function el(tag, attrs = {}, text = '') {
  const e = Object.assign(document.createElement(tag), attrs);
  if (text) e.textContent = text;
  return e;
}

const open = new Set();                                   // the open lists' close functions
document.addEventListener('pointerdown', (e) => {
  if (!e.target.closest?.('.fl-field')) for (const close of open) close();
});

// items: [{value, label}] plus {group: label} headings and {rule: true} separators.
// onChoose(value) runs when the user picks an entry other than the current one.
export function dropdown(name, onChoose) {
  const field = el('div', { className: 'fl-field' });
  const btn = el('button', { type: 'button', className: 'fl-dd' });
  btn.setAttribute('aria-label', name);
  btn.setAttribute('aria-haspopup', 'listbox');
  btn.setAttribute('aria-expanded', 'false');
  const list = el('ul', { className: 'fl-list', hidden: true });
  list.setAttribute('role', 'listbox');
  list.setAttribute('aria-label', name);
  field.append(el('span', {}, name), btn, list);

  let items = [], value = null, options = [], active = -1;
  function label() {
    btn.textContent = items.find((i) => 'value' in i && i.value === value)?.label ?? '';
  }
  function build() {
    list.replaceChildren();
    options = [];
    for (const it of items) {
      if (it.rule) { list.append(el('li', { className: 'fl-rule', role: 'presentation' })); continue; }
      if (it.group) { list.append(el('li', { className: 'fl-group', role: 'presentation' }, it.group)); continue; }
      if (it.hidden && it.value !== value) continue;
      const li = el('li', {}, it.label);
      li.setAttribute('role', 'option');
      li.setAttribute('aria-selected', String(it.value === value));
      li.onmouseenter = () => mark(options.indexOf(li));
      li.onclick = () => choose(it.value);
      li.dataset.value = it.value;
      options.push(li);
      list.append(li);
    }
  }
  function mark(i) {
    options.forEach((li, j) => li.classList.toggle('fl-active', j === i));
    active = i;
    options[i]?.scrollIntoView({ block: 'nearest' });
  }
  function show() {
    for (const c of open) c();
    build();
    list.hidden = false;
    btn.setAttribute('aria-expanded', 'true');
    open.add(close);
    mark(options.findIndex((li) => li.dataset.value === String(value)));
  }
  function close() {
    list.hidden = true;
    btn.setAttribute('aria-expanded', 'false');
    open.delete(close);
  }
  function choose(v) {
    close();
    btn.focus();
    if (v !== value) onChoose(v);
  }
  btn.onclick = () => (list.hidden ? show() : close());
  btn.onkeydown = (e) => {
    const k = e.key;
    if (list.hidden) {
      if (['ArrowDown', 'Enter', ' '].includes(k)) { e.preventDefault(); show(); }
      return;
    }
    if (!['Escape', 'ArrowDown', 'ArrowUp', 'Enter', ' '].includes(k)) return;
    e.preventDefault();
    if (k === 'Escape') close();
    else if (k === 'ArrowDown') mark(Math.min(active + 1, options.length - 1));
    else if (k === 'ArrowUp') mark(Math.max(active - 1, 0));
    else if (options[active]) choose(items.find((i) => String(i.value) === options[active].dataset.value).value);
  };
  return {
    field,
    setItems(next) { items = next; label(); },
    set(v) { value = v; label(); },
    get value() { return value; },
    set disabled(d) { btn.disabled = d; },
  };
}

// cfg: { model (current entry key), levels [{value, label}], spots (items), onModel(key) (house
// entries, house page only), onLevel(value), onSpot(value), onReset(), sun (house: {toggle(),
// isDusk(), enabled()}), flags (house: {<FLAGS key>: {get(), set(on), enabled()}}), layers (house: {<LAYERS key>: {get(), set(on), enabled()}}) }. Returns the three
// drop-downs and refresh() for the sun and flag buttons.
export function createToolbar(cfg) {
  const onHouse = !!cfg.onModel;
  const model = dropdown('Modell', (key) => {
    const house = HOUSE.find(([k]) => k === key), page = PAGES.find(([k]) => k === key);
    if (house && onHouse) { model.set(key); cfg.onModel(key); }
    else location.href = house ? `./?m=${key}` : page[2];
  });
  model.setItems([...HOUSE.map(([value, label]) => ({ value, label })), { rule: true },
    ...STOREYS.flatMap(([s, group]) => [{ group }, ...PAGES.filter((p) => p[3] === s).map(([value, label]) => ({ value, label }))])]);
  model.set(cfg.model);
  const level = dropdown('Darstellung', (v) => { level.set(v); cfg.onLevel(v); });
  level.setItems(cfg.levels);
  const spot = dropdown('Standpunkt', (v) => cfg.onSpot(v));
  spot.setItems(cfg.spots);

  // the light switch, captioned like the drop-downs: Tag | Abend, the current one pressed; on the
  // sub-model pages an empty slot of the same width
  const sun = el(cfg.sun ? 'div' : 'span', { className: 'fl-sun' });
  const lightButtons = [];
  if (cfg.sun) {
    const seg = el('div', { className: 'fl-seg' });
    seg.setAttribute('role', 'group');
    seg.setAttribute('aria-label', 'Licht');
    for (const [dusk, text] of [[false, '☀ Tag'], [true, '☾ Abend']]) {
      const b = el('button', { type: 'button' }, text);
      b.dataset.dusk = String(dusk);
      b.onclick = () => { if (cfg.sun.isDusk() !== dusk) { cfg.sun.toggle(); refresh(); } };
      lightButtons.push(b);
      seg.append(b);
    }
    sun.append(el('span', {}, 'Licht'), seg);
  }
  // the on/off switches: Aus | An per FLAGS entry (a different class than the light's .fl-seg: that one is
  // read by its tests); an empty slot on the sub-model pages
  const flagButtons = [];
  const flagSlots = FLAGS.map(([key, caption]) => {
    const f = cfg.flags?.[key], slot = el(f ? 'div' : 'span', { className: 'fl-flag' });
    if (f) {
      const seg = el('div', { className: 'fl-fseg' });
      seg.setAttribute('role', 'group');
      seg.setAttribute('aria-label', caption);
      for (const [on, text] of [[false, 'Aus'], [true, 'An']]) {
        const b = el('button', { type: 'button' }, text);
        b.onclick = () => { if (f.get() !== on) { f.set(on); refresh(); } };
        flagButtons.push({ b, f, on });
        seg.append(b);
      }
      slot.append(el('span', {}, caption), seg);
    }
    return slot;
  });
  // the layers (house only): one toggle per LAYERS entry (pressed = shown), a second row under the toolbar (ui.css)
  const layerButtons = [];
  const layerSlot = el('div', { className: 'fl-layers' });
  if (cfg.layers) {
    const seg = el('div', { className: 'fl-fseg' });
    seg.setAttribute('role', 'group');
    seg.setAttribute('aria-label', 'Ebenen');
    for (const [key, caption] of LAYERS) {
      const f = cfg.layers[key], b = el('button', { type: 'button' }, caption);
      b.dataset.layer = key;
      b.onclick = () => { f.set(!f.get()); refresh(); };
      layerButtons.push({ b, f });
      seg.append(b);
    }
    layerSlot.append(el('span', {}, 'Ebenen'), seg);
  }
  const reset = el('button', { type: 'button', className: 'fl-reset' }, '↺ Reset');
  reset.title = 'Niedrigste Darstellung, Standard-Standpunkt';
  reset.onclick = () => cfg.onReset();

  const tools = el('div', { className: 'fl-tools' });
  tools.append(model.field, level.field, spot.field, el('span', { className: 'fl-sep' }), sun, ...flagSlots, ...(cfg.layers ? [layerSlot] : []), reset);
  document.body.append(tools);
  // narrow screens wrap the toolbar (ui.css); the title box sits below it
  const place = () => {                                       // --tools-left: the title box stops short of the toolbar (wide screens)
    const r = tools.getBoundingClientRect(), st = document.documentElement.style;
    st.setProperty('--tools-bottom', `${r.bottom}px`);
    st.setProperty('--tools-left', `${r.left}px`);
  };
  new ResizeObserver(place).observe(tools);
  place();

  function refresh() {
    for (const { b, f, on } of flagButtons) {
      b.setAttribute('aria-pressed', String(f.enabled() ? f.get() === on : !on));   // unavailable: shown as Aus
      b.disabled = !f.enabled();
    }
    for (const { b, f } of layerButtons) {
      b.setAttribute('aria-pressed', String(f.enabled() && f.get()));
      b.disabled = !f.enabled();
    }
    if (!cfg.sun) return;
    const dusk = cfg.sun.isDusk(), enabled = cfg.sun.enabled();
    for (const b of lightButtons) {
      b.setAttribute('aria-pressed', String((b.dataset.dusk === 'true') === dusk));
      b.disabled = !enabled;
    }
  }
  refresh();
  return { tools, model, level, spot, refresh };
}
