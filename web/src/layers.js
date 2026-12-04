// The layers of the house page (#148): Haus, Einbauten (the fixed interiors: sanitary, kitchen, stoves,
// Speis, Garderobe, Wandlampen), Möbel (the loose furnishings = the stage Eingerichtet's furniture) and
// Wasser (the drains, code/house_core.py DRAINS), each with a look (Aus / Skizze / Massenmodell / Detail). A node's layer is
// its extras.layer (code/export_gltf.py); a plan version without it falls back to furniture -> Möbel, the surroundings -> none,
// the rest -> Haus.
import * as THREE from 'three/webgpu';

// the layer of a node's userData: 'haus' | 'einbauten' | 'moebel', null = outside the layers (Umgebung, always shown)
export const layerOf = (u) => u.layer ?? (u.collection === 'Umgebung' ? null : u.furniture ? 'moebel' : 'haus');

// The Ebenen menu's data (#148): the layer list comes from extras.layers (code/house_core.py LAYERS); a plan version without
// it offers Haus, plus Möbel when its nodes are marked furniture. nodes: the nodes' extras.
const FULL = ['skizze', 'massen', 'detail'];
export const layerList = (extras, nodes) => (extras?.layers?.length ? extras.layers : [
  { key: 'haus', title: 'Haus', default: 'skizze', looks: FULL },
  ...((nodes ?? []).some((u) => u.furniture) ? [{ key: 'moebel', title: 'Möbel', default: 'aus', looks: FULL }] : []),
]);
// a look is 'aus' | 'skizze' | 'massen' | 'detail' (| 'ein' for Wasser); looks = {layer key: look}
export const lookOf = (layer, looks) => looks[layer.key] ?? layer.default;
export const shown = (look) => look !== 'aus';
export const inkShown = (look) => look === 'skizze' || look === 'massen';   // the ink lines p = 0..1 drew
export const envLook = (looks) => looks.haus ?? 'skizze';                    // garden, sky and paper follow the Haus look
export const furnished = (looks) => (looks.moebel ?? 'aus') !== 'aus';       // what "Eingerichtet" was: doors swing, table swaps
// What follows the Haus look (#148): the garden (a one-hot weight of Skizze / Massenmodell / Detail, null when Haus is Aus), the stoves'
// fires (Einbauten Detail; a plan version without that layer: the Haus look), the dusk (Abend only shows with Haus Detail) and
// whether the Licht switch has any effect.
export const environment = (looks, sun) => {
  const haus = envLook(looks);
  return {
    garden: haus === 'aus' ? null : { sketch: +(haus === 'skizze'), massing: +(haus === 'massen'), detail: +(haus === 'detail') },
    fire: (looks.einbauten ?? haus) === 'detail',
    dusk: sun && haus === 'detail' ? 1 : 0,
    light: haus === 'detail',
  };
};

// the Rundgang's looks: every layer that has a Detail look shows it, the others (Wasser) stay as the user had them
export const tourLooks = (list, looks) => ({ ...looks, ...Object.fromEntries(list.filter((l) => l.looks.includes('detail')).map((l) => [l.key, 'detail'])) });

// the drains as dots: model point (y-up) and the cutaway level it goes with (an old file has none)
export const drainDots = (drains) => (drains ?? []).map((d) => ({
  kind: d.kind, at: [d.at[0], d.at[2], -d.at[1]], level: d.level === 'OG' ? 'og' : 'base',
}));

const BLUE = 0x1e88e5, R = 0.07;

// Wasser: a blue dot at every drain, drawn over the walls (no depth test) like a layer of a plan; only the
// top shown storey's (main.js applyVisibility). Not part of the Blueprint's geometry: no shadow, no ink, no clicks.
export function createDrains(drains) {
  const group = new THREE.Group(), dots = drainDots(drains);
  const geo = new THREE.SphereGeometry(R, 16, 12);
  const mat = new THREE.MeshBasicMaterial({ color: BLUE, transparent: true, depthTest: false, depthWrite: false });
  group.name = 'Wasser';
  group.visible = false;
  for (const d of dots) {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(...d.at);
    m.renderOrder = 10;
    m.castShadow = m.receiveShadow = false;
    m.userData = { kind: d.kind, level: d.level, collection: 'Wasser' };
    group.add(m);
  }
  return { group, available: dots.length > 0 };
}
