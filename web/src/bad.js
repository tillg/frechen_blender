// Bad Großeltern sub-model (bad.html): the grandparents' bathroom of house_core.build_bad()
// (code/bad.py, #66, #135): the WC / shower zone in the south (no wall to the rest since #135), the Waschbecken doppelt
// on the west wall under the narrowed west window, the Schrankwand on the north wall, drawn by submodel.js. Model origin: the room's inner SW corner; the room is
// 2.048 x 3.817 m, open to the bedroom in the east.
import { startSubmodel } from './submodel.js';

await startSubmodel({
  glb: 'bad.glb',
  views: {
    iso: ['Schräg', [6.6, -1.4, 4.4], [1.0, 1.9, 0.8]],         // from the bedroom side, above
    top: ['Von oben', [1.024, 1.9, 10.5], [1.024, 1.901, 0.0]],   // plan, north at the top
    niche: ['In die Nische', [1.52, 2.45, 1.7], [1.47, 0.4, 0.6]],     // from the room into the WC / shower zone (#135: no door)
  },
  colors: { Bad_Sanitaer: 0x2b5f8e, Bad_Moebel: 0x8a5a2b, Bad_Fliesen: 0x4f7a5a, Bad_Waende: 0x8a8a8a },
  walls: [],                                                                      // the four walls are real (#99)
  grid: [1.024, 1.9],
  sun: [[4.5, 1.2, 5.0], [1.0, 1.9, 0.5]],
  hook: '__bad',
});
