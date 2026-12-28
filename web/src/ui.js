// German UI of the house page: the title and the toolbar (toolbar.js) with the house entries
// (Ganzes Haus / Erdgeschoss / 1. Stock = cutaway all / eg / noroof) and the plan sheets (plans.js) under Modell, the Ebenen
// menu (the layers and their looks), the Standpunkte and Routen, the sun toggle and Reset. body.dataset.ebenen / .cutaway
// reflect the state (for tests).
import { createToolbar, dropdown, HOUSE } from './toolbar.js';
import { versionLabel } from './versions.js';

function el(tag, attrs = {}, text = '') {
  const e = Object.assign(document.createElement(tag), attrs);
  if (text) e.textContent = text;
  return e;
}

// api: { model (entry key), spots (drop-down items), ebenen (the Ebenen menu's api, toolbar.js), ebenenState() (the written
// looks, for body.dataset.ebenen), lightEnabled(), getPlan(), setPlan(key | null), setCutaway(c), onModel(key), onSpot(value),
// onReset(), isDusk(), toggleSun(), flags ({<viewstate.js FLAGS key>: {get(), set(on), enabled()}}),
// variants [{title, sides [first, second], get() -> second side shown?, set(on)}],
// versions [{id, name}] (versionen.json), version (the one shown, null = Aktuell), onVersion(id | null) }
export function createUI(api) {
  const title = el('div', { className: 'fl-title' });
  title.append(el('h1', {}, 'Frechenlehen'), el('p', {}, 'Vom Strich zum Haus'),
    el('a', { className: 'fl-photos', href: 'vorlagen.html' }, 'Fotos & Vorlagen'));   // the reference photos by Bereich
  // the plan versions (issue #59): a drop-down in the title box, naming what is shown; a frozen
  // version tints the box, so it is not taken for Aktuell
  if (api.versions?.length) {
    const version = dropdown('Version', (id) => api.onVersion(id || null));
    version.field.classList.add('fl-version');
    version.setItems([{ value: '', label: 'Aktuell' }, ...api.versions.map((v) => ({ value: v.id, label: versionLabel(v) }))]);
    version.set(api.version?.id ?? '');
    version.field.querySelector('.fl-dd').title = versionLabel(api.version ?? { id: 'Aktuell', name: '' }).trim();   // the full name when the box cuts it
    title.append(version.field);
    title.classList.toggle('fl-frozen', !!api.version);
  }
  // the model's variants (code/house_core.py VARIANTS): a drop-down each, below the version; a plan sheet draws the first side
  const variants = api.variants.map((v) => {
    const dd = dropdown(v.title, (on) => { v.set(on); dd.set(on); });
    dd.field.classList.add('fl-version');
    dd.setItems(v.sides.map((label, i) => ({ value: i === 1, label })));
    dd.set(v.get());
    title.append(dd.field);
    return dd;
  });
  document.body.append(title);

  let model = api.model;
  const tb = createToolbar({
    model: api.model,
    ebenen: { ...api.ebenen, set: (k, look) => { api.ebenen.set(k, look); refresh(); } },   // Licht, the URL-state follow
    spots: api.spots,
    onModel: (key) => { api.onModel(key); setModel(key); refresh(); },
    onPlan: (k) => { api.setPlan(k); refresh(); },
    onSpot: api.onSpot,
    onReset: api.onReset,
    sun: { toggle: api.toggleSun, isDusk: api.isDusk, enabled: api.lightEnabled },   // light only matters with the Haus in Detail
    flags: api.flags,
  });

  // a house entry: its cutaway, without a reload
  function setModel(key) {
    model = key;
    const cut = HOUSE.find(([k]) => k === key)[2];
    api.setCutaway(cut);
    document.body.dataset.cutaway = cut;
    tb.model.set(key);
  }

  function refresh() {
    document.body.dataset.ebenen = api.ebenenState();
    const plan = api.getPlan();
    tb.model.set(plan ? `plan:${plan}` : model);          // a sheet is named in Modell
    tb.spot.disabled = !!plan;                            // a sheet has no Standpunkt
    for (const dd of variants) dd.disabled = !!plan;
    tb.refresh();
  }

  setModel(api.model);
  refresh();
  return { refresh, setModel, spot: tb.spot };
}
