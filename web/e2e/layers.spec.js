import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';

// Issue #148: the layers Haus / Einbauten / Möbel / Wasser add to the stages; with no switch touched every
// view is the stage's own; the state lives in the URL (only values that differ from the default).
const LIST = JSON.parse(readFileSync(new URL('../public/versionen.json', import.meta.url)));

async function open(page, url) {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  return errors;
}
const toggle = (page, key) => page.locator(`.fl-tools button[data-layer="${key}"]`);
const pressed = (page, key) => toggle(page, key).getAttribute('aria-pressed');

test('untouched: no layer key in the URL, furniture follows the stage, drains hidden', async ({ page }) => {
  await open(page, '/?cam=8,-12,9&at=8,7,1&p=2');
  const q = new URL(page.url()).searchParams;
  for (const k of ['haus', 'einbauten', 'moebel', 'wasser']) expect(q.has(k)).toBe(false);
  expect(await page.evaluate(() => window.__fl.visible('EG_Moebel'))).toBe(false);
  expect(await page.evaluate(() => window.__fl.visible('EG_Sanitaer'))).toBe(true);
  expect(await page.evaluate(() => window.__fl.drains())).toEqual([]);
  expect(await pressed(page, 'haus')).toBe('true');
  expect(await pressed(page, 'moebel')).toBe('false');
  expect(await pressed(page, 'wasser')).toBe('false');
});

test('Möbel on below Eingerichtet shows the furniture; the URL carries it and survives a reload', async ({ page }) => {
  await open(page, '/?cam=8,-12,9&at=8,7,1&p=2');
  await toggle(page, 'moebel').click();
  expect(await page.evaluate(() => window.__fl.visible('EG_Moebel'))).toBe(true);
  await expect.poll(() => new URL(page.url()).searchParams.get('moebel')).toBe('1');
  await page.reload();
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect(await page.evaluate(() => window.__fl.visible('EG_Moebel'))).toBe(true);
  expect(await pressed(page, 'moebel')).toBe('true');
});

test('Möbel on in Skizze draws the furniture\'s ink lines, built only then', async ({ page }) => {
  await open(page, '/?cam=8,-12,9&at=8,7,1&p=0');
  expect(await page.evaluate(() => window.__fl.lineSources)).not.toContain('EG_Tisch');
  await toggle(page, 'moebel').click();
  expect(await page.evaluate(() => window.__fl.lineSources)).toContain('EG_Tisch');
  expect(await page.evaluate(() => window.__fl.inks().length)).toBeGreaterThan(0);
  await toggle(page, 'moebel').click();                       // off again: its lines go, the house's stay
  expect(await page.evaluate(() => window.__fl.visible('EG_Tisch'))).toBe(false);
});

test('Haus off hides the house, not the Einbauten or the surroundings; in Eingerichtet Möbel off hides the furniture', async ({ page }) => {
  await open(page, '/?cam=8,-12,9&at=8,7,1&p=4&haus=0');
  const v = (n) => page.evaluate((n) => window.__fl.visible(n), n);
  expect(await v('EG_Waende')).toBe(false);
  expect(await v('Dach')).toBe(false);
  expect(await v('EG_Sanitaer')).toBe(true);
  expect(await v('EG_Moebel')).toBe(true);
  expect(await v('Gelaende')).toBe(true);
  await toggle(page, 'moebel').click();
  expect(await v('EG_Moebel')).toBe(false);
  expect(await v('EG_Sanitaer')).toBe(true);
  await expect.poll(() => new URL(page.url()).searchParams.get('moebel')).toBe('0');
});

test('Wasser: the dots of the top storey shown, the EG ones only with the OG cut away', async ({ page }) => {
  const errors = await open(page, '/?cam=8,-12,9&at=8,7,1&p=4&wasser=1');
  const og = await page.evaluate(() => window.__fl.drains());
  expect(og).toHaveLength(13);                                       // drawn over the walls: the EG's would show through the OG floor
  expect(og.every(([, , z]) => z > 2.7)).toBe(true);
  await page.evaluate(() => window.__fl.setCutaway('eg'));
  const eg = await page.evaluate(() => window.__fl.drains());
  expect(eg).toHaveLength(7);
  expect(eg.every(([, , z]) => z < 1.5)).toBe(true);
  await toggle(page, 'wasser').click();
  expect(await page.evaluate(() => window.__fl.drains())).toEqual([]);
  await expect.poll(() => new URL(page.url()).searchParams.has('wasser')).toBe(false);
  expect(errors).toEqual([]);
});

test('Reset puts the layers back', async ({ page }) => {
  await open(page, '/?cam=8,-12,9&at=8,7,1&p=2&wasser=1&moebel=1&haus=0');
  await page.getByRole('button', { name: /Reset/ }).click();
  expect(await page.evaluate(() => window.__fl.layers)).toEqual({ haus: true, einbauten: true, moebel: null, wasser: false });
});

for (const v of LIST) {
  test(`version ${v.id}: layers fall back (furniture -> Möbel, rest -> Haus); Wasser is unavailable if it lacks drains`, async ({ page }) => {
    const errors = await open(page, `/?m=haus&v=${v.id}&p=2&moebel=1&wasser=1`);
    expect(await page.evaluate(() => window.__fl.visible('EG_Waende'))).toBe(true);
    expect(await page.evaluate(() => window.__fl.visible('EG_Moebel'))).toBe(true);         // Möbel on below Eingerichtet
    const hasDrains = await page.evaluate(() => window.__fl.drains().length > 0);
    expect(await toggle(page, 'wasser').isDisabled()).toBe(!hasDrains);
    if (!hasDrains) expect(await pressed(page, 'wasser')).toBe('false');
    expect(await toggle(page, 'haus').isDisabled()).toBe(false);
    expect(errors).toEqual([]);
  });
}

test('Möbel on in Skizze: only the shown swap alternative has lines, and they follow a swap click', async ({ page }) => {
  const errors = await open(page, '/?cam=6.9,0.5,9.0&at=6.9,3.0,0.5&p=0&cut=eg&moebel=1');
  const inks = () => page.evaluate(() => window.__fl.inks().filter((n) => n.includes('Esstisch')));
  await expect.poll(inks).toEqual(['Ink_EG_base_Esstisch']);
  const small = await page.evaluate(() => window.__fl.project(7.3, 2.0275, 0.76));   // on the small table's top
  await page.mouse.click(small.x, small.y);
  await expect.poll(inks).toEqual(['Ink_EG_base_Esstisch-alt']);
  expect(errors).toEqual([]);
});
