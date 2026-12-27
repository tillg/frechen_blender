import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { openableLeaves, splitLeaves } from './openable.js';
import { createClicks, swingingNodes } from './slides.js';

// a wall quad (triangles 0..1) and a 1 x 1 sash (2..3) in the plane z = 0, hinged at x = 0
function model() {
  const quad = (x0, x1, y0, y1) => [x0, y0, 0, x1, y0, 0, x1, y1, 0, x0, y1, 0];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([...quad(2, 4, 0, 1), ...quad(0, 1, 0, 1)], 3));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array([0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]), 1));
  g.userData.leaves = [[0, 6, 6]];
  const mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }));
  mesh.name = 'W';
  mesh.updateMatrixWorld(true);
  const meshes = [mesh];
  return { mesh, meshes, leaves: openableLeaves({ byName: { W: mesh }, extras: { openable: [{ node: 'W', opening: 'w', hinge: [0, 0, 0], turn: Math.PI / 2, shut: true }] } },
    () => meshes, (_, __, m) => meshes.push(m)) };
}
const shoot = (meshes, x, y) => {
  meshes[0].updateMatrixWorld(true);
  const r = new THREE.Raycaster(new THREE.Vector3(x, y, 5), new THREE.Vector3(0, 0, -1));
  return [r.ray, r.intersectObjects(meshes, false)[0]];
};

describe('openable leaves', () => {
  it('a click opens the leaf about its hinge, a click through the open window shuts it', () => {
    const { meshes, leaves } = model();
    expect(leaves.pick(...shoot(meshes, 3, 0.5))).toBe(null);              // the wall
    expect(leaves.pick(...shoot(meshes, 0.5, 0.5))).toBe(0);
    leaves.toggle(0, 10);
    expect(leaves.update(10.5)).toBe(true);
    expect(leaves.state().w).toBeGreaterThan(0);
    leaves.update(20);
    expect(leaves.state()).toEqual({ w: 1 });
    expect(leaves.update(21)).toBe(false);                                 // at rest: nothing to draw
    const [ray, hit] = shoot(meshes, 0.5, 0.5);
    expect(hit).toBe(undefined);                                           // the opening is free
    expect(leaves.pick(ray, hit)).toBe(0);
    leaves.toggle(0, 30);
    leaves.update(40);
    expect(leaves.state()).toEqual({ w: 0 });
    expect(shoot(meshes, 0.5, 0.5)[1].object.userData.leaf).toBe(0);       // shut again, hit as its own mesh
  });
  it('a Rundgang gets it back as built', () => {
    const { leaves } = model();
    leaves.toggle(0, 0); leaves.update(5);
    leaves.release();
    expect(leaves.update(6)).toBe(true);
    expect(leaves.state()).toEqual({ w: 0 });
  });
  it('splits a geometry into the rest and its leaves; an old version without leaves has none', () => {
    const { mesh } = model(), { rest, parts } = splitLeaves(mesh.geometry);
    expect([...rest.index.array]).toEqual([0, 1, 2, 0, 2, 3]);
    expect([...parts[0][1].index.array]).toEqual([4, 5, 6, 4, 6, 7]);
    expect(openableLeaves({ byName: {}, extras: {} }, () => []).leaves).toEqual([]);
  });
});

describe('clicked doors that also move on their own', () => {
  it('a click takes over from the clock and stays', () => {
    const c = createClicks(1);
    expect(c.at('d', 0, 0.3)).toBe(0.3);
    c.toggle('d', 0, 0);
    expect(c.at('d', 5, 0.3)).toBe(1);
    c.toggle('d', 5);
    expect(c.at('d', 9, 0.3)).toBe(0);
    c.clear();
    expect(c.at('d', 9, 0.3)).toBe(0.3);
  });
  it('works with Möbel off, and release() gives the door back', () => {
    const o = new THREE.Object3D();
    o.name = 'EG_X'; o.userData.swing = 1;
    const s = swingingNodes([o], () => 0);
    s.toggle(o, 0);
    s.update(2, false);
    expect(s.state().EG_X.pos).toBe(1);
    s.update(50, true);
    expect(s.state().EG_X.pos).toBe(1);
    s.release();
    s.update(51, false);
    expect(s.state().EG_X.pos).toBe(0);
  });
});
