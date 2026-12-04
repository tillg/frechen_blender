import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { choose, chooseLook, entries } from './menu.js';
import { shot } from './pixels.js';

// Issue #148, step 7: the house page's toolbar has Ebenen (a menu of the layers of extras.layers, each opening its looks)
// instead of Darstellung; the plan sheets are under Modell; the sub-model pages have the same menu (step 16).
const LIST = JSON.parse(readFileSync(new URL('../public/versionen.json', import.meta.url)));
const ROOM = 'cam=10.574,-0.612,7.695&at=6.955,3.006,0.386&cut=eg';
const SHEETS = ['Grundriss EG', 'Grundriss OG', 'Ansicht Nord', 'Ansicht Ost', 'Ansicht Süd', 'Ansicht West'];

async function open(page, url = '/') {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  return errors;
}
const looks = (page) => page.evaluate(() => window.__fl.looks);
const layerRow = (page, key) => page.locator(`.fl-tools [role="menuitem"][data-layer="${key}"]`);
const ebenenQ = (page) => new URL(page.url()).searchParams.get('ebenen');

test('house page: button Ebenen, no Darstellung; lists every layer of extras.layers with its look', async ({ page }) => {
  await open(page);
  await expect(page.getByRole('button', { name: 'Ebenen', exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Darstellung', exact: true })).toHaveCount(0);
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  const rows = page.locator('.fl-tools [role="menuitem"][data-layer]');
  expect(await rows.allInnerTexts()).toEqual(['Haus\nSkizze', 'Einbauten\nSkizze', 'Möbel\nAus', 'Wasser\nAus']);
  await expect(page.getByRole('menuitem', { name: /^Haus/ })).toHaveAttribute('aria-expanded', 'false');
});

test('a layer row opens its looks; choosing changes the picture and the URL, survives a reload', async ({ page }) => {
  await open(page, `/?${ROOM}`);
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  await layerRow(page, 'moebel').click();
  await expect(layerRow(page, 'moebel')).toHaveAttribute('aria-expanded', 'true');
  expect(await page.locator('.fl-tools .fl-looks:not([hidden]) [role="menuitemradio"]').allInnerTexts()).toEqual(['Aus', 'Skizze', 'Massenmodell', 'Detail']);
  await expect(page.getByRole('menuitemradio', { name: 'Aus', exact: true })).toHaveAttribute('aria-checked', 'true');
  await page.getByRole('menuitemradio', { name: 'Detail', exact: true }).click();
  expect((await looks(page)).moebel).toBe('detail');
  expect(await page.evaluate(() => window.__fl.visible('EG_Moebel'))).toBe(true);
  await expect.poll(() => ebenenQ(page)).toBe('moebel.detail');
  await expect(layerRow(page, 'moebel')).toContainText('Detail');
  await page.reload();
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect((await looks(page)).moebel).toBe('detail');
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  await expect(layerRow(page, 'moebel')).toContainText('Detail');
  // Haus Massenmodell: clay, a different picture from the paper Skizze
  await chooseLook(page, 'haus', 'Massenmodell');
  expect((await looks(page)).haus).toBe('massen');
  await expect.poll(() => ebenenQ(page)).toBe('haus.massen,moebel.detail');
  await chooseLook(page, 'haus', 'Aus');
  expect(await page.evaluate(() => window.__fl.visible('EG_Waende'))).toBe(false);
});

test('Wasser offers Aus and Ein', async ({ page }) => {
  await open(page);
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  await layerRow(page, 'wasser').click();
  expect(await page.locator('.fl-tools .fl-looks:not([hidden]) [role="menuitemradio"]').allInnerTexts()).toEqual(['Aus', 'Ein']);
  await page.getByRole('menuitemradio', { name: 'Ein', exact: true }).click();
  expect(await page.evaluate(() => window.__fl.drains().length)).toBeGreaterThan(0);
  await expect.poll(() => ebenenQ(page)).toBe('wasser.ein');
});

test('Escape and an outside click close the menu', async ({ page }) => {
  await open(page);
  const btn = page.getByRole('button', { name: 'Ebenen', exact: true });
  await btn.click();
  await expect(btn).toHaveAttribute('aria-expanded', 'true');
  await page.keyboard.press('Escape');
  await expect(btn).toHaveAttribute('aria-expanded', 'false');
  await btn.click();
  await layerRow(page, 'haus').click();
  await page.mouse.click(300, 400);
  await expect(btn).toHaveAttribute('aria-expanded', 'false');
  await expect(page.locator('.fl-tools .fl-list:not([hidden])')).toHaveCount(0);
  // opening another drop-down closes it
  await btn.click();
  await page.getByRole('button', { name: 'Modell', exact: true }).click();
  await expect(btn).toHaveAttribute('aria-expanded', 'false');
});

test('Reset returns to the default looks', async ({ page }) => {
  await open(page, '/?cam=8,-12,9&at=8,7,1&ebenen=haus.detail,moebel.massen,wasser.ein&sun=1');
  await page.getByRole('button', { name: /Reset/ }).click();
  expect(await looks(page)).toEqual({ haus: 'skizze', einbauten: 'skizze', moebel: 'aus', wasser: 'aus' });
  await expect(page.getByRole('button', { name: 'Licht' }).or(page.getByRole('group', { name: 'Licht' }).getByRole('button', { name: /Tag/ }))).toHaveAttribute('aria-pressed', 'true');
  await expect.poll(() => new URL(page.url()).search).toBe('');
});

test('the saved view keeps the looks', async ({ page }) => {
  await open(page, '/?m=haus');
  await chooseLook(page, 'moebel', 'Skizze');
  await expect.poll(() => ebenenQ(page)).toBe('moebel.skizze');
  await page.goto('/?m=haus');                                       // no view in the URL: the stored one applies
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect((await looks(page)).moebel).toBe('skizze');
});

test('Modell lists the six Pläne; choosing one shows the sheet, ?plan=eg still works', async ({ page }) => {
  await open(page);
  await page.getByRole('button', { name: 'Modell', exact: true }).click();
  expect((await entries(page)).slice(-6)).toEqual(SHEETS);
  await expect(page.locator('.fl-list:not([hidden]) .fl-group', { hasText: 'Pläne' })).toHaveCount(1);
  await page.getByRole('option', { name: 'Ansicht Nord', exact: true }).click();
  await expect(page.locator('.fl-plan img')).toBeVisible();
  expect(await page.locator('.fl-plan img').getAttribute('src')).toMatch(/plans\/nord\.svg$/);
  await expect(page.getByRole('button', { name: 'Modell', exact: true })).toHaveText('Ansicht Nord');
  await expect(page).toHaveURL(/[?&]plan=nord\b/);
  await choose(page, 'Modell', 'Ganzes Haus');
  await expect(page.locator('.fl-plan')).toBeHidden();
  await open(page, '/?plan=eg');
  await expect(page.locator('.fl-plan img')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Modell', exact: true })).toHaveText('Grundriss EG');
});

test('a sub-model page has the Ebenen menu with its layers (Wasser only with drains), a Maße switch (default An, dim=0 in the URL when off) and no Darstellung', async ({ page }) => {
  await page.goto('/bad.html');
  await page.waitForFunction(() => window.__bad?.ready === true);
  await expect(page.getByRole('button', { name: 'Darstellung', exact: true })).toHaveCount(0);
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  expect(await page.locator('.fl-tools [role="menuitem"][data-layer]').allInnerTexts()).toEqual(['Haus\nSkizze', 'Einbauten\nSkizze', 'Möbel\nSkizze', 'Wasser\nAus']);
  await chooseLook(page, 'moebel', 'Detail');
  expect((await page.evaluate(() => window.__bad.looks())).moebel).toBe('detail');
  await expect.poll(() => ebenenQ(page)).toBe('moebel.detail');
  await expect(layerRow(page, 'moebel')).toContainText('Detail');
  await chooseLook(page, 'wasser', 'Ein');
  await expect.poll(() => ebenenQ(page)).toBe('moebel.detail,wasser.ein');
  // Maße: An by default (every dimension label shown), dim=0 only when off
  const maße = page.getByRole('group', { name: 'Maße', exact: true });
  await expect(maße.getByRole('button', { name: 'An', exact: true })).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.dim').first()).toBeVisible();
  expect(new URL(page.url()).searchParams.has('dim')).toBe(false);
  await maße.getByRole('button', { name: 'Aus', exact: true }).click();
  await expect(page.locator('.dim').first()).toBeHidden();
  await expect.poll(() => new URL(page.url()).searchParams.get('dim')).toBe('0');
  await page.reload();
  await page.waitForFunction(() => window.__bad?.ready === true);
  await expect(page.locator('.dim').first()).toBeHidden();
  await expect(maße.getByRole('button', { name: 'Aus', exact: true })).toHaveAttribute('aria-pressed', 'true');
  await maße.getByRole('button', { name: 'An', exact: true }).click();
  await expect(page.locator('.dim').first()).toBeVisible();
  await expect.poll(() => new URL(page.url()).searchParams.has('dim')).toBe(false);
  // Reset: the default layers, Maße on
  await page.getByRole('button', { name: /Reset/ }).click();
  expect(await page.evaluate(() => window.__bad.looks())).toEqual({ haus: 'skizze', einbauten: 'skizze', moebel: 'skizze', wasser: 'aus' });
  // Wasser only where the page has drains: the Ofen page has Haus and Einbauten
  await page.goto('/ofen.html');
  await page.waitForFunction(() => window.__ofen?.ready === true);
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  expect(await page.locator('.fl-tools [role="menuitem"][data-layer]').allInnerTexts()).toEqual(['Haus\nSkizze', 'Einbauten\nSkizze']);
  // and the house sheet is still reached from Modell
  await choose(page, 'Modell', 'Grundriss OG');
  await page.waitForURL(/\/\?plan=og/);
  await page.waitForFunction(() => window.__fl?.ready === true);
  await expect(page.locator('.fl-plan img')).toBeVisible();
});

test('a layer added to extras.layers in the glb appears without code change', async ({ page }) => {
  await page.route('**/frechenlehen.glb', async (route) => {
    const res = await route.fetch();
    const buf = Buffer.from(await res.body());
    const len = buf.readUInt32LE(12), json = JSON.parse(buf.subarray(20, 20 + len).toString());
    json.scenes[0].extras.layers.push({ key: 'strom', title: 'Strom', default: 'aus', looks: ['ein'] });
    let text = JSON.stringify(json);
    while (Buffer.byteLength(text) % 4) text += ' ';
    const head = Buffer.alloc(20);
    buf.copy(head, 0, 0, 20);
    head.writeUInt32LE(Buffer.byteLength(text), 12);
    const out = Buffer.concat([head, Buffer.from(text), buf.subarray(20 + len)]);
    out.writeUInt32LE(out.length, 8);
    await route.fulfill({ response: res, body: out });
  });
  await open(page);
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  await expect(layerRow(page, 'strom')).toContainText('Strom');
  await layerRow(page, 'strom').click();
  await page.getByRole('menuitemradio', { name: 'Ein', exact: true }).click();
  expect((await looks(page)).strom).toBe('ein');
  await expect.poll(() => ebenenQ(page)).toBe('strom.ein');
});

for (const v of LIST) {
  test(`version ${v.id}: the menu lists the layers that version supports`, async ({ page }) => {
    const errors = await open(page, `/?m=haus&v=${v.id}`);
    const keys = await page.evaluate(() => Object.keys(window.__fl.looks));
    await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
    const rows = await page.locator('.fl-tools [role="menuitem"][data-layer]').evaluateAll((r) => r.map((e) => e.dataset.layer));
    expect(rows).toEqual(keys);
    expect(rows).toContain('haus');
    expect(errors).toEqual([]);
  });
}

test('screenshots of the menu (desktop and phone)', async ({ page }) => {
  await open(page, `/?${ROOM}&ebenen=moebel.detail`);
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  await shot(page, '148_menu_desktop_open.png');
  await layerRow(page, 'haus').click();
  await shot(page, '148_menu_desktop_sub.png');
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(300);
  await shot(page, '148_menu_phone_sub.png');
  await page.keyboard.press('Escape');
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  await shot(page, '148_menu_phone_open.png');
});
