// A click on a window or door opens or closes it (web/src/openable.js, code/house_core.py OPENABLE).
import { test, expect } from '@playwright/test';

const DETAIL = 'ebenen=haus.detail,einbauten.detail';
async function open(page, url) {
  const errors = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.__fl?.ready === true);
  return errors;
}
const click = async (page, ...p) => {
  const at = await page.evaluate((q) => window.__fl.project(...q), p);
  await page.mouse.click(at.x, at.y);
};
const settled = (page, name, pos) => page.waitForFunction(([n, v]) => window.__fl.openings()[n] === v, [name, pos], { timeout: 15000 });

for (const look of ['skizze', 'detail']) {
  test(`a french door opens on a click and closes on a click through it (${look})`, async ({ page }) => {
    const errors = await open(page, `/?cam=7.3,-5,1.8&at=7.3,0,1.2&fotos=0&ebenen=haus.${look}`);
    expect(await page.evaluate(() => window.__fl.openings())).toEqual({});
    await click(page, 7.0, 0.2, 1.3);
    const name = await page.waitForFunction(() => Object.keys(window.__fl.openings())[0]).then((h) => h.jsonValue());
    expect(name).toMatch(/^EG_FD_7\.27_/);
    await settled(page, name, 1);
    const lines = await page.evaluate(() => window.__fl.inks().filter((n) => n.startsWith('Ink_leaf_')).length);
    expect(lines > 0).toBe(look === 'skizze');                                   // the ink lines turn with it
    await page.screenshot({ path: `../tmp/web/openable_${look}.png` });
    await click(page, 7.0, 0.2, 1.3);
    await settled(page, name, 0);
    expect(errors).toEqual([]);
  });
}

test('only the left button opens; the room dimensions show through the open door', async ({ page }) => {
  const errors = await open(page, `/?cam=7.3,-4,1.7&at=7.3,2,0.6&fotos=0&dim=1&${DETAIL}`);
  const at = await page.evaluate(() => window.__fl.project(7.0, 0.2, 1.3));
  const labels = () => page.evaluate(() => [...document.querySelectorAll('.fl-dim:not([hidden])')].map((e) => e.textContent));
  await page.mouse.click(at.x, at.y, { button: 'right' });
  await page.mouse.click(at.x, at.y, { button: 'middle' });
  await page.waitForTimeout(300);
  expect(await page.evaluate(() => window.__fl.openings())).toEqual({});
  const shut = await labels();
  await page.mouse.click(at.x, at.y);
  await page.waitForFunction(() => Object.values(window.__fl.openings())[0] === 1, null, { timeout: 15000 });
  await expect.poll(async () => (await labels()).length).toBeGreaterThan(shut.length);
  expect(errors).toEqual([]);
});

test('the entrance door and an inner door obey; a route shows everything as built', async ({ page }) => {
  const errors = await open(page, `/?cam=20,7,1.8&at=14.8,7,1.2&fotos=0&${DETAIL}`);
  await click(page, 14.75, 6.8, 1.1);
  await settled(page, 'EG_Haustuer', 1);
  await page.screenshot({ path: '../tmp/web/openable_haustuer.png' });
  await page.goto('/?cam=12,2.5,1.6&at=12.2,5.7,1.3&fotos=0&ebenen=haus.detail,einbauten.detail');   // in the Stube: its door stands open on the wall
  await page.waitForFunction(() => window.__fl?.ready === true);
  await click(page, 12.25, 5.75, 1.3);
  const stube = await page.waitForFunction(() => Object.keys(window.__fl.openings())[0]).then((h) => h.jsonValue());
  expect(stube).toMatch(/^EG_door_11\.40/);
  await settled(page, stube, 1);
  await page.screenshot({ path: '../tmp/web/openable_stube.png' });
  await page.evaluate(() => window.__fl.tour.enter(0));
  await settled(page, stube, 0);
  expect(await page.evaluate(() => window.__fl.doorOpen)).toBe(true);            // the route opens it itself
  expect(errors).toEqual([]);
});

test('a door on its own clock obeys the click, also with Möbel off, and stays', async ({ page }) => {
  const errors = await open(page, `/?cam=-5,7.9,1.8&at=0,7.9,1.2&fotos=0&${DETAIL}`);
  await page.evaluate(() => { window.__fl.setLook('moebel', 'aus'); });
  const pos = () => page.evaluate(() => window.__fl.doors().EG_Hintertuer.pos);
  expect(await pos()).toBe(0);                                                   // built shut
  await click(page, 0.0, 7.9, 0.6);
  await page.waitForFunction(() => window.__fl.doors().EG_Hintertuer.pos === 1, null, { timeout: 15000 });
  await page.screenshot({ path: '../tmp/web/openable_hintertuer.png' });
  expect(errors).toEqual([]);
});
