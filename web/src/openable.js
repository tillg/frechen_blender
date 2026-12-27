// The windows and doors a click opens and closes (code/house_core.py OPENABLE): scene.extras.openable lists the leaves
// ({ node, opening, hinge [x, y, z] in the node's frame, turn (radians about the vertical), shut: built shut? }), a primitive's
// extras.leaves (in geometry.userData) where their triangles lie in its index: [leaf, first, count]. A leaf stays part
// of its object's mesh until it is first clicked; then it is cut out and turns about its hinge with the leaves of its opening.
import * as THREE from 'three';
import { createClicks } from './slides.js';

const part = (geometry, index) => {
  const g = new THREE.BufferGeometry();
  for (const [k, a] of Object.entries(geometry.attributes)) g.setAttribute(k, a);    // shared, only the index is its own
  return g.setIndex(new THREE.BufferAttribute(index, 1));
};
const cutOut = (geometry, start, count) => part(geometry, geometry.index.array.slice(start, start + count));

// a geometry without its leaves, and each leaf's own: { rest, parts: [[leaf, geometry]] }
export function splitLeaves(geometry) {
  const spans = geometry.userData.leaves ?? [];
  if (!spans.length) return { rest: geometry, parts: [] };
  const index = geometry.index.array.slice();
  for (const [, start, count] of spans) index.fill(0, start, start + count);
  return { rest: part(geometry, index.filter((v, i) => { const t = i - i % 3; return !(index[t] === index[t + 1] && index[t] === index[t + 2]); })),
    parts: spans.map(([leaf, start, count]) => [leaf, cutOut(geometry, start, count)]) };
}

// bp: the loaded blueprint; meshesOf(node): the node's meshes; added(node, from, mesh): a leaf's mesh was cut out of
// `from`; ink: ink.js' lines (cutLeaf), optional.
export function openableLeaves(bp, meshesOf, added = () => {}, ink = null) {
  const leaves = (bp.extras.openable ?? []).map((l) => ({ ...l, obj: bp.byName[l.node] }));
  const clicks = createClicks(), cut = new Map();          // leaf -> { pivot, lines, box (world, as built) }
  const pos = {};                                          // opening -> 0 as built .. 1, of the clicked ones
  const at = (k) => pos[leaves[k].opening] ?? 0;

  function extract(k) {
    const l = leaves[k], pivot = new THREE.Group(), hinge = new THREE.Vector3().fromArray(l.hinge);
    pivot.position.copy(hinge);
    l.obj.add(pivot);
    for (const m of [...meshesOf(l.obj)]) {
      for (const [, start, count] of (m.geometry.userData.leaves ?? []).filter(([leaf]) => leaf === k)) {
        const mesh = new THREE.Mesh(cutOut(m.geometry, start, count), m.material);
        mesh.position.copy(hinge).negate();
        mesh.userData.leaf = k;
        Object.assign(mesh, { castShadow: m.castShadow, receiveShadow: m.receiveShadow });
        pivot.add(mesh);
        m.geometry.index.array.fill(0, start, start + count);           // degenerate: neither drawn nor hit
        m.geometry.index.needsUpdate = true;
        added(l.obj, m, mesh);
      }
    }
    l.obj.updateWorldMatrix(true, true);
    const box = new THREE.Box3(), v = new THREE.Vector3();             // of its own triangles: the vertices are shared
    for (const mesh of pivot.children) for (const i of mesh.geometry.index.array) box.expandByPoint(v.fromBufferAttribute(mesh.geometry.attributes.position, i).applyMatrix4(mesh.matrixWorld));
    cut.set(k, { pivot, box, lines: ink?.cutLeaf(k, pivot.getWorldPosition(new THREE.Vector3())) ?? [] });
  }

  return {
    leaves,
    // the leaf under the click: the one hit, or an open window whose opening the ray passes before it hits anything
    pick(ray, hit, seen = () => true) {
      let near = null, d = hit ? hit.distance : Infinity;
      for (const [k, { box, pivot }] of cut) {
        const p = leaves[k].shut && at(k) > 0.5 && seen(pivot) && ray.intersectBox(box, new THREE.Vector3());
        if (p && p.distanceTo(ray.origin) < d) { near = k; d = p.distanceTo(ray.origin); }
      }
      if (near !== null || !hit) return near;
      if (hit.object.userData.leaf !== undefined) return hit.object.userData.leaf;
      const i = hit.faceIndex * 3;
      return hit.object.geometry.userData.leaves?.find(([, start, count]) => i >= start && i < start + count)?.[0] ?? null;
    },
    toggle(k, t) {
      const { opening } = leaves[k];
      leaves.forEach((l, i) => { if (l.opening === opening && !cut.has(i)) extract(i); });
      clicks.toggle(opening, t);
      pos[opening] ??= 0;
    },
    moved: (k) => at(k) > 0,                                 // no longer where it was built (occlusion.js)
    release: clicks.clear,                                   // as built again (a Rundgang)
    update(t) {                                              // says whether any moved
      let moved = false;
      for (const o of Object.keys(pos)) { const p = clicks.at(o, t); if (p !== pos[o]) { pos[o] = p; moved = true; } }
      if (moved) for (const [k, { pivot, lines }] of cut) for (const o of [pivot, ...lines]) o.rotation.y = leaves[k].turn * at(k);
      return moved;
    },
    state: () => ({ ...pos }),
  };
}
