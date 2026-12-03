import { describe, expect, it } from 'vitest';
import { drainDots, layerOf, layerShown } from './layers.js';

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
