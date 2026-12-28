import { test, expect } from '@playwright/test';
import { shot } from './pixels.js';

// Issue #148: every layer has its own look; the URL key is ebenen=<layer>.<look>,… (only non-defaults).
const ROOM = 'cam=10.574,-0.612,7.695&at=6.955,3.006,0.386&cut=eg';   // the Stube from above, storeys above cut away

async function open(page, query = '') {
  await page.goto(`/?${ROOM}${query}`);
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  await page.addStyleTag({ content: '.fl-title, .fl-tools, .fl-bar, .fl-vorlage { visibility: hidden !important; }' });
  await page.waitForTimeout(500);
}

// mean colour of a 7×7 CSS-pixel patch around a model point (z-up metres)
async function patch(page, img, x, y, z) {
  const s = await page.evaluate((p) => window.__fl.project(...p), [x, y, z]);
  const acc = [0, 0, 0];
  for (let dy = -3; dy <= 3; dy++)
    for (let dx = -3; dx <= 3; dx++) {
      const i = 4 * (Math.round(s.y + dy) * img.width + Math.round(s.x + dx));
      for (let k = 0; k < 3; k++) acc[k] += img.data[i + k] / 49;
    }
  return acc;
}
const chroma = ([r, g, b]) => Math.max(r, g, b) - Math.min(r, g, b);
const luma = ([r, g, b]) => 0.299 * r + 0.587 * g + 0.114 * b;

function coloured(img) {
  let n = 0;
  for (let i = 0; i < img.data.length; i += 4) if (chroma([img.data[i], img.data[i + 1], img.data[i + 2]]) > 40) n++;
  return n / (img.width * img.height);
}

function inkShare(img) {
  let ink = 0;
  for (let i = 0; i < img.data.length; i += 4) if (0.299 * img.data[i] + 0.587 * img.data[i + 1] + 0.114 * img.data[i + 2] < 110) ink++;
  return ink / (img.width * img.height);
}

test('Haus Skizze and Möbel Detail in one frame', async ({ page }) => {
  await open(page, '&ebenen=moebel.detail');
  expect(await page.evaluate(() => window.__fl.looks)).toMatchObject({ haus: 'skizze', einbauten: 'skizze', moebel: 'detail', wasser: 'aus' });
  expect(await page.evaluate(() => window.__fl.visible('EG_Moebel'))).toBe(true);
  const img = await shot(page, '148_haus-skizze_moebel-detail.png');
  const wall = await patch(page, img, 6.5, 0.2, 2.6);                  // south wall top: paper
  expect(luma(wall)).toBeGreaterThan(200);
  expect(chroma(wall)).toBeLessThan(25);
  expect(coloured(img)).toBeGreaterThan(0.05);                         // the furniture's wood (and nothing else is coloured in Skizze)
  expect(inkShare(img)).toBeGreaterThan(0.005);                        // the house's ink lines
});

test('Haus Massenmodell is clay with ink lines, Haus Detail has none', async ({ page }) => {
  await open(page, '&ebenen=haus.massen');
  const clay = await shot(page, '148_haus-massen.png');
  expect(await page.evaluate(() => window.__fl.linesVisible)).toBe(true);
  expect(inkShare(clay)).toBeGreaterThan(0.005);
  expect(coloured(clay)).toBeLessThan(0.01);
  const w = await patch(page, clay, 6.5, 0.2, 2.6);
  expect(chroma(w)).toBeLessThan(25);
  expect(luma(w)).toBeLessThan(245);                                   // shaded clay, not paper
  await page.evaluate(() => window.__fl.setLooks({ haus: 'detail', einbauten: 'detail' }));
  await page.waitForTimeout(400);
  expect(await page.evaluate(() => window.__fl.linesVisible)).toBe(false);
});

test('Haus Aus hides the walls, the URL carries the look', async ({ page }) => {
  await open(page, '&ebenen=haus.aus');
  expect(await page.evaluate(() => window.__fl.visible('EG_Waende'))).toBe(false);
  expect(await page.evaluate(() => window.__fl.visible('EG_Sanitaer'))).toBe(true);   // Einbauten stay
  await page.evaluate(() => window.__fl.setLooks({ haus: 'detail', moebel: 'skizze' }));
  await expect.poll(() => new URL(page.url()).searchParams.get('ebenen')).toBe('haus.detail,moebel.skizze');
  expect(new URL(page.url()).searchParams.has('p')).toBe(false);
});

test('an ebenen= link with sun=1 opens every layer in Detail and Abend; an old p= link is ignored (the defaults)', async ({ page }) => {
  await open(page, '&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1');
  expect(await page.evaluate(() => window.__fl.looks)).toMatchObject({ haus: 'detail', einbauten: 'detail', moebel: 'detail' });
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(true);
  await open(page, '&p=4&moebel=1');
  expect(await page.evaluate(() => window.__fl.looks)).toMatchObject({ haus: 'skizze', einbauten: 'skizze', moebel: 'aus' });
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(false);
});

test('the garden follows the Haus look', async ({ page }) => {
  await open(page);
  const g = () => page.evaluate(() => window.__fl.garden);
  expect(await g()).toMatchObject({ circlesVisible: true, blobsVisible: false, leavesVisible: false });          // Skizze: circles
  await page.evaluate(() => window.__fl.setLook('haus', 'massen'));
  expect(await g()).toMatchObject({ circlesVisible: true, blobsVisible: true, leavesVisible: false });           // Massenmodell: blobs
  await page.evaluate(() => window.__fl.setLook('haus', 'detail'));
  expect(await g()).toMatchObject({ circlesVisible: false, blobsVisible: true, leavesVisible: true });           // Detail: leaves and grass
  await page.evaluate(() => window.__fl.setLook('moebel', 'detail'));                                           // another layer: no change
  expect(await g()).toMatchObject({ circlesVisible: false, blobsVisible: true, leavesVisible: true });
});

test('Abend shows dusk only with the Haus in Detail; an ebenen= link opens Detail and Abend', async ({ page }) => {
  await open(page, '&sun=1');
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(false);                                // Haus Skizze: Abend is chosen, not shown
  expect(new URL(page.url()).searchParams.get('sun')).toBe('1');                                  // ... and kept
  await page.evaluate(() => window.__fl.setLook('haus', 'detail'));
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(true);
  await page.evaluate(() => window.__fl.setLook('haus', 'massen'));
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(false);
  const pressed = (name) => page.locator(`button[data-dusk="${name === 'Abend'}"]`).getAttribute('aria-pressed');
  expect([await pressed('Tag'), await pressed('Abend')]).toEqual(['true', 'false']);              // the switch shows the day shown
  await page.evaluate(() => window.__fl.setLook('haus', 'detail'));
  expect([await pressed('Tag'), await pressed('Abend')]).toEqual(['false', 'true']);              // ... and the kept Abend again
  await page.goto(`/?${ROOM}&ebenen=haus.detail,einbauten.detail&sun=1`);
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  expect(await page.evaluate(() => window.__fl.looks)).toMatchObject({ haus: 'detail', einbauten: 'detail', moebel: 'aus' });
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(true);
});

test('doors swing and the table swaps only while Möbel is on', async ({ page }) => {
  await page.goto('/?cam=6.9,0.5,9.0&at=6.9,3.0,0.5&cut=eg&ebenen=haus.detail');   // Möbel Aus
  await page.waitForFunction(() => window.__fl?.ready === true, null, { timeout: 60_000 });
  const pos = () => page.evaluate(() => Object.values(window.__fl.doors()).map((s) => s.pos));
  const click = async () => {
    const s = await page.evaluate(() => window.__fl.project(7.3, 2.0275, 0.76));    // the small dining table's top
    await page.mouse.click(s.x, s.y);
  };
  await page.waitForTimeout(4500);                                                  // a door would swing within 3 s
  expect((await pos()).every((p) => p === 0)).toBe(true);
  await click();
  expect(await page.evaluate(() => window.__fl.swaps)).toEqual({ Esstisch: false, bruestung: false });   // no table to hit
  await page.evaluate(() => window.__fl.setLook('moebel', 'detail'));
  await page.waitForFunction(() => Object.values(window.__fl.doors()).some((s) => s.pos > 0), null, { timeout: 9000, polling: 16 });
  await click();
  await expect.poll(() => page.evaluate(() => window.__fl.swaps)).toEqual({ Esstisch: true, bruestung: false });
  await page.evaluate(() => window.__fl.setLook('moebel', 'aus'));
  await page.waitForTimeout(100);
  expect((await pos()).every((p) => p === 0)).toBe(true);                           // as built again
});
