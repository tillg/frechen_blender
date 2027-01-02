import { test, expect } from '@playwright/test';
import { choose, chooseLook } from './menu.js';
import { shot } from './pixels.js';

const luma = (d, i) => 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];

// share of pixels that are ink (dark) and that are mid-tone (shading, shadows, clay in light)
function tones(img) {
  let ink = 0, mid = 0;
  const n = img.width * img.height;
  for (let i = 0; i < 4 * n; i += 4) {
    const l = luma(img.data, i);
    if (l < 110) ink++;
    else if (l < 205) mid++;
  }
  return { ink: ink / n, mid: mid / n };
}

async function open(page) {
  await page.goto('/');
  await page.waitForFunction(() => window.__fl?.ready === true);
}

// the old stages as layer looks: Haus and Einbauten in one look (#148: no blend between looks, a look switches at once)
async function at(page, look) {
  await page.evaluate((l) => window.__fl.setLooks({ haus: l, einbauten: l }), look);
  await page.waitForTimeout(400);
}
// (__fl.setLooks does not refresh the toolbar: the Licht button is enabled through the menu, as a user does it)
const abend = async (page) => {
  await chooseLook(page, 'haus', 'Detail');
  await page.getByRole('button', { name: '☾ Abend', exact: true }).click();
};

test('Skizze is hidden-line: ink on paper, no shading', async ({ page }) => {
  await open(page);
  // measure the rendering, not the page's controls: their text and frames are mid-tones in both shots (#148)
  await page.addStyleTag({ content: '.fl-title, .fl-tools, .fl-bar, .fl-vorlage { visibility: hidden !important; }' });
  await at(page, 'skizze');
  expect(await page.evaluate(() => window.__fl.linesVisible)).toBe(true);
  const sk = tones(await shot(page, 'skizze.png'));
  await at(page, 'massen');
  const ms = tones(await shot(page, 'massing.png'));
  expect(sk.ink).toBeGreaterThan(0.01);
  expect(sk.mid).toBeLessThan(0.05);              // only anti-aliasing between ink and paper
  console.log(`massing/skizze mid-tone ratio ${(ms.mid / sk.mid).toFixed(2)}`);
  expect(ms.mid).toBeGreaterThan(2 * sk.mid);     // massing has shaded clay and shadows (measured 2.5×)
  expect(await page.evaluate(() => window.__fl.linesVisible)).toBe(true);   // Massenmodell keeps its lines, Detail has none
  await at(page, 'detail');
  expect(await page.evaluate(() => window.__fl.linesVisible)).toBe(false);
});

test('Skizze hides interior lines', async ({ page }) => {
  await open(page);
  await at(page, 'skizze');
  const shown = tones(await shot(page, 'skizze.png')).ink;
  await page.evaluate(() => window.__fl.setSurfaces(false));
  await page.waitForTimeout(400);
  const xray = tones(await shot(page, 'skizze_xray.png')).ink;
  expect(shown).toBeLessThan(0.8 * xray);
});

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

test('Detailmodell is coloured: blue shutters, larch cladding', async ({ page }) => {
  await open(page);
  await at(page, 'detail');
  const se = await shot(page, 'detail.png');
  const [r, , b] = await patch(page, se, 3.6, -0.031, 1.5);         // south EG shutter
  expect(b).toBeGreaterThan(r + 15);
  await page.evaluate(() => window.__fl.lookFrom(-22, 34, 13));
  await page.waitForTimeout(500);
  const nw = await shot(page, 'detail_nw.png');
  const [r2, , b2] = await patch(page, nw, -0.08, 9.0, 3.5);         // west larch cladding
  expect(r2).toBeGreaterThan(b2 + 25);
  for (const [name, p] of [['detail_west_close.png', [-7, 10, 3]], ['detail_shutters_close.png', [4.5, -6, 2]]]) {
    await page.evaluate((p) => window.__fl.lookFrom(...p), p);      // close-ups for the eye
    await page.waitForTimeout(500);
    await shot(page, name);
  }
});

test('garden per look: circles, clay blobs, then grass and leaves', async ({ page }) => {
  await open(page);
  const g = () => page.evaluate(() => window.__fl.garden);
  await at(page, 'skizze');
  let s = await g();
  expect(s.shrubs).toBe(s.layoutShrubs);                      // one shrub per layout entry
  // Skizze: only the circles (a paper blob would hide them)
  expect(s).toMatchObject({ grassVisible: false, circlesVisible: true, leavesVisible: false, blobsVisible: false });
  await at(page, 'massen');
  expect(await g()).toMatchObject({ grassVisible: false, leavesVisible: false, blobsVisible: true });
  await at(page, 'detail');
  s = await g();
  expect(s).toMatchObject({ grassVisible: true, leavesVisible: true, circlesVisible: false });
  expect(s.grassCount).toBeGreaterThan(1000);
  const ms = await page.evaluate(async () => {                // mean frame time over 30 frames
    const t0 = performance.now();
    for (let i = 0; i < 30; i++) await new Promise((r) => requestAnimationFrame(r));
    return (performance.now() - t0) / 30;
  });
  console.log(`grassCount ${s.grassCount}, mean frame ${ms.toFixed(1)} ms (headless Chromium, WebGL2 on GPU)`);
  await shot(page, 'detail.png');
});

test('no grass while the camera is indoors, except with hires=on', async ({ page }) => {
  const grass = () => page.evaluate(() => window.__fl.garden.grassVisible);
  // fast mode hides it indoors, in the Rundgang too; hires=on (film capture) keeps everything
  for (const [url, indoor] of [['/', false], ['/?hires=on', true]]) {
    await page.goto(url);
    await page.waitForFunction(() => window.__fl?.ready === true);
    await at(page, 'detail');
    await page.evaluate(() => window.__fl.lookFrom(7.25, 0.6, 1.6));    // Küche
    await page.waitForTimeout(300);
    expect(await grass(), url).toBe(indoor);
    await page.evaluate(() => window.__fl.lookFrom(33, -24, 13));       // outside again
    await page.waitForTimeout(300);
    expect(await grass(), url).toBe(true);
    await choose(page, 'Standpunkt', 'Um und durch das Haus');
    await page.evaluate(() => {                                          // a tour frame inside the house
      const T = window.__fl.tour.duration;
      for (let i = 0; ; i++) {
        const [x, y] = window.__fl.tourKey(i);
        if (x > 1 && x < 13 && y > 1 && y < 11) return window.__fl.tour.seek(i / 25);
        if (i / 25 > T) throw new Error('no indoor tour frame');
      }
    });
    await page.waitForTimeout(300);
    expect(await grass(), `${url} Rundgang`).toBe(indoor);
  }
});

test.describe('on a 2× screen', () => {
  test.use({ deviceScaleFactor: 2 });
  test('hires=on: full pixel ratio, else capped at 1.5', async ({ page }) => {
    await open(page);
    expect(await page.evaluate(() => window.__fl.pixelRatio)).toBe(1.5);
    await page.goto('/?hires=on');
    await page.waitForFunction(() => window.__fl?.ready === true);
    expect(await page.evaluate(() => window.__fl.pixelRatio)).toBe(2);
  });
});

// leaf-green pixels (green clearly above red and blue) within r CSS px of a model point
async function greenAround(page, img, [x, y, z], r) {
  const s = await page.evaluate((p) => window.__fl.project(...p), [x, y, z]);
  let n = 0;
  for (let dy = -r; dy <= r; dy++)
    for (let dx = -r; dx <= r; dx++) {
      const i = 4 * (Math.round(s.y + dy) * img.width + Math.round(s.x + dx));
      const [R, G, B] = img.data.slice(i, i + 3);
      if (G > R + 8 && G > B + 8) n++;
    }
  return n;
}

test('shrub leaves stay in the beds: none in the house footprint, in Massenmodell and Detail', async ({ page }) => {
  await open(page);
  await at(page, 'detail');
  await page.evaluate(() => { window.__fl.setSurfaces(false); window.__fl.lookFrom(7.6, 6.0, 45); });
  await page.waitForTimeout(500);
  const img = await shot(page, 'leaves_detail.png');
  let inside = 0;                                            // no grass, blobs or leaves in the footprint
  for (let x = 1.5; x < 14; x += 1.5) for (let y = 1.5; y < 12; y += 1.5) inside += await greenAround(page, img, [x, y, 0.3], 12);
  expect(inside).toBe(0);
  expect(await greenAround(page, img, [15.32, 9.5, 0.3], 25)).toBeGreaterThan(20);   // east bed
  expect(await greenAround(page, img, [-0.36, 10.7, 0.3], 25)).toBeGreaterThan(20);  // west bed
  await at(page, 'massen');                                  // clay blobs, no leaves
  const clay = await shot(page, 'leaves_massen.png');
  inside = 0;
  for (let x = 1.5; x < 14; x += 1.5) for (let y = 1.5; y < 12; y += 1.5) inside += await greenAround(page, clay, [x, y, 0.3], 12);
  expect(inside).toBe(0);
  expect(await greenAround(page, clay, [15.32, 9.5, 0.3], 25)).toBe(0);
});

test('Detail + Abend is darker outside, with warm windows', async ({ page }) => {
  await open(page);
  const sky = (img) => {                                   // mean luma of the top 15 % (sky)
    let s = 0, n = 0;
    for (let i = 0; i < img.width * Math.floor(img.height * 0.15) * 4; i += 16, n++) s += luma(img.data, i);
    return s / n;
  };
  await at(page, 'detail');
  const day = await shot(page, 'detail.png');
  await abend(page);
  await page.waitForTimeout(400);
  const dusk = await shot(page, 'gebaut.png');
  expect(sky(dusk)).toBeLessThan(sky(day) - 40);
  const [r, , b] = await patch(page, dusk, 11.3, 0.2, 1.2);    // Stube glazed doors, light behind
  expect(r).toBeGreaterThan(b + 10);
});

test('lights: none by day, the nearest few at dusk', async ({ page }) => {
  await open(page);
  const lights = () => page.evaluate(() => window.__fl.lights);     // visible room/outside lights, model coords
  await at(page, 'detail');
  expect(await lights()).toEqual({ room: [], outside: [] });
  await chooseLook(page, 'haus', 'Detail');
  const ms = await page.evaluate(async () => {                      // the first dusk compiles the pool variant once
    const t = performance.now();
    [...document.querySelectorAll('.fl-seg button')].find((b) => b.textContent === '☾ Abend').click();
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    return performance.now() - t;
  });
  console.log(`first dusk: ${ms.toFixed(0)} ms to the second frame (headless Chromium, WebGL2 on GPU)`);
  await page.waitForTimeout(400);
  let L = await lights();
  expect(L.room.length).toBe(6);
  expect(L.outside.length).toBe(2);
  await page.goto('/?cam=13.1,2.2,1.6&at=9.5,4,1.4&ebenen=haus.detail,einbauten.detail&sun=1&fov=55');      // the Stube as in the Rundgang
  await page.waitForFunction(() => window.__fl?.ready === true);
  await page.waitForTimeout(400);
  expect((await lights()).room.some(([x, y, z]) => 9.06 < x && x < 14.36 && 0.4 < y && y < 5.85 && z < 2.4)).toBe(true);
  await shot(page, 'lights_dusk.png');
});

test('hires=on keeps every light', async ({ page }) => {
  await page.goto('/?hires=on&ebenen=haus.detail,einbauten.detail&sun=1');
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect(await page.evaluate(() => window.__fl.hires)).toBe(true);
  const L = await page.evaluate(() => window.__fl.lights);
  expect(L.room.length).toBe(1 + 69);                                // the Speis's fill light + every Wandlampe light (#19, #3, #22, #34, #33, #32; #61: 4 fewer; #65: 1; #66: 12 more; #87: 2 more; #131: 4 fewer; 2026-12-03: the Tafel's 4 for 2; 2026-12-30: 2 at the bed more, 1 fewer in the Küche; 2027-01-02: 2 beside the hood gone)
  expect(L.outside.length).toBe(10);
  await page.evaluate(() => window.__fl.lookFrom(11.7, 3.2, 1.6));
  await page.waitForTimeout(600);                                    // saveView() runs 300 ms after a change
  expect(await page.evaluate(() => location.search)).toContain('hires=on');
});

test('no lines for smooth objects (pebbles, lamps)', async ({ page }) => {
  await open(page);
  const src = await page.evaluate(() => window.__fl.lineSources);
  expect(src).toContain('EG_Waende');
  expect(src).not.toContain('Kiesel');
  expect(src).not.toContain('Aussenleuchten');
});
