// #131: a click on the dining table swaps it between the 2.00 table across (8 chairs) and the 3.00 table north-south
// (10 chairs): the swap group "Esstisch" (code/house_core.py SWAP); a drag (orbiting) does not swap.
import { test, expect } from '@playwright/test';

const URL = '/?cam=6.9,0.5,9.0&at=6.9,3.0,0.5&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=eg';                  // Möbel on, from above the Essen

test('a click on the dining table swaps the small and the big table, a drag does not', async ({ page }) => {
  await page.goto(URL);
  await page.waitForFunction(() => window.__fl?.ready === true);
  const vis = () => page.evaluate(() => ['EG_Tisch', 'EG_Stuehle', 'EG_Tisch_Gross', 'EG_Stuehle_Gross'].map((n) => window.__fl.visible(n)));
  const at = (...p) => page.evaluate((q) => window.__fl.project(...q), p);
  expect(await vis()).toEqual([true, true, false, false]);
  const small = await at(7.3, 2.0275, 0.76);                                  // on the small table's top, off the big one
  await page.mouse.move(small.x, small.y); await page.mouse.down(); await page.mouse.move(small.x + 40, small.y); await page.mouse.up();
  expect(await vis()).toEqual([true, true, false, false]);                    // dragged: no swap
  await page.goto(URL);
  await page.waitForFunction(() => window.__fl?.ready === true);
  await page.mouse.click(small.x, small.y);
  await expect.poll(vis).toEqual([false, false, true, true]);
  expect(await page.evaluate(() => window.__fl.swaps)).toEqual({ Esstisch: true, bruestung: false });
  const big = await at(6.7225, 4.0, 0.76);                                    // on the big table's top, off the small one
  await page.mouse.click(big.x, big.y);
  await expect.poll(vis).toEqual([true, true, false, false]);
});
