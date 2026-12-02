// Dimension lines of the core (scene extras "dims" of a sub-model, "room_dims" of the house): a line
// between two points with an end tick at each end, and a label with the length. Shared by the
// sub-model pages (submodel.js) and the house viewer's switch "Maße" (roomdims.js).
import * as THREE from 'three/webgpu';

export const DIM_COLOR = 0x5a6f86;

// the line segments of the dimension a-b (three.js points) as a flat position list: the line and a
// tick across each end (up on a horizontal line, sideways on a vertical one)
export function dimSegments(a, b) {
  const tick = a.y === b.y ? new THREE.Vector3(0, 0.04, 0) : new THREE.Vector3(0.03, 0, 0.03);
  const pos = [];
  for (const [u, v] of [[a, b], [a.clone().sub(tick), a.clone().add(tick)], [b.clone().sub(tick), b.clone().add(tick)]]) pos.push(...u, ...v);
  return pos;
}

// the label element, class dim (styled by the sub-model page) or the one given; a length the core marks
// "angenommen" is set apart
export function dimLabel(text, cls = 'dim') {
  const div = document.createElement('div');
  div.className = cls + (text.includes('angenommen') ? ' assumed' : '');
  div.textContent = text;
  return div;
}

// Keeps the labels of a sub-model page clear of the menu (#116): after the labels are drawn, a label (element) that
// lies under one of the blocker boxes (elements: toolbar, title box) is moved down below it when that is at most
// MAX_SHIFT px, otherwise hidden. Runs every frame, so it follows the camera.
const MAX_SHIFT = 60;
export function clearOfBlockers(elements, blockers) {
  for (const e of elements) { e.style.translate = ''; e.style.visibility = ''; }
  const boxes = blockers.map((b) => b.getBoundingClientRect());
  const rects = elements.map((e) => (e.style.display === 'none' ? null : e.getBoundingClientRect()));
  elements.forEach((e, i) => {
    let r = rects[i], dy = 0;
    for (const b of boxes) {
      if (!r || r.left >= b.right || b.left >= r.right || r.top + dy >= b.bottom || b.top >= r.bottom + dy) continue;
      dy = b.bottom + 2 - r.top;
    }
    if (dy > MAX_SHIFT) e.style.visibility = 'hidden';
    else if (dy) e.style.translate = `0 ${dy}px`;
  });
}
