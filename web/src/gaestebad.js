// Gästebad sub-model page (gaestebad.html): the OG Bad at the end of the Flur of house_core.build_gaestebad()
// (code/gaestebad.py, issue #18) with the pieces of its four walls, drawn by submodel.js. Model origin:
// the room's inner SW corner; the room spans x 0..2.26, y 0..3.11 (#32): the shower in the SW corner (x 0..1.01,
// to y 1.40, limestone walls), a glass pane, the freestanding slipper tub along the west wall (y 1.43..3.08) under
// the window, its head end to the shower, the glass
// wall (x 1.01, to y 0.88) and east of it the WC, the basin on the north wall between the tub and the door.
import { startSubmodel } from './submodel.js';

await startSubmodel({
  glb: 'gaestebad.glb',
  views: {
    iso: ['Schräg', [4.6, 4.9, 4.2], [1.1, 1.5, 0.8]],             // from the Flur's side (north-east), above
    top: ['Von oben', [1.13, 1.55, 9.0], [1.13, 1.551, 0.0]],      // plan, north at the top
    door: ['Von der Tür', [2.1, 2.6, 1.6], [0.2, 0.6, 0.7]],       // inside the Flur door, looking at shower and tub
  },
  colors: { Gaestebad_Sanitaer: 0x2b5f8e, Gaestebad_Spiegel: 0x2b5f8e, Gaestebad_Wandlampen: 0x8a6a2b,
    Gaestebad_Fliesen: 0x4f7a5a, Gaestebad_Waende: 0x8a8a8a,
    Gaestebad_Innentueren: 0x8a5a2b, Gaestebad_Gaestebadtuer: 0x8a5a2b, Gaestebad_Fenster_Tueren: 0x4f7a5a },
  walls: [],
  grid: [1.13, 1.55],
  sun: [[3.0, 4.0, 5.0], [1.1, 1.5, 0.5]],
  hook: '__gaestebad',
});
