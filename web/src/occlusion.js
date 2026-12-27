// A fast "is anything between these two points?" for the room dimensions (roomdims.js): the occluding
// meshes are baked once into world-space triangles in chunks with a bounding box each, and a query is a
// slab test per chunk and a triangle test (any hit ends it) only in the boxes the ray crosses. three.js'
// Raycaster tests every triangle of a mesh and collects all hits: with 40 000 triangles and a thousand
// rays per placement that took 80 … 600 ms. Meshes that move (a swinging door) are not baked: the
// caller tests those with a Raycaster.
import * as THREE from 'three';

const CHUNK = 24;                                          // triangles per bounding box

// objects: top-level objects (their visibility decides); returns { blocked(from, to): boolean } for the
// visible ones, from/to THREE.Vector3. moved(leaf): has an openable leaf (geometry.userData.leaves, openable.js) left its
// place? Its triangles are chunks of their own, passed over while it has.
export function createOcclusion(objects, moved = () => false) {
  const chunks = [];
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  for (const owner of objects) {
    owner.updateWorldMatrix(true, true);
    owner.traverse((m) => {
      if (!m.isMesh) return;
      const pos = m.geometry.attributes.position, idx = m.geometry.index;
      const n = idx ? idx.count / 3 : pos.count / 3;
      const leaves = [...m.geometry.userData.leaves ?? []].sort((p, q) => p[1] - q[1]).map(([leaf, first, count]) => [leaf, first / 3, (first + count) / 3]);
      for (let t0 = 0, k; t0 < n; t0 += k) {
        const next = leaves.find(([, , end]) => end > t0), leaf = next && next[1] <= t0 ? next[0] : undefined;
        k = Math.min(CHUNK, (leaf !== undefined ? next[2] : next ? next[1] : n) - t0);
        const tris = new Float32Array(9 * k);
        const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
        for (let t = 0; t < k; t++) {
          for (const [j, v] of [a, b, c].entries()) {
            const i = idx ? idx.getX((t0 + t) * 3 + j) : (t0 + t) * 3 + j;
            v.fromBufferAttribute(pos, i).applyMatrix4(m.matrixWorld);
            tris.set([v.x, v.y, v.z], 9 * t + 3 * j);
            for (let d = 0; d < 3; d++) { min[d] = Math.min(min[d], v.getComponent(d)); max[d] = Math.max(max[d], v.getComponent(d)); }
          }
        }
        chunks.push({ owner, leaf, min, max, tris });
      }
    });
  }
  const o = [0, 0, 0], r = [0, 0, 0];
  function blocked(from, to, margin = 0.05) {
    const len = from.distanceTo(to), far = len - margin;
    o[0] = from.x; o[1] = from.y; o[2] = from.z;
    r[0] = (to.x - from.x) / len; r[1] = (to.y - from.y) / len; r[2] = (to.z - from.z) / len;
    for (const ch of chunks) {
      if (!ch.owner.visible || (ch.leaf !== undefined && moved(ch.leaf))) continue;
      let t0 = 0, t1 = far;                                // slab test against the chunk's box
      for (let d = 0; d < 3 && t0 <= t1; d++) {
        if (Math.abs(r[d]) < 1e-12) { if (o[d] < ch.min[d] || o[d] > ch.max[d]) t1 = -1; continue; }
        let u = (ch.min[d] - o[d]) / r[d], w = (ch.max[d] - o[d]) / r[d];
        if (u > w) [u, w] = [w, u];
        t0 = Math.max(t0, u); t1 = Math.min(t1, w);
      }
      if (t0 > t1) continue;
      const T = ch.tris;
      for (let i = 0; i < T.length; i += 9) {              // Möller-Trumbore, both sides
        const e1x = T[i + 3] - T[i], e1y = T[i + 4] - T[i + 1], e1z = T[i + 5] - T[i + 2];
        const e2x = T[i + 6] - T[i], e2y = T[i + 7] - T[i + 1], e2z = T[i + 8] - T[i + 2];
        const px = r[1] * e2z - r[2] * e2y, py = r[2] * e2x - r[0] * e2z, pz = r[0] * e2y - r[1] * e2x;
        const det = e1x * px + e1y * py + e1z * pz;
        if (Math.abs(det) < 1e-12) continue;
        const tx = o[0] - T[i], ty = o[1] - T[i + 1], tz = o[2] - T[i + 2];
        const u = (tx * px + ty * py + tz * pz) / det;
        if (u < 0 || u > 1) continue;
        const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x;
        const v = (r[0] * qx + r[1] * qy + r[2] * qz) / det;
        if (v < 0 || u + v > 1) continue;
        const t = (e2x * qx + e2y * qy + e2z * qz) / det;
        if (t > 1e-6 && t < far) return true;
      }
    }
    return false;
  }
  return { blocked, chunks: chunks.length };
}
