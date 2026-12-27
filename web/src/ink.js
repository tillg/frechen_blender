// Skizze: ink edge lines (EdgesGeometry, 30°), merged into one LineSegments per collection, cutaway
// level (so "Nur EG" can hide the OG balconies' lines) and layer (#148: a layer's switch hides its lines).
// SMOOTH objects (pebbles, lamps) get none: they would turn into ink noise; furniture only on demand (addFurniture).
import * as THREE from 'three/webgpu';
import { cutLevel } from './blueprint.js';
import { layerOf } from './layers.js';
import { splitLeaves } from './openable.js';

export const INK = 0x2b2926;

export function inkLines(bp) {
  bp.root.updateMatrixWorld(true);
  const material = new THREE.LineBasicNodeMaterial({ color: INK, transparent: true, depthWrite: false });
  const group = new THREE.Group(), sources = [];
  const leaves = new Map();                                // openable leaf -> where its lines lie in the baked ones: [{ lines, start, count }]
  const followers = [];                                    // lines of an object that moves (a swinging or sliding door)
  const lineObject = (pos, name, userData) => {
    const geo = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const lines = new THREE.LineSegments(geo, material);
    lines.name = name;
    lines.userData = userData;
    group.add(lines);
    return lines;
  };
  const edgesOf = (geometry, matrix) => {
    const e = new THREE.EdgesGeometry(geometry, 30).applyMatrix4(matrix), a = e.attributes.position.array;
    e.dispose();
    return a;
  };
  // the lines of the objects `wanted` picks, one LineSegments per collection, level and layer
  function add(wanted) {
    const perCollection = {};
    for (const obj of bp.objects) {
      if (obj.userData.smooth || obj.userData.hidden || !wanted(obj)) continue;
      sources.push(obj.name);
      if (obj.userData.swing || obj.userData.slide) {      // lines of its own, in the object's frame
        const inv = obj.matrixWorld.clone().invert(), own = [];
        obj.traverse((m) => m.isMesh && own.push(...edgesOf(m.geometry, inv.clone().multiply(m.matrixWorld))));
        const lines = lineObject(new Float32Array(own), 'Ink_' + obj.name,
          { collection: obj.userData.collection, level: cutLevel(obj), layer: layerOf(obj.userData) });
        lines.matrixAutoUpdate = false;
        followers.push([lines, obj]);
        continue;
      }
      obj.traverse((m) => {
        if (!m.isMesh) return;
        const swap = obj.userData.swap ? obj.userData.swap + (obj.userData.swap_alt ? '-alt' : '') : '';   // a swap alternative apart (#131)
        const into = perCollection[[obj.userData.collection, cutLevel(obj), layerOf(obj.userData) ?? '', swap].join(':')] ??= [];
        const { rest, parts } = splitLeaves(m.geometry);
        into.push({ a: edgesOf(rest, m.matrixWorld) });
        for (const [leaf, geo] of parts) into.push({ a: edgesOf(geo, m.matrixWorld), leaf });
      });
    }
    for (const [key, arrays] of Object.entries(perCollection)) {
      const [collection, level, layer, swap] = key.split(':');
      const pos = new Float32Array(arrays.reduce((n, { a }) => n + a.length, 0));
      const lines = lineObject(pos, ['Ink', collection, level, swap].filter(Boolean).join('_'), { collection, level, layer: layer || null });
      arrays.reduce((off, { a, leaf }) => {
        pos.set(a, off);
        if (leaf !== undefined) leaves.set(leaf, [...(leaves.get(leaf) ?? []), { lines, start: off, count: a.length }]);
        return off + a.length;
      }, 0);
      if (swap) Object.assign(lines.userData, { swap: swap.replace(/-alt$/, ''), swap_alt: swap.endsWith('-alt') });   // as swaps.shown() reads it
    }
  }
  add((obj) => !obj.userData.furniture);
  // the furniture's lines (layer Möbel, #148) only when it is shown below Eingerichtet: not built unless asked
  let furniture = false;
  const addFurniture = () => { if (!furniture) { furniture = true; add((obj) => obj.userData.furniture); } };
  // an openable leaf's lines taken out of the baked ones: line objects of their own at the hinge (world), to be turned
  function cutLeaf(leaf, hinge) {
    const out = (leaves.get(leaf) ?? []).map(({ lines, start, count }) => {
      const base = lines.geometry.attributes.position, own = base.array.slice(start, start + count);
      base.array.fill(0, start, start + count);
      base.needsUpdate = true;
      const l = lineObject(own, 'Ink_leaf_' + leaf, { ...lines.userData });
      l.geometry.translate(-hinge.x, -hinge.y, -hinge.z);
      l.position.copy(hinge);
      return l;
    });
    leaves.delete(leaf);
    return out;
  }
  const follow = () => { for (const [l, obj] of followers) { obj.updateMatrix(); l.matrix.copy(obj.matrix); l.matrixWorldNeedsUpdate = true; } };
  follow();
  return { group, sources, addFurniture, cutLeaf, follow };
}
