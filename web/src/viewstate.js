// The saved view per model entry (no three.js): the same query string the page writes to its URL,
// kept in localStorage under frechenlehen:<page>:<entry>. A URL that carries a view wins (shared
// links, show.py, the reload after a core change); otherwise the stored view applies, plus the URL's
// other keys (hires=on). Storage may be missing or throw (private window): then nothing is stored.
// the house page's on/off switches: URL key, caption (toolbar.js) and default (omitted = off). The URL
// carries a switch only where it differs from its default (`dim=1`, `fotos=0`). A further switch is one
// more entry here and one entry in main.js' `features` (what it shows: {available, update, hide}); the
// toolbar and the URL follow from this list.
export const FLAGS = [['dim', 'Maße'], ['fotos', 'Fotos', true]];
export const flagValue = (q, key) => (q.has(key) ? q.get(key) === '1' : FLAGS.find(([k]) => k === key)[2] ?? false);
// the layers (#148, layers.js): Haus, Einbauten on, Wasser off, Möbel null = the stage decides (Eingerichtet);
// like a flag only a value that differs from its default is in the URL
export const LAYERS = [['haus', 'Haus', true], ['einbauten', 'Einbauten', true], ['moebel', 'Möbel', null], ['wasser', 'Wasser', false]];
export const layerValue = (q, key) => (q.has(key) ? q.get(key) === '1' : LAYERS.find(([k]) => k === key)[2]);
export const layerQuery = (layers) => LAYERS.filter(([k, , d]) => layers[k] !== d).map(([k]) => `&${k}=${layers[k] ? 1 : 0}`).join('');
const VIEW_KEYS = ['cam', 'at', 'p', 'cut', 'look', 'fov', 'sun', 'ebenen', ...FLAGS.map(([k]) => k), ...LAYERS.map(([k]) => k)];

// the layers' looks (#148, layers.js): `&ebenen=haus.detail,moebel.aus`, only the layers that differ from their default
// (looks: {layer key: look}; a layer the object lacks is at its default)
export const ebenenQuery = (looks, list) => {
  const kv = list.filter((l) => looks[l.key] !== undefined && looks[l.key] !== l.default).map((l) => `${l.key}.${looks[l.key]}`);
  return kv.length ? `&ebenen=${kv.join(',')}` : '';
};
// the looks of the URL on top of base (default: every layer's default); unknown layers and looks are ignored
export function readEbenen(q, list, base = Object.fromEntries(list.map((l) => [l.key, l.default]))) {
  const out = { ...base };
  for (const pair of (q.get('ebenen') ?? '').split(',')) {
    const [key, look] = pair.split('.');
    const layer = list.find((l) => l.key === key);
    if (layer && (look === 'aus' || layer.looks.includes(look))) out[key] = look;
  }
  return out;
}
// old links (read, never written): p = the stage (0 Skizze, 1 Massenmodell, 2 Detail, 3 + Abend, 4 + Möbel), haus= / einbauten=
// (0 = Aus), moebel= (1 = on at the picture's look, 0 = Aus), wasser=1; -> {looks, sun}, sun null where nothing says it
const PICTURE = ['skizze', 'massen', 'detail', 'detail', 'detail'];
export function legacy(q, list) {
  const has = (k) => list.some((l) => l.key === k);
  const looks = Object.fromEntries(list.map((l) => [l.key, l.default]));
  const n = q.has('p') && Number.isFinite(Number(q.get('p'))) && q.get('p') !== '' ? Math.min(Math.max(Math.round(Number(q.get('p'))), 0), 4) : null;
  const look = PICTURE[n ?? 0];
  if (n !== null) for (const k of ['haus', 'einbauten']) if (has(k)) looks[k] = look;
  if (n === 4 && has('moebel')) looks.moebel = 'detail';
  for (const k of ['haus', 'einbauten']) if (has(k) && q.get(k) === '0') looks[k] = 'aus';
  if (has('moebel') && q.has('moebel')) looks.moebel = q.get('moebel') === '1' ? look : q.get('moebel') === '0' ? 'aus' : looks.moebel;
  if (has('wasser') && q.get('wasser') === '1') looks.wasser = 'ein';
  const sun = q.has('sun') ? Number(q.get('sun')) : n === null ? null : n >= 3 ? 1 : 0;
  return { looks, sun };
}

export const storageKey = (page, entry) => `frechenlehen:${page}:${entry}`;

// the page's localStorage, or null where reading it throws
export function safeStorage() {
  try { return window.localStorage; } catch { return null; }
}

export function read(storage, key) {
  try { return storage?.getItem(key) ?? null; } catch { return null; }
}

export function write(storage, key, value) {
  try { storage?.setItem(key, value); } catch { /* full or blocked: the view just isn't kept */ }
}

export function remove(storage, key) {
  try { storage?.removeItem(key); } catch { /* blocked */ }
}

export function hasView(search) {
  const q = new URLSearchParams(search);
  return VIEW_KEYS.some((k) => q.has(k));
}

// a malformed view key (a hand-edited link, an old stored value) is dropped, so it never turns into
// a NaN camera that is then saved: cam/at 3 finite numbers, p finite, fov finite in 10…90
const nums = (v) => v.split(',').map((s) => (s.trim() === '' ? NaN : Number(s)));
const VALID = {
  cam: (v) => nums(v).length === 3 && nums(v).every(Number.isFinite),
  at: (v) => nums(v).length === 3 && nums(v).every(Number.isFinite),
  p: (v) => v !== '' && Number.isFinite(Number(v)),
  fov: (v) => v !== '' && Number(v) >= 10 && Number(v) <= 90,
  sun: (v) => v === '0' || v === '1',                              // Tag / Abend set by hand
  ebenen: (v) => /^[a-z]\w*\.[a-z]+(,[a-z]\w*\.[a-z]+)*$/.test(v),
  ...Object.fromEntries([...FLAGS, ...LAYERS].map(([k]) => [k, (v) => v === '0' || v === '1'])),
};
// raw pairs, not URLSearchParams.toString(): that would escape the commas of cam=x,y,z
const pairs = (search) => (search ?? '').replace(/^\?/, '').split('&').filter(Boolean);
const ok = (kv) => {
  const [k, v = ''] = kv.split('=');
  if (!VALID[k]) return true;
  try { return VALID[k](decodeURIComponent(v)); } catch { return false; }   // a broken %-escape
};
export const cleanView = (search) => {
  const kept = pairs(search).filter(ok);
  return kept.length ? `?${kept.join('&')}` : '';
};

// the view's flag pairs, `&key=1|0` for each switch that differs from its default (flags: {key: boolean};
// a switch the file lacks is not in it)
export const flagQuery = (flags) => FLAGS.filter(([k, , d = false]) => k in flags && flags[k] !== d).map(([k]) => `&${k}=${flags[k] ? 1 : 0}`).join('');

// the query the page starts from: the URL's view, else the stored one with the URL's other keys
export function initialQuery(search, storage, key) {
  const url = cleanView(search);
  if (hasView(url)) return url;
  const stored = cleanView(read(storage, key));
  if (!hasView(stored)) return url;
  const view = pairs(stored).filter((kv) => VIEW_KEYS.includes(kv.split('=')[0]));
  return `?${[...view, ...pairs(url)].join('&')}`;
}
