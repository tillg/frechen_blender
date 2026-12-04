// The Bad Großeltern sub-model page (bad.html): house_core.build_bad() (code/bad.py) with its dimensions.
import { test, expect } from '@playwright/test';
import { choose, chooseAllLooks } from './menu.js';
import { existsSync, readFileSync } from 'node:fs';
import { shot } from './pixels.js';

const file = new URL('../public/bad.glb', import.meta.url);
const glb = existsSync(file) ? readFileSync(file) : null;
const DIMS = glb ? JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)).toString()).scenes[0].extras.dims : [];

test('Bad page draws the bathroom with the core dimensions, without errors', async ({ page }) => {
  const errors = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/bad.html');
  await page.waitForFunction(() => window.__bad?.ready === true);
  expect(await page.evaluate(() => window.__bad.edges)).toBeGreaterThan(50);
  expect(DIMS.length).toBeGreaterThan(8);
  await expect(page.locator('.dim')).toHaveCount(DIMS.length);
  for (const t of ['Raumbreite 204.8', 'Raumtiefe 381.7', 'Dusche 90', 'Glas 75', 'Einstieg 67', '142 tief',
                   'Doppelwaschbecken 120', 'Spiegel 50 × 85', 'Westfenster 111.4', 'Schrankwand 172.5']) {   // #135: no
                                                                  // niche wall, the double basin on the west wall
    await expect(page.locator('.dim', { hasText: t })).toBeVisible();
  }
  for (const [view, look] of [['Schräg', 'Skizze'], ['Von oben', 'Massenmodell'], ['In die Nische', 'Detail']]) {
    await choose(page, 'Standpunkt', view);
    await chooseAllLooks(page, look);
    await page.waitForTimeout(600);
    const img = await shot(page, `bad_e2e_${look}.png`);
    let ink = 0;
    for (let i = 0; i < img.data.length; i += 16) if (img.data[i] < 110) ink++;
    expect(ink).toBeGreaterThan(20);
  }
  expect(errors).toEqual([]);
});

test('the Bad page and the house have the two sliding leaves to the bedroom (#135 B); the house also the Elternbad\'s (#134)', async ({ page }) => {
  await page.goto('/bad.html');
  await page.waitForFunction(() => window.__bad?.ready === true);
  expect(Object.keys(await page.evaluate(() => window.__bad.slides())).sort()).toEqual(['Bad_Schiebetuer_1', 'Bad_Schiebetuer_2']);
  await page.goto('/?cam=3.9,10.4,1.7&at=1.2,9.9,0.9&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=eg');                 // bedroom, the niche ahead
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect(Object.keys(await page.evaluate(() => window.__fl.slides())).sort()).toEqual(['EG_Schiebetuer_1', 'EG_Schiebetuer_2', 'OG_Schiebetuer']);
});

test('the house links to the Bad page and back', async ({ page }) => {
  await page.goto('/');
  await page.waitForFunction(() => window.__fl?.ready === true);
  await choose(page, 'Modell', 'Bad Oma & Opa');
  await page.waitForFunction(() => window.__bad?.ready === true);
  expect(new URL(page.url()).pathname).toBe('/bad.html');
  await choose(page, 'Modell', 'Ganzes Haus');
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect(new URL(page.url()).pathname).toBe('/');
});
