import { describe, expect, it } from 'vitest';
import { placementKey, roomDimVisible } from './roomdims.js';

const S = { on: true, touring: false, hires: false, plan: null, cut: 'all' };

describe('roomDimVisible (the switch Maße, issue #68)', () => {
  it('off: nothing', () => {
    expect(roomDimVisible('EG', { ...S, on: false })).toBe(false);
  });
  it('on: both storeys, the OG goes with the cutaway of the OG', () => {
    for (const cut of ['all', 'noroof']) for (const st of ['EG', 'OG']) expect(roomDimVisible(st, { ...S, cut })).toBe(true);
    expect(roomDimVisible('EG', { ...S, cut: 'eg' })).toBe(true);
    expect(roomDimVisible('OG', { ...S, cut: 'eg' })).toBe(false);
  });
  it('never in a route, the film capture or on a plan sheet', () => {
    for (const k of [{ touring: true }, { hires: true }, { plan: 'eg' }]) expect(roomDimVisible('EG', { ...S, ...k })).toBe(false);
  });
});

describe('placementKey (when the labels are placed again)', () => {
  const cam = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 5, 6, 7, 1, 1, 1];
  const A = { ...S, furnished: false, motion: false, size: '1280x720' };
  it('stays the same while nothing changed, so the rays are not cast again', () => {
    expect(placementKey(cam, A)).toBe(placementKey([...cam], { ...A }));
  });
  it('changes with the camera, Möbel on (furnished), the cutaway, the switch and the window', () => {
    const k = placementKey(cam, A);
    for (const [a, b] of [[cam.map((v, i) => (i === 12 ? 9 : v)), A], [cam, { ...A, furnished: true }], [cam, { ...A, cut: 'eg' }],
      [cam, { ...A, on: false }], [cam, { ...A, size: '800x600' }]]) expect(placementKey(a, b)).not.toBe(k);
  });
  it('is new on every frame while a door or leaf moves', () => {
    const m = { ...A, motion: true };
    expect(placementKey(cam, m)).not.toBe(placementKey(cam, m));
  });
});
