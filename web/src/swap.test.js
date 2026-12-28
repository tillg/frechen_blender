import { test, expect } from 'vitest';
import * as THREE from 'three';
import { swapGroups } from './swap.js';

const obj = (name, ud) => Object.assign(new THREE.Group(), { name, userData: ud });

test('one side of a group is shown, a swap shows the other; objects outside any group always', () => {
  const a = obj('EG_Tisch', { swap: 'Esstisch', swap_alt: false }), b = obj('EG_Tisch_Gross', { swap: 'Esstisch', swap_alt: true });
  const c = obj('EG_Moebel', {}), mesh = new THREE.Mesh();
  b.add(mesh);
  const S = swapGroups([a, b, c]);
  expect([S.shown(a), S.shown(b), S.shown(c)]).toEqual([true, false, true]);
  expect(S.groupOf(mesh)).toBe('Esstisch');
  expect(S.groupOf(c)).toBe(null);
  S.swap('Esstisch');
  expect([S.shown(a), S.shown(b), S.shown(c)]).toEqual([false, true, true]);
});

test('a group can be set to a side; one chosen in a menu does not swap on a click', () => {
  const a = obj('OG_Verschlag', { swap: 'bruestung', swap_alt: false }), b = obj('OG_Verschlag_Glas', { swap: 'bruestung', swap_alt: true });
  const t = obj('EG_Tisch', { swap: 'Esstisch', swap_alt: false });
  const S = swapGroups([a, b, t], ['bruestung']);
  expect(S.groupOf(a)).toBeNull();
  expect(S.groupOf(t)).toBe('Esstisch');
  S.set('bruestung', true);
  expect([a, b, t].map(S.shown)).toEqual([false, true, true]);
  S.set('bruestung', false);
  expect([a, b, t].map(S.shown)).toEqual([true, false, true]);
});
