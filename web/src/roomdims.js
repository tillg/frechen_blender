// The room dimensions of the house viewer (issue #68): the switch "Maße" shows, for every room of
// scene.extras.room_dims (code/house_core.py), its width (E-W) and depth (N-S) as a line on the floor
// with end ticks and the number in cm (dimlines.js). The line is drawn twice: solid and depth-tested (so
// a wall or the furniture hides it as it hides the floor) and, faint and without depth test, over everything
// in its way (so it stays readable under a bed or table). A dimension shows only while no wall, ceiling
// or roof is between the eye and its label point (a ray, as for the Vorlagen markers), so none shows
// through the house from outside or from the storey above. A version frozen before #68 has none (the
// switch is disabled).
import * as THREE from 'three/webgpu';
import { dimLabel, dimSegments, placeLabels } from './dimlines.js';
import { blocked } from './markers.js';
import { createOcclusion } from './occlusion.js';

// Is a dimension of `storey` ('EG' | 'OG') shown? s: { on, touring, hires, plan, cut ('all' | 'noroof' |
// 'eg') }. Never in a route, the film capture or on a plan sheet; the OG's go with the OG's cutaway.
export function roomDimVisible(storey, s) {
  if (!s.on || s.touring || s.hires || s.plan) return false;
  return !(storey === 'OG' && s.cut === 'eg');
}

// the key of a placement: everything the labels' places depend on. A new key (or motion: a door or leaf is
// moving, which can open or close a line of sight) means the search runs again; else it is skipped.
export const placementKey = (cam, s) => [...cam, s.on, s.touring, s.hires, s.plan, s.cut, s.furnished, s.size, s.marks,
  s.motion ? Math.random() : ''].join();

// bp: the loaded blueprint; yup: model -> three.js coords; moving: objects that move (their occlusion is not baked); leafMoved(leaf): openable.js moved(). Returns available (the file has room_dims),
// update(camera, state) (call where a frame is drawn; state as roomDimVisible's plus furnished (Möbel on), motion) and hide().
// What hides a dimension is named by the core (extras.room_dims_occluders), read with a default.
export function createRoomDims(bp, yup, scene, moving = [], leafMoved = undefined) {
  const dims = bp.extras.room_dims ?? [];
  const named = (bp.extras.room_dims_occluders ?? []).map((n) => bp.byName[n]).filter(Boolean);
  const occluders = named.filter((o) => moving.includes(o));          // a swinging door: tested by the Raycaster, as it moves
  const still = createOcclusion(named.filter((o) => !moving.includes(o)), leafMoved);   // the rest: baked, fast
  const color = 0x2f86e0;                                 // brighter than the sub-models' lines: on dark floors
  const solid = new THREE.LineBasicNodeMaterial({ color });
  const ghost = new THREE.LineBasicNodeMaterial({ color, depthTest: false, transparent: true, opacity: 0.3 });
  const ray = new THREE.Raycaster(), v = new THREE.Vector3();
  // a label sits on its line where it is visible: candidates 10 … 90 % along it, nearest the preferred 30 % (E-W) /
  // 70 % (N-S) first, so a room whose preferred spot is behind its near wall still shows; the two labels of a room
  // prefer spots 40 px apart on screen
  const RAISED_BY = 2.2;                                       // a room whose floor is hidden altogether (a small bath seen over its near wall)
                                                          // gets its label up under the ceiling, over the line
  const FRACTIONS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9];
  const items = dims.map(([storey, p0, p1, text], i) => {
    const a = yup(p0), b = yup(p1);
    const geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(dimSegments(a, b), 3));
    const line = new THREE.Group().add(new THREE.LineSegments(geometry, solid), new THREE.LineSegments(geometry, ghost));
    line.children[1].renderOrder = 10;
    line.visible = false;
    scene.add(line);
    const el = dimLabel(text, 'fl-dim');                  // not class dim: that is the sub-model pages' labels
    el.hidden = true;
    el.dataset.room = String(bp.extras.room_dims_room?.[i] ?? i >> 1);   // two lines per PLAN_ROOMS room, then the
    // extra lines (ROOM_DIMS_EXTRA, #131) with their room; an older version has no room_dims_room
    document.body.append(el);
    const first = p0[0] === p1[0] ? 0.7 : 0.3;
    const along = [...FRACTIONS].sort((x, y) => Math.abs(x - first) - Math.abs(y - first));
    const spots = [0, RAISED_BY].flatMap((up) => along.map((t) => a.clone().lerp(b, t).setY(a.y + up)));   // on the floor, else raised
    return { storey, line, el, spots, a, b };
  });
  let last = '';                                          // the view the labels were last placed for
  function update(camera, s) {
    camera.updateMatrixWorld();
    const key = placementKey([...camera.matrixWorld.elements, camera.projectionMatrix.elements[0], camera.projectionMatrix.elements[5]],
      { ...s, size: `${window.innerWidth}x${window.innerHeight}`,
        marks: [...document.querySelectorAll('.fl-vorlage:not([hidden])')].map((e) => e.style.transform).join('|') });   // the links the labels yield to
    if (key === last) return;                             // nothing changed: the search (rays) runs only after a change
    last = key;
    const toScreen = (p) => v.copy(p).project(camera) && ({ x: ((v.x + 1) / 2) * window.innerWidth, y: ((1 - v.y) / 2) * window.innerHeight, on: v.z < 1 && Math.abs(v.x) < 1 && Math.abs(v.y) < 1 });
    const ends = (p) => { const q = toScreen(p); return q.on ? [q.x, q.y] : null; };
    let partner = null;                                      // the room's first label, on screen
    items.forEach((d, i) => {
      let pick = null;
      if (roomDimVisible(d.storey, s)) {
        for (const at of d.spots) {
          const q = toScreen(at);
          if (!q.on || still.blocked(camera.position, at) || blocked(ray, occluders, camera.position, at)) continue;
          pick ??= q;
          if (!(i % 2) || !partner || Math.hypot(q.x - partner.x, q.y - partner.y) >= 40) { pick = q; break; }
        }
      }
      if (!(i % 2)) partner = pick;
      d.line.visible = !!pick;
      d.el.hidden = !pick;
      if (pick) d.el.style.transform = `translate(${pick.x}px, ${pick.y}px) translate(-50%, -50%)`;
    });
    // #120: a label that lies under the toolbar, the title box, the Rundgang bar or a Vorlagen link (they keep their place:
    // the markers are updated before this) moves along its line, else it hides
    const shown = items.filter((d) => !d.el.hidden).map((d) => ({ el: d.el, a: ends(d.a), b: ends(d.b) }));
    const boxes = [...document.querySelectorAll('.fl-tools, .fl-title, .fl-tour, .fl-vorlage')].filter((e) => e.getClientRects().length);
    placeLabels(shown, boxes);
  }
  const hide = () => { last = ''; items.forEach((d) => { d.line.visible = false; d.el.hidden = true; }); }   // a plan sheet covers the 3D view
  return { available: dims.length > 0, update, hide };
}
