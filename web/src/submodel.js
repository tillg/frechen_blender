// A sub-model page (ofen.html, desk.html): one Blueprint .glb of the core with its dimension lines
// (scene extras "dims"). Like the house it has layers (scene extras "layers": Haus, Einbauten, Möbel, Wasser), each in its own
// look (#148, submodel-looks.js): Skizze = see-through line drawing on a 10 cm floor grid, Massenmodell = clay with shadows,
// Detail = the house's materials (materials.js); the dimension lines have their own switch Maße. The page passes what
// differs: the .glb, the views, line colours, the room walls behind it and the test hook's name.
import * as THREE from 'three/webgpu';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { CSS2DObject, CSS2DRenderer } from 'three/addons/renderers/CSS2DRenderer.js';
import { loadBlueprint } from './blueprint.js';
import { DIM_COLOR, dimLabel, dimSegments, placeLabels } from './dimlines.js';
import { createFire } from './fire.js';
import { INK } from './ink.js';
import { createDrains, layerList, layerOf } from './layers.js';
import { lookSets, roomEnvironment, setReflections } from './materials.js';
import { liftingNodes, slidingNodes, swingingNodes } from './slides.js';
import { SLACK, backdropLook, beyondRoom, defaultLooks, objectDraw, pageDraw } from './submodel-looks.js';
import { createToolbar } from './toolbar.js';
import { ebenenQuery, initialQuery, readEbenen, remove, safeStorage, storageKey, write } from './viewstate.js';
import './offline.js';

const yup = ([x, y, z]) => new THREE.Vector3(x, z, -y);        // model z-up -> three.js y-up

// cfg: glb (file under public/), views {name: [label, cam, target]} (model coords; the first is
// the default Standpunkt), colors {object: line colour}, walls [[w, h, centre, rotation about the vertical]],
// grid [x, y] (centre of the 4 x 4 m floor), sun [position, target], hook (window.<hook>).
// Objects with extras.slide (sliding leaves: the Elternbad's, #134) roll there and back, those with extras.swing
// (the doors by the back hall) swing open and shut about their hinge (slides.js).
export async function startSubmodel(cfg) {
  const first = Object.keys(cfg.views)[0], page = location.pathname.split('/').pop().replace('.html', '');
  const bp = await loadBlueprint(import.meta.env.BASE_URL + cfg.glb);       // first: the toolbar lists its layers
  bp.root.updateMatrixWorld(true);
  const list = layerList(bp.extras, bp.objects.map((o) => o.userData));
  let looks = defaultLooks(list), dimOn = true;                              // Maße: An
  const tb = createToolbar({
    model: page,
    ebenen: { list, get: (k) => looks[k], enabled: () => true, set: (k, look) => setLooks({ [k]: look }) },
    flags: { dim: { get: () => dimOn, set: (on) => setDims(on), enabled: () => true } },
    spots: [{ group: 'Standpunkte' }, ...Object.entries(cfg.views).map(([value, [label]]) => ({ value, label })),
      { value: 'custom', label: 'Eigene Ansicht', hidden: true }],
    onSpot: (name) => view(name),
    onReset: () => { setLooks(defaultLooks(list)); setDims(true); view(first); tb.refresh(); },
  });
  const renderer = new THREE.WebGPURenderer({ antialias: true });
  renderer.setPixelRatio(window.devicePixelRatio);
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  document.body.appendChild(renderer.domElement);
  const labels = new CSS2DRenderer();
  labels.setSize(window.innerWidth, window.innerHeight);
  Object.assign(labels.domElement.style, { position: 'absolute', top: '0', pointerEvents: 'none', zIndex: '0' });  // own stacking context: labels stay below the menu
  document.body.appendChild(labels.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xf3efe6);
  const camera = new THREE.PerspectiveCamera(35, window.innerWidth / window.innerHeight, 0.05, 100);
  // the picture sits below the toolbar: the camera's view is the window minus the band the toolbar takes at the top (#116)
  function fit() {
    const w = window.innerWidth, h = window.innerHeight, band = Math.min(Math.round(tb.tools.getBoundingClientRect().bottom + 6), h / 2);
    camera.aspect = w / (h - band);
    camera.setViewOffset(w, h - band, 0, -band, w, h);
  }
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;

  const heights = [];                              // labels of vertical dimensions: hidden in the plan
  let heightsHidden = false;
  let spot = first;                                 // the view shown; null = Eigene Ansicht (moved by the user)
  function view(name) {
    const [, pos, target] = cfg.views[name];
    heightsHidden = name === 'top';
    applyDims();
    controls.enableDamping = false; controls.update(); controls.enableDamping = true;   // spend the momentum first
    camera.position.copy(yup(pos));
    controls.target.copy(yup(target));
    controls.update();
    spot = name;                                     // after the updates: their change events see the old view
    tb.spot.set(name);
  }
  const matching = () => Object.keys(cfg.views).find((k) => {     // the view the camera is at, if any
    const [, pos, target] = cfg.views[k];
    return camera.position.distanceTo(yup(pos)) < 0.01 && controls.target.distanceTo(yup(target)) < 0.01;
  }) ?? null;
  // light for Massenmodell and Detail: sun from the room side, hemisphere fill
  const sun = new THREE.DirectionalLight(0xffffff, 2.2);
  sun.position.copy(yup(cfg.sun[0]));
  sun.target.position.copy(yup(cfg.sun[1]));
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 1, far: 15 });
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.01;
  sun.shadow.radius = 3;
  scene.add(sun, sun.target, new THREE.HemisphereLight(0xffffff, 0xb8b0a0, 1.4));

  // floor grid 10 cm, every 50 cm darker (line drawing); floor and the room walls behind the model
  const fine = new THREE.GridHelper(4, 40, 0xd9d1c1, 0xd9d1c1);
  const coarse = new THREE.GridHelper(4, 8, 0xb8ae9a, 0xb8ae9a);
  coarse.position.y = 0.001;
  for (const g of [fine, coarse]) { g.position.add(yup([...cfg.grid, 0])); scene.add(g); }
  const wallLine = new THREE.MeshBasicNodeMaterial({ color: 0xc8c0b0, transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false });
  const wallSolid = new THREE.MeshStandardNodeMaterial({ color: 0xe6e0d4, side: THREE.DoubleSide });
  const walls = [];
  for (const [w, h, pos, rot] of cfg.walls) {
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(w, h), wallLine);
    wall.position.copy(yup(pos));
    wall.rotation.y = rot;
    wall.receiveShadow = true;
    wall.userData = rot ? { axis: 0, at: pos[0] } : { axis: 1, at: pos[1] };   // the axis it stands across, where
    walls.push(wall);
    scene.add(wall);
  }
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.MeshStandardNodeMaterial({ color: 0xece6da }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.copy(yup([...cfg.grid, -0.001]));
  floor.receiveShadow = true;
  scene.add(floor);

  const surface = new THREE.MeshBasicNodeMaterial({ color: 0xffffff, transparent: true, opacity: 0.35, depthWrite: false });
  const defs = {}, meshes = [], lines = new THREE.Group();
  let textures = 0;
  bp.root.traverse((m) => m.isMesh && (defs[m.material.name] = { name: m.material.name, extras: m.material.userData }));
  // a material set per look (Massenmodell, Detail), built when a layer first shows it; the metals' environment map comes with the renderer
  const rawSets = lookSets(Object.values(defs), { textureBase: import.meta.env.BASE_URL, onTexture: () => textures++ });
  const setsBuilt = new Map();
  let envMap = null;
  const setOf = (look) => {
    const set = rawSets(look);
    if (!setsBuilt.has(look)) { setsBuilt.set(look, set); if (envMap) setReflections(set, envMap); }
    return set;
  };
  // the edge lines of a layer's objects are one group, shown in Skizze
  const lineGroups = {};
  const layerKey = (node) => layerOf(node.userData) ?? 'haus';
  const lineGroup = (node) => lineGroups[layerKey(node)] ??= lines.add(new THREE.Group()).children.at(-1);
  const lookOfNode = (node) => looks[layerKey(node)] ?? backdropLook(looks);
  let edges = 0;
  const slides = slidingNodes(bp.objects);                  // the sliding leaves, each with its edge lines
  const sliders = slides.nodes.map((n) => ({ ...n, lines: new THREE.Group() }));
  for (const s of sliders) lineGroup(s.obj).add(s.lines);
  const swings = swingingNodes(bp.objects);                 // the swinging doors: edge lines turn about the hinge
  const swingers = swings.nodes.map((n) => {
    const at = n.obj.getWorldPosition(new THREE.Vector3()), group = new THREE.Group(), inner = new THREE.Group();
    group.position.copy(at);
    inner.position.copy(at).negate();
    group.add(inner);
    lineGroup(n.obj).add(group);
    return { ...n, lines: group, inner };
  });
  const lifts = liftingNodes(bp.objects);                   // the desk's top and devices, its hand wheel (crank)
  const lifters = lifts.nodes.map((n) => {                  // edge lines rise / turn about the node's origin
    const at = n.obj.getWorldPosition(new THREE.Vector3()), group = new THREE.Group(), inner = new THREE.Group();
    group.position.copy(at);
    inner.position.copy(at).negate();
    group.add(inner);
    lineGroup(n.obj).add(group);
    return { ...n, lines: group, inner, at };
  });
  for (const obj of bp.objects) {
    const lineMat = new THREE.LineBasicNodeMaterial({ color: cfg.colors[obj.name] ?? INK });
    const into = sliders.find((s) => s.obj === obj)?.lines ?? swingers.find((s) => s.obj === obj)?.inner
      ?? lifters.find((s) => s.obj === obj)?.inner ?? lineGroup(obj);
    obj.traverse((m) => {
      if (!m.isMesh) return;
      m.userData.matName = m.material.name;
      m.userData.node = obj;
      m.receiveShadow = true;
      meshes.push(m);
      const geo = new THREE.EdgesGeometry(m.geometry, 1).applyMatrix4(m.matrixWorld);
      edges += geo.attributes.position.count / 2;
      into.add(new THREE.LineSegments(geo, lineMat));
    });
  }
  const fire = createFire(bp.extras);                       // a stove's fire behind the glass (code/fire.py)
  const drains = createDrains(bp.extras.drains);            // Wasser: a dot per drain
  scene.add(bp.root, lines, fire.group, drains.group);

  // cutaway (#110): in the solid looks (Massenmodell, Detail) the triangles of the room's walls (and what hangs on them, door
  // frames, tiles) on the camera's side are left out, so a view from outside shows the room; the room is
  // the box of the dimensions Raumbreite (x) and Raumtiefe (y), wall face to wall face. Whole swinging
  // doors go by their rest position. A page without the two dimensions cuts nothing. Loose furniture (the core's
  // extras.furniture, e.g. the Gäste-WC's shoe rack in the hall) is no wall and is never cut (#117).
  const span = (key, axis) => {
    const d = bp.extras.dims.find((e) => e[2].startsWith(key));
    return d && [Math.min(d[0][axis], d[1][axis]), Math.max(d[0][axis], d[1][axis])];
  };
  const room = [span('Raumbreite', 0), span('Raumtiefe', 1)];
  // the room's box for the wall planes: the same, or for a page without the two dimensions (Küche) the box of its wall planes
  const boxOf = cfg.walls.flatMap(([w, , pos, rot]) => (rot ? [[pos[0], pos[0], 0], [pos[1] - w / 2, pos[1] + w / 2, 1]] : [[pos[0] - w / 2, pos[0] + w / 2, 0], [pos[1], pos[1], 1]]));
  const roomBox = [0, 1].map((a) => {                          // none when it has no extent (the desk's one wall)
    const e = boxOf.filter((q) => q[2] === a), r = room[a] ?? (e.length ? [Math.min(...e.map((q) => q[0])), Math.max(...e.map((q) => q[1]))] : null);
    return r && r[1] > r[0] ? r : null;
  });
  const swingObjs = new Set(swings.nodes.map((n) => n.obj));
  const pieces = [];
  if (room[0] && room[1]) for (const m of meshes) {
    const pos = m.geometry.attributes.position, index = m.geometry.index;
    const n = index ? index.count : pos.count, at = (i) => (index ? index.getX(i) : i);
    const own = (m.parent && m.parent !== bp.root ? m.parent : m), swing = swingObjs.has(m) || swingObjs.has(own);
    const loose = !!(own.userData.furniture || m.userData.furniture);
    const tris = [], v = new THREE.Vector3();
    for (let i = 0; i < n; i += 3) {
      const lo = [Infinity, Infinity], hi = [-Infinity, -Infinity];
      for (let k = 0; k < 3; k++) {
        v.fromBufferAttribute(pos, at(i + k)).applyMatrix4(m.matrixWorld);
        for (const [a, c] of [[0, v.x], [1, -v.z]]) { lo[a] = Math.min(lo[a], c); hi[a] = Math.max(hi[a], c); }
      }
      tris.push({ i, lo, hi });
    }
    pieces.push({ m, all: Array.from({ length: n }, (_, i) => at(i)), tris, swing, loose, own, lo: [Math.min(...tris.map((t) => t.lo[0])), Math.min(...tris.map((t) => t.lo[1]))],
      hi: [Math.max(...tris.map((t) => t.hi[0])), Math.max(...tris.map((t) => t.hi[1]))] });
  }
  // Wandlampen (#122): a lamp hangs on a wall by its rosette and has no triangle wholly beyond the wall, so it goes with
  // its wall as a whole. The core puts a lamp's light 0.5 out of the wall along its facing (house_core.WALL_LIGHTS): the
  // wall point is that light moved back 0.5 along the axis that lands it on a plane of the room box (within 3 cm).
  const lamps = [];
  for (const [lx, ly, lz] of bp.extras.wall_lights ?? []) {
    const mount = [[0, 1], [0, -1], [1, 1], [1, -1]].map(([a, f]) => ({ a, f, at: (a ? ly : lx) - 0.5 * f }))
      .find((q) => roomBox[q.a] && [0, 1].some((side) => Math.abs(q.at - roomBox[q.a][side]) < 0.03));
    if (mount) lamps.push({ ...mount, side: Math.abs(mount.at - roomBox[mount.a][0]) < 0.03 ? 0 : 1, c: [lx, ly, lz], hidden: false });
  }
  const lampPieces = [];
  for (const m of meshes) {
    const own = m.parent && m.parent !== bp.root ? m.parent : m;
    if (!lamps.length || !(own.name.endsWith('Wandlampen') || m.name.endsWith('Wandlampen'))) continue;
    const pos = m.geometry.attributes.position, index = m.geometry.index, v = new THREE.Vector3(), c = [0, 0, 0];
    const n = index ? index.count : pos.count, at = (i) => (index ? index.getX(i) : i);
    const tris = [];
    for (let i = 0; i < n; i += 3) {
      c.fill(0);
      for (let k = 0; k < 3; k++) { v.fromBufferAttribute(pos, at(i + k)).applyMatrix4(m.matrixWorld); c[0] += v.x / 3; c[1] -= v.z / 3; c[2] += v.y / 3; }
      tris.push({ i, lamp: lamps.find((l) => Math.abs(c[2] - l.c[2]) < 0.2 && Math.abs(c[1 - l.a] - l.c[1 - l.a]) < 0.1
        && (c[l.a] - l.at) * l.f > -0.01 && (c[l.a] - l.at) * l.f < 0.3) });
    }
    lampPieces.push({ m, own, all: Array.from({ length: n }, (_, i) => at(i)), tris });
  }
  const lampMeshes = new Set(lampPieces.map((p) => p.m));
  let sides = [0, 0];                                          // per axis: -1 camera below the room, 1 above, 0 within
  let anySolid = false;                                        // some layer draws solid: the cutaway is on
  let planes = true;                                           // the plane walls are drawn at all
  function applyCut() {
    // Skizze objects are not cut (as the wire look was not): only what draws solid, per object; the plane walls follow the Haus look
    const cam = !roomBox[0] || !roomBox[1] ? [0, 0] : [0, 1].map((a) => {
      const c = a ? -camera.position.z : camera.position.x;
      return c < roomBox[a][0] ? -1 : c > roomBox[a][1] ? 1 : 0;
    });
    const want = anySolid ? cam : [0, 0], planeWant = pageDraw(looks).planes === 'solid' ? cam : [0, 0];
    sides = want;
    for (const w of walls) {                                   // a wall plane on the camera's side of the room is left out
      const a = w.userData.axis, s = planeWant[a], face = w.userData.at;
      w.visible = planes && !((s < 0 && face <= roomBox[a][0] + SLACK) || (s > 0 && face >= roomBox[a][1] - SLACK));
    }
    for (const l of lamps) l.hidden = (want[l.a] < 0 && l.side === 0) || (want[l.a] > 0 && l.side === 1);
    const keepIndex = (p, keep) => {                           // keep = p.all (uncut) is set once, not on every frame
      if (keep === p.all) { if (p.uncut) return; p.uncut = true; } else p.uncut = false;
      p.m.geometry.setIndex(keep);
    };
    for (const p of lampPieces) {
      const solid = p.m.userData.solid;
      const keep = solid ? p.tris.filter((t) => !t.lamp?.hidden).flatMap((t) => [t.i, t.i + 1, t.i + 2].map((i) => p.all[i])) : p.all;
      keepIndex(p, keep);
      p.m.visible = p.m.userData.shown && keep.length > 0;     // nothing left: not drawn (a draw of 0 indices warns, #159)
    }
    for (const p of pieces) {
      const beyond = (lo, hi) => beyondRoom(want, room, lo, hi);
      if (p.loose || lampMeshes.has(p.m)) continue;           // a lamp goes with its wall by its own rule above, not by the wall cull (#182)
      const shown = p.m.userData.shown;
      if (p.swing) { p.own.visible = shown && !(p.m.userData.solid && beyond(p.lo, p.hi)); continue; }
      const keep = p.m.userData.solid && (want[0] || want[1]) ? p.tris.filter((t) => !beyond(t.lo, t.hi)).flatMap((t) => [t.i, t.i + 1, t.i + 2].map((i) => p.all[i])) : p.all;
      keepIndex(p, keep);
      p.m.visible = shown && keep.length > 0;                  // nothing left: not drawn (a draw of 0 indices warns, #159)
    }
  }
  // test hook: the triangles drawn of one object that lie wholly beyond the room on the camera's side, and the
  // bounding box (model coordinates) of everything drawn of it (null = nothing)
  function visibleBox(name, beyondCamera = false) {
    const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity], v = new THREE.Vector3(), c = [camera.position.x, -camera.position.z];
    let count = 0;
    for (const p of [...pieces, ...lampPieces]) {
      if (!(p.own.name === name || p.m.name === name) || p.swing) continue;
      const pos = p.m.geometry.attributes.position, idx = p.m.geometry.index;
      for (let i = 0; i < idx.count; i += 3) {
        const t = [0, 1, 2].map((k) => { v.fromBufferAttribute(pos, idx.getX(i + k)).applyMatrix4(p.m.matrixWorld);
          [v.x, -v.z, v.y].forEach((x, d) => { lo[d] = Math.min(lo[d], x); hi[d] = Math.max(hi[d], x); }); return [v.x, -v.z]; });
        if (!p.loose && [0, 1].some((a) => roomBox[a] && ((c[a] < roomBox[a][0] && t.every((q) => q[a] <= roomBox[a][0] + SLACK)) || (c[a] > roomBox[a][1] && t.every((q) => q[a] >= roomBox[a][1] - SLACK))))) count++;
      }
    }
    return lo[0] === Infinity ? null : { min: lo, max: hi, beyond: count };
  }

  // the layers' looks (#148): per object by its layer's look, grid / floor / plane walls by Haus', the fire by Einbauten'
  function applyLooks() {
    const draw = pageDraw(looks);
    anySolid = list.some((l) => l.key !== 'wasser' && objectDraw(looks[l.key]).solid);
    planes = draw.planes !== null;
    for (const m of meshes) {
      const d = objectDraw(lookOfNode(m.userData.node));
      if (d.set) m.material = d.set === 'surface' ? surface : setOf(d.set)[m.userData.matName];
      m.castShadow = d.solid && !m.material.transparent;
      m.userData.shown = d.visible;
      m.userData.solid = d.solid;
      m.visible = d.visible;
      if (m.userData.node !== m) m.userData.node.visible = d.visible;
    }
    for (const [key, g] of Object.entries(lineGroups)) g.visible = objectDraw(looks[key] ?? backdropLook(looks)).lines;
    fine.visible = coarse.visible = draw.grid;
    floor.visible = draw.floor;
    for (const w of walls) w.material = draw.planes === 'solid' ? wallSolid : wallLine;
    fire.group.visible = draw.fire;
    drains.group.visible = looks.wasser === 'ein' && drains.available;
    applyCut();
  }
  function setLooks(next) {
    looks = { ...looks, ...next };
    applyLooks();
    tb.refresh();
    saveView();
  }

  // dimension lines from the core, with end ticks and a label at the middle
  const dimMat = new THREE.LineBasicNodeMaterial({ color: DIM_COLOR });
  const dimPos = [], dimItems = [], dimLabels = [];
  for (const [p0, p1, text] of bp.extras.dims) {
    const a = yup(p0), b = yup(p1);
    dimPos.push(...dimSegments(a, b));
    const label = new CSS2DObject(dimLabel(text));
    dimItems.push({ el: label.element, p: [a, b] });
    label.position.copy(a.clone().add(b).multiplyScalar(0.5));
    scene.add(label);
    dimLabels.push(label);
    if (a.y !== b.y) heights.push(label);
  }
  const dimGeo = new THREE.BufferGeometry();
  dimGeo.setAttribute('position', new THREE.Float32BufferAttribute(dimPos, 3));
  const dimLine = new THREE.LineSegments(dimGeo, dimMat);
  scene.add(dimLine);
  // Maße (the switch is independent of the layers): the lines and labels; the labels of heights also yield to the plan view
  function applyDims() {
    dimLine.visible = dimOn;
    for (const l of dimLabels) l.visible = dimOn && !(heightsHidden && heights.includes(l));
  }
  function setDims(on) {
    dimOn = on;
    applyDims();
    saveView();
  }

  // ?cam=x,y,z&at=x,y,z&ebenen=haus.detail,…&dim=0: the URL follows the view, so a reload (e.g. after a
  // core change) or a shared link opens the same view. The page also keeps its view in the browser
  // (viewstate.js): opened without a view in the URL, it shows the saved one.
  const storage = safeStorage(), key = storageKey(page, page);
  const query = new URLSearchParams(initialQuery(location.search, storage, key)), xyz = (k) => query.get(k)?.split(',').map(Number);
  const zup = (v) => [v.x, -v.z, v.y].map((n) => +n.toFixed(3)).join(',');
  const [, homeCam, homeAt] = cfg.views[first];
  let saveTimer = 0;
  function saveView() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
      const q = `?cam=${zup(camera.position)}&at=${zup(controls.target)}${ebenenQuery(looks, list)}${dimOn ? '' : '&dim=0'}`;
      const home = q === `?cam=${homeCam}&at=${homeAt}`;   // the default (Reset): nothing saved, bare URL
      if ((home ? '' : q) !== location.search) history.replaceState(history.state, '', home ? location.pathname : q);
      if (home) remove(storage, key); else write(storage, key, q);
    }, 300);
  }
  view(first);
  looks = readEbenen(query, list);
  dimOn = query.get('dim') !== '0';
  applyDims();
  applyLooks();
  tb.refresh();
  if (xyz('cam')) camera.position.copy(yup(xyz('cam')));
  if (xyz('at')) controls.target.copy(yup(xyz('at')));
  controls.update();
  applyCut();
  if (xyz('cam')) {                                  // a saved or linked view: name it if it is one
    spot = matching();
    tb.spot.set(spot ?? 'custom');
    heightsHidden = spot === 'top';
    applyDims();
  }
  controls.addEventListener('change', () => {
    if (anySolid) applyCut();
    if (spot && matching() !== spot) { spot = null; tb.spot.set('custom'); }
    saveView();
  });
  window.addEventListener('resize', () => {
    fit();
    renderer.setSize(window.innerWidth, window.innerHeight);
    labels.setSize(window.innerWidth, window.innerHeight);
  });
  fit();
  new ResizeObserver(fit).observe(tb.tools);
  await renderer.init();
  envMap = roomEnvironment(renderer);                              // metals reflect a neutral room, not black
  for (const set of setsBuilt.values()) setReflections(set, envMap);
  let t0;
  renderer.setAnimationLoop((now) => {
    controls.update();
    fire.tick(now / 1000);
    const t = now / 1000 - (t0 ??= now / 1000);
    if (slides.update(t)) for (const s of sliders) s.lines.position.subVectors(s.obj.position, s.home);
    if (swings.update(t)) for (const s of swingers) s.lines.quaternion.copy(s.home).invert().premultiply(s.obj.quaternion);
    if (lifts.update(t)) for (const s of lifters) {
      s.lines.position.copy(s.at).add(s.obj.position).sub(s.home);
      s.lines.quaternion.copy(s.turn).invert().premultiply(s.obj.quaternion);
    }
    renderer.render(scene, camera);
    labels.render(scene, camera);
    const screen = (v) => { const q = v.clone().project(camera); return q.z < 1 ? [(q.x + 1) / 2 * window.innerWidth, (1 - q.y) / 2 * window.innerHeight] : null; };
    for (const it of dimItems) [it.a, it.b] = it.p.map(screen);
    placeLabels(dimItems, [tb.tools, document.querySelector('.fl-title')]);
  });
  if (import.meta.env.DEV) window[cfg.hook] = { ready: true, view, setLooks, setLook: (layer, look) => setLooks({ [layer]: look }), looks: () => ({ ...looks }), visibleBox, cut: () => sides, wallsShown: () => walls.filter((w) => w.visible).map((w) => [w.userData.axis, w.userData.at]), backdrop: () => ({ grid: fine.visible, floor: floor.visible }),
    drawn: (name) => {                                                         // the look an object is drawn in now (null = hidden), and whether its lines show
      const m = meshes.find((q) => q.userData.node.name === name);
      return { look: m.userData.shown ? (m.material === surface ? 'skizze' : m.material.userData.look) : null, lines: lineGroups[layerKey(m.userData.node)].visible };
    },
    drains: () => (drains.group.visible ? drains.group.children.map((d) => [d.position.x, -d.position.z, d.position.y].map((v) => +v.toFixed(3))) : []),   // shown drain dots, model coords
    project: ([x, y, z]) => { const q = new THREE.Vector3(x, z, -y).project(camera); return [(q.x + 1) / 2 * window.innerWidth, (1 - q.y) / 2 * window.innerHeight]; },   // model point -> CSS pixel
    edges, dims: bp.extras.dims.length,
    textures: () => textures,                                                  // image textures loaded
    empty: () => meshes.filter((m) => { for (let o = m; o; o = o.parent) if (!o.visible) return false; return (m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count) === 0; }).map((m) => m.name || m.parent?.name),   // meshes drawn with nothing in them (#159)
    slides: slides.state,
    doors: swings.state,                                                       // the swinging doors
    lift: lifts.state,                                                         // the desk cranking up and down
    get camera() { const p = camera.position; return [p.x, -p.z, p.y]; },        // model z-up coords
    fire: () => fire.group.visible && fire.group.children[0].children[0].scale.y };   // a flame's height (0: off)
}
