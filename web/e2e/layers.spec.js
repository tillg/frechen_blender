import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { chooseLook } from './menu.js';

// Issue #148: the layers Haus / Einbauten / Möbel / Wasser each have a look; with no look chosen every view is the
// default's (Möbel and Wasser off); the state lives in the URL (only values that differ from the default).
const LIST = JSON.parse(readFileSync(new URL('../public/versionen.json', import.meta.url)));

async function open(page, url) {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  return errors;
}
const row = (page, key) => page.locator(`.fl-tools [role="menuitem"][data-layer="${key}"]`);
const ebenenQ = (page) => new URL(page.url()).searchParams.get('ebenen');
const DETAIL = 'haus.detail,einbauten.detail';

test('untouched: no layer key in the URL, furniture off, drains hidden', async ({ page }) => {
  await open(page, '/?cam=8,-12,9&at=8,7,1');
  const q = new URL(page.url()).searchParams;
  for (const k of ['ebenen', 'haus', 'einbauten', 'moebel', 'wasser']) expect(q.has(k)).toBe(false);
  expect(await page.evaluate(() => window.__fl.visible('EG_Moebel'))).toBe(false);
  expect(await page.evaluate(() => window.__fl.visible('EG_Sanitaer'))).toBe(true);
  expect(await page.evaluate(() => window.__fl.drains())).toEqual([]);
  expect(await page.evaluate(() => window.__fl.looks)).toEqual({ haus: 'skizze', einbauten: 'skizze', moebel: 'aus', wasser: 'aus' });
});

test('Möbel on shows the furniture in any look; the URL carries it and survives a reload', async ({ page }) => {
  await open(page, `/?cam=8,-12,9&at=8,7,1&ebenen=${DETAIL}`);
  await chooseLook(page, 'moebel', 'Detail');
  expect(await page.evaluate(() => window.__fl.visible('EG_Moebel'))).toBe(true);
  await expect.poll(() => ebenenQ(page)).toBe(`${DETAIL},moebel.detail`);
  await page.reload();
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect(await page.evaluate(() => window.__fl.visible('EG_Moebel'))).toBe(true);
  expect((await page.evaluate(() => window.__fl.looks)).moebel).toBe('detail');
});

test('Möbel in Skizze draws the furniture\'s ink lines, built only then', async ({ page }) => {
  await open(page, '/?cam=8,-12,9&at=8,7,1');
  expect(await page.evaluate(() => window.__fl.lineSources)).not.toContain('EG_Tisch');
  await chooseLook(page, 'moebel', 'Skizze');
  expect(await page.evaluate(() => window.__fl.lineSources)).toContain('EG_Tisch');
  expect(await page.evaluate(() => window.__fl.inks().length)).toBeGreaterThan(0);
  await chooseLook(page, 'moebel', 'Aus');                    // off again: its lines go, the house's stay
  expect(await page.evaluate(() => window.__fl.visible('EG_Tisch'))).toBe(false);
});

test('Haus Aus hides the house, not the Einbauten or the surroundings; Möbel Aus hides the furniture', async ({ page }) => {
  await open(page, '/?cam=8,-12,9&at=8,7,1&ebenen=haus.aus,einbauten.detail,moebel.detail');
  const v = (n) => page.evaluate((n) => window.__fl.visible(n), n);
  expect(await v('EG_Waende')).toBe(false);
  expect(await v('Dach')).toBe(false);
  expect(await v('EG_Sanitaer')).toBe(true);
  expect(await v('EG_Moebel')).toBe(true);
  expect(await v('Gelaende')).toBe(true);
  await chooseLook(page, 'moebel', 'Aus');
  expect(await v('EG_Moebel')).toBe(false);
  expect(await v('EG_Sanitaer')).toBe(true);
  await expect.poll(() => ebenenQ(page)).toBe('haus.aus,einbauten.detail');
});

test('Wasser: the dots of the top storey shown, the EG ones only with the OG cut away', async ({ page }) => {
  const errors = await open(page, `/?cam=8,-12,9&at=8,7,1&ebenen=${DETAIL},moebel.detail,wasser.ein`);
  const og = await page.evaluate(() => window.__fl.drains());
  expect(og).toHaveLength(13);                                       // drawn over the walls: the EG's would show through the OG floor
  expect(og.every(([, , z]) => z > 2.7)).toBe(true);
  await page.evaluate(() => window.__fl.setCutaway('eg'));
  const eg = await page.evaluate(() => window.__fl.drains());
  expect(eg).toHaveLength(7);
  expect(eg.every(([, , z]) => z < 1.5)).toBe(true);
  await chooseLook(page, 'wasser', 'Aus');
  expect(await page.evaluate(() => window.__fl.drains())).toEqual([]);
  await expect.poll(() => ebenenQ(page)).toBe(`${DETAIL},moebel.detail`);
  expect(errors).toEqual([]);
});

test('Reset puts the layers back', async ({ page }) => {
  await open(page, '/?cam=8,-12,9&at=8,7,1&ebenen=haus.aus,einbauten.detail,moebel.detail,wasser.ein');
  await page.getByRole('button', { name: /Reset/ }).click();
  expect(await page.evaluate(() => window.__fl.looks)).toEqual({ haus: 'skizze', einbauten: 'skizze', moebel: 'aus', wasser: 'aus' });
});

for (const v of LIST) {
  test(`version ${v.id}: layers fall back (furniture -> Möbel, rest -> Haus); Wasser is unavailable if it lacks drains`, async ({ page }) => {
    const errors = await open(page, `/?m=haus&v=${v.id}&ebenen=haus.detail,moebel.detail,wasser.ein`);
    expect(await page.evaluate(() => window.__fl.visible('EG_Waende'))).toBe(true);
    expect(await page.evaluate(() => window.__fl.visible('EG_Moebel'))).toBe(true);         // Möbel on
    const hasDrains = await page.evaluate(() => window.__fl.drains().length > 0);
    await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
    if (await row(page, 'wasser').count()) expect(await row(page, 'wasser').isDisabled()).toBe(!hasDrains);
    expect(await row(page, 'haus').isDisabled()).toBe(false);
    expect(errors).toEqual([]);
  });
}

test('Möbel in Skizze: only the shown swap alternative has lines, and they follow a swap click', async ({ page }) => {
  const errors = await open(page, '/?cam=6.9,0.5,9.0&at=6.9,3.0,0.5&ebenen=moebel.skizze&cut=eg');
  const inks = () => page.evaluate(() => window.__fl.inks().filter((n) => n.includes('Esstisch')));
  await expect.poll(inks).toEqual(['Ink_EG_base_Esstisch']);
  const small = await page.evaluate(() => window.__fl.project(7.3, 2.0275, 0.76));   // on the small table's top
  await page.mouse.click(small.x, small.y);
  await expect.poll(inks).toEqual(['Ink_EG_base_Esstisch-alt']);
  expect(errors).toEqual([]);
});
