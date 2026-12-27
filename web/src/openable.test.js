import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { openableLeaves, splitLeaves } from './openable.js';
import { createOcclusion } from './occlusion.js';
import { inkLines } from './ink.js';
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

describe('open leaves, what is behind them and their lines', () => {
  it('a click through two open windows shuts the near one, whichever was opened first', () => {
    const near = model(), far = model();
    far.mesh.name = 'F'; far.mesh.position.z = -3; far.mesh.updateMatrixWorld(true);
    const nodes = { W: near.mesh, F: far.mesh }, meshes = new Map([[near.mesh, [near.mesh]], [far.mesh, [far.mesh]]]);
    far.mesh.geometry.userData.leaves = [[1, 6, 6]];
    const leaf = (node) => ({ node, opening: node, hinge: [0, 0, 0], turn: Math.PI / 2, shut: true });
    const leaves = openableLeaves({ byName: nodes, extras: { openable: [leaf('W'), leaf('F')] } }, (o) => meshes.get(o));
    leaves.toggle(1, 0); leaves.toggle(0, 0); leaves.update(9);
    const ray = new THREE.Ray(new THREE.Vector3(0.5, 0.5, 5), new THREE.Vector3(0, 0, -1));
    expect(leaves.pick(ray, undefined)).toBe(0);
  });
  it('an opened leaf no longer hides what is behind it (Maße), a closed one does', () => {
    const { mesh, leaves } = model(), o = createOcclusion([mesh], leaves.moved);
    const through = (x) => o.blocked(new THREE.Vector3(x, 0.4, 5), new THREE.Vector3(x, 0.4, -5));
    expect([through(0.6), through(3)]).toEqual([true, true]);
    leaves.toggle(0, 0); leaves.update(9);
    expect([through(0.6), through(3)]).toEqual([false, true]);
    leaves.toggle(0, 10); leaves.update(19);
    expect(through(0.6)).toBe(true);
  });
  it('the ink lines leave the baked ones and turn with the leaf; a swinging door takes its own along', () => {
    const { mesh } = model(), root = new THREE.Group(), door = new THREE.Mesh(new THREE.BoxGeometry(1, 2, 0.1));
    mesh.userData = { collection: 'EG' }; door.name = 'EG_D_Tuer'; door.userData = { collection: 'EG', swing: 1 }; door.position.set(5, 0, 0);
    root.add(mesh, door);
    const bp = { root, objects: [mesh, door], byName: { W: mesh }, extras: { openable: [{ node: 'W', opening: 'w', hinge: [0, 0, 0], turn: Math.PI / 2, shut: true }] } };
    const ink = inkLines(bp), baked = ink.group.children.find((l) => l.name === 'Ink_EG_base').geometry.attributes.position;
    const near = () => { let n = 0; for (let i = 0; i < baked.count; i++) if (baked.getX(i) > 0 && baked.getX(i) < 1.5) n++; return n; };   // the sash's own ends at x = 1
    expect(near()).toBeGreaterThan(0);
    const meshes = [mesh], leaves = openableLeaves(bp, () => meshes, (_, __, m) => meshes.push(m), ink);
    leaves.toggle(0, 0); leaves.update(9);
    expect(near()).toBe(0);
    const line = ink.group.children.find((l) => l.name === 'Ink_leaf_0');
    expect(line.rotation.y).toBeCloseTo(Math.PI / 2);
    door.rotation.y = 1; ink.follow();
    const own = ink.group.children.find((l) => l.name === 'Ink_EG_D_Tuer');
    expect(new THREE.Vector3(0, 0, 0).applyMatrix4(own.matrix).x).toBeCloseTo(5);
    expect(new THREE.Euler().setFromRotationMatrix(own.matrix).y).toBeCloseTo(1);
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
