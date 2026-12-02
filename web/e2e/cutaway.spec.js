// Sub-model pages, solid looks (Masse, Gerendert): the wall pieces between the camera and the room are
// cut away, so a Standpunkt like "Schräg" shows the fixtures, not a wall (#110). In "Drahtmodell" nothing is cut.
import { test, expect } from '@playwright/test';

const PAGES = [
  ['elternbad', '__elternbad', 'Elternbad', '?cam=6.4,5.0,5.0&at=1.5,1.1,0.7', {}],
  ['gaestebad', '__gaestebad', 'Gaestebad', '?cam=4.6,4.9,4.2&at=1.1,1.5,0.8', {}],
  ['gaeste_wc', '__gaeste_wc', 'GaesteWC', '?cam=-1.6,4.6,3.4&at=1.1,0.9,0.8', {}],
];

for (const [page, hook, prefix, view, room] of PAGES) {
  test(`${page}: Schräg in Gerendert/Masse cuts away the near walls, Drahtmodell keeps them`, async ({ page: p }) => {
    for (const look of ['full', 'mass']) {
      await p.goto(`/${page}.html${view}&look=${look}`);
      await p.waitForFunction((h) => window[h]?.ready === true, hook);
      const box = (name) => p.evaluate(([h, n]) => window[h].visibleBox(n), [hook, `${prefix}_${name}`]);
      expect(await box('Sanitaer'), 'fixtures stay').not.toBeNull();
      for (const n of ['Waende', 'Fenster_Tueren']) expect((await box(n))?.beyond ?? 0, `${n} between camera and room`).toBe(0);
      if (prefix !== 'GaesteWC') expect((await box('Waende')).max[2], 'the far walls stay').toBeGreaterThan(2);   // the Gäste-WC's one wall is the near one
    }
    await p.goto(`/${page}.html${view}&look=wire`);
    await p.waitForFunction((h) => window[h]?.ready === true, hook);
    const all = await p.evaluate(([h, n]) => ({ vis: window[h].visibleBox(n), cut: window[h].cut() }), [hook, `${prefix}_${prefix === 'GaesteWC' ? 'Fenster_Tueren' : 'Waende'}`]);
    expect(all.cut).toEqual([0, 0]);
    expect(all.vis.beyond, 'nothing cut in the wire look').toBeGreaterThan(0);
  });
}
