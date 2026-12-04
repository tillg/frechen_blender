import { describe, expect, it } from 'vitest';
import { drainDots, envLook, environment, furnished, inkShown, layerList, layerOf, lookOf, shown, tourLooks } from './layers.js';

describe('layers (#148)', () => {
  it('the exported layer wins; an old plan version falls back: furniture -> moebel, surroundings -> none, else haus', () => {
    expect(layerOf({ layer: 'einbauten', collection: 'EG' })).toBe('einbauten');
    expect(layerOf({ furniture: true, collection: 'EG' })).toBe('moebel');
    expect(layerOf({ collection: 'EG' })).toBe('haus');
    expect(layerOf({ collection: 'Dach' })).toBe('haus');
    expect(layerOf({ collection: 'Umgebung' })).toBeNull();
  });

  it('drain dots: one per drain at its point (y-up), its storey as the cutaway level; an old file has none', () => {
    const dots = drainDots([{ kind: 'wc', at: [1, 2, 0.32], level: 'EG' }, { kind: 'dusche', at: [3, 4, 2.72], level: 'OG' }]);
    expect(dots.map((d) => d.level)).toEqual(['base', 'og']);
    expect(dots[0].at).toEqual([1, 0.32, -2]);
    expect(dots[1].kind).toBe('dusche');
    expect(drainDots(undefined)).toEqual([]);
  });
});

describe('looks per layer (#148)', () => {
  const LIST = [
    { key: 'haus', title: 'Haus', default: 'skizze', looks: ['skizze', 'massen', 'detail'] },
    { key: 'moebel', title: 'Möbel', default: 'aus', looks: ['skizze', 'massen', 'detail'] },
  ];

  it('layerList is extras.layers; an old plan version falls back to Haus, plus Möbel when nodes are marked furniture', () => {
    expect(layerList({ layers: LIST }, [])).toEqual(LIST);
    const fb = layerList({}, [{ collection: 'EG' }, { collection: 'EG', furniture: true }]);
    expect(fb.map((l) => l.key)).toEqual(['haus', 'moebel']);
    expect(fb[0]).toMatchObject({ default: 'skizze', looks: ['skizze', 'massen', 'detail'] });
    expect(fb[1].default).toBe('aus');
    expect(layerList({}, [{ collection: 'EG' }]).map((l) => l.key)).toEqual(['haus']);
    expect(layerList(undefined, undefined).map((l) => l.key)).toEqual(['haus']);
  });

  it("lookOf is the layer's look in the state, else its default", () => {
    expect(lookOf(LIST[0], { haus: 'detail' })).toBe('detail');
    expect(lookOf(LIST[0], {})).toBe('skizze');
    expect(lookOf(LIST[1], {})).toBe('aus');
  });

  it('shown: not Aus; inkShown: Skizze and Massenmodell only; envLook: the Haus look; furnished: Möbel not Aus', () => {
    expect(['aus', 'skizze', 'massen', 'detail', 'ein'].map(shown)).toEqual([false, true, true, true, true]);
    expect(['aus', 'skizze', 'massen', 'detail', 'ein'].map(inkShown)).toEqual([false, true, true, false, false]);
    expect(envLook({ haus: 'massen', moebel: 'detail' })).toBe('massen');
    expect(envLook({ haus: 'aus' })).toBe('aus');
    expect(envLook({})).toBe('skizze');
    expect(furnished({ moebel: 'detail' })).toBe(true);
    expect(furnished({ moebel: 'aus' })).toBe(false);
    expect(furnished({})).toBe(false);
  });

  it('environment: the garden follows the Haus look (none when Aus), the fire Einbauten Detail, dusk only Abend with Haus Detail', () => {
    const env = (looks, sun = 0) => environment({ haus: 'skizze', einbauten: 'skizze', ...looks }, sun);
    expect(env({}).garden).toEqual({ sketch: 1, massing: 0, detail: 0 });
    expect(env({ haus: 'massen' }).garden).toEqual({ sketch: 0, massing: 1, detail: 0 });
    expect(env({ haus: 'detail' }).garden).toEqual({ sketch: 0, massing: 0, detail: 1 });
    expect(env({ haus: 'aus' }).garden).toBeNull();
    expect(env({ einbauten: 'detail' }).fire).toBe(true);
    expect(env({ haus: 'detail', einbauten: 'massen' }).fire).toBe(false);
    expect(environment({ haus: 'detail' }, 0).fire).toBe(true);           // an old plan version has no Einbauten: the Haus look decides
    expect(env({ haus: 'detail' }, 1).dusk).toBe(1);
    expect(env({ haus: 'detail' }, 0).dusk).toBe(0);
    expect(env({ haus: 'massen' }, 1).dusk).toBe(0);                      // Abend is chosen but only Detail shows it
    expect(env({ haus: 'massen' }, 1).light).toBe(false);
    expect(env({ haus: 'detail' }, 0).light).toBe(true);
  });
});

describe('the Rundgang preset (#148)', () => {
  const LIST = [
    { key: 'haus', default: 'skizze', looks: ['skizze', 'massen', 'detail'] },
    { key: 'moebel', default: 'aus', looks: ['skizze', 'massen', 'detail'] },
    { key: 'wasser', default: 'aus', looks: ['ein'] },
  ];
  it('every layer with a Detail look goes to Detail, the others (Wasser) stay as the user had them', () => {
    expect(tourLooks(LIST, { haus: 'aus', moebel: 'massen', wasser: 'ein' })).toEqual({ haus: 'detail', moebel: 'detail', wasser: 'ein' });
    expect(tourLooks(LIST, {})).toEqual({ haus: 'detail', moebel: 'detail' });
  });
});
