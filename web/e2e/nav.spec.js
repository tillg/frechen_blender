// The toolbar of every page (toolbar.js): Modell / Ebenen (house and sub-models) / Standpunkt, sun toggle, Reset.
import { test, expect } from '@playwright/test';
import { choose, chooseLook, chooseAllLooks, entries } from './menu.js';

const PAGES = [['/', '__fl'], ['/ofen.html', '__ofen'], ['/desk.html', '__desk'], ['/bad.html', '__bad'],
  ['/kueche.html', '__kueche'], ['/gaeste_wc.html', '__gaeste_wc'], ['/regal.html', '__regal'],
  ['/schrankbett.html', '__schrankbett'], ['/gaestebad.html', '__gaestebad'], ['/elternbad.html', '__elternbad']];

async function open(page, url = '/', hook = '__fl') {
  await page.goto(url);
  await page.waitForFunction((h) => window[h]?.ready === true, hook);
}

const boxes = (page) => page.evaluate(() => ['Modell', 'Ebenen', 'Standpunkt', '↺ Reset'].map((n) => {
  const b = [...document.querySelectorAll('.fl-tools button')].find((e) => n.split('|').some((m) => e.getAttribute('aria-label') === m || e.textContent === m));
  return b.getBoundingClientRect().toJSON();
}));

test('the three drop-downs (Modell, Ebenen, Standpunkt) and Reset sit at the same box on the house and every sub-model page', async ({ page }) => {
  await open(page);
  const house = await boxes(page);
  for (const [url, hook] of PAGES.slice(1)) {
    await open(page, url, hook);
    expect(await boxes(page), url).toEqual(house);
  }
});

// the open list with its group headings as '[heading]'
const withGroups = (page) => page.evaluate(() => [...document.querySelectorAll('.fl-list:not([hidden]) li')]
  .map((li) => (li.classList.contains('fl-rule') ? '—' : li.classList.contains('fl-group') ? `[${li.textContent}]` : li.textContent)));

test('Modell lists the house entries, a separator, then the sub-models by storey: Erdgeschoss, then 1. Stock', async ({ page }) => {
  for (const [url, hook] of [PAGES[0], PAGES[1], PAGES[9]]) {
    await open(page, url, hook);
    await page.getByRole('button', { name: 'Modell', exact: true }).click();
    expect(await withGroups(page), url).toEqual(['Ganzes Haus', 'Erdgeschoss', '1. Stock', '—',
      '[Erdgeschoss]', 'Ofen', 'Schreibtisch', 'Bad Oma & Opa', 'Küche', 'Gäste-WC', 'Schrank im Büro',
      '[1. Stock]', 'Schrankbett', 'Gästebad', 'Bad Nadine & Till',
      '—', '[Pläne]', 'Grundriss EG', 'Grundriss OG', 'Ansicht Nord', 'Ansicht Ost', 'Ansicht Süd', 'Ansicht West']);
  }
});

test('Ebenen lists the layers on the house and the layers the page has on a sub-model', async ({ page }) => {
  await open(page);
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  expect(await page.locator('.fl-tools [role="menuitem"][data-layer]').allInnerTexts()).toEqual(['Haus\nSkizze', 'Einbauten\nSkizze', 'Möbel\nAus', 'Wasser\nAus']);
  await open(page, '/ofen.html', '__ofen');
  await page.getByRole('button', { name: 'Ebenen', exact: true }).click();
  expect(await page.locator('.fl-tools [role="menuitem"][data-layer]').allInnerTexts()).toEqual(['Haus\nSkizze', 'Einbauten\nSkizze']);
});

test('the lists open below their box', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Um und durch das Haus');               // the last entry chosen
  await page.getByRole('button', { name: 'Beenden' }).click();
  const btn = page.getByRole('button', { name: 'Standpunkt', exact: true });
  await btn.click();
  const [b, l] = [await btn.boundingBox(), await page.locator('.fl-list:not([hidden])').boundingBox()];
  expect(l.y).toBeGreaterThan(b.y + b.height);
});

test('Erdgeschoss hides roof and OG, without a reload', async ({ page }) => {
  await open(page);
  await page.evaluate(() => { window.__same = true; });
  await choose(page, 'Modell', 'Erdgeschoss');
  expect(await page.evaluate(() => document.body.dataset.cutaway)).toBe('eg');
  for (const n of ['Dach', 'OG_Waende']) expect(await page.evaluate((x) => window.__fl.visible(x), n)).toBe(false);
  expect(await page.evaluate(() => window.__fl.visible('EG_Waende'))).toBe(true);
  expect(await page.evaluate(() => window.__same)).toBe(true);
  await expect(page.getByRole('button', { name: 'Modell', exact: true })).toHaveText('Erdgeschoss');
});

// ---------------------------------------------------------------- saved view per model entry, Reset
const btnText = (page, name) => page.getByRole('button', { name, exact: true }).textContent();

test('Ofen: Massenmodell + Von oben survive leaving to the house and coming back', async ({ page }) => {
  await open(page, '/ofen.html', '__ofen');
  await chooseAllLooks(page, 'Massenmodell');
  await choose(page, 'Standpunkt', 'Von oben');
  await page.waitForTimeout(500);                                          // the view is written after 300 ms
  await choose(page, 'Modell', 'Ganzes Haus');
  await page.waitForFunction(() => window.__fl?.ready === true);
  await page.goto('/ofen.html');                                          // no query: the saved view
  await page.waitForFunction(() => window.__ofen?.ready === true);
  expect(await page.evaluate(() => window.__ofen.looks())).toEqual({ haus: 'massen', einbauten: 'massen' });
  const cam = await page.evaluate(() => window.__ofen.camera);
  [1.701, 1.1, 8.5].forEach((v, i) => expect(Math.abs(cam[i] - v)).toBeLessThan(0.01));
  expect(await btnText(page, 'Standpunkt')).toBe('Von oben');
});

test('a sub-model: orbiting shows Eigene Ansicht, and picking the view again returns the camera', async ({ page }) => {
  await open(page, '/ofen.html', '__ofen');
  await page.mouse.move(640, 400);
  await page.mouse.down();
  await page.mouse.move(450, 380, { steps: 10 });
  await page.mouse.up();
  await expect(page.getByRole('button', { name: 'Standpunkt', exact: true })).toHaveText('Eigene Ansicht');
  await choose(page, 'Standpunkt', 'Schräg');
  await page.waitForTimeout(300);
  const cam = await page.evaluate(() => window.__ofen.camera);
  [5.0, 4.4, 3.0].forEach((v, i) => expect(Math.abs(cam[i] - v)).toBeLessThan(0.01));
  expect(await btnText(page, 'Standpunkt')).toBe('Schräg');
});

test('the looks are global: they stay across the entries and the bare URL restores them with the last entry', async ({ page }) => {
  await open(page);
  await chooseLook(page, 'haus', 'Detail');
  await choose(page, 'Modell', 'Erdgeschoss');
  expect((await page.evaluate(() => window.__fl.looks)).haus).toBe('detail');     // not the entry's own
  await chooseLook(page, 'haus', 'Massenmodell');
  await page.waitForTimeout(500);
  await page.goto('/');
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect(await btnText(page, 'Modell')).toBe('Erdgeschoss');
  expect((await page.evaluate(() => window.__fl.looks)).haus).toBe('massen');
  expect(await page.evaluate(() => document.body.dataset.ebenen)).toBe('haus.massen');
  await choose(page, 'Modell', 'Ganzes Haus');
  expect((await page.evaluate(() => window.__fl.looks)).haus).toBe('massen');
  expect(await page.evaluate(() => document.body.dataset.cutaway)).toBe('all');
});

test('the light switch shows the light it is in; set by hand it is global, in the URL and over a reload', async ({ page }) => {
  // request 2026-11-25: the toggle read as where a click leads; now Tag | Abend with the current one pressed
  // (#148: the light and the looks are global, no longer kept per entry)
  const pressed = () => page.evaluate(() => [...document.querySelectorAll('.fl-seg button')]
    .filter((b) => b.getAttribute('aria-pressed') === 'true').map((b) => b.textContent));
  const tag = page.getByRole('button', { name: '☀ Tag', exact: true });
  const abend = page.getByRole('button', { name: '☾ Abend', exact: true });
  await open(page);
  await expect(page.getByRole('group', { name: 'Licht' })).toBeVisible();
  expect(await pressed()).toEqual(['☀ Tag']);
  await expect(abend).toBeDisabled();                                    // Haus in Skizze: light does not matter yet
  await chooseLook(page, 'haus', 'Detail');
  expect(await pressed()).toEqual(['☀ Tag']);
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(false);
  await abend.click();
  expect(await pressed()).toEqual(['☾ Abend']);
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(true);
  await abend.click();                                                   // the current one: nothing changes
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(true);
  await page.waitForTimeout(500);                                        // the view is written after 300 ms
  expect(new URL(page.url()).searchParams.get('sun')).toBe('1');
  await choose(page, 'Modell', 'Erdgeschoss');
  expect(await pressed()).toEqual(['☾ Abend']);                          // global: the entry keeps it
  await tag.click();
  expect(await pressed()).toEqual(['☀ Tag']);
  await page.waitForTimeout(500);
  await choose(page, 'Modell', 'Ganzes Haus');
  expect(await pressed()).toEqual(['☀ Tag']);
  expect(await page.evaluate(() => window.__fl.dusk)).toBe(false);
  await abend.click();
  await page.waitForTimeout(500);
  await page.goto('/');                                                  // bare URL: the last entry, its view
  await page.waitForFunction(() => window.__fl?.ready === true);
  expect(await btnText(page, 'Modell')).toBe('Ganzes Haus');
  expect(await pressed()).toEqual(['☾ Abend']);
  expect((await page.evaluate(() => window.__fl.looks)).haus).toBe('detail');
});

test('a ?cam= link wins over the saved view', async ({ page }) => {
  await open(page, '/ofen.html', '__ofen');
  await chooseAllLooks(page, 'Massenmodell');
  await page.waitForTimeout(500);
  await page.goto('/ofen.html?cam=3.6,3.6,1&at=0.95,0.95,0.6&ebenen=einbauten.detail');
  await page.waitForFunction(() => window.__ofen?.ready === true);
  expect(await page.evaluate(() => window.__ofen.looks())).toEqual({ haus: 'skizze', einbauten: 'detail' });
});

test('Reset: the default looks (Skizze) and the standard Standpunkt, and the saved view is gone', async ({ page }) => {
  await open(page, '/ofen.html', '__ofen');
  await chooseAllLooks(page, 'Detail');
  await choose(page, 'Standpunkt', 'Von oben');
  await page.waitForTimeout(500);
  await page.getByRole('button', { name: '↺ Reset' }).click();
  expect(await page.evaluate(() => window.__ofen.looks())).toEqual({ haus: 'skizze', einbauten: 'skizze' });
  expect(await btnText(page, 'Standpunkt')).toBe('Schräg');
  await page.waitForTimeout(500);
  expect(await page.evaluate(() => Object.keys(localStorage).filter((k) => k.startsWith('frechenlehen:ofen')))).toEqual([]);
  await open(page);
  await chooseLook(page, 'moebel', 'Detail');
  await page.evaluate(() => window.__fl.lookFrom(-22, 34, 13));
  await page.getByRole('button', { name: '↺ Reset' }).click();
  expect(await page.evaluate(() => window.__fl.looks)).toEqual({ haus: 'skizze', einbauten: 'skizze', moebel: 'aus', wasser: 'aus' });
  expect(await page.evaluate(() => window.__fl.cameraAt())).toEqual([33, -24, 13]);
  expect(await btnText(page, 'Standpunkt')).toBe('Von Südosten');
  await page.waitForTimeout(500);
  expect(await page.evaluate(() => Object.keys(localStorage).filter((k) => k === 'frechenlehen:index:haus'))).toEqual([]);
});

// ---------------------------------------------------------------- house Standpunkte (tour.py SPOTS)
const camAt = (page) => page.evaluate(() => window.__fl.cameraAt());
const distTo = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

test('Bibliothek - Ecke hinten rechts puts the camera at its spot, looking at its target; dragging turns the view in place', async ({ page }) => {
  await open(page);
  await choose(page, 'Standpunkt', 'Bibliothek - Ecke hinten rechts');
  expect(distTo(await camAt(page), [13.7, 12.05, 1.6])).toBeLessThan(0.01);
  const c = await page.evaluate(() => window.__fl.project(9.75, 9.72, 1.0));     // the target sits mid-screen (#151: off the wall stub)
  const vp = page.viewportSize();
  expect(Math.abs(c.x - vp.width / 2)).toBeLessThan(2);
  expect(Math.abs(c.y - vp.height / 2)).toBeLessThan(2);
  expect(await page.evaluate(() => window.__fl.fov)).toBe(60);
  const v0 = await page.evaluate(() => window.__fl.view);
  await page.mouse.move(640, 400);
  await page.mouse.down();
  await page.mouse.move(400, 380, { steps: 10 });
  await page.mouse.up();
  await page.waitForTimeout(800);
  expect(distTo(await camAt(page), [13.7, 12.05, 1.6])).toBeLessThan(0.15);       // stays in the corner
  const v1 = await page.evaluate(() => window.__fl.view);
  expect(v0[0] * v1[0] + v0[1] * v1[1] + v0[2] * v1[2]).toBeLessThan(0.99);        // but the view turned
  await expect(page.getByRole('button', { name: 'Standpunkt', exact: true })).toHaveText('Eigene Ansicht');
});

test('Ganzes Haus lists the outside views, both storeys\' rooms and the routes; Erdgeschoss no OG room', async ({ page }) => {
  await open(page);
  await page.getByRole('button', { name: 'Standpunkt', exact: true }).click();
  const all = await entries(page);
  for (const n of ['Von Südosten', 'Von Nordwesten', 'Stube', 'Bibliothek - Ecke hinten rechts', 'Bibliothek - Klavierspieler', 'Bichlach', 'Yoga', 'Um und durch das Haus', 'Durch die Stube & Küche'])
    expect(all, n).toContain(n);
  await page.keyboard.press('Escape');
  await choose(page, 'Modell', 'Erdgeschoss');
  await expect(page.getByRole('button', { name: 'Standpunkt', exact: true })).toHaveText('Von oben');   // its standard
  await page.getByRole('button', { name: 'Standpunkt', exact: true }).click();
  const eg = await entries(page);
  expect(eg).toContain('Bibliothek - Ecke hinten rechts');
  expect(eg).toContain('Bibliothek - Klavierspieler');
  for (const n of ['Bichlach', 'Yoga', 'Von Südosten', 'Um und durch das Haus']) expect(eg, n).not.toContain(n);
});

test('orbiting shows Eigene Ansicht; Von Südosten restores orbiting', async ({ page }) => {
  await open(page);
  await page.evaluate(() => window.__fl.lookFrom(-22, 34, 13));
  await expect(page.getByRole('button', { name: 'Standpunkt', exact: true })).toHaveText('Eigene Ansicht');
  await choose(page, 'Standpunkt', 'Stube');
  await choose(page, 'Standpunkt', 'Von Südosten');
  expect(await camAt(page)).toEqual([33, -24, 13]);
  expect(await page.evaluate(() => window.__fl.fov)).toBe(28);
  await page.mouse.move(640, 360);                                                  // orbit again: the camera moves
  await page.mouse.down();
  await page.mouse.move(500, 360, { steps: 10 });
  await page.mouse.up();
  await page.waitForTimeout(800);
  expect(distTo(await camAt(page), [33, -24, 13])).toBeGreaterThan(1);
});

test('a show.py view from above inside the walls still orbits and zooms (no look-around)', async ({ page }) => {
  await page.goto('/?cam=11.636,3.269,4.566&at=9.66,5.245,0.575&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=eg');        // show.py EG_Ofen_Koerper
  await page.waitForFunction(() => window.__fl?.ready === true);
  const d0 = distTo(await camAt(page), [9.66, 5.245, 0.575]);
  await page.mouse.move(640, 360);
  await page.mouse.wheel(0, -400);                                                     // zoom in
  await page.waitForTimeout(800);
  expect(distTo(await camAt(page), [9.66, 5.245, 0.575])).toBeLessThan(d0 - 0.3);
});

// issue #105: the URL follows an orbit at pointer release, not only 300 ms after the last damping step
test('the view is in the URL right at pointer release', async ({ page }) => {
  await open(page, '/?cam=33,-24,13&at=11,5,2&ebenen=haus.detail,einbauten.detail,moebel.detail&sun=1&cut=all');
  await page.waitForTimeout(800);
  const before = page.url();
  await page.mouse.move(600, 400);
  await page.mouse.down();
  await page.mouse.move(700, 430, { steps: 4 });
  await page.mouse.up();
  const after = await page.evaluate(() => location.href);              // no wait: the debounce has not fired yet
  expect(after).not.toBe(before);
});
