import { test, expect } from '@playwright/test';
import { choose, chooseLook } from './menu.js';
import { shot } from './pixels.js';

async function open(page) {
  await page.goto('/');
  await page.waitForFunction(() => window.__fl?.ready === true);
}

const tourState = (page) => page.evaluate(() => document.body.dataset.tour);
const cam = (page) => page.evaluate(() => window.__fl.camera);          // model coords
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

test('Rundgang starts at the first key, whole house', async ({ page }) => {
  await open(page);
  await choose(page, 'Modell', 'Erdgeschoss');
  await choose(page, 'Modell', 'Ganzes Haus');                       // the routes are listed there
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  expect(await tourState(page)).toBe('playing');
  expect(await page.evaluate(() => document.body.dataset.cutaway)).toBe('all');
  await expect(page.getByRole('button', { name: 'Beenden' })).toBeVisible();
  await page.evaluate(() => window.__fl.tour.seek(0));
  expect(await tourState(page)).toBe('paused');
  expect(dist(await cam(page), await page.evaluate(() => window.__fl.tourKey(0)))).toBeLessThan(1e-3);
});

test('Rundgang sets every layer to Detail and Abend, the door open', async ({ page }) => {
  await open(page);
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(false);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  expect(await page.evaluate(() => window.__fl.looks)).toEqual({ haus: 'detail', einbauten: 'detail', moebel: 'detail', wasser: 'aus' });   // Wasser has no Detail: as the user had it
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(true);
  expect(await page.evaluate(() => window.__fl.doorOpen)).toBe(true);
});

test('the Rundgang leaves Wasser as the user had it', async ({ page }) => {
  await page.goto('/?ebenen=wasser.ein');
  await page.waitForFunction(() => window.__fl?.ready === true);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  expect((await page.evaluate(() => window.__fl.looks)).wasser).toBe('ein');
});

test('playing advances the camera along the route', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  const c0 = await cam(page);
  await page.waitForTimeout(1500);
  expect(await page.evaluate(() => window.__fl.tour.time)).toBeGreaterThan(0.8);
  expect(dist(await cam(page), c0)).toBeGreaterThan(1);                 // orbit: ~4 m/s
  await page.getByRole('button', { name: 'Rundgang anhalten' }).click();
  expect(await tourState(page)).toBe('paused');
  const t = await page.evaluate(() => window.__fl.tour.time);
  await page.waitForTimeout(500);
  expect(await page.evaluate(() => window.__fl.tour.time)).toBe(t);
});

test('Beenden restores the previous view', async ({ page }) => {
  await open(page);
  const before = await cam(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  await page.evaluate(() => window.__fl.tour.seek(60));
  await page.getByRole('button', { name: 'Beenden' }).click();
  expect(await tourState(page)).toBe('off');
  await page.waitForTimeout(300);
  expect(dist(await cam(page), before)).toBeLessThan(1e-3);
});

test('stills along the Rundgang (for the eye)', { tag: '@eye' }, async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  for (const s of [10, 30, 40, 55, 75, 95, 115, 135]) {
    await page.evaluate((x) => window.__fl.tour.seek(x), s);
    await page.waitForTimeout(400);
    const img = await shot(page, `tour_${String(s).padStart(3, '0')}s.png`);
    let lit = 0;
    for (let i = 0; i < img.data.length; i += 64) if (img.data[i] + img.data[i + 1] + img.data[i + 2] > 90) lit++;
    expect(lit / (img.data.length / 64), `${s} s`).toBeGreaterThan(0.3);   // not a black frame
  }
});

test('paused, dragging looks around in place', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  await page.evaluate(() => window.__fl.tour.seek(40));
  const c0 = await cam(page);
  const v0 = await page.evaluate(() => window.__fl.view);
  await page.mouse.move(640, 360);
  await page.mouse.down();
  await page.mouse.move(400, 330, { steps: 10 });
  await page.mouse.up();
  await page.waitForTimeout(800);
  expect(dist(await cam(page), c0)).toBeLessThan(0.15);                // stays where it stopped
  const v1 = await page.evaluate(() => window.__fl.view);
  expect(v0[0] * v1[0] + v0[1] * v1[1] + v0[2] * v1[2]).toBeLessThan(0.99);   // but the view turned (> 8°)
  expect(await tourState(page)).toBe('paused');
});

const tourTime = (page) => page.evaluate(() => window.__fl.tour.time);

test('plays at 0.75× the film speed', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  const [t0, r0] = await page.evaluate(() => [window.__fl.tour.time, performance.now()]);
  await page.waitForTimeout(3000);
  const [t1, r1] = await page.evaluate(() => [window.__fl.tour.time, performance.now()]);
  expect((t1 - t0) / ((r1 - r0) / 1000)).toBeGreaterThan(0.65);
  expect((t1 - t0) / ((r1 - r0) / 1000)).toBeLessThan(0.8);
});

test('without Endlos it stops at the end, with Endlos it starts over', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  const T = await page.evaluate(() => window.__fl.tour.duration);
  await page.evaluate((x) => window.__fl.tour.seek(x), T - 0.3);
  await page.getByRole('button', { name: 'Rundgang abspielen' }).click();
  await page.waitForTimeout(1500);
  expect(await tourState(page)).toBe('paused');
  expect(await tourTime(page)).toBe(T);
  await page.getByRole('button', { name: 'Endlos' }).click();
  await expect(page.getByRole('button', { name: 'Endlos' })).toHaveAttribute('aria-pressed', 'true');
  await expect(page.getByRole('button', { name: 'Endlos' })).toHaveCSS('background-color', 'rgb(43, 41, 38)');   // dark like the active buttons
  await page.evaluate((x) => window.__fl.tour.seek(x), T - 0.3);
  await page.getByRole('button', { name: 'Rundgang abspielen' }).click();
  await page.waitForTimeout(1500);
  expect(await tourState(page)).toBe('playing');
  expect(await tourTime(page)).toBeLessThan(1.5);
  await page.getByRole('button', { name: 'Rundgang anhalten' }).click();
  const t = await tourTime(page);
  expect(dist(await cam(page), await page.evaluate((i) => window.__fl.tourKey(i), Math.round(t * 25)))).toBeLessThan(0.3);
});

test('resize while paused refits the lens; choosing a Modell ends the route', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  await page.evaluate(() => window.__fl.tour.seek(60));                  // inside: 16 mm
  const wide = await page.evaluate(() => window.__fl.fov);
  await page.setViewportSize({ width: 720, height: 1280 });
  await page.waitForTimeout(300);
  expect(wide).toBeCloseTo(64.65, 1);
  expect(await page.evaluate(() => window.__fl.fov)).toBeCloseTo(96.73, 1);   // portrait: 36 mm tall
  await page.setViewportSize({ width: 1280, height: 720 });
  await choose(page, 'Modell', 'Erdgeschoss');
  expect(await tourState(page)).toBe('off');
  expect(await page.evaluate(() => document.body.dataset.cutaway)).toBe('eg');
});

test('the tour draws at most ~30 frames per second (the film has 25)', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  const [d0, r0] = await page.evaluate(() => [window.__fl.draws, performance.now()]);
  await page.waitForTimeout(2000);
  const [d1, r1] = await page.evaluate(() => [window.__fl.draws, performance.now()]);
  expect((d1 - d0) / ((r1 - r0) / 1000)).toBeLessThan(32);
  // lower bound: only "no frames at all" (#54: headless Chromium draws the furnished house at 9–13 fps here)
  expect((d1 - d0) / ((r1 - r0) / 1000)).toBeGreaterThan(3);
});

test('Durch die Stube & Küche: starts at its first key, plays, and with Endlos wraps without a jump', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Durch die Stube & Küche');
  expect(await tourState(page)).toBe('playing');
  await expect(page.getByRole('button', { name: 'Standpunkt', exact: true })).toHaveText('Durch die Stube & Küche');
  await page.evaluate(() => window.__fl.tour.seek(0));
  expect(dist(await cam(page), await page.evaluate(() => window.__fl.tour.key(0)))).toBeLessThan(1e-3);
  const T = await page.evaluate(() => window.__fl.tour.duration);
  expect(T).toBeGreaterThan(20);
  expect(T).toBeLessThan(80);                                                  // a short walk, not the 2½ min one
  const n = await page.evaluate(() => Math.round(window.__fl.tour.duration * 25));
  expect(dist(await page.evaluate((i) => window.__fl.tour.key(i), n), await page.evaluate(() => window.__fl.tour.key(0)))).toBeLessThan(0.05);
  await page.getByRole('button', { name: 'Endlos' }).click();
  await page.evaluate((x) => window.__fl.tour.seek(x), T - 0.3);
  await page.getByRole('button', { name: 'Rundgang abspielen' }).click();
  await page.waitForTimeout(1500);
  expect(await tourState(page)).toBe('playing');
  expect(await tourTime(page)).toBeLessThan(1.5);
});

test('a playing route leaves the URL alone', async ({ page }) => {
  await open(page);
  await chooseLook(page, 'haus', 'Massenmodell');
  await page.waitForFunction(() => location.search.includes('ebenen=haus.massen'));      // the view is saved after 300 ms
  const before = await page.evaluate(() => location.search);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  await page.waitForTimeout(1000);
  expect(await tourState(page)).toBe('playing');
  expect(await page.evaluate(() => location.search)).toBe(before);
});

test('Beenden restores the user\'s looks and Licht', async ({ page }) => {
  await open(page);
  await chooseLook(page, 'haus', 'Massenmodell');
  await chooseLook(page, 'moebel', 'Skizze');
  const before = await page.evaluate(() => window.__fl.looks);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  expect(await page.evaluate(() => window.__fl.looks)).not.toEqual(before);
  await page.getByRole('button', { name: 'Beenden' }).click();
  expect(await page.evaluate(() => window.__fl.looks)).toEqual(before);
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(false);
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  await expect(page.locator('[role="menuitem"][data-layer="haus"]')).toContainText('Massenmodell');   // the menu shows it too
  await expect(page.getByRole('button', { name: 'Ebenen', exact: true })).toHaveAttribute('aria-expanded', 'true');
});

test('Beenden restores the user\'s cutaway', async ({ page }) => {
  await page.goto('/?cam=3,-6,5&at=3,3,1&cut=eg');
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect(await page.evaluate(() => document.body.dataset.cutaway)).toBe('eg');
  await page.evaluate(() => window.__fl.tour.enter(0));
  expect(await page.evaluate(() => document.body.dataset.cutaway)).toBe('all');
  await page.getByRole('button', { name: 'Beenden' }).click();
  expect(await page.evaluate(() => document.body.dataset.cutaway)).toBe('eg');
  await page.waitForTimeout(400);
  expect(await page.evaluate(() => location.search)).toContain('cut=eg');
});

test('choosing a Standpunkt ends the route and keeps that Standpunkt', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  await choose(page, 'Standpunkt', 'Bibliothek - Ecke hinten rechts');
  expect(await tourState(page)).toBe('off');
  expect(dist(await cam(page), [13.7, 12.05, 1.6])).toBeLessThan(0.01);
  await expect(page.getByRole('button', { name: 'Standpunkt', exact: true })).toHaveText('Bibliothek - Ecke hinten rechts');
});

// issue #102: an open Standpunkt list stays above the Rundgang bar and scrolls when too long
for (const height of [720, 600]) {
  test(`Standpunkt list during a route is clickable at 1280x${height}`, async ({ page }) => {
    await page.setViewportSize({ width: 1280, height });
    await open(page);
    await choose(page, 'Standpunkt', 'Um und durch das Haus');
    expect(await tourState(page)).toBe('playing');
    await page.getByRole('button', { name: 'Standpunkt', exact: true }).click();
    const options = page.getByRole('option');
    const n = await options.count();
    for (let i = 0; i < n; i++) {
      await options.nth(i).scrollIntoViewIfNeeded();
      const hit = await options.nth(i).evaluate((li) => {
        const r = li.getBoundingClientRect();
        const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return li === e || li.contains(e);
      });
      expect(hit, `option ${i}`).toBe(true);
    }
    await page.getByRole('option', { name: 'Durch die Stube & Küche', exact: true }).click();
    expect(await page.evaluate(() => window.__fl.tour.route)).toBeDefined();
    await expect(page.getByRole('button', { name: 'Standpunkt', exact: true })).toHaveText(/Durch die Stube/);
  });
}

// issue #103: choosing a plan sheet during a route ends the route and shows the sheet
test('a plan sheet chosen during a route ends it', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  expect(await tourState(page)).toBe('playing');
  await choose(page, 'Modell', 'Grundriss OG');
  expect(await tourState(page)).toBe('off');
  await expect(page.locator('.fl-tour')).toBeHidden();
  await expect(page.locator('.fl-plan')).toBeVisible();
  await choose(page, 'Modell', 'Ganzes Haus');
  await expect(page.locator('.fl-plan')).toBeHidden();
  await expect(page.getByRole('button', { name: 'Standpunkt', exact: true })).not.toHaveText(/Um und durch/);
});

// issue #104: a layer the user changed during a route stays at Beenden; the untouched ones return
test('a layer changed during the route is kept', async ({ page }) => {
  await open(page);
  await chooseLook(page, 'haus', 'Massenmodell');
  await chooseLook(page, 'einbauten', 'Aus');
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  await chooseLook(page, 'moebel', 'Skizze');                    // the route has it in Detail
  await page.getByRole('button', { name: 'Beenden' }).click();
  expect(await page.evaluate(() => window.__fl.looks)).toEqual({ haus: 'massen', einbauten: 'aus', moebel: 'skizze', wasser: 'aus' });
});

// issue #105: Tag/Abend set during a route is written to the URL when the route ends
test('Tag/Abend set during a route is in the URL right after Beenden', async ({ page }) => {
  await page.goto('/?ebenen=haus.detail&sun=1');
  await page.waitForFunction(() => window.__fl?.ready === true);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');
  await page.getByRole('button', { name: '☀ Tag', exact: true }).click();
  await page.getByRole('button', { name: 'Beenden' }).click();
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(false);
  expect(await page.evaluate(() => location.search)).not.toContain('sun=1');
  expect(await page.evaluate(() => location.search)).toContain('ebenen=haus.detail');
});
