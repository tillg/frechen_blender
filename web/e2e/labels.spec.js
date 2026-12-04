// Dimension labels of the sub-model pages stay clear of the menu (#116): no visible label under the toolbar or
// the title box, and the title box does not run under the toolbar. Every page, Standpunkt and look (every layer Skizze, Massenmodell, Detail) at 1280 x 720.
import { test, expect } from '@playwright/test';
import { choose, chooseAllLooks } from './menu.js';

const PAGES = ['ofen', 'desk', 'bad', 'kueche', 'gaeste_wc', 'regal', 'schrankbett', 'gaestebad', 'elternbad'];
const LOOKS = ['Skizze', 'Massenmodell', 'Detail'];

// the visible labels' texts and rects, the toolbar's and the title box's rects
const scan = (page) => page.evaluate(() => {
  const box = (e) => { const r = e.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; };
  const shown = (e) => { const s = getComputedStyle(e); return s.display !== 'none' && s.visibility !== 'hidden' && e.getBoundingClientRect().width > 0; };
  return { labels: [...document.querySelectorAll('.dim')].filter(shown).map((e) => ({ text: e.textContent, ...box(e) })),
    tools: box(document.querySelector('.fl-tools')), title: box(document.querySelector('.fl-title')) };
});
const hit = (a, b) => a.l < b.r && b.l < a.r && a.t < b.b && b.t < a.b;

for (const name of PAGES) {
  test(`${name}: labels clear of toolbar, title box and each other, title clear of toolbar (#116, #119)`, async ({ page }) => {
    await page.goto(`/${name}.html`);
    await page.waitForFunction((h) => window[h]?.ready === true, `__${name}`);
    await page.getByRole('button', { name: 'Standpunkt', exact: true }).click();
    const views = await page.evaluate(() => [...document.querySelectorAll('.fl-list:not([hidden]) li[role=option]')].map((li) => li.textContent).filter((t) => t !== 'Eigene Ansicht'));
    await page.keyboard.press('Escape');
    const bad = [], crowded = [];
    for (const view of views) for (const look of LOOKS) {
      await choose(page, 'Standpunkt', view);
      await chooseAllLooks(page, look);
      await page.waitForTimeout(150);
      const s = await scan(page);
      if (hit(s.title, s.tools)) bad.push(`${view}/${look}: title box under the toolbar`);
      for (const l of s.labels) {
        if (hit(l, s.tools)) bad.push(`${view}/${look}: "${l.text}" under the toolbar`);
        if (hit(l, s.title)) bad.push(`${view}/${look}: "${l.text}" under the title box`);
      }
      s.labels.forEach((l, i) => s.labels.slice(i + 1).forEach((m) => hit(l, m) && crowded.push(`${view}/${look}: "${l.text}" over "${m.text}"`)));
    }
    expect(bad).toEqual([]);
    expect(crowded, 'labels on top of each other').toEqual([]);
  });
}
