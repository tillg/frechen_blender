// @vitest-environment happy-dom
import { beforeEach, describe, expect, it } from 'vitest';
import { cleanView, ebenenQuery, readEbenen, FLAGS, flagQuery, flagValue, hasView, initialQuery, readVariants, remove, storageKey, variantQuery, write } from './viewstate.js';

describe('viewstate (the saved view per model entry)', () => {
  beforeEach(() => localStorage.clear());
  const key = storageKey('ofen', 'ofen');

  it('keys are prefixed frechenlehen:<page>:<entry>', () => {
    expect(storageKey('index', 'eg')).toBe('frechenlehen:index:eg');
    expect(key).toBe('frechenlehen:ofen:ofen');
  });

  it('URL query wins over storage', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&ebenen=haus.massen');
    expect(initialQuery('?cam=5,5,5&at=1,1,1&ebenen=haus.detail', localStorage, key)).toBe('?cam=5,5,5&at=1,1,1&ebenen=haus.detail');
  });

  it('stored query used when the URL has none', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&ebenen=haus.massen');
    expect(initialQuery('', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.massen');
  });

  it('a URL without view keys (only hires=on) takes the stored view and keeps its own keys', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&ebenen=haus.detail&cut=eg');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&cut=eg&hires=on');
  });

  it('default when neither', () => {
    expect(initialQuery('', localStorage, key)).toBe('');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?hires=on');
  });

  it('reset removes the key', () => {
    write(localStorage, key, '?ebenen=haus.massen');
    remove(localStorage, key);
    expect(localStorage.getItem(key)).toBeNull();
    expect(initialQuery('', localStorage, key)).toBe('');
  });

  it('malformed view keys are dropped', () => {
    expect(initialQuery('?cam=abc&at=1,2&sun=x&fov=abc&hires=on', localStorage, key)).toBe('?hires=on');
    write(localStorage, key, '?cam=1,2&sun=x');
    expect(initialQuery('', localStorage, key)).toBe('');
    expect(initialQuery('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&fov=200', null, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.detail');
  });

  it('the light set by hand (sun=0 Tag, 1 Abend) is part of the view; anything else is dropped', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&ebenen=haus.detail&cut=all&sun=1');
    expect(initialQuery('', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&cut=all&sun=1');
    expect(initialQuery('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&sun=0', null, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&sun=0');
    expect(initialQuery('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&sun=2', null, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.detail');
  });

  it('a malformed URL view falls back to the stored one', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&ebenen=haus.massen');
    expect(initialQuery('?cam=abc', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.massen');
  });

  it('no storage (blocked in a private window) falls back to the default', () => {
    expect(() => write(null, key, '?ebenen=haus.massen')).not.toThrow();
    expect(() => remove(null, key)).not.toThrow();
    expect(initialQuery('', null, key)).toBe('');
    expect(initialQuery('?ebenen=haus.detail', null, key)).toBe('?ebenen=haus.detail');
  });
});

describe('a sub-model view (#148)', () => {
  const key = storageKey('bad', 'bad');
  it('look is no view key: a view with only look= is no view, a stored one does not bring it back', () => {
    expect(hasView('?look=full')).toBe(false);
    expect(hasView('?look=wire&hires=on')).toBe(false);
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&look=full');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&hires=on');
  });

  it('ebenen= and dim= carry a sub-model view; dim=0 is valid, dim=x is dropped', () => {
    expect(hasView('?ebenen=haus.detail')).toBe(true);
    expect(hasView('?dim=0')).toBe(true);
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&ebenen=moebel.detail&dim=0');
    expect(initialQuery('', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=moebel.detail&dim=0');
    expect(initialQuery('?cam=1,2,3&at=0,0,0&dim=x', null, key)).toBe('?cam=1,2,3&at=0,0,0');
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
    expect(cleanView('?dim=0&ebenen=haus.detail')).toBe('?dim=0&ebenen=haus.detail');
    expect(cleanView('?dim=2')).toBe('');
    expect(cleanView('?dim=on&ebenen=haus.detail')).toBe('?ebenen=haus.detail');
  });

  it('flagQuery writes the switches that are on, off ones are left out', () => {
    expect(flagQuery({ dim: true })).toBe('&dim=1');
    expect(flagQuery({ dim: false })).toBe('');
    expect(flagQuery({})).toBe('');
  });

  it('a stored view brings its flag back, like the light', () => {
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&ebenen=haus.detail&cut=all&dim=1');
    expect(initialQuery('', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&cut=all&dim=1');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&cut=all&dim=1&hires=on');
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
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&ebenen=haus.detail&cut=all&fotos=0');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&cut=all&fotos=0&hires=on');
  });
});

describe('old links are gone (#148, owner 2026-12-04)', () => {
  it('p= and the old layer keys are no view keys any more: they carry no view and are not validated', () => {
    for (const k of ['p=2', 'haus=0', 'einbauten=0', 'moebel=1', 'wasser=1']) expect(hasView(`?${k}`)).toBe(false);
    expect(cleanView('?wasser=2&moebel=1&haus=x&p=x')).toBe('?wasser=2&moebel=1&haus=x&p=x');
    expect(initialQuery('?moebel=1&p=2', null, 'k')).toBe('?moebel=1&p=2');
    write(localStorage, 'k', '?cam=1,2,3&at=0,0,0&p=2&moebel=1');
    expect(initialQuery('', localStorage, 'k')).toBe('?cam=1,2,3&at=0,0,0');          // a stored view drops them
  });
  it('legacy() is gone', async () => {
    expect((await import('./viewstate.js')).legacy).toBeUndefined();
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

  it('ebenen is a view key: hasView sees it, cleanView keeps a well-formed value and drops a malformed one', () => {
    expect(hasView('?ebenen=haus.detail')).toBe(true);
    expect(cleanView('?ebenen=haus.detail,moebel.aus&ebenen=haus.detail')).toBe('?ebenen=haus.detail,moebel.aus&ebenen=haus.detail');
    expect(cleanView('?ebenen=&ebenen=haus.detail')).toBe('?ebenen=haus.detail');
    expect(cleanView('?ebenen=haus&ebenen=haus.detail')).toBe('?ebenen=haus.detail');
    expect(cleanView('?ebenen=haus.detail,,x&ebenen=haus.detail')).toBe('?ebenen=haus.detail');
  });

  it('a stored view brings its ebenen back', () => {
    const key = storageKey('index', 'haus');
    localStorage.clear();
    write(localStorage, key, '?cam=1,2,3&at=0,0,0&ebenen=haus.detail');
    expect(initialQuery('?hires=on', localStorage, key)).toBe('?cam=1,2,3&at=0,0,0&ebenen=haus.detail&hires=on');
  });
});

describe('the chosen variants (swap groups with a menu)', () => {
  const list = [{ group: 'bruestung', title: 'Brüstung Nord', sides: ['Bretter', 'Glas'] }];
  it('the URL names the groups that show their other side; the first side is not written', () => {
    expect(variantQuery({ bruestung: true, Esstisch: true }, list)).toBe('&variante=bruestung');
    expect(variantQuery({ bruestung: false }, list)).toBe('');
    expect(variantQuery({}, [])).toBe('');
  });
  it('reads them back; an unknown group is ignored', () => {
    expect(readVariants(new URLSearchParams('?variante=bruestung,dach'), list)).toEqual({ bruestung: true });
    expect(readVariants(new URLSearchParams(''), list)).toEqual({ bruestung: false });
    expect(readVariants(new URLSearchParams('?variante=bruestung'), [])).toEqual({});
  });
  it('is part of the view; a malformed one is dropped', () => {
    expect(hasView('?variante=bruestung')).toBe(true);
    expect(cleanView('?variante=bruestung&hires=on')).toBe('?variante=bruestung&hires=on');
    expect(cleanView('?variante=%3Cb%3E')).toBe('');
  });
});
