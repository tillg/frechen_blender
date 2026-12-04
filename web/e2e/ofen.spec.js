// The Ofen sub-model page (ofen.html): line drawing of house_core.build_ofen() with its dimensions.
import { test, expect } from '@playwright/test';
import { choose, chooseAllLooks } from './menu.js';
import { readFileSync } from 'node:fs';
import { shot } from './pixels.js';

const glb = readFileSync(new URL('../public/ofen.glb', import.meta.url));
const DIMS = JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)).toString()).scenes[0].extras.dims;

test('Ofen page draws the stove with the core dimensions, without errors', async ({ page }) => {
  const errors = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/ofen.html');
  await page.waitForFunction(() => window.__ofen?.ready === true);
  expect(await page.evaluate(() => window.__ofen.edges)).toBeGreaterThan(50);
  await expect(page.locator('.dim')).toHaveCount(DIMS.length);
  await expect(page.locator('.dim', { hasText: 'Tür 65' })).toBeVisible();
  await choose(page, 'Standpunkt', 'Von oben');
  await expect(page.locator('.dim', { hasText: 'Höhe' })).toBeHidden();      // heights: not in the plan
  await expect(page.locator('.dim', { hasText: 'Bett 190' })).toBeVisible();
  const img = await shot(page, 'ofen_e2e_top.png');
  let ink = 0;
  for (let i = 0; i < img.data.length; i += 16) if (img.data[i] < 110) ink++;
  expect(ink).toBeGreaterThan(20);                                               // lines are drawn
  expect(errors).toEqual([]);
});

test('Ofen looks: Skizze, Massenmodell, Detail (fire behind the glass)', async ({ page }) => {
  await page.goto('/ofen.html');
  await page.waitForFunction(() => window.__ofen?.ready === true);
  await choose(page, 'Standpunkt', 'Auf die Feuertür');
  const fire = async (name) => {
    await chooseAllLooks(page, name);
    const want = { Skizze: 'skizze', Massenmodell: 'massen', Detail: 'detail' }[name];
    expect(await page.evaluate(() => window.__ofen.looks())).toEqual({ haus: want, einbauten: want });
    await page.waitForTimeout(800);
    const img = await shot(page, `ofen_e2e_${name}.png`);
    let n = 0;
    for (let i = 0; i < img.data.length; i += 4) if (img.data[i] > 200 && img.data[i + 1] > 90 && img.data[i + 1] < 190 && img.data[i + 2] < 90) n++;
    return n;
  };
  expect(await fire('Massenmodell')).toBe(0);                                          // clay: no colours
  expect(await fire('Detail')).toBeGreaterThan(2000);                        // orange flames
  expect(await fire('Skizze')).toBe(0);
});

test('the drop-down "Modell" leads back to the house', async ({ page }) => {
  await page.goto('/ofen.html');
  await page.waitForFunction(() => window.__ofen?.ready === true);
  await choose(page, 'Modell', 'Ganzes Haus');
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect(new URL(page.url()).pathname).toBe('/');
});

test('house and Ofen page share the menu style (title panel, toolbar, drop-downs, Reset)', async ({ page }) => {
  const look = () => page.evaluate(() => {
    const css = (sel, keys) => { const s = getComputedStyle(document.querySelector(sel)); return keys.map((k) => s[k]); };
    return {
      title: css('.fl-title', ['top', 'left', 'backgroundColor', 'borderRadius', 'boxShadow']),
      h1: css('.fl-title h1', ['fontFamily', 'fontSize']),
      tools: css('.fl-tools', ['top', 'right', 'backgroundColor', 'borderRadius', 'padding', 'fontSize']),
      nav: css('.fl-tools .fl-dd', ['padding', 'borderRadius', 'fontSize', 'color', 'borderTopColor']),
      button: css('.fl-tools .fl-reset', ['padding', 'borderRadius', 'backgroundColor']),
    };
  });
  await page.goto('/');
  await page.waitForFunction(() => window.__fl?.ready === true);
  const house = await look();
  await page.goto('/ofen.html');
  await page.waitForFunction(() => window.__ofen?.ready === true);
  expect(await look()).toEqual(house);
  await choose(page, 'Standpunkt', 'Auf die Feuertür');                    // dimension labels stay below
  await page.waitForTimeout(800);
  await page.addStyleTag({ content: '.dim { pointer-events: auto !important; }' });   // so elementFromPoint sees them
  expect(await page.evaluate(() => [...document.querySelectorAll('.fl-tools > *')].every((e) => {
    const r = e.getBoundingClientRect();
    return e.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2));
  }))).toBe(true);
});

test('the fire burns and moves in Detail only', async ({ page }) => {
  await page.goto('/ofen.html');
  await page.waitForFunction(() => window.__ofen?.ready === true);
  await chooseAllLooks(page, 'Massenmodell');
  expect(await page.evaluate(() => window.__ofen.fire())).toBe(false);
  await chooseAllLooks(page, 'Detail');
  const a = await page.evaluate(() => window.__ofen.fire());
  await page.waitForTimeout(300);
  const b = await page.evaluate(() => window.__ofen.fire());
  expect(a).toBeGreaterThan(0);
  expect(b).not.toBe(a);                                                     // it really moves
});

test('the URL follows the Ofen view and the layer looks; a reload restores them', async ({ page }) => {
  await page.goto('/ofen.html');
  await page.waitForFunction(() => window.__ofen?.ready === true);
  await choose(page, 'Standpunkt', 'Auf die Feuertür');
  await chooseAllLooks(page, 'Massenmodell');
  await expect.poll(() => new URL(page.url()).searchParams.get('ebenen')).toBe('haus.massen,einbauten.massen');
  const q = new URL(page.url()).searchParams;
  expect(q.get('cam').split(',').map(Number)).toEqual([3.6, 3.6, 1]);
  expect(q.get('at').split(',').map(Number)).toEqual([0.95, 0.95, 0.6]);
  await page.reload();
  await page.waitForFunction(() => window.__ofen?.ready === true);
  expect(await page.evaluate(() => window.__ofen.looks())).toEqual({ haus: 'massen', einbauten: 'massen' });
  const cam = await page.evaluate(() => window.__ofen.camera);
  [3.6, 3.6, 1].forEach((v, i) => expect(Math.abs(cam[i] - v)).toBeLessThan(0.01));
  await expect(page.getByRole('button', { name: 'Ebenen', exact: true })).toBeVisible();
});
