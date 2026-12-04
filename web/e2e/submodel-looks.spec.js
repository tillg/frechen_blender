// Issue #148, step 15: a sub-model page draws a look per layer (Haus, Einbauten, Möbel, Wasser), not one for the whole page.
// Skizze = the old Drahtmodell (see-through surface + edge lines on the grid), Massenmodell = the old Masse (clay, no lines),
// Detail = the old Gerendert (real materials); page-wide things (grid, floor) follow Haus, the fire Einbauten.
import { test, expect } from '@playwright/test';
import { shot, pixel } from './pixels.js';

async function open(page, name, query = '') {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(`/${name}.html${query}`);
  await page.waitForFunction((h) => window[h]?.ready === true, `__${name}`, { timeout: 60_000 });
  return errors;
}
const hook = (page, name, fn, ...args) => page.evaluate(([h, f, a]) => window[h][f](...a), [`__${name}`, fn, args]);
const colourful = (img) => {                                   // saturated pixels: real materials, the line drawing is grey
  let n = 0;
  for (let i = 0; i < img.data.length; i += 4) if (Math.max(...img.data.slice(i, i + 3)) - Math.min(...img.data.slice(i, i + 3)) > 40) n++;
  return n;
};

test('the default view is every layer in Skizze (Wasser Aus): lines, grid, see-through surface', async ({ page }) => {
  const errors = await open(page, 'bad');
  expect(await hook(page, 'bad', 'looks')).toEqual({ haus: 'skizze', einbauten: 'skizze', moebel: 'skizze', wasser: 'aus' });
  for (const name of ['Bad_Waende', 'Bad_Sanitaer', 'Bad_Moebel']) expect(await hook(page, 'bad', 'drawn', name)).toEqual({ look: 'skizze', lines: true });
  expect(await hook(page, 'bad', 'backdrop')).toEqual({ grid: true, floor: false });
  expect(errors).toEqual([]);
});

// the saturated share of a 9 x 9 pixel patch round a model point (CSS pixels of the shot)
async function patch(page, name, img, point) {
  const [px, py] = await hook(page, name, 'project', point);
  let n = 0;
  for (let dy = -4; dy <= 4; dy++) for (let dx = -4; dx <= 4; dx++) {
    const [r, g, b] = pixel(img, px + dx, py + dy);
    if (Math.max(r, g, b) - Math.min(r, g, b) > 25) n++;
  }
  return n / 81;
}
const middle = (box) => box.min.map((v, i) => (v + box.max[i]) / 2);

test('Haus Skizze + Möbel Detail in one frame: the wall pixel is see-through, the furniture pixel coloured', async ({ page }) => {
  const errors = await open(page, 'bad', '?ebenen=moebel.detail');
  expect(await hook(page, 'bad', 'looks')).toEqual({ haus: 'skizze', einbauten: 'skizze', moebel: 'detail', wasser: 'aus' });
  expect(await hook(page, 'bad', 'drawn', 'Bad_Waende')).toEqual({ look: 'skizze', lines: true });
  expect(await hook(page, 'bad', 'drawn', 'Bad_Moebel')).toEqual({ look: 'detail', lines: false });
  expect(await hook(page, 'bad', 'drawn', 'Bad_Sanitaer')).toEqual({ look: 'skizze', lines: true });
  await page.waitForTimeout(1500);
  const cabinet = await hook(page, 'bad', 'visibleBox', 'Bad_Moebel');              // the pine Schrankwand
  const furniture = [...middle(cabinet).slice(0, 2), cabinet.min[2] + 0.3 * (cabinet.max[2] - cabinet.min[2])];   // low: clear of the dimension labels
  const walls = await hook(page, 'bad', 'visibleBox', 'Bad_Waende');
  const wall = [walls.min[0], middle(walls)[1], middle(walls)[2]];                  // the west wall's outer face, mid height
  const img = await shot(page, 'sub_looks_moebel_detail.png');
  expect(await patch(page, 'bad', img, furniture)).toBeGreaterThan(0.8);
  expect(await patch(page, 'bad', img, wall)).toBeLessThan(0.1);
  expect(colourful(img)).toBeGreaterThan(1500);
  // the same views with Möbel in Skizze: the furniture patch is mostly grey (the ink lines tint it a little)
  await open(page, 'bad');
  await page.waitForTimeout(1000);
  expect(await patch(page, 'bad', await shot(page, 'sub_looks_all_skizze.png'), furniture)).toBeLessThan(0.3);
  expect(errors).toEqual([]);
});

test('setLook / setLooks switch a layer at once; Massenmodell has no lines, Aus hides, Haus follows grid and floor', async ({ page }) => {
  await open(page, 'bad');
  await hook(page, 'bad', 'setLook', 'haus', 'massen');
  expect(await hook(page, 'bad', 'drawn', 'Bad_Waende')).toEqual({ look: 'massen', lines: false });
  expect(await hook(page, 'bad', 'backdrop')).toEqual({ grid: false, floor: true });
  await hook(page, 'bad', 'setLooks', { haus: 'aus', moebel: 'detail', einbauten: 'detail' });
  expect(await hook(page, 'bad', 'drawn', 'Bad_Waende')).toEqual({ look: null, lines: false });
  expect(await hook(page, 'bad', 'backdrop')).toEqual({ grid: false, floor: false });
  expect((await hook(page, 'bad', 'looks')).einbauten).toBe('detail');
  expect(await hook(page, 'bad', 'drawn', 'Bad_Sanitaer')).toEqual({ look: 'detail', lines: false });
  await hook(page, 'bad', 'setLook', 'haus', 'detail');
  expect(await hook(page, 'bad', 'drawn', 'Bad_Waende')).toEqual({ look: 'detail', lines: false });
});

test('Wasser shows the drain dots (Bad: 3), Aus none', async ({ page }) => {
  await open(page, 'bad');
  expect(await hook(page, 'bad', 'drains')).toEqual([]);
  await hook(page, 'bad', 'setLook', 'wasser', 'ein');
  expect(await hook(page, 'bad', 'drains')).toHaveLength(3);
});

test('Ofen: the fire shows with Einbauten Detail only', async ({ page }) => {
  await open(page, 'ofen', '?cam=3.6,-3.6,1&at=0.95,0.95,0.6');
  expect(await hook(page, 'ofen', 'looks')).toEqual({ haus: 'skizze', einbauten: 'skizze' });
  expect(await page.evaluate(() => window.__ofen.fire())).toBeFalsy();
  await hook(page, 'ofen', 'setLook', 'einbauten', 'massen');
  expect(await page.evaluate(() => window.__ofen.fire())).toBeFalsy();
  await hook(page, 'ofen', 'setLook', 'einbauten', 'detail');
  await page.waitForTimeout(500);
  expect(await page.evaluate(() => window.__ofen.fire())).toBeGreaterThan(0);
  expect(await hook(page, 'ofen', 'backdrop')).toEqual({ grid: true, floor: false });   // the backdrop follows Haus (Skizze), not Einbauten
});

test('the cutaway culls the room walls only of an object drawn solid (Skizze is not cut)', async ({ page }) => {
  await open(page, 'bad', '?cam=-6,1.9,2&at=1.0,1.9,0.8');                // from the west, outside the room
  expect(await hook(page, 'bad', 'cut')).toEqual([0, 0]);                  // Skizze: nothing cut
  await hook(page, 'bad', 'setLook', 'haus', 'detail');
  expect((await hook(page, 'bad', 'cut'))[0]).toBe(-1);
  expect((await hook(page, 'bad', 'visibleBox', 'Bad_Waende', true)).beyond).toBe(0);
  await hook(page, 'bad', 'setLook', 'haus', 'skizze');
  expect(await hook(page, 'bad', 'cut')).toEqual([0, 0]);
});
