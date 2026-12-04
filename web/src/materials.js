// TSL materials from the MAT_DEF extras in the GLB, following make_materials() in build_house.py:
// wood/speck: noise in object space -> colour ramp 0.35..0.68 -> value (and hue) varied by _rnd;
// wood and bump: noise height -> bump. One material per FL_* covers all stages:
// colour = mix(clay, detail, uDetail), Skizze paper via emissive (uPaper). image: a picture
// (path under public/) mapped in object space, local x / size[0] and model z / size[1] from the
// object's pivot (its lower-left corner), also its emission (a screen).
import * as THREE from 'three/webgpu';
import {
  attribute, bumpMap, clamp, color, float, hue, mix, mx_fractal_noise_float, normalView, positionLocal, texture, vec2, vec3,
} from 'three/tsl';

export const PAPER = 0xf3efe6;
export const CLAY = 0xeeebe4;

export const srgbToLinear = (v) => {
  const c = v / 255;
  return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
};

const AXIS = ['x', 'z', 'y'];          // three.js local axis i holds model axis AXIS[i] (x, z, -y)

// Blender Noise Texture (Scale 5, Roughness 0.6) as a 0..1 factor around 0.5
const noise = (scale, octaves) =>
  mx_fractal_noise_float(positionLocal.mul(scale).mul(5), octaves, 2, 0.6).mul(0.3).add(0.5);

const ramp = (fac, c1, c2) => mix(color(...c1), color(...c2), clamp(fac.sub(0.35).div(0.33), 0, 1));

function detail(d, base, image) {
  const rnd = attribute('_rnd', 'float');
  if (image) return { col: texture(image, vec2(positionLocal.x.div(d.size[0]), positionLocal.y.div(d.size[1]))).rgb, height: null, usesRnd: false };
  if (!d.wood && !d.speck) return { col: color(...base.slice(0, 3)), height: null, usesRnd: false };
  const [c1, c2, p] = d.wood || d.speck;
  const scale = d.wood ? vec3(...AXIS.map((a) => (a === p ? 1.5 : 60))) : vec3(p, p, p);
  const fac = noise(scale, 6);
  let col = ramp(fac, c1, c2).mul(rnd.mul(0.5).add(0.75));
  if (d.hue) col = hue(col, rnd.sub(0.5).mul(d.hue * 2 * Math.PI));
  return { col, height: d.wood ? [fac, 0.15] : null, usesRnd: true };
}

export function makeMaterials(defs, { uPaper, uDetail, uDusk = float(1), textureBase = '/', onTexture = () => {} }) {   // uDusk: lamps marked night
  const out = {};
  for (const { name, extras: d } of defs) {
    let image = null;                              // loads in the background; onTexture once it is there
    if (d.image) {
      const url = textureBase + d.image;
      image = new THREE.TextureLoader().load(url, onTexture, undefined, () => console.error(`texture missing: ${url}`));
      image.colorSpace = THREE.SRGBColorSpace;
      image.anisotropy = 8;
    }
    const base = d.paint ? [...d.paint.map(srgbToLinear), (d.rgba || [0, 0, 0, 1])[3]]
      : d.rgba || [...d[d.wood ? 'wood' : 'speck'].slice(0, 2).reduce((a, b) => a.map((x, i) => (x + b[i]) / 2)), 1];
    const m = new THREE.MeshStandardNodeMaterial();
    const { col, height, usesRnd } = detail(d, base, image);
    m.colorNode = mix(color(CLAY), col, uDetail).mul(uPaper.oneMinus());
    let emissive = color(PAPER).mul(uPaper);
    if (d.emit) emissive = emissive.add((image ? col : color(...base.slice(0, 3))).mul(d.emit).mul(uDetail).mul(d.night ? uDusk : 1));
    m.emissiveNode = emissive;
    m.roughnessNode = mix(float(0.9), float(d.rough ?? 0.8), uDetail);
    m.metalnessNode = float(d.metal ?? 0).mul(uDetail);
    const bump = d.bump ? [noise(vec3(d.bump[0], d.bump[0], d.bump[0]).div(5), 8), d.bump[1]] : height;
    if (bump) m.normalNode = mix(normalView, bumpMap(bump[0], bump[1] * 0.05), uDetail).normalize();
    if (d.alpha !== undefined) {
      m.transparent = true;
      m.opacityNode = mix(float(1), float(d.alpha), uDetail);
    }
    m.polygonOffset = true;                         // the ink lines win the depth test
    m.polygonOffsetFactor = m.polygonOffsetUnits = 1;
    m.name = name;
    m.userData = { kind: d.kind, base, emit: d.emit, night: d.night, alpha: d.alpha, usesRnd, metal: d.metal ?? 0 };
    out[name] = m;
  }
  return out;
}

// A look (#148) is a material set with fixed uniforms: paper (Skizze) / clay (Massenmodell) / real materials (Detail). Each layer
// of the house page gets the set of its look, so layers can differ in one frame; a look switches at once (no blend).
export const LOOK_UNIFORMS = { skizze: { paper: 1, detail: 0 }, massen: { paper: 0, detail: 0 }, detail: { paper: 0, detail: 1 } };

// opts as makeMaterials without uPaper/uDetail (uDusk is shared by passing the same one to every set)
export function makeLookSet(defs, look, opts) {
  const u = LOOK_UNIFORMS[look];
  if (!u) throw new Error(`no material set for look '${look}'`);
  const uPaper = float(u.paper), uDetail = float(u.detail);
  const set = makeMaterials(defs, { ...opts, uPaper, uDetail });
  for (const m of Object.values(set)) {
    Object.assign(m.userData, { look, uPaper, uDetail });
    if (m.userData.alpha !== undefined) m.depthWrite = look !== 'detail';   // glass: only Detail sees through the windows
  }
  return set;
}

// look -> its set, built on first use (every set is a full copy of the node materials: compile cost)
export function lookSets(defs, opts) {
  const built = {};
  return (look) => (built[look] ??= makeLookSet(defs, look, opts));
}

// A metal shows only what it reflects, and the viewer has no world: fully metallic materials
// (metal >= 0.5: Metall, Spiegel, ...) would render black. They get envMap (a PMREM of a neutral world,
// light above, mid grey below, made by roomEnvironment() once the renderer is up); the rest stays lit by the scene's lights only.
// Returns the names of the materials that got it.
export function setReflections(mats, envMap) {
  const out = [];
  for (const [name, m] of Object.entries(mats)) {
    if (m.userData.metal < 0.5) continue;
    m.envMap = envMap;
    m.needsUpdate = true;
    out.push(name);
  }
  return out;
}

export function roomEnvironment(renderer) {
  const world = new THREE.Scene();
  for (const [col, theta] of [[0xf2f0ec, 0], [0x8c8a86, Math.PI / 2]]) {          // upper / lower half
    world.add(new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16, 0, Math.PI * 2, theta, Math.PI / 2),
      new THREE.MeshBasicMaterial({ color: col, side: THREE.BackSide })));
  }
  return new THREE.PMREMGenerator(renderer).fromScene(world, 0.04).texture;
}

// glass writes depth until the detail stage, so the Skizze keeps hiding the interior
export function updateStage(mats, w) {
  const see = w.detail + w.built >= 0.5;
  for (const m of Object.values(mats)) {
    if (m.userData.alpha === undefined || m.depthWrite === !see) continue;
    m.depthWrite = !see;
    m.needsUpdate = true;
  }
}
