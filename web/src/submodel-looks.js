// What a sub-model page draws for the layers' looks (#148; no three.js, pure): per object by its layer's look, the page-wide
// things (floor grid, floor, the room's plane walls, a stove's fire) by the Haus look and the Einbauten look. Skizze is the
// old Drahtmodell (see-through surface, edge lines on a grid), Massenmodell the old Masse (clay, no lines), Detail the old Gerendert.

import { shown } from './layers.js';

export const defaultLooks = (list) => Object.fromEntries(list.map((l) => [l.key, l.default]));

// set: which material an object's meshes get ('surface' = the see-through one, 'massen' / 'detail' = that look's set, null = hidden);
// lines: its edge lines show; solid: it draws solid (the cutaway culls its room's walls).
// Differs from layers.js on purpose: Massenmodell has no ink here (the old Masse had none; the house's inkShown has it).
export const objectDraw = (look) => ({
  visible: shown(look),
  set: { skizze: 'surface', massen: 'massen', detail: 'detail' }[look] ?? null,
  lines: look === 'skizze',
  solid: look === 'massen' || look === 'detail',
});

// the look of what is not an object: the Haus layer's (every page has one)
export const backdropLook = (looks) => looks.haus ?? 'skizze';

// planes: the plane walls' material ('line' / 'solid') or null (hidden)
export function pageDraw(looks) {
  const back = backdropLook(looks), { solid } = objectDraw(back);
  return { grid: back === 'skizze', floor: solid, planes: back === 'skizze' ? 'line' : solid ? 'solid' : null, fire: looks.einbauten === 'detail' };
}

// The cutaway's cull (#110): a triangle (box lo..hi per axis x, y) lies beyond the room on the camera's side (want: -1 camera
// below the room, 1 above, 0 within, per axis) when it is wholly outside the room's wall face plus SLACK. SLACK covers what hangs
// on a wall (the mirror frame's 2.5 cm, #182) and stays under the 10 cm of the nearest room-side thing.
export const SLACK = 0.03;
export const beyondRoom = (want, room, lo, hi, slack = SLACK) =>
  want.some((s, a) => (s < 0 && hi[a] <= room[a][0] + slack) || (s > 0 && lo[a] >= room[a][1] - slack));
