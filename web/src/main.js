import * as THREE from 'three/webgpu';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { uniform } from 'three/tsl';
import { cutLevel, loadBlueprint } from './blueprint.js';
import { createFire } from './fire.js';
import { createDrains, envLook, environment, furnished, inkShown, layerList, layerOf, shown, tourLooks } from './layers.js';
import { buildGarden, indoors } from './garden.js';
import { inkLines } from './ink.js';
import { createPlanView, PLANS } from './plans.js';
import { createLighting } from './lighting.js';
import { LOOK_UNIFORMS, lookSets, roomEnvironment, setReflections } from './materials.js';
import { createMarkers } from './markers.js';
import { createRoomDims } from './roomdims.js';
import { liftingNodes, slidingNodes, swingingNodes } from './slides.js';
import { swapGroups } from './swap.js';
import { openableLeaves } from './openable.js';
import { createTour, drawDue, LOOK } from './tour.js';
import { createUI } from './ui.js';
import { cleanView, ebenenQuery, FLAGS, flagQuery, flagValue, hasView, initialQuery, read, readEbenen, readVariants, remove, safeStorage, storageKey, variantQuery, write } from './viewstate.js';
import { dataBase, loadVersions, pick, versionHref } from './versions.js';
import './offline.js';

const yup = ([x, y, z]) => new THREE.Vector3(x, z, -y);        // model z-up -> three.js y-up
// ?hires=on: full quality for the film capture, no speed shortcut that changes the picture
const hires = new URLSearchParams(location.search).get('hires') === 'on';

const renderer = new THREE.WebGPURenderer({ antialias: true });
renderer.setPixelRatio(hires ? window.devicePixelRatio : Math.min(window.devicePixelRatio, 1.5));   // Retina: 44 % fewer pixels, barely softer
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;      // soft via shadow.radius
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();

const FOV = 28;                                    // default vertical field of view; ?fov= overrides it
const camera = new THREE.PerspectiveCamera(FOV, window.innerWidth / window.innerHeight, 0.1, 500);
const controls = new OrbitControls(camera, renderer.domElement);
const ORBIT = { maxPolarAngle: Math.PI / 2 - 0.02, enableZoom: true, enablePan: true };
controls.enableDamping = true;
Object.assign(controls, ORBIT);

// the Haus look for what is not a node material (#148): sky, garden. uPaper 1 = Skizze (paper), uDetail 0 = clay,
// 1 = real materials; the node materials have their own per look (materials.js lookSets); uInk: the garden's circles
const uPaper = uniform(1), uDetail = uniform(0), uInk = uniform(1);

// the plan versions (issue #59, ADR-005-JXWL): ?v=<id> shows a frozen version's house and sheets
const VERSIONS = await loadVersions(import.meta.env.BASE_URL), version = pick(VERSIONS, location.search);
const DATA = dataBase(import.meta.env.BASE_URL, version);
const bp = await loadBlueprint(DATA + 'frechenlehen.glb');
// the Standpunkte of code/tour.py; the first, "Von Südosten" (the README view, setup_scene in
// build_house.py), is the opening view, and the sun is aimed at its target
const SPOTS = bp.extras.spots;
camera.position.copy(yup(SPOTS[0].cam));
controls.target.copy(yup(SPOTS[0].at));
controls.update();
const defs = {};
const isHouse = (o) => o.isMesh && o.material.userData.kind;       // not the grass clump
bp.root.traverse((o) => isHouse(o) && (defs[o.material.name] = { name: o.material.name, extras: o.material.userData }));
const lights = createLighting(scene, bp.extras, controls.target.clone(), uDetail, { hires });   // sun fixed on the house
// a material set per look, built when a layer first shows it (#148); the metals' environment map comes with the renderer
const rawSets = lookSets(Object.values(defs), { uDusk: lights.uDusk,
  textureBase: import.meta.env.BASE_URL, onTexture: () => { dirty = true; } });   // screen images (desk)
let envMap = null;
const setsBuilt = new Set();
const setOf = (look) => {
  const set = rawSets(look);
  if (!setsBuilt.has(look)) { setsBuilt.add(look); if (envMap) setReflections(set, envMap); }
  return set;
};
const surfaces = [], matName = new Map(), nodeMeshes = new Map();     // mesh -> its FL_* material's name; node -> its meshes
for (const node of bp.objects) {
  const meshes = [];
  node.traverse((o) => {
    if (!isHouse(o)) return;
    matName.set(o, o.material.name);
    o.castShadow = defs[o.material.name].extras.alpha === undefined;
    o.receiveShadow = true;
    surfaces.push(o);
    meshes.push(o);
  });
  nodeMeshes.set(node, meshes);
}
const ink = inkLines(bp);
const garden = buildGarden(bp, { uPaper, uDetail, uInk });
const fire = createFire(bp.extras);                       // the stoves' fires (code/fire.py)
// the Bad's sliding leaves roll in Eingerichtet, outside the Rundgang (it sees them as built); their
// travel boxes count as in view like the fires
const slides = slidingNodes(bp.objects);
const slideBoxes = slides.nodes.map((n) => new THREE.Box3().setFromObject(n.obj)
  .union(new THREE.Box3().setFromObject(n.obj).translate(n.by)));
// the doors by the back hall (code/gaeste_wc.py) swing open and shut the same way; their boxes cover
// both states plus the arc between
const swings = swingingNodes(bp.objects);
const swingBoxes = swings.nodes.map((n) => {
  const b = new THREE.Box3().setFromObject(n.obj);
  n.obj.quaternion.multiplyQuaternions(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), n.by), n.home);
  n.obj.updateMatrixWorld(true);
  b.union(new THREE.Box3().setFromObject(n.obj)).expandByScalar(0.3);
  n.obj.quaternion.copy(n.home);
  n.obj.updateMatrixWorld(true);
  return b;
});
// the Büro desk (code/desk.py) cranks up and down the same way, its box covering both heights
const lifts = liftingNodes(bp.objects);
const liftBoxes = lifts.nodes.map((n) => n.obj.updateMatrixWorld(true) || new THREE.Box3().setFromObject(n.obj)
  .union(new THREE.Box3().setFromObject(n.obj).translate(new THREE.Vector3(0, n.lift, 0))));
scene.add(bp.root, ink.group, garden.group, fire.group);
// the windows and doors a click opens and closes (openable.js); a leaf cut out of its mesh joins the node's meshes
const openables = openableLeaves(bp, (node) => nodeMeshes.get(node), (node, from, mesh) => {
  matName.set(mesh, matName.get(from));
  surfaces.push(mesh);
  nodeMeshes.get(node).push(mesh);
}, ink);
const VARIANTS = bp.extras.variants ?? [];                        // the swap groups chosen in the title box; an old plan version has none
const swaps = swapGroups(bp.objects, VARIANTS.map((v) => v.group));   // #131: the dining table, a click swaps 2.00 <-> 3.00
// the on/off switches (viewstate.js FLAGS), each with what it shows: { available (does the file have it: an
// old plan version has no room_dims, Maße is disabled), update(camera, state), hide() }. Their state is kept in
// the view like the light; an unavailable one stays off, so it never reaches the URL.
const features = {
  fotos: createMarkers(bp, yup),                                          // Fotos: the Vorlagen links in the rooms (code/vorlagen.py); first: Maße's labels yield to them
  dim: createRoomDims(bp, yup, scene, swings.nodes.map((n) => n.obj), openables.moved),   // Maße: the room dimensions (code/house_core.py room_dims)
};
const flags = Object.fromEntries(FLAGS.filter(([k]) => features[k].available).map(([k, , d = false]) => [k, d]));   // only the available ones: flagQuery leaves the others out
const flagApi = Object.fromEntries(FLAGS.map(([k]) => [k, {
  get: () => flags[k] ?? false, enabled: () => features[k].available,
  set: (on) => { flags[k] = on; dirty = true; saveView(); },
}]));

// the layers and their looks (#148): the list is the file's (layers.js layerList), a look is Aus / Skizze / Massenmodell / Detail
// (Wasser: Aus / Ein). Haus, Einbauten and Möbel show with the material set and ink lines of their look; unlisted nodes
// (Umgebung) are always shown, in the Haus look.
const drains = createDrains(bp.extras.drains);
scene.add(drains.group);
const list = layerList(bp.extras, bp.objects.map((o) => o.userData));
const DEFAULT_LOOKS = Object.fromEntries(list.map((l) => [l.key, l.default]));
let looks = { ...DEFAULT_LOOKS };

let cut = 'all', sun = 0;                                // sun: Abend 1 / Tag 0
// drawn on demand: a frame only when something changed (dirty), a fire in view flickers, or the tour runs
let dirty = true;
const nodeLook = (layer) => {                            // the look a node (layer null: Umgebung) is drawn in
  const l = layer === null ? envLook(looks) : looks[layer] ?? envLook(looks);
  return layer === null && l === 'aus' ? 'skizze' : l;
};
// the Haus look for sky and garden, the fires by Einbauten', the dusk (layers.js environment)
function applyEnvironment() {
  const e = environment(looks, sun), look = envLook(looks), u = LOOK_UNIFORMS[look] ?? LOOK_UNIFORMS.skizze;
  uPaper.value = u.paper;
  uDetail.value = u.detail;
  if (e.garden) garden.update({ ...e.garden, built: 0 });
  garden.group.visible = !!e.garden;
  fire.group.visible = e.fire;
  lights.setDusk(e.dusk);
}
function applyState() {
  applyVisibility();
  applyLineVisibility();
  applyEnvironment();
  dirty = true;
  saveView();
}
function setLooks(next, abend = sun) {
  looks = { ...looks, ...next };
  sun = abend;
  applyState();
}
// the Ebenen menu's api (toolbar.js): a look the user chooses during a route is kept at Beenden
const touched = new Set();                                // layers (and 'sun') the user changed during the route
const layersHave = { einbauten: bp.objects.some((o) => o.userData.layer), wasser: drains.available };
const ebenenApi = {
  list,
  get: (k) => looks[k] ?? DEFAULT_LOOKS[k],
  enabled: (k) => layersHave[k] ?? true,
  set: (k, look) => {
    if (tour.state !== 'off') touched.add(k);
    setLooks({ [k]: look });
  },
};
// cutaway: hide whole collections ('roof' = Dach incl. west cladding, 'og' = OG + OG balconies)
const HIDE = { all: [], noroof: ['roof'], eg: ['roof', 'og'] };
// a node shows in its layer's look (Aus: hidden), with that look's material set
function applyVisibility() {
  for (const o of bp.objects) {
    const look = nodeLook(layerOf(o.userData));
    if (shown(look)) for (const m of nodeMeshes.get(o)) m.material = setOf(look)[matName.get(m)];
    if (!o.userData.hidden) o.visible = !HIDE[cut].includes(cutLevel(o)) && shown(look) && swaps.shown(o);
  }
  // the OG stove's fire goes with the OG
  for (const g of fire.group.children) g.visible = !HIDE[cut].includes(cutLevel(g));
  drains.group.visible = looks.wasser === 'ein' && layersHave.wasser;
  // only the top shown storey's: the dots are drawn over everything, so the EG's would show through the OG floor
  for (const d of drains.group.children) d.visible = d.userData.level === (cut === 'eg' ? 'base' : 'og');
}
// the ink lines follow the cutaway and the look of their layer (Skizze, Massenmodell)
function applyLineVisibility() {
  if (inkShown(looks.moebel ?? 'aus')) ink.addFurniture();   // the furniture's outlines are built when Möbel first needs them
  for (const l of ink.group.children) l.visible = !HIDE[cut].includes(l.userData.level) && inkShown(nodeLook(l.userData.layer)) && swaps.shown(l);
  ink.group.visible = ink.group.children.some((l) => l.visible);
}
// a click (press and release within 6 px and 500 ms) on a shown object of a swap group swaps the group (#131), one on a
// window or door opens or closes it (not in a route: it shows them as built)
let clock = 0;                                             // the render loop's time, s
function clickDoor(hit) {
  if (tour.state !== 'off') return false;
  const leaf = openables.pick(clickRay.ray, hit, seen);
  if (leaf !== null) { openables.toggle(leaf, clock); return true; }
  for (const doors of [swings, slides]) {                  // the doors that move on their own: they obey and stay
    const n = hit && doors.nodes.find(({ obj }) => { for (let p = hit.object; p; p = p.parent) if (p === obj) return true; return false; });
    if (n) { doors.toggle(n.obj, clock); return true; }
  }
  return false;
}
const seen = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
const clickRay = new THREE.Raycaster();
let press = null;
renderer.domElement.addEventListener('pointerdown', (e) => { press = { x: e.clientX, y: e.clientY, t: performance.now() }; });
renderer.domElement.addEventListener('pointerup', (e) => {
  if (e.button !== 0 || !press || Math.hypot(e.clientX - press.x, e.clientY - press.y) > 6 || performance.now() - press.t > 500) return;
  const r = renderer.domElement.getBoundingClientRect();
  clickRay.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1), camera);
  const hit = clickRay.intersectObjects(surfaces, false).find((h) => seen(h.object));
  const group = hit && swaps.groupOf(hit.object);
  if (clickDoor(hit)) { applyLineVisibility(); dirty = true; return; }
  if (!group) return;
  swaps.swap(group);
  applyVisibility();
  applyLineVisibility();
  dirty = true;
});
function setCutaway(c) {
  cut = c;
  applyVisibility();
  applyLineVisibility();
  dirty = true;
  saveView();
}

// ?cam=x,y,z&at=x,y,z&ebenen=haus.detail,…&sun=1&cut=all|noroof|eg: start at a viewpoint (model coordinates, z up),
// looks and cutaway (no old p= / haus= links: owner 2026-12-04). The URL follows the view, so a reload (e.g. after a core change) or a shared
// link opens the same view. Each house entry (Ganzes Haus / Erdgeschoss / 1. Stock) also keeps its
// view in the browser (viewstate.js): a URL without a view opens the last entry at its saved view.
const ENTRY = { all: 'haus', eg: 'eg', noroof: 'og' }, HOUSE_ENTRIES = Object.values(ENTRY);
const storage = safeStorage(), key = (m) => storageKey('index', m), LAST = key('last');
const url = new URLSearchParams(location.search);
const urlPlan = PLANS.some(([k]) => k === url.get('plan')) ? url.get('plan') : null;   // ?plan=eg: a sheet of Ganzes Haus
let model = (urlPlan && 'haus') ?? [url.get('m'), ENTRY[url.get('cut')], read(storage, LAST)].find((m) => HOUSE_ENTRIES.includes(m)) ?? 'haus';
url.delete('m');                                                    // ?m=: from a sub-model page
const query = new URLSearchParams(initialQuery(url.size ? `?${url}`.replaceAll('%2C', ',') : '', storage, key(model)));
const zup = (v) => [v.x, -v.z, v.y].map((n) => +n.toFixed(3)).join(',');
const cutOf = (m) => Object.keys(ENTRY).find((c) => ENTRY[c] === m);
const standard = (m) => SPOTS.find((s) => s.entries.includes(m));   // the entry's first Standpunkt
let saveTimer = 0;
// the view is written 300 ms after the last change (at once when the pointer is released); a pending write is flushed before the entry
// changes (switchModel), so it lands under the entry it belongs to
function saveView() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(flushView, 300);
}
function flushView() {
  clearTimeout(saveTimer);
  saveTimer = 0;
  const view = `?cam=${zup(camera.position)}&at=${zup(controls.target)}&cut=${cut}`
    + (viewFov !== FOV ? `&fov=${viewFov}` : '') + (sun ? '&sun=1' : '') + flagQuery(flags) + variantQuery(swaps.alt, VARIANTS) + ebenenQuery(looks, list);
  // the entry's default (Reset) is kept as no saved view and a bare URL
  const std = standard(model), home = view === `?cam=${std.cam}&at=${std.at}&cut=${cutOf(model)}`;
  const extra = [plan && `plan=${plan}`, hires && 'hires=on', version && `v=${version.id}`].filter(Boolean);
  const q = (home ? '' : view) + (extra.length ? (home ? '?' : '&') + extra.join('&') : '');
  if (tour.state !== 'off') return;                               // a route is not saved, not even in the URL
  if (q !== location.search) history.replaceState(history.state, '', q || location.pathname);
  if (home) remove(storage, key(model)); else write(storage, key(model), view);
  write(storage, LAST, model);
}

// an inside Standpunkt (eye level inside the house) looks around in place, as in a paused route: the
// orbit target sits LOOK ahead, no zoom or pan; so does a URL or saved view whose target is that
// close (one saved from looking around). Every other view orbits its target.
const { W_OUT, D_OUT, Z_OG } = bp.extras;
const eyeLevel = ([x, y, z]) => x > 0 && x < W_OUT && y > 0 && y < D_OUT && (z < Z_OG - 0.3 || (z > Z_OG && z < Z_OG + 2));
let viewFov = FOV, spot = null;                                     // spot: the Standpunkt's name, null = Eigene Ansicht
function place(cam, at, fov, inside) {
  controls.enableDamping = false; controls.update(); controls.enableDamping = true;   // spend the momentum first
  camera.position.copy(yup(cam));
  Object.assign(controls, inside ? { maxPolarAngle: Math.PI, enableZoom: false, enablePan: false } : ORBIT);
  controls.target.copy(inside ? yup(at).sub(camera.position).setLength(LOOK).add(camera.position) : yup(at));
  controls.update();
  viewFov = camera.fov = fov;
  camera.updateProjectionMatrix();
  dirty = true;
}
// the camera stands at Standpunkt s and looks its way
function at(s) {
  const d = yup(s.at).sub(yup(s.cam)).normalize();
  return camera.position.distanceTo(yup(s.cam)) < 0.01 && camera.getWorldDirection(new THREE.Vector3()).dot(d) > 0.9999;
}
function applyView(q) {                                             // the camera of a query
  const v = (k) => q.get(k)?.split(',').map(Number), std = standard(model);
  if (v('cam')) place(v('cam'), v('at') ?? std.at, Number(q.get('fov') ?? FOV), !!v('at') && Math.hypot(...v('cam').map((c, i) => c - v('at')[i])) < 2 * LOOK);
  else place(std.cam, std.at, std.fov, false);
  spot = SPOTS.find((s) => s.entries.includes(model) && at(s))?.name ?? null;
}
applyView(query);
looks = readEbenen(query, list);                                    // the looks and the light are global: read at the start only, not per entry (switchModel)
sun = query.get('sun') === '1' ? 1 : 0;
for (const [group, on] of Object.entries(readVariants(query, VARIANTS))) swaps.set(group, on);   // global too
applyState();
for (const [k] of FLAGS) if (features[k].available) flags[k] = flagValue(query, k);           // the switches are global: read at the start only, not per entry (switchModel)
controls.addEventListener('end', flushView);                        // pointer released: the URL follows at once, the debounce only for damping/wheel
controls.addEventListener('change', () => {
  dirty = true;
  const routing = tour.state !== 'off' || String(ui.spot.value).startsWith('route:');   // also while a route starts
  if (!routing && spot && !at(SPOTS.find((s) => s.name === spot))) { spot = null; showSpot(); }
  saveView();
});

const isDusk = () => environment(looks, sun).dusk === 1;   // the dusk shown: Abend chosen (sun) and the Haus in Detail (#148)
// the Standpunkt drop-down of an entry: its spots by group, then (Ganzes Haus) the routes
const ROUTES = [{ name: 'Um und durch das Haus', ...bp.extras.tour },
  ...bp.extras.routes.map((r) => ({ fps: bp.extras.tour.fps, ...r }))];
function spotItems(m) {
  const items = [];
  let group;
  for (const s of SPOTS.filter((x) => x.entries.includes(m))) {
    if (s.group !== group) items.push({ group: (group = s.group) });
    items.push({ value: `spot:${s.name}`, label: s.name });
  }
  if (m === 'haus') items.push({ group: 'Routen' }, ...ROUTES.map((r, i) => ({ value: `route:${i}`, label: r.name })));
  return [...items, { value: 'custom', label: 'Eigene Ansicht', hidden: true }];
}
const showSpot = () => ui.spot.set(spot ? `spot:${spot}` : 'custom');
function goSpot(name) {
  tour.leave();
  const s = SPOTS.find((x) => x.name === name);
  place(s.cam, s.at, s.fov, eyeLevel(s.cam));
  spot = name;
  showSpot();
  saveView();
}
// a plan sheet of Ganzes Haus over the 3D view (plans.js), or null: back to the 3D view
const planView = createPlanView(DATA);
let plan = null;
function setPlan(k) {
  plan = k;
  if (k) { planView.show(k); Object.values(features).forEach((f) => f.hide()); } else planView.hide();
  dirty = true;
  saveView();
}
// another house entry: its saved view, else its standard Standpunkt (the looks stay)
function switchModel(m) {
  tour.leave();
  setPlan(null);
  flushView();                                                      // the old entry's view, under its key
  model = m;
  ui.spot.setItems(spotItems(m));
  const saved = cleanView(read(storage, key(m)));
  if (hasView(saved)) { applyView(new URLSearchParams(saved)); ui.refresh(); showSpot(); }
  else goSpot(standard(m).name);
}
const ui = createUI({
  model,
  spots: spotItems(model),
  ebenen: ebenenApi,
  ebenenState: () => ebenenQuery(looks, list).replace('&ebenen=', ''),
  lightEnabled: () => environment(looks, sun).light,
  getPlan: () => plan,
  setPlan: (k) => { if (k) tour.leave(); setPlan(k); },   // a plan sheet ends a route (as a Standpunkt or Modell does)
  setCutaway,
  onModel: switchModel,
  onSpot: (v) => (v.startsWith('route:') ? tour.enter(Number(v.slice(6))) : goSpot(v.slice(5))),
  onReset: () => { setPlan(null); setLooks({ ...DEFAULT_LOOKS }, 0); ui.refresh(); goSpot(standard(model).name); },
  isDusk,
  flags: flagApi,
  toggleSun: () => { if (tour.state !== 'off') touched.add('sun'); sun = isDusk() ? 0 : 1; applyState(); },
  variants: VARIANTS.map(({ group, title, sides }) => ({ title, sides, get: () => swaps.alt[group],
    set: (on) => { swaps.set(group, on); applyVisibility(); applyLineVisibility(); dirty = true; saveView(); } })),
  versions: VERSIONS,
  version,
  onVersion: (id) => { flushView(); location.href = location.pathname + versionHref(location.search, id); },   // a reload, the view kept
});
showSpot();
if (urlPlan) { setPlan(urlPlan); ui.refresh(); }
// Rundgang (a route's camera keys): every layer in Detail, Abend, whole house, entrance door open; at its end the looks and the
// light it started from come back, except what the user changed during the route
let routeFrom = null;
const tour = createTour({
  camera, controls, routes: ROUTES, door: bp.byName.EG_Haustuer,
  onStart: (i) => {
    setPlan(null);
    routeFrom = { looks: { ...looks }, sun, model };
    touched.clear();
    setLooks(tourLooks(list, looks), 1);
    if (model !== 'haus') { model = 'haus'; ui.spot.setItems(spotItems('haus')); ui.setModel('haus'); }
    ui.refresh();
    ui.spot.set(`route:${i}`);
  },
  onEnd: () => {
    if (routeFrom) {
      setLooks(Object.fromEntries(Object.entries(routeFrom.looks).filter(([k]) => !touched.has(k))), touched.has('sun') ? sun : routeFrom.sun);
      if (model !== routeFrom.model) {                              // the route showed the whole house: the cutaway comes back (a model switch would have ended the route)
        model = routeFrom.model;
        ui.spot.setItems(spotItems(model));
        ui.setModel(model);
      }
      ui.refresh();
    }
    showSpot();
    flushView();                                                    // Tag/Abend set during the route (flushView skipped it)
  },
});

// a fire counts as in view when its box (tongues at full height) meets the camera frustum
const fireBoxes = fire.group.children.map((g) => new THREE.Box3().setFromObject(g));
const frustum = new THREE.Frustum(), viewProj = new THREE.Matrix4();
function inView(boxes) {
  camera.updateMatrixWorld();
  frustum.setFromProjectionMatrix(viewProj.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse), camera.coordinateSystem);
  return boxes.some((b) => frustum.intersectsBox(b));
}
const fireInView = () => fire.group.visible && inView(fireBoxes.filter((b, i) => fire.group.children[i].visible));

window.addEventListener('resize', () => {                             // before the awaits: no resize lost while compiling
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  tour.resize();
  renderer.setSize(window.innerWidth, window.innerHeight);
  dirty = true;
});

await renderer.init();
envMap = roomEnvironment(renderer);                                // metals reflect a neutral room, not black
setsBuilt.forEach((look) => setReflections(rawSets(look), envMap));
await lights.prewarm(() => renderer.compileAsync(scene, camera));   // fast mode: no stall at the first dusk
let draws = 0, lastDraw = -Infinity, t0, turning = false;
renderer.setAnimationLoop((now) => {
  if (plan) return;                                                 // a plan sheet covers the 3D view
  const touring = tour.state !== 'off';
  if (!tour.update(now)) controls.update();
  const p = camera.position, inside = indoors(bp.extras, [p.x, -p.z, p.y]);
  if (garden.setIndoors(!hires && inside)) dirty = true;            // hires (film capture) keeps the grass
  const t = now / 1000 - (t0 ??= now / 1000), moving = furnished(looks) && !touring;
  clock = t;
  if (touring) for (const d of [slides, swings, openables]) d.release();
  if (openables.update(t)) { dirty = true; turning = true; } else turning = false;
  const rolling = slides.update(t, moving), swinging = swings.update(t, moving), lifting = lifts.update(t, moving, touring);
  if (rolling || swinging) ink.follow();
  // tour, fire, rolling leaves, swinging doors, the desk: ≤ 30 fps, less GPU load; otherwise only after a change
  if (touring || (!dirty && (fireInView() || (rolling && inView(slideBoxes)) || (swinging && inView(swingBoxes.filter((b, i) => swings.nodes[i].obj.visible)))
      || (lifting && inView(liftBoxes))))) {
    if (!drawDue(now, lastDraw)) return;
  }
  else if (!dirty) return;
  dirty = touring;                                                  // the first frame after the tour draws too
  lastDraw = now;
  fire.tick(now / 1000);
  lights.update(p, inside);                                         // fast mode, dusk: the pool to the nearest sites
  const motion = !!(rolling || swinging || lifting || turning);                  // a leaf moves: a line of sight may change
  for (const [k, f] of Object.entries(features)) f.update(camera, { on: !!flags[k], touring, hires, plan, cut, camInside: inside, furnished: furnished(looks), motion });   // the switches: hidden in a route and the film capture
  renderer.render(scene, camera);
  draws++;
});

if (import.meta.env.MODE !== 'production') {
  window.__fl = {
    ready: false,
    objectCount: bp.objects.length,
    lineSources: ink.sources,
    get looks() { return { ...looks }; },
    get dusk() { return lights.uDusk.value >= 0.5; },               // the light shown: Abend and the Haus in Detail
    get doorOpen() { return bp.byName.EG_Haustuer.rotation.y > 1; },   // the entrance door swung open (Rundgang)
    get linesVisible() { return ink.group.visible; },
    get garden() { return garden.state; },
    hires,
    get pixelRatio() { return renderer.getPixelRatio(); },
    get lights() {                                                  // visible room / outside lights, model coords
      const at = (ls) => ls.filter((l) => l.visible).map((l) => [l.position.x, -l.position.z, l.position.y].map((v) => +v.toFixed(3)));
      return { room: at(lights.roomLights), outside: at(lights.outsideLights) };
    },
    cameraAt: () => [camera.position.x, -camera.position.z, camera.position.y].map((v) => +v.toFixed(3)),
    fire: () => fire.group.visible && fire.group.children[0].children[0].scale.y,   // a flame's height (0: off)
    fires: () => fire.group.children.filter((g) => g.visible).map((g) => g.userData.collection),   // shown fires' collections
    slides: slides.state,                                                       // sliding leaves (the Elternbad's, #134)
    doors: swings.state,                                                        // the doors by the back hall
    openings: openables.state,                                                  // clicked windows and doors: opening -> 0 as built .. 1
    swaps: swaps.alt,                                                           // #131: swap group -> alternative shown?
    lift: lifts.state,                                                          // the Büro desk (code/desk.py)
    dimsCost: (n = 60) => {                                                     // ms per placement search of the room dimensions
      const t = performance.now();
      for (let i = 0; i < n; i++) { camera.position.x += 0.01; features.dim.update(camera, { on: true, touring: false, hires: false, plan: null, cut, furnished: furnished(looks), motion: false }); }
      return (performance.now() - t) / n;
    },
    setLook: (layer, look) => { setLooks({ [layer]: look }); ui.refresh(); },
    setLooks: (map) => { setLooks(map); ui.refresh(); },          // as the menu does: the toolbar follows
    setCutaway,
    visible: (name) => bp.byName[name].visible,
    drains: () => (drains.group.visible ? drains.group.children.filter((d) => d.visible).map((d) => [d.position.x, -d.position.z, d.position.y].map((v) => +v.toFixed(3))) : []),   // shown drain dots, model coords
    inks: () => ink.group.children.filter((l) => l.visible).map((l) => l.name),   // shown Skizze line groups
    get spot() { return spot; },                                               // the Standpunkt's name, or null
    setSurfaces: (on) => { surfaces.forEach((m) => { m.visible = on; }); dirty = true; },
    lookFrom: (...p) => { camera.position.copy(yup(p)); controls.update(); dirty = true; },   // model z-up coords
    get camera() { const p = camera.position; return [p.x, -p.z, p.y]; },        // model z-up coords
    get fov() { return camera.fov; },
    get draws() { return draws; },
    get view() { return camera.getWorldDirection(new THREE.Vector3()).toArray(); },  // y-up
    tour,
    tourKey: (i) => bp.extras.tour.frames[i].slice(0, 3),
    project: (...p) => {                                                        // model -> CSS px
      camera.updateMatrixWorld();                                               // also before the next frame is drawn
      const v = yup(p).project(camera);
      return { x: ((v.x + 1) / 2) * window.innerWidth, y: ((1 - v.y) / 2) * window.innerHeight };
    },
  };
  // ready once two frames have been drawn with the blueprint
  renderer.render(scene, camera);
  requestAnimationFrame(() => requestAnimationFrame(() => { window.__fl.ready = true; }));
}
