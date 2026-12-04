// The Gäste-WC sub-model page (gaeste_wc.html): house_core.build_gaeste_wc() (code/gaeste_wc.py) with its dimensions.
import { test, expect } from '@playwright/test';
import { choose, chooseAllLooks } from './menu.js';
import { existsSync, readFileSync } from 'node:fs';
import { shot } from './pixels.js';

const file = new URL('../public/gaeste_wc.glb', import.meta.url);
const glb = existsSync(file) ? readFileSync(file) : null;
const DIMS = glb ? JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)).toString()).scenes[0].extras.dims : [];

test('Gäste-WC page draws the Duschbad (#61) and the shoe rack with the core dimensions, without errors', async ({ page }) => {
  const errors = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/gaeste_wc.html');
  await page.waitForFunction(() => window.__gaeste_wc?.ready === true);
  expect(await page.evaluate(() => window.__gaeste_wc.edges)).toBeGreaterThan(50);
  expect(DIMS.length).toBeGreaterThan(10);
  await expect(page.locator('.dim')).toHaveCount(DIMS.length);
  for (const t of ['Raumbreite 204.8', 'Raumtiefe 129.9', 'Dusche 90', 'Glas 75', 'Einstieg 54.9', 'Tür 76', 'HWB 40', 'Spiegel 40 × 60',
                   'Schuhregal 79.8', '33 tief']) {
    await expect(page.locator('.dim', { hasText: t })).toBeVisible();
  }
  for (const [view, look] of [['Schräg', 'Skizze'], ['Von oben', 'Massenmodell'], ['Vom Flur', 'Detail']]) {
    await choose(page, 'Standpunkt', view);
    await chooseAllLooks(page, look);
    await page.waitForTimeout(600);
    const img = await shot(page, `gaeste_wc_e2e_${look}.png`);
    let ink = 0;
    for (let i = 0; i < img.data.length; i += 16) if (img.data[i] < 110) ink++;
    expect(ink).toBeGreaterThan(20);
  }
  expect(errors).toEqual([]);
});

test('the three doors swing: every 3 s one, picked at random, to its other state in 3 s', async ({ page }) => {
  await page.goto('/gaeste_wc.html');
  await page.waitForFunction(() => window.__gaeste_wc?.ready === true);
  const at = () => page.evaluate(() => window.__gaeste_wc.doors());
  const first = await at();
  expect(Object.keys(first).sort()).toEqual(['GaesteWC_Hintertuer', 'GaesteWC_WC_Tuer', 'GaesteWC_Windfangtuer']);
  expect(Object.values(first).map((s) => s.pos)).toEqual([0, 0, 0]);               // as built after loading
  await page.waitForFunction(() => Object.values(window.__gaeste_wc.doors()).some((s) => s.pos > 0.2 && s.pos < 0.8), null, { timeout: 6000, polling: 16 });
  await page.waitForFunction(() => Object.values(window.__gaeste_wc.doors()).some((s) => s.pos === 1), null, { timeout: 6000 });
  const swung = Object.values(await at()).filter((s) => s.pos === 1);
  expect(swung).toHaveLength(1);
  expect(Math.abs(swung[0].yaw)).toBeCloseTo(Math.PI / 2, 3);                      // a quarter turn about the hinge
});

test('in the house the doors swing too: with Möbel on, drawn while they move; not in the Rundgang', async ({ page }) => {
  await page.goto('/?cam=1.0,8.35,1.6&at=1.5,6.2,1.0&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=eg');               // back hall, looking south
  await page.waitForFunction(() => window.__fl?.ready === true);
  const at = () => page.evaluate(() => window.__fl.doors());
  expect(Object.keys(await at()).sort()).toEqual(['EG_Buerotuer', 'EG_Hintertuer',   // + Büro (regal.py; the saloon
    'EG_WC_Tuer', 'EG_Windfangtuer', 'OG_Gaestebadtuer']);                          // leaves are gone, #61) + Gästebad (#190)
  await page.waitForFunction(() => ['EG_Hintertuer', 'EG_WC_Tuer', 'EG_Windfangtuer']             // a back hall door
    .some((n) => window.__fl.doors()[n].pos > 0 && window.__fl.doors()[n].pos < 0.5), null, { timeout: 9000, polling: 16 });
  const d0 = await page.evaluate(() => window.__fl.draws);
  await page.waitForTimeout(500);
  expect(await page.evaluate(() => window.__fl.draws)).toBeGreaterThan(d0 + 3);   // drawn while swinging
  await page.evaluate(() => window.__fl.setLook('moebel', 'aus'));                   // Möbel off: as built
  await page.waitForTimeout(100);
  expect(Object.values(await at()).map((s) => s.pos)).toEqual([0, 0, 0, 0, 0]);
  await choose(page, 'Modell', 'Ganzes Haus');                      // the routes are listed there
  await choose(page, 'Standpunkt', 'Um und durch das Haus');        // Möbel on again,
  await page.waitForTimeout(4000);                                                  // but the tour (the film)
  expect(Object.values(await at()).map((s) => s.pos)).toEqual([0, 0, 0, 0, 0]);       // sees them as built
});
