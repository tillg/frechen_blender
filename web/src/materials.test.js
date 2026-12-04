// @vitest-environment happy-dom
import { test, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { uniform } from 'three/tsl';
import { makeMaterials, makeLookSet, lookSets, LOOK_UNIFORMS, setReflections, srgbToLinear } from './materials.js';

const buf = readFileSync('public/frechenlehen.glb');
const json = JSON.parse(buf.subarray(20, 20 + buf.readUInt32LE(12)).toString());
const u = { uPaper: uniform(0), uDetail: uniform(1) };
const mats = makeMaterials(json.materials.map((m) => ({ name: m.name, extras: m.extras })), u);

test('every material in the GLB gets a node material of its kind', () => {
  expect(Object.keys(mats).sort()).toEqual(json.materials.map((m) => m.name).sort());
  for (const m of Object.values(mats)) {
    expect(m.isNodeMaterial).toBe(true);
    expect(['plain', 'wood', 'speck']).toContain(m.userData.kind);
  }
});

const defs = json.materials.map((m) => ({ name: m.name, extras: m.extras }));

test('FL_Glas is transparent', () => {
  expect(mats.FL_Glas.transparent).toBe(true);
});

test('look sets: one call per look, fixed uniforms: Skizze paper 1 / detail 0, Massenmodell 0 / 0, Detail 0 / 1', () => {
  expect(LOOK_UNIFORMS).toEqual({ skizze: { paper: 1, detail: 0 }, massen: { paper: 0, detail: 0 }, detail: { paper: 0, detail: 1 } });
  for (const [look, want] of Object.entries(LOOK_UNIFORMS)) {
    const set = makeLookSet(defs, look, {});
    expect(Object.keys(set).sort()).toEqual(json.materials.map((m) => m.name).sort());
    for (const m of Object.values(set)) {
      expect(m.userData.look).toBe(look);
      expect(m.userData.uPaper.value).toBe(want.paper);
      expect(m.userData.uDetail.value).toBe(want.detail);
    }
  }
  expect(() => makeLookSet(defs, 'aus', {})).toThrow();
});

test('look sets: glass writes depth (windows hide the interior) except in the Detail set', () => {
  for (const look of ['skizze', 'massen']) expect(makeLookSet(defs, look, {}).FL_Glas.depthWrite).toBe(true);
  expect(makeLookSet(defs, 'detail', {}).FL_Glas.depthWrite).toBe(false);
});

test('lookSets builds a set only on first use and keeps it', () => {
  const uDusk = uniform(0);
  const sets = lookSets(defs, { uDusk });
  const a = sets('detail');
  expect(sets('detail')).toBe(a);
  expect(sets('skizze')).not.toBe(a);
  expect(sets('skizze').FL_Putz).not.toBe(a.FL_Putz);
});

test('look sets share one texture object per image path (one load, not one per look)', () => {
  const paths = new Set(defs.filter((d) => d.extras.image).map((d) => d.extras.image));
  expect(paths.size).toBeGreaterThan(0);
  const sets = lookSets(defs, {});
  const images = (set) => Object.values(set).map((m) => m.userData.image).filter(Boolean);
  const [a, b] = [images(sets('massen')), images(sets('detail'))];
  expect(a.length).toBe(b.length);
  a.forEach((img, i) => expect(b[i]).toBe(img));
  expect(new Set(a).size).toBe(paths.size);
});

test('FL_Feuer is emissive', () => {
  expect(mats.FL_Feuer.userData.emit).toBe(2.0);              // flames (code/fire.py): pure emission now
  expect(mats.FL_Feuer.emissiveNode).toBeTruthy();
});

test('FL_Laden uses the RAL 5014 paint colour', () => {
  const want = [99, 125, 150].map(srgbToLinear);
  mats.FL_Laden.userData.base.slice(0, 3).forEach((v, i) => expect(v).toBeCloseTo(want[i], 6));
});

test('wood and speck materials vary by _rnd, plain ones do not', () => {
  expect(mats.FL_Laerche.userData.usesRnd).toBe(true);
  expect(mats.FL_Granit.userData.usesRnd).toBe(true);
  expect(mats.FL_Putz.userData.usesRnd).toBe(false);
});

test('the lamp filament glows only at dusk (night), the fire always', () => {
  expect(mats.FL_Gluehfaden.userData.night).toBe(true);
  expect(mats.FL_Feuer.userData.night).toBeFalsy();
});

test('fully metallic materials (metal >= 0.5) get the environment to reflect, the rest not', () => {
  const env = { isTexture: true };
  const ms = makeMaterials(json.materials.map((m) => ({ name: m.name, extras: m.extras })), u);
  const metallic = setReflections(ms, env);
  expect(metallic).toContain('FL_Metall');                                  // cup pulls, rings, fittings: black before
  for (const [name, m] of Object.entries(ms)) {
    const metal = json.materials.find((j) => j.name === name).extras.metal ?? 0;
    expect(m.envMap ?? null).toBe(metal >= 0.5 ? env : null);
  }
});
