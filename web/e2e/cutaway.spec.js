// Sub-model pages, solid looks (Massenmodell, Detail): the wall pieces between the camera and the room are
// cut away, so a Standpunkt like "Schräg" shows the fixtures, not a wall (#110). In Skizze (the old Drahtmodell) nothing is cut.
import { test, expect } from '@playwright/test';

// the ebenen= query of every layer in one look (#148; the old look=wire|mass|full)
const EBENEN = {
  wire: '',
  mass: '&ebenen=haus.massen,einbauten.massen,moebel.massen',
  full: '&ebenen=haus.detail,einbauten.detail,moebel.detail',
};

const PAGES = [
  ['elternbad', '__elternbad', 'Elternbad', '?cam=6.4,5.0,5.0&at=1.5,1.1,0.7', {}],
  ['gaestebad', '__gaestebad', 'Gaestebad', '?cam=4.6,4.9,4.2&at=1.1,1.5,0.8', {}],
  ['gaeste_wc', '__gaeste_wc', 'GaesteWC', '?cam=-1.6,4.6,3.4&at=1.1,0.9,0.8', {}],
  ['bad', '__bad', 'Bad', '?cam=6.6,-1.4,4.4&at=1.0,1.9,0.8', {}],            // #99: the Bad and Gäste-WC pages have their four walls
];

for (const [page, hook, prefix, view, room] of PAGES) {
  test(`${page}: Schräg in Detail/Massenmodell cuts away the near walls, Skizze keeps them`, async ({ page: p }) => {
    for (const look of ['full', 'mass']) {
      await p.goto(`/${page}.html${view}${EBENEN[look]}`);
      await p.waitForFunction((h) => window[h]?.ready === true, hook);
      const box = (name) => p.evaluate(([h, n]) => window[h].visibleBox(n), [hook, `${prefix}_${name}`]);
      expect(await box('Sanitaer'), 'fixtures stay').not.toBeNull();
      for (const n of ['Waende', 'Fenster_Tueren']) expect((await box(n))?.beyond ?? 0, `${n} between camera and room`).toBe(0);
      expect((await box('Waende')).max[2], 'the far walls stay').toBeGreaterThan(2);
    }
    await p.goto(`/${page}.html${view}${EBENEN.wire}`);
    await p.waitForFunction((h) => window[h]?.ready === true, hook);
    const all = await p.evaluate(([h, n]) => ({ vis: window[h].visibleBox(n), cut: window[h].cut() }), [hook, `${prefix}_Waende`]);
    expect(all.cut).toEqual([0, 0]);
    expect(all.vis.beyond, 'nothing cut in Skizze').toBeGreaterThan(0);
  });
}

test('gaeste_wc: Vom Flur in Detail/Massenmodell keeps the shoe rack in the hall, it is no wall (#117)', async ({ page: p }) => {
  for (const look of ['full', 'mass']) {
    await p.goto(`/gaeste_wc.html?cam=0.9,4.4,1.6&at=1.1,0.6,1.0${EBENEN[look]}`);
    await p.waitForFunction(() => window.__gaeste_wc?.ready === true);
    const box = (n) => p.evaluate((o) => window.__gaeste_wc.visibleBox(o), `GaesteWC_${n}`);
    for (const n of ['Schuhregal', 'Kleidung']) {
      const b = await box(n);
      expect(b, `${n} drawn in ${look}`).not.toBeNull();
      expect(b.max[1], `${n} whole, to its hall edge`).toBeGreaterThan(1.7);
    }
    expect((await box('Waende'))?.beyond ?? 0, 'the wall between camera and room is still cut').toBe(0);
  }
});

test('kueche: Schräg in Massenmodell/Detail leaves out the wall planes in front of the cabinets, Skizze and Südzeile keep them (#118)', async ({ page: p }) => {
  const shown = () => p.evaluate(() => window.__kueche.wallsShown());
  for (const look of ['mass', 'full']) {
    await p.goto(`/kueche.html?cam=4.6,4.4,3.6&at=1.1,1.1,0.8${EBENEN[look]}`);
    await p.waitForFunction(() => window.__kueche?.ready === true);
    const walls = await shown();
    expect(walls.some(([axis, at]) => axis === 1 && at > 3), `the north wall (Nordzeile) is cut in ${look}`).toBe(false);
    expect(walls.some(([axis, at]) => axis === 1 && at < 1), 'the south wall stays').toBe(true);
    expect(walls.some(([axis, at]) => axis === 0 && at < 1), 'the west wall stays').toBe(true);
  }
  await p.goto('/kueche.html?cam=4.6,4.4,3.6&at=1.1,1.1,0.8');
  await p.waitForFunction(() => window.__kueche?.ready === true);
  expect((await shown()).length, 'nothing cut in Skizze').toBe(6);
  await p.goto('/kueche.html?cam=1.5,2.5,1.6&at=1.5,0,1.0&ebenen=haus.massen,einbauten.massen');            // Südzeile, from inside the U
  await p.waitForFunction(() => window.__kueche?.ready === true);
  expect((await shown()).length, 'from inside nothing is cut').toBe(6);
});

test('kueche: Schräg in Massenmodell/Detail cuts the Wandlampen with their wall, those on the kept walls stay (#122)', async ({ page: p }) => {
  await p.goto('/kueche.html?cam=4.6,4.4,3.6&at=1.1,1.1,0.8');
  await p.waitForFunction(() => window.__kueche?.ready === true);
  const all = await p.evaluate(() => window.__kueche.visibleBox('Kueche_Wandlampen'));    // Skizze: nothing cut
  expect(all, 'the page has Wandlampen').not.toBeNull();
  for (const look of ['mass', 'full']) {
    await p.goto(`/kueche.html?cam=4.6,4.4,3.6&at=1.1,1.1,0.8${EBENEN[look]}`);
    await p.waitForFunction(() => window.__kueche?.ready === true);
    const cut = await p.evaluate(() => window.__kueche.visibleBox('Kueche_Wandlampen'));
    expect(cut, `lamps on the kept walls stay in ${look}`).not.toBeNull();
    // a lamp's rosette sits on its wall: none on the camera-side north wall (y 3.225) is drawn ...
    expect(cut.max[1], `no lamp on the north wall in ${look}`).toBeLessThan(all.max[1] - 0.1);
    // ... the lamps on the kept west and south walls are drawn whole (the south one, west of the window, reaches x 0.918;
    // since 2026-12-30 the easternmost lamp hangs on the north wall, over the sink)
    expect(cut.min[0], `the west wall keeps its lamps in ${look}`).toBeLessThan(all.min[0] + 0.01);
    expect(cut.min[1], `the south wall keeps its lamps in ${look}`).toBeLessThan(all.min[1] + 0.01);
    expect(cut.max[0], `the south lamps are whole in ${look}`).toBeCloseTo(0.918, 2);
  }
});

// #182: a wall-hung mirror frame (2.5 cm deep) and the lamps beside it go with their wall, nothing floats
for (const [page, hook, prefix, cam, at, lampsGone] of [
  ['bad', '__bad', 'Bad', '-8.3,2.0,6.6', '1.0,2.0,1.2', (b) => b.min[0] > 0.5],           // west lamps x 0.5 are gone, the south one stays
  ['gaestebad', '__gaestebad', 'Gaestebad', '2.0,12.0,6.0', '2.0,2.0,1.2', (b) => b.max[1] < 2.5],  // the north lamps (y 3.11 - 0.5)
  ['elternbad', '__elternbad', 'Elternbad', '2.0,-10.0,6.0', '2.0,2.0,1.2', (b) => b === null],   // all three lamps hang on the south wall
]) {
  test(`${page}: the mirror frame and its lamps are culled with the wall when the camera is on that side (#182)`, async ({ page: p }) => {
    await p.goto(`/${page}.html?cam=${cam}&at=${at}${EBENEN.full}`);
    await p.waitForFunction((h) => window[h]?.ready === true, hook);
    const sides = await p.evaluate((h) => window[h].cut(), hook);
    const spiegel = await p.evaluate(([h, n]) => window[h].visibleBox(n), [hook, `${prefix}_Spiegel`]);
    const side = [0, 1].findIndex((a) => sides[a]);
    expect(side, 'camera is outside the room on one axis').toBeGreaterThanOrEqual(0);
    expect(spiegel, `${prefix}_Spiegel`).toBeNull();
    const lamps = await p.evaluate(([h, n]) => window[h].visibleBox(n), [hook, `${prefix}_Wandlampen`]);
    expect(lampsGone(lamps), `${prefix}_Wandlampen on the cut wall go with it: ${JSON.stringify(lamps)}`).toBe(true);
  });
}
