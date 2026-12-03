// Skizze: ink edge lines (EdgesGeometry, 30°), merged into one LineSegments per collection, cutaway
// level (so "Nur EG" can hide the OG balconies' lines) and layer (#148: a layer's switch hides its lines).
// SMOOTH objects (pebbles, lamps) get none: they would turn into ink noise; furniture only on demand (addFurniture).
import * as THREE from 'three/webgpu';
import { cutLevel } from './blueprint.js';
import { layerOf } from './layers.js';

export const INK = 0x2b2926;

export function inkLines(bp, opacityNode) {
  bp.root.updateMatrixWorld(true);
  const material = new THREE.LineBasicNodeMaterial({ color: INK, transparent: true, depthWrite: false });
  material.opacityNode = opacityNode;
  const group = new THREE.Group(), sources = [];
  // the lines of the objects `wanted` picks, one LineSegments per collection, level and layer
  function add(wanted) {
    const perCollection = {};
    for (const obj of bp.objects) {
      if (obj.userData.smooth || obj.userData.hidden || !wanted(obj)) continue;
      sources.push(obj.name);
      obj.traverse((m) => {
        if (!m.isMesh) return;
        const edges = new THREE.EdgesGeometry(m.geometry, 30).applyMatrix4(m.matrixWorld);
        const swap = obj.userData.swap ? obj.userData.swap + (obj.userData.swap_alt ? '-alt' : '') : '';   // a swap alternative apart (#131)
        (perCollection[[obj.userData.collection, cutLevel(obj), layerOf(obj.userData) ?? '', swap].join(':')] ??= [])
          .push(edges.attributes.position.array);
        edges.dispose();
      });
    }
    for (const [key, arrays] of Object.entries(perCollection)) {
      const [collection, level, layer, swap] = key.split(':');
      const pos = new Float32Array(arrays.reduce((n, a) => n + a.length, 0));
      arrays.reduce((off, a) => (pos.set(a, off), off + a.length), 0);
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      const lines = new THREE.LineSegments(geo, material);
      lines.name = ['Ink', collection, level, swap].filter(Boolean).join('_');
      lines.userData = { collection, level, layer: layer || null };
      if (swap) Object.assign(lines.userData, { swap: swap.replace(/-alt$/, ''), swap_alt: swap.endsWith('-alt') });   // as swaps.shown() reads it
      group.add(lines);
    }
  }
  add((obj) => !obj.userData.furniture);
  // the furniture's lines (layer Möbel, #148) only when it is shown below Eingerichtet: not built unless asked
  let furniture = false;
  const addFurniture = () => { if (!furniture) { furniture = true; add((obj) => obj.userData.furniture); } };
  return { group, sources, addFurniture };
}
