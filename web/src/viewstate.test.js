// @vitest-environment happy-dom
import { beforeEach, describe, expect, it } from 'vitest';
import { cleanView, ebenenQuery, legacy, readEbenen, FLAGS, LAYERS, layerQuery, layerValue, flagQuery, flagValue, hasView, initialQuery, remove, storageKey, write } from './viewstate.js';

describe('viewstate (the saved view per model entry)', () => {
  beforeEach(() => localStorage.clear());
  const key = storageKey('ofen', 'ofen');

  it('keys are prefixed frechenlehen:<page>:<entry>', () => {
    expect(storageKey('index', 'eg')).toBe('frechenlehen:index:eg');
    expect(key).toBe('frechenlehen:ofen:ofen');
  });

  it('URL query wins over storage', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&look=mass');
    expect(initialQuery('?cam=5,5,5&at=1,1,1&look=full', localStorage, key)).toBe('?cam=5,5,5&at=1,1,1&look=full');
  });

  it('stored query used when the URL has none', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&look=mass');
    expect(initialQuery('', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&look=mass');
  });

  it('a URL without view keys (only hires=on) takes the stored view and keeps its own keys', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&p=2&cut=eg');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&p=2&cut=eg&hires=on');
  });

  it('default when neither', () => {
    expect(initialQuery('', localStorage, key)).toBe('');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?hires=on');
  });

  it('reset removes the key', () => {
    write(localStorage, key, '?look=mass');
    remove(localStorage, key);
    expect(localStorage.getItem(key)).toBeNull();
    expect(initialQuery('', localStorage, key)).toBe('');
  });

  it('malformed view keys are dropped', () => {
    expect(initialQuery('?cam=abc&at=1,2&p=x&fov=abc&hires=on', localStorage, key)).toBe('?hires=on');
    write(localStorage, key, '?cam=1,2&p=x');
    expect(initialQuery('', localStorage, key)).toBe('');
    expect(initialQuery('?cam=1,2,3&at=0,0,0&p=2&fov=200', null, key)).toBe('?cam=1,2,3&at=0,0,0&p=2');
  });

  it('the light set by hand (sun=0 Tag, 1 Abend) is part of the view; anything else is dropped', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&p=4&cut=all&sun=1');
    expect(initialQuery('', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&p=4&cut=all&sun=1');
    expect(initialQuery('?cam=1,2,3&at=0,0,0&p=4&sun=0', null, key)).toBe('?cam=1,2,3&at=0,0,0&p=4&sun=0');
    expect(initialQuery('?cam=1,2,3&at=0,0,0&p=4&sun=2', null, key)).toBe('?cam=1,2,3&at=0,0,0&p=4');
  });

  it('a malformed URL view falls back to the stored one', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&look=mass');
    expect(initialQuery('?cam=abc', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&look=mass');
  });

  it('no storage (blocked in a private window) falls back to the default', () => {
    expect(() => write(null, key, '?look=mass')).not.toThrow();
    expect(() => remove(null, key)).not.toThrow();
    expect(initialQuery('', null, key)).toBe('');
    expect(initialQuery('?look=full', null, key)).toBe('?look=full');
  });
});

describe('on/off switches (FLAGS: Maße = dim, issue #68)', () => {
  beforeEach(() => localStorage.clear());
  const key = storageKey('index', 'haus');

  it('are listed with their caption; dim is the first', () => {
    expect(FLAGS[0]).toEqual(['dim', 'Maße']);
  });

  it('a flag is a view key: a URL with only dim=1 carries a view, and only 0 / 1 are valid', () => {
    expect(hasView('?dim=1')).toBe(true);
    expect(cleanView('?dim=1')).toBe('?dim=1');
    expect(cleanView('?dim=0&p=2')).toBe('?dim=0&p=2');
    expect(cleanView('?dim=2')).toBe('');
    expect(cleanView('?dim=on&p=2')).toBe('?p=2');
  });

  it('flagQuery writes the switches that are on, off ones are left out', () => {
    expect(flagQuery({ dim: true })).toBe('&dim=1');
    expect(flagQuery({ dim: false })).toBe('');
    expect(flagQuery({})).toBe('');
  });

  it('a stored view brings its flag back, like the light', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&p=3&cut=all&dim=1');
    expect(initialQuery('', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&p=3&cut=all&dim=1');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&p=3&cut=all&dim=1&hires=on');
  });
});

describe('on/off switches with a default (Fotos = fotos, issue #69)', () => {
  beforeEach(() => localStorage.clear());
  const key = storageKey('index', 'haus');

  it('Fotos is listed after Maße, on by default; Maße stays off by default', () => {
    expect(FLAGS.map(([k, c, d]) => [k, c, d ?? false])).toEqual([['dim', 'Maße', false], ['fotos', 'Fotos', true]]);
  });

  it('flagQuery writes a flag only where it differs from its default: fotos=0, never fotos=1', () => {
    expect(flagQuery({ dim: false, fotos: true })).toBe('');
    expect(flagQuery({ dim: false, fotos: false })).toBe('&fotos=0');
    expect(flagQuery({ dim: true, fotos: false })).toBe('&dim=1&fotos=0');
    expect(flagQuery({ dim: true })).toBe('&dim=1');                   // a flag the file lacks is not in the object
  });

  it('flagValue reads the URL value, else the default', () => {
    const q = (s) => new URLSearchParams(s);
    expect(flagValue(q(''), 'fotos')).toBe(true);
    expect(flagValue(q('fotos=0'), 'fotos')).toBe(false);
    expect(flagValue(q('fotos=1'), 'fotos')).toBe(true);
    expect(flagValue(q(''), 'dim')).toBe(false);
    expect(flagValue(q('dim=1'), 'dim')).toBe(true);
  });

  it('fotos=0 is a view key and survives a stored view', () => {
    expect(hasView('?fotos=0')).toBe(true);
    expect(cleanView('?fotos=2')).toBe('');
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&p=3&cut=all&fotos=0');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&p=3&cut=all&fotos=0&hires=on');
  });
});

describe('viewstate: the layer switches (#148)', () => {
  const none = { haus: true, einbauten: true, moebel: null, wasser: false };
  it('defaults: Haus, Einbauten on, Möbel follows the stage (null), Wasser off; none of them in the URL', () => {
    expect(LAYERS.map(([k]) => k)).toEqual(['haus', 'einbauten', 'moebel', 'wasser']);
    const q = new URLSearchParams('');
    expect(Object.fromEntries(LAYERS.map(([k]) => [k, layerValue(q, k)]))).toEqual(none);
    expect(layerQuery(none)).toBe('');
  });

  it('only a value that differs from its default is written, in the order of LAYERS', () => {
    expect(layerQuery({ ...none, wasser: true })).toBe('&wasser=1');
    expect(layerQuery({ haus: false, einbauten: true, moebel: true, wasser: true })).toBe('&haus=0&moebel=1&wasser=1');
    expect(layerQuery({ ...none, moebel: false })).toBe('&moebel=0');
    expect(layerValue(new URLSearchParams('moebel=0&haus=0&wasser=1'), 'moebel')).toBe(false);
    expect(layerValue(new URLSearchParams('moebel=0&haus=0&wasser=1'), 'haus')).toBe(false);
    expect(layerValue(new URLSearchParams('moebel=0&haus=0&wasser=1'), 'wasser')).toBe(true);
  });

  it('a layer key alone is a view (like dim=1); a malformed value is dropped', () => {
    expect(hasView('?wasser=1')).toBe(true);
    expect(cleanView('?wasser=2&moebel=1&haus=x')).toBe('?moebel=1');
    expect(initialQuery('?moebel=1&p=2', null, 'k')).toBe('?moebel=1&p=2');
  });
});

describe('Ebenen in the URL (#148)', () => {
  const q = (s) => new URLSearchParams(s);
  const LIST = [
    { key: 'haus', default: 'skizze', looks: ['skizze', 'massen', 'detail'] },
    { key: 'einbauten', default: 'skizze', looks: ['skizze', 'massen', 'detail'] },
    { key: 'moebel', default: 'aus', looks: ['skizze', 'massen', 'detail'] },
    { key: 'wasser', default: 'aus', looks: ['ein'] },
  ];
  const DEF = { haus: 'skizze', einbauten: 'skizze', moebel: 'aus', wasser: 'aus' };

  it('ebenenQuery writes only non-defaults, in list order, Aus as the token aus', () => {
    expect(ebenenQuery(DEF, LIST)).toBe('');
    expect(ebenenQuery({ ...DEF, haus: 'detail', moebel: 'massen' }, LIST)).toBe('&ebenen=haus.detail,moebel.massen');
    expect(ebenenQuery({ ...DEF, einbauten: 'aus', wasser: 'ein' }, LIST)).toBe('&ebenen=einbauten.aus,wasser.ein');
    expect(ebenenQuery({ haus: 'detail' }, LIST)).toBe('&ebenen=haus.detail');          // a layer the state lacks = default
  });

  it('readEbenen round-trips, starts from the defaults, ignores unknown layers and looks', () => {
    const looks = { ...DEF, haus: 'detail', einbauten: 'aus', moebel: 'massen', wasser: 'ein' };
    expect(readEbenen(q(ebenenQuery(looks, LIST)), LIST)).toEqual(looks);
    expect(readEbenen(q(''), LIST)).toEqual(DEF);
    expect(readEbenen(q('ebenen=haus.detail,dach.detail,moebel.glitzer,wasser.detail,xx'), LIST)).toEqual({ ...DEF, haus: 'detail' });
    expect(readEbenen(q('ebenen=haus.massen'), LIST, { ...DEF, haus: 'detail', moebel: 'detail' }))
      .toEqual({ ...DEF, haus: 'massen', moebel: 'detail' });                           // explicit pairs win over the base
  });

  it('legacy maps p 0..4 to looks and Licht (the table of the domain doc), a fractional p to the nearest stage', () => {
    const at = (p) => legacy(q(`p=${p}`), LIST);
    expect(at(0)).toEqual({ looks: DEF, sun: 0 });
    expect(at(1)).toEqual({ looks: { ...DEF, haus: 'massen', einbauten: 'massen' }, sun: 0 });
    expect(at(2)).toEqual({ looks: { ...DEF, haus: 'detail', einbauten: 'detail' }, sun: 0 });
    expect(at(3)).toEqual({ looks: { ...DEF, haus: 'detail', einbauten: 'detail' }, sun: 1 });
    expect(at(4)).toEqual({ looks: { ...DEF, haus: 'detail', einbauten: 'detail', moebel: 'detail' }, sun: 1 });
    expect(at(1.4).looks.haus).toBe('massen');
    expect(at(1.6).looks.haus).toBe('detail');
    expect(at(9).looks.moebel).toBe('detail');
    expect(at(-3).looks).toEqual(DEF);
  });

  it('legacy: no p = the defaults and no Licht; haus=0 / einbauten=0 / moebel=0|1 / wasser=1 apply on top; an explicit sun= wins', () => {
    expect(legacy(q(''), LIST)).toEqual({ looks: DEF, sun: null });
    expect(legacy(q('haus=0&einbauten=0&wasser=1'), LIST).looks).toEqual({ ...DEF, haus: 'aus', einbauten: 'aus', wasser: 'ein' });
    expect(legacy(q('p=4&moebel=0'), LIST).looks.moebel).toBe('aus');
    expect(legacy(q('p=2&moebel=1'), LIST).looks.moebel).toBe('detail');                // on at the picture's look
    expect(legacy(q('p=0&moebel=1'), LIST).looks.moebel).toBe('skizze');
    expect(legacy(q('haus=1&einbauten=1&moebel=1'), LIST).looks).toEqual({ ...DEF, moebel: 'skizze' });
    expect(legacy(q('p=3&sun=0'), LIST).sun).toBe(0);
    expect(legacy(q('p=0&sun=1'), LIST).sun).toBe(1);
    expect(legacy(q('sun=1'), LIST).sun).toBe(1);
  });

  it('legacy leaves out layers the list lacks (an old plan version)', () => {
    const old = [LIST[0]];
    expect(legacy(q('p=4&wasser=1&moebel=1'), old).looks).toEqual({ haus: 'detail' });
  });

  it('ebenen is a view key: hasView sees it, cleanView keeps a well-formed value and drops a malformed one', () => {
    expect(hasView('?ebenen=haus.detail')).toBe(true);
    expect(cleanView('?ebenen=haus.detail,moebel.aus&p=2')).toBe('?ebenen=haus.detail,moebel.aus&p=2');
    expect(cleanView('?ebenen=&p=2')).toBe('?p=2');
    expect(cleanView('?ebenen=haus&p=2')).toBe('?p=2');
    expect(cleanView('?ebenen=haus.detail,,x&p=2')).toBe('?p=2');
  });

  it('a stored view brings its ebenen back', () => {
    const key = storageKey('index', 'haus');
    localStorage.clear();
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&ebenen=haus.detail');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&hires=on');
  });
});
