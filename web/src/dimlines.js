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

// Keeps the labels of a sub-model page apart from the menu and from each other (#116, #119). After the labels are
// drawn, the longest dimension first: a label (item {el, a, b}: its element, the line's end points on the screen,
// null when behind the camera) that lies under a blocker box (elements: toolbar, title box) or on a label already
// placed moves to the nearest free spot, slid along its own dimension line, up or down by its height, or (under a
// blocker) down below it; none within reach (MAX_SHIFT px) hides it. Runs every frame, so it follows the camera.
const MAX_SHIFT = 60, GAP = 2;
const clash = (r, q) => r.left < q.right + GAP && q.left < r.right + GAP && r.top < q.bottom + GAP && q.top < r.bottom + GAP;
export function placeLabels(items, blockers) {
  for (const { el } of items) { el.style.translate = ''; el.style.visibility = ''; }
  const fixed = blockers.map((b) => b.getBoundingClientRect());
  const rects = items.map(({ el }) => (el.style.display === 'none' ? null : el.getBoundingClientRect()));
  const len = (it) => (it.a && it.b ? Math.hypot(it.b[0] - it.a[0], it.b[1] - it.a[1]) : 0);
  const placed = [];
  items.map((it, i) => i).sort((p, q) => len(items[q]) - len(items[p])).forEach((i) => {
    const r = rects[i], { el, a, b } = items[i];
    if (!r) return;
    const h = r.height + GAP, free = (dx, dy) => {
      const m = { left: r.left + dx, right: r.right + dx, top: r.top + dy, bottom: r.bottom + dy };
      return ![...fixed, ...placed].some((q) => clash(m, q)) && m;
    };
    const downs = [0, h, -h, ...fixed.map((q) => q.bottom + GAP - r.top)];
    const alongs = a && b ? [0, 0.2, -0.2, 0.35, -0.35].map((t) => [t * (b[0] - a[0]), t * (b[1] - a[1])]) : [[0, 0]];
    const spots = alongs.flatMap(([x, y]) => downs.map((dy) => [x, y + dy])).filter(([x, y]) => Math.abs(x) + Math.abs(y) <= MAX_SHIFT * 2 && Math.abs(y) <= MAX_SHIFT)
      .sort((p, q) => Math.abs(p[0]) + Math.abs(p[1]) - Math.abs(q[0]) - Math.abs(q[1]));
    for (const [dx, dy] of spots) {
      const m = free(dx, dy);
      if (!m) continue;
      placed.push(m);
      if (dx || dy) el.style.translate = `${dx}px ${dy}px`;
      return;
    }
    el.style.visibility = 'hidden';
  });
}
