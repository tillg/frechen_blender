// The variant of the north doors' parapets (code/house_core.py VARIANTS): the menu "Brüstung Nord" in the title box shows
// boards or glass; the choice is in the URL and survives a reload; a frozen plan version without it has no menu.
import { test, expect } from '@playwright/test';
import { choose, entries } from './menu.js';

const NORTH = '/?cam=8.8,26,5&at=8.8,12.5,3.4&fotos=0&ebenen=haus.detail,einbauten.detail';
async function open(page, url) {
  const errors = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  return errors;
}
const menu = (page) => page.getByRole('button', { name: 'Brüstung Nord', exact: true });
const sides = (page) => page.evaluate(() => ['OG_Verschlag', 'OG_Verschlag_Glas'].map((n) => window.__fl.visible(n)));

test('the menu shows boards or glass; the choice is in the URL and survives a reload', async ({ page }) => {
  const errors = await open(page, NORTH);
  await expect(menu(page)).toHaveText('Bretter');
  expect(await sides(page)).toEqual([true, false]);
  await page.screenshot({ path: '../tmp/web/bruestung_bretter.png' });
  await menu(page).click();
  expect(await entries(page)).toEqual(['Bretter', 'Glas']);
  await page.keyboard.press('Escape');
  await choose(page, 'Brüstung Nord', 'Glas');
  await expect(menu(page)).toHaveText('Glas');
  expect(await sides(page)).toEqual([false, true]);
  await expect(page).toHaveURL(/[?&]variante=bruestung\b/);
  await page.screenshot({ path: '../tmp/web/bruestung_glas.png' });
  await page.reload();
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  await expect(menu(page)).toHaveText('Glas');
  expect(await sides(page)).toEqual([false, true]);
  await choose(page, 'Modell', 'Erdgeschoss');                                // the cutaway takes both away
  expect(await sides(page)).toEqual([false, false]);
  await choose(page, 'Modell', 'Ganzes Haus');
  expect(await sides(page)).toEqual([false, true]);
  await choose(page, 'Brüstung Nord', 'Bretter');
  expect(await sides(page)).toEqual([true, false]);
  await expect(page).not.toHaveURL(/variante=/);
  expect(errors).toEqual([]);
});

test('in Skizze only the shown side has lines', async ({ page }) => {
  await open(page, '/?cam=8.8,26,5&at=8.8,12.5,3.4&variante=bruestung');
  const lines = () => page.evaluate(() => window.__fl.inks().filter((n) => n.includes('bruestung')));
  expect(await lines()).toEqual(['Ink_OG_og_bruestung-alt']);
  await choose(page, 'Brüstung Nord', 'Bretter');
  expect(await lines()).toEqual(['Ink_OG_og_bruestung']);
});

test('a click on a parapet does not swap it; the door above it still opens', async ({ page }) => {
  await open(page, NORTH);
  const click = async (...p) => { const q = await page.evaluate((v) => window.__fl.project(...v), p); await page.mouse.click(q.x, q.y); };
  await click(7.42, 12.8, 3.2);
  expect(await page.evaluate(() => window.__fl.openings())).toEqual({});
  expect(await sides(page)).toEqual([true, false]);
  await click(7.2, 12.6, 4.1);
  await expect.poll(() => page.evaluate(() => Object.keys(window.__fl.openings()).length)).toBe(1);
  expect(await sides(page)).toEqual([true, false]);
});

test('a plan version without the variant has no menu and ignores it in the URL', async ({ page }) => {
  const errors = await open(page, '/?m=haus&v=2026-12-25&variante=bruestung');
  await expect(menu(page)).toHaveCount(0);
  expect(errors).toEqual([]);
});
