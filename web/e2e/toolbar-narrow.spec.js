import { test, expect } from '@playwright/test';

// Issue #85: on a phone and on an iPad (portrait) the toolbar wraps inside the viewport and the title
// box sits below it; every control is reachable.
const HOOKS = ['__fl', '__ofen', '__bad'];

for (const [w, h] of [[390, 844], [768, 1024]])
  for (const path of ['/', '/bad.html', '/ofen.html'])
    test(`toolbar and title fit at ${w}×${h} on ${path}`, async ({ page }) => {
      await page.setViewportSize({ width: w, height: h });
      await page.goto(path);
      await page.waitForFunction((hs) => hs.some((k) => window[k]?.ready === true), HOOKS);
      const r = await page.evaluate(() => {
        const box = (e) => e.getBoundingClientRect().toJSON();
        const controls = [...document.querySelectorAll('.fl-tools button, .fl-tools select')].map((e) => {
          const b = box(e), hit = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2);
          return { name: e.textContent.trim() || e.getAttribute('aria-label'), b, hit: !!hit && e.contains(hit) };
        });
        const kids = [...document.querySelectorAll('.fl-title h1, .fl-title p, .fl-title a, .fl-title .fl-dd')].map((e) => box(e));
        return { w: innerWidth, h: innerHeight, controls, title: box(document.querySelector('.fl-title')), tools: box(document.querySelector('.fl-tools')), kids };
      });
      expect(r.controls.length).toBeGreaterThan(3);
      const inside = (b) => b.left >= 0 && b.top >= 0 && b.right <= r.w && b.bottom <= r.h;
      for (const c of r.controls) {
        expect(inside(c.b), `${c.name} inside viewport`).toBe(true);
        expect(c.hit, `${c.name} clickable`).toBe(true);
      }
      expect(inside(r.title), 'title inside viewport').toBe(true);
      expect(inside(r.tools), 'toolbar inside viewport').toBe(true);
      for (const k of r.kids) expect(inside(k), 'title part inside viewport').toBe(true);
      const a = r.title, b = r.tools;
      expect(a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom, 'title/toolbar overlap').toBe(false);
    });
