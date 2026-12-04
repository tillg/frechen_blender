// #159: no sub-model page draws a mesh with an index count of 0 (WebGPU warns on every such draw).
import { test, expect } from '@playwright/test';
import { choose, chooseAllLooks } from './menu.js';

for (const [page_, hook] of [['bad', '__bad'], ['elternbad', '__elternbad'], ['gaeste_wc', '__gaeste_wc'], ['gaestebad', '__gaestebad']]) {
  test(`${page_} page draws no empty mesh in any look or view`, async ({ page }) => {
    await page.goto(`/${page_}.html`);
    await page.waitForFunction((h) => window[h]?.ready === true, hook);
    for (const look of ['Skizze', 'Massenmodell', 'Detail']) {
      await chooseAllLooks(page, look);
      for (const view of ['Schräg', 'Von oben']) {
        await choose(page, 'Standpunkt', view);
        await page.waitForTimeout(300);
        expect(await page.evaluate((h) => window[h].empty(), hook), `${page_} ${look} ${view}`).toEqual([]);
      }
    }
  });
}
