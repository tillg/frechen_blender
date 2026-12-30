// Küche sub-model (kueche.html): the kitchen of house_core.build_kueche() (code/kueche.py, #65, #66): a U in the
// Essen's SW corner, the Westzeile along the Heizraum wall (cooktop 90), the Südzeile along the terrace wall
// (drawers, the Wamsler partly under the window) and the Nordzeile along the Speis's drywall (dishwasher, sink, drawers), drawn by
// submodel.js. Model origin: the room's inner SW corner; the U spans x 0..2.40, y 0..3.225.
import { startSubmodel } from './submodel.js';

const WIN = [1.059, 1.958, 1.03, 2.0];                             // the south window: x from, to, sill, head

await startSubmodel({
  glb: 'kueche.glb',
  views: {
    iso: ['Schräg', [4.6, 4.4, 3.6], [1.1, 1.1, 0.8]],               // from the open north-east (Essen), above
    top: ['Von oben', [1.3, 1.4, 8.0], [1.3, 1.401, 0.0]],           // plan, north at the top
    zeile: ['Südzeile', [1.5, 2.5, 1.6], [1.5, 0.0, 1.0]],           // from inside the U onto the Südzeile and its window
  },
  colors: { Kueche_Kueche: 0x8a5a2b, Kueche_Herd: 0x555555 },
  walls: [[3.225, 2.4, [0, 1.6125, 1.2], Math.PI / 2],              // west (Heizraum)
          [2.9, 2.4, [1.45, 3.225, 1.2], 0],                         // north (the Speis's drywall, #66)
          [WIN[0], 2.4, [WIN[0] / 2, 0, 1.2], 0], [2.9 - WIN[1], 2.4, [(2.9 + WIN[1]) / 2, 0, 1.2], 0],   // south
          [WIN[1] - WIN[0], WIN[2], [(WIN[0] + WIN[1]) / 2, 0, WIN[2] / 2], 0],                            // (terrace),
          [WIN[1] - WIN[0], 2.4 - WIN[3], [(WIN[0] + WIN[1]) / 2, 0, (2.4 + WIN[3]) / 2], 0]],           // the window
  grid: [1.3, 1.4],
  sun: [[5.0, 4.0, 5.0], [1.2, 1.2, 0.5]],
  hook: '__kueche',
});
