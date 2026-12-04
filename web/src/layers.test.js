import { describe, expect, it } from 'vitest';
import { drainDots, envLook, furnished, inkShown, layerList, layerOf, layerShown, lookOf, shown } from './layers.js';

describe('layers (#148)', () => {
  it('the exported layer wins; an old plan version falls back: furniture -> moebel, surroundings -> none, else haus', () => {
    expect(layerOf({ layer: 'einbauten', collection: 'EG' })).toBe('einbauten');
    expect(layerOf({ furniture: true, collection: 'EG' })).toBe('moebel');
    expect(layerOf({ collection: 'EG' })).toBe('haus');
    expect(layerOf({ collection: 'Dach' })).toBe('haus');
    expect(layerOf({ collection: 'Umgebung' })).toBeNull();
  });

  it('by default (no switch touched) only the stage decides: furniture in Eingerichtet, the rest always', () => {
    const state = { haus: true, einbauten: true, moebel: null, wasser: false };
    expect(layerShown('haus', state, false)).toBe(true);
    expect(layerShown('einbauten', state, false)).toBe(true);
    expect(layerShown('moebel', state, false)).toBe(false);
    expect(layerShown('moebel', state, true)).toBe(true);
    expect(layerShown(null, state, false)).toBe(true);
  });

  it('a switch overrides the stage: Möbel on below Eingerichtet, off in it; Haus off hides the house, not the surroundings', () => {
    expect(layerShown('moebel', { moebel: true }, false)).toBe(true);
    expect(layerShown('moebel', { moebel: false }, true)).toBe(false);
    expect(layerShown('haus', { haus: false }, true)).toBe(false);
    expect(layerShown('einbauten', { haus: false, einbauten: true }, true)).toBe(true);
    expect(layerShown(null, { haus: false, einbauten: false, moebel: false }, true)).toBe(true);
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
});
