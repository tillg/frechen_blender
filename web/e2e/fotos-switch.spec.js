// Issue #69: the switch "Fotos" of the house viewer: the Vorlagen markers (links to the photo pages) on
// (the default) or off; fotos=0 in the URL when off; independent of Maße (dim=1); global like it.
import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { choose } from './menu.js';

const LIST = JSON.parse(readFileSync(new URL('../public/versionen.json', import.meta.url)));
const STUBE = 'cam=13.2,2.4,1.6&at=11.6,3.4,1.6&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=all';          // in the Stube: its marker shows
const group = (page, name) => page.getByRole('group', { name, exact: true });
const btn = (page, name, text) => group(page, name).getByRole('button', { name: text, exact: true });
const markers = (page) => page.locator('a.fl-vorlage:visible').count();

async function open(page, query) {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(`/?${query}`);
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  return errors;
}

test('Fotos: on by default; off hides every marker and writes fotos=0; reload keeps it; on brings them back', async ({ page }) => {
  const errors = await open(page, STUBE);
  await expect(btn(page, 'Fotos', 'An')).toHaveAttribute('aria-pressed', 'true');
  await expect.poll(() => markers(page)).toBeGreaterThan(0);
  expect(page.url()).not.toContain('fotos=');
  await btn(page, 'Fotos', 'Aus').click();
  await expect(btn(page, 'Fotos', 'Aus')).toHaveAttribute('aria-pressed', 'true');
  await expect.poll(() => markers(page)).toBe(0);
  await expect(page).toHaveURL(/[?&]fotos=0\b/);
  await page.reload();
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  await expect(btn(page, 'Fotos', 'Aus')).toHaveAttribute('aria-pressed', 'true');
  await page.waitForTimeout(500);
  expect(await markers(page)).toBe(0);
  await btn(page, 'Fotos', 'An').click();
  await expect.poll(() => markers(page)).toBeGreaterThan(0);
  await expect(page).not.toHaveURL(/fotos=/);
  expect(errors).toEqual([]);
});

test('Fotos and Maße are independent of each other', async ({ page }) => {
  await open(page, `${STUBE}&dim=1`);
  await btn(page, 'Fotos', 'Aus').click();
  await expect(btn(page, 'Maße', 'An')).toHaveAttribute('aria-pressed', 'true');
  await expect(page).toHaveURL(/dim=1.*fotos=0/);
  await btn(page, 'Maße', 'Aus').click();
  await expect(btn(page, 'Fotos', 'Aus')).toHaveAttribute('aria-pressed', 'true');
  await expect(page).toHaveURL(/fotos=0/);
  await expect(page).not.toHaveURL(/dim=/);
  await btn(page, 'Fotos', 'An').click();
  await btn(page, 'Maße', 'An').click();
  await expect(page).toHaveURL(/dim=1/);
  await expect(page).not.toHaveURL(/fotos=/);
});

test('Fotos is global: changing the Modell entry never flips it', async ({ page }) => {
  await open(page, `${STUBE}&fotos=0`);
  await choose(page, 'Modell', 'Erdgeschoss');
  await page.waitForTimeout(500);
  await expect(btn(page, 'Fotos', 'Aus')).toHaveAttribute('aria-pressed', 'true');
  await btn(page, 'Fotos', 'An').click();
  await page.waitForTimeout(500);
  await choose(page, 'Modell', 'Ganzes Haus');
  await expect(btn(page, 'Fotos', 'An')).toHaveAttribute('aria-pressed', 'true');   // not off from the other entry's saved view
});

test('every plan version loads with the Fotos switch, no errors', async ({ page }) => {
  for (const v of LIST) {
    const errors = await open(page, `m=haus&v=${v.id}&${STUBE}`);
    await expect(group(page, 'Fotos').getByRole('button')).toHaveCount(2);
    expect(errors).toEqual([]);
  }
});

// issue #105: Maße and Fotos are global preferences; Reset (which forgets view, looks and light) leaves them
test('Reset keeps the Fotos switch', async ({ page }) => {
  await open(page, STUBE);
  await btn(page, 'Fotos', 'Aus').click();
  await page.getByRole('button', { name: '↺ Reset' }).click();
  await expect(btn(page, 'Fotos', 'Aus')).toHaveAttribute('aria-pressed', 'true');
  await page.waitForTimeout(500);
  await expect(page).toHaveURL(/[?&]fotos=0\b/);
});
