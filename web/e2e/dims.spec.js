// Issue #68: the switch "Maße" of the house viewer: every room's width and depth on its floor
// (scene.extras.room_dims, code/house_core.py), in the URL as dim=1; not in the film capture, not
// through walls or roof; an old plan version has none and the switch is disabled.
import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { choose } from './menu.js';

const LIST = JSON.parse(readFileSync(new URL('../public/versionen.json', import.meta.url)));
// the house's rooms per storey: PLAN_ROOMS of code/house_core.py (12 on the EG since #135, 10 on the OG)
const EG = 12, OG = 10, ANBAU = 2;      // the Elektroraum and Heizung of the Anbau have no OG above them
const EG_EXTRA = 1;                    // #131: the Essen's Speis wall .. Stube wall (ROOM_DIMS_EXTRA)
const TOP = 'cam=7.4,6.5,40&at=7.4,6.4,0';        // from straight above, the whole house in view
const SWITCH = (page) => page.getByRole('group', { name: 'Maße', exact: true });
const shown = (page) => page.locator('.fl-dim:not([hidden])').count();

async function open(page, query) {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(`/?${query}`);
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  return errors;
}

test('Maße: off by default; on shows two labels per room of the open storeys; the URL carries dim=1', async ({ page }) => {
  const errors = await open(page, `${TOP}&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=eg`);
  const on = SWITCH(page).getByRole('button', { name: 'An', exact: true }), off = SWITCH(page).getByRole('button', { name: 'Aus', exact: true });
  await expect(off).toHaveAttribute('aria-pressed', 'true');
  expect(await shown(page)).toBe(0);
  expect(page.url()).not.toContain('dim=');
  await on.click();
  await expect(on).toHaveAttribute('aria-pressed', 'true');
  await expect.poll(() => shown(page)).toBe(2 * EG + EG_EXTRA);                   // the OG is cut away
  await expect(page).toHaveURL(/[?&]dim=1\b/);
  const texts = await page.locator('.fl-dim:not([hidden])').allTextContents();
  expect(texts.every((t) => /^\d+(\.\d)?$/.test(t))).toBe(true);        // cm, no unit
  await page.reload();
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  await expect(on).toHaveAttribute('aria-pressed', 'true');
  await expect.poll(() => shown(page)).toBe(2 * EG + EG_EXTRA);
  await off.click();
  await expect.poll(() => shown(page)).toBe(0);
  await expect(page).not.toHaveURL(/dim=/);
  expect(errors).toEqual([]);
});

test('Maße follows the cutaway and the looks: the OG from above, Skizze and Möbel Detail', async ({ page }) => {
  await open(page, `${TOP}&cut=noroof&dim=1`);                      // Haus in Skizze, roof off: the OG and the Anbau are in view
  await expect.poll(() => shown(page)).toBe(2 * (OG + ANBAU));
  await page.evaluate(() => window.__fl.setLooks({ haus: 'detail', einbauten: 'detail', moebel: 'detail' }));   // furnished
  await expect.poll(() => shown(page)).toBe(2 * (OG + ANBAU));
  await page.evaluate(() => window.__fl.setCutaway('eg'));
  await expect.poll(() => shown(page)).toBe(2 * EG + EG_EXTRA);
});

test('Maße: no label floats through the roof or into the film capture', async ({ page }) => {
  await open(page, `${TOP}&ebenen=haus.detail,einbauten.detail&sun=1&cut=eg&dim=1`);                          // roof off: the labels show
  await expect.poll(() => shown(page)).toBe(2 * EG + EG_EXTRA);
  await page.evaluate(() => window.__fl.setCutaway('all'));             // the roof on: none through it
  await expect.poll(() => shown(page)).toBe(0);
  await open(page, `${TOP}&ebenen=haus.detail,einbauten.detail&sun=1&cut=eg&dim=1`);
  await expect.poll(() => shown(page)).toBe(2 * EG + EG_EXTRA);
  await open(page, `${TOP}&ebenen=haus.detail,einbauten.detail&sun=1&cut=eg&dim=1&hires=on`);                 // film capture: none
  await page.waitForTimeout(500);
  expect(await shown(page)).toBe(0);
});

// per room (PLAN_ROOMS index, EG 0-11, OG 12-21): how many of its two labels are shown
const perRoom = (page) => page.evaluate(() => {
  const n = {};
  for (const e of document.querySelectorAll('.fl-dim:not([hidden])')) n[e.dataset.room] = (n[e.dataset.room] ?? 0) + 1;
  return n;
});

test('Maße from the usual oblique top views: every room of the open storey shows a label', async ({ page }) => {
  await open(page, 'cam=7.4,-8,22&at=7.4,6.4,0&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=eg&dim=1');
  await expect.poll(async () => Object.keys(await perRoom(page)).length).toBe(EG);
  expect(Object.keys(await perRoom(page)).map(Number).every((r) => r < EG)).toBe(true);
  await open(page, 'cam=7.4,-8,26&at=7.4,6.4,2.7&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=noroof&dim=1');
  await expect.poll(async () => Object.keys(await perRoom(page)).filter((r) => r >= EG).length).toBe(OG);
});

// issue #120: a label never lies under a Vorlagen link, the toolbar, the title box or the Rundgang bar
const covered = (page) => page.evaluate(() => {
  const vis = (e) => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  const box = (e) => { const r = e.getBoundingClientRect(); return { l: r.left, r: r.right, t: r.top, b: r.bottom }; };
  const blockers = [...document.querySelectorAll('.fl-vorlage, .fl-tools, .fl-title, .fl-tour')].filter(vis);
  const hit = [];
  for (const e of document.querySelectorAll('.fl-dim')) {
    if (!vis(e)) continue;
    const a = box(e);
    for (const o of blockers) { const q = box(o); if (a.l < q.r && q.l < a.r && a.t < q.b && q.t < a.b) hit.push(`${e.textContent} under ${o.className}`); }
  }
  return { hit, markers: blockers.filter((o) => o.classList.contains('fl-vorlage')).length };
});

for (const [name, url] of [['EG', 'cam=7.4,-8,22&at=7.4,6.4,0&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=eg&dim=1'], ['OG', 'cam=7.4,-8,26&at=7.4,6.4,2.7&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=noroof&dim=1']]) {
  test(`Maße (${name}): no label lies under a Vorlagen link, the toolbar or the title box; every room keeps a label`, async ({ page }) => {
    await open(page, url);
    const inStorey = async () => Object.keys(await perRoom(page)).map(Number).filter((r) => (name === 'EG' ? r < EG : r >= EG)).length;
    await expect.poll(inStorey).toBe(name === 'EG' ? EG : OG);
    await page.waitForTimeout(500);
    const c = await covered(page);
    expect(c.markers).toBeGreaterThan(0);
    expect(c.hit).toEqual([]);
    const rooms = await page.evaluate(() => [...new Set([...document.querySelectorAll('.fl-dim')].filter((e) => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden').map((e) => +e.dataset.room))]);
    expect(rooms.filter((r) => (name === 'EG' ? r < EG : r >= EG)).length).toBe(name === 'EG' ? EG : OG);
  });
}

test('Maße: seen from outside, over the roof, through a wall or a door glass, no label shows', async ({ page }) => {
  await open(page, `cam=26,-22,12&at=7.4,6.4,2&ebenen=haus.detail,einbauten.detail&sun=1&cut=all&dim=1`);     // the south facade with its glazed doors
  await page.waitForTimeout(500);
  expect(await shown(page)).toBe(0);
  await page.evaluate(() => { window.__fl.lookFrom(7.4, 6.5, 40); window.__fl.setCutaway('eg'); });   // control: from above, the roof off
  await expect.poll(() => shown(page)).toBeGreaterThan(0);
});

test('Maße is global: changing the Modell entry never flips it', async ({ page }) => {
  await open(page, `${TOP}&ebenen=haus.detail,einbauten.detail&sun=1&cut=all&dim=1`);
  const on = SWITCH(page).getByRole('button', { name: 'An', exact: true }), off = SWITCH(page).getByRole('button', { name: 'Aus', exact: true });
  await choose(page, 'Modell', 'Erdgeschoss');
  await page.waitForTimeout(500);                                      // the Ganzes-Haus view (with dim=1) is saved
  await expect(on).toHaveAttribute('aria-pressed', 'true');
  await off.click();
  await page.waitForTimeout(500);
  await choose(page, 'Modell', 'Ganzes Haus');
  await expect(off).toHaveAttribute('aria-pressed', 'true');           // not back on from Ganzes Haus's saved view
  await on.click();
  await page.waitForTimeout(500);
  await choose(page, 'Modell', '1. Stock');
  await expect(on).toHaveAttribute('aria-pressed', 'true');            // and not off from the other's
});

test('an old plan version has no room dimensions: the switch is disabled, no errors', async ({ page }) => {
  const old = LIST[LIST.length - 1];
  const errors = await open(page, `m=haus&v=${old.id}&dim=1&${TOP}&ebenen=haus.detail,einbauten.detail&sun=1&cut=eg`);
  await expect(SWITCH(page).getByRole('button')).toHaveCount(2);
  for (const b of await SWITCH(page).getByRole('button').all()) await expect(b).toBeDisabled();
  await expect(SWITCH(page).getByRole('button', { name: 'Aus', exact: true })).toHaveAttribute('aria-pressed', 'true');   // not "An" though the URL says dim=1
  expect(await shown(page)).toBe(0);
  await page.waitForTimeout(600);                                      // the view is written after 300 ms
  expect(page.url()).not.toContain('dim=');                            // an unavailable switch stays off: dim=1 is not kept
  expect(errors).toEqual([]);
});
