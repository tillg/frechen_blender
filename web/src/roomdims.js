// The room dimensions of the house viewer (issue #68): the switch "Maße" shows, for every room of
// scene.extras.room_dims (code/house_core.py), its width (E-W) and depth (N-S) as a line on the floor
// with end ticks and the number in cm (dimlines.js). The line is drawn twice: solid and depth-tested (so
// a wall or the furniture hides it as it hides the floor) and, faint and without depth test, over everything
// in its way (so it stays readable under a bed or table). A dimension shows only while no wall, ceiling
// or roof is between the eye and its label point (a ray, as for the Vorlagen markers), so none shows
// through the house from outside or from the storey above. A version frozen before #68 has none (the
// switch is disabled).
import * as THREE from 'three/webgpu';
import { dimLabel, dimSegments } from './dimlines.js';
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
export const placementKey = (cam, s) => [...cam, s.on, s.touring, s.hires, s.plan, s.cut, s.stage, s.size,
  s.motion ? Math.random() : ''].join();

// bp: the loaded blueprint; yup: model -> three.js coords; moving: objects that move (their occlusion is not baked). Returns available (the file has room_dims),
// update(camera, state) (call where a frame is drawn; state as roomDimVisible's plus stage, motion) and hide().
// What hides a dimension is named by the core (extras.room_dims_occluders), read with a default.
export function createRoomDims(bp, yup, scene, moving = []) {
  const dims = bp.extras.room_dims ?? [];
  const named = (bp.extras.room_dims_occluders ?? []).map((n) => bp.byName[n]).filter(Boolean);
  const occluders = named.filter((o) => moving.includes(o));          // a swinging door: tested by the Raycaster, as it moves
  const still = createOcclusion(named.filter((o) => !moving.includes(o)));   // the rest: baked, fast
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
    el.dataset.room = String(i >> 1);                     // two lines per PLAN_ROOMS room
    document.body.append(el);
    const first = p0[0] === p1[0] ? 0.7 : 0.3;
    const along = [...FRACTIONS].sort((x, y) => Math.abs(x - first) - Math.abs(y - first));
    const spots = [0, RAISED_BY].flatMap((up) => along.map((t) => a.clone().lerp(b, t).setY(a.y + up)));   // on the floor, else raised
    return { storey, line, el, spots };
  });
  let last = '';                                          // the view the labels were last placed for
  function update(camera, s) {
    camera.updateMatrixWorld();
    const key = placementKey([...camera.matrixWorld.elements, camera.projectionMatrix.elements[0], camera.projectionMatrix.elements[5]],
      { ...s, size: `${window.innerWidth}x${window.innerHeight}` });
    if (key === last) return;                             // nothing changed: the search (rays) runs only after a change
    last = key;
    const toScreen = (p) => v.copy(p).project(camera) && ({ x: ((v.x + 1) / 2) * window.innerWidth, y: ((1 - v.y) / 2) * window.innerHeight, on: v.z < 1 && Math.abs(v.x) < 1 && Math.abs(v.y) < 1 });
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
  }
  const hide = () => { last = ''; items.forEach((d) => { d.line.visible = false; d.el.hidden = true; }); }   // a plan sheet covers the 3D view
  return { available: dims.length > 0, update, hide };
}
