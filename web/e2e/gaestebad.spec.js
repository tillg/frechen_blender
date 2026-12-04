// The Gästebad sub-model page (gaestebad.html, #18): house_core.build_gaestebad() (code/gaestebad.py) with its dimensions.
import { test, expect } from '@playwright/test';
import { choose, chooseAllLooks } from './menu.js';
import { existsSync, readFileSync } from 'node:fs';
import { shot } from './pixels.js';

const file = new URL('../public/gaestebad.glb', import.meta.url);
const glb = existsSync(file) ? readFileSync(file) : null;
const DIMS = glb ? JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)).toString()).scenes[0].extras.dims : [];

test('Gästebad page draws shower, tub, WC niche and basin with the core dimensions, without errors', async ({ page }) => {
  const errors = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/gaestebad.html');
  await page.waitForFunction(() => window.__gaestebad?.ready === true);
  expect(await page.evaluate(() => window.__gaestebad.edges)).toBeGreaterThan(50);
  expect(DIMS.length).toBeGreaterThan(10);
  await expect(page.locator('.dim')).toHaveCount(DIMS.length);
  for (const t of ['Raumbreite 226', 'Raumtiefe 311', 'WC 125.1', 'Dusche 100.9 × 140.5', 'Glas 88', 'Glas 82.3', 'Durchgang 52.5', 'Wanne 165 × 75', 'Waschbecken 60', 'Spiegel 80 × 85', 'Tür 81']) {
    await expect(page.locator('.dim', { hasText: t })).toBeVisible();
  }
  for (const [view, look] of [['Schräg', 'Skizze'], ['Von oben', 'Massenmodell'], ['Von der Tür', 'Detail']]) {
    await choose(page, 'Standpunkt', view);
    await chooseAllLooks(page, look);
    await page.waitForTimeout(600);
    const img = await shot(page, `gaestebad_e2e_${look}.png`);
    let ink = 0;
    for (let i = 0; i < img.data.length; i += 16) if (img.data[i] < 110) ink++;
    expect(ink).toBeGreaterThan(20);
  }
  expect(errors).toEqual([]);
});

test('the Flur door swings its half turn through the room, after a random wait of 4..6 s, and back (#190)', async ({ page }) => {
  await page.goto('/gaestebad.html?ebenen=haus.detail,einbauten.detail,moebel.detail');
  await page.waitForFunction(() => window.__gaestebad?.ready === true);
  const at = () => page.evaluate(() => window.__gaestebad.doors());
  expect(Object.keys(await at())).toEqual(['Gaestebad_Gaestebadtuer']);
  expect((await at()).Gaestebad_Gaestebadtuer.pos).toBe(0);                            // as built: open, flat in the room
  const t0 = Date.now();
  await page.waitForFunction(() => window.__gaestebad.doors().Gaestebad_Gaestebadtuer.pos > 0.2, null, { timeout: 8000, polling: 16 });
  expect(Date.now() - t0).toBeGreaterThan(3500);                                       // waited 4..6 s
  await page.waitForFunction(() => window.__gaestebad.doors().Gaestebad_Gaestebadtuer.pos === 1, null, { timeout: 5000 });
  expect(Math.abs((await at()).Gaestebad_Gaestebadtuer.yaw)).toBeCloseTo(Math.PI, 3);  // shut
  await page.waitForFunction(() => window.__gaestebad.doors().Gaestebad_Gaestebadtuer.pos === 0, null, { timeout: 12000 });
});
