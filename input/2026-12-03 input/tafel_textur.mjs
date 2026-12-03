// Issue #156: the chalk image of the Büro's blackboard (web/public/textures/tafel.jpg, 2000 x 1061 = the pane's 2.45 x 1.30;
// the content is laid out on 2000 x 1184 (the pane of 1.45 before 2026-12-03) and scaled evenly, centred).
// Regenerate:  node "input/2026-12-03 input/tafel_textur.mjs" && sips -s format jpeg -s formatOptions 80 tmp/tafel.png --out web/public/textures/tafel.jpg
import { chromium } from '/Users/tgartner/git/frechen_blender/web/node_modules/@playwright/test/index.mjs';
import fs from 'node:fs';

const W = 2000, H = 1061;
const page_html = `<html><body style="margin:0"><canvas id=c width=${W} height=${H}></canvas></body></html>`;

const draw = ([W, H]) => {
  // seeded random: the same board every run
  let seed = 156;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) % 4294967296; return seed / 4294967296; };
  const jit = (a) => (rnd() - 0.5) * 2 * a;
  const cv = document.getElementById('c'), ctx = cv.getContext('2d');
  const chalk = document.createElement('canvas'); chalk.width = W; chalk.height = H;
  const g = chalk.getContext('2d');
  const FONT = (s, it) => `${it ? 'italic ' : ''}${s}px Chalkduster, "Bradley Hand", Noteworthy, "Marker Felt", serif`;
  const WHITE = '#f2f0e6', YEL = '#f3d86b', BLU = '#8ec9f0', PNK = '#f0a0b8', GRN = '#a6e3a1';

  // background: slate with a soft vertical gradient and old wiped haze
  const bg = ctx.createLinearGradient(0, 0, W, H);
  bg.addColorStop(0, '#222826'); bg.addColorStop(1, '#1b201e');
  ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
  for (let i = 0; i < 70; i++) {                       // wiped chalk haze
    ctx.save(); ctx.globalAlpha = 0.012 + rnd() * 0.02; ctx.strokeStyle = '#e8e8e0';
    ctx.lineWidth = 40 + rnd() * 90; ctx.lineCap = 'round';
    const x = rnd() * W, y = rnd() * H, a = -0.35 + jit(0.25), l = 200 + rnd() * 500;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l * 0.4); ctx.stroke(); ctx.restore();
  }
  for (let i = 0; i < 9000; i++) {                     // fine slate grain
    ctx.fillStyle = `rgba(255,255,255,${rnd() * 0.05})`; ctx.fillRect(rnd() * W, rnd() * H, 1 + rnd() * 2, 1);
  }

  const col = (c) => { g.strokeStyle = c; g.fillStyle = c; };
  // one chalk stroke: a few passes, slightly jittered, low alpha
  const stroke = (pts, c, w = 5, passes = 3) => {
    for (let p = 0; p < passes; p++) {
      g.save(); g.globalAlpha = 0.5 + rnd() * 0.3; col(c); g.lineWidth = w * (0.7 + rnd() * 0.5); g.lineCap = 'round'; g.lineJoin = 'round';
      g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x + jit(1.3), y + jit(1.3)) : g.moveTo(x + jit(1.3), y + jit(1.3)))); g.stroke(); g.restore();
    }
  };
  const line = (x1, y1, x2, y2, c = WHITE, w = 5) => {
    const n = Math.max(2, Math.round(Math.hypot(x2 - x1, y2 - y1) / 40)), pts = [];
    for (let i = 0; i <= n; i++) pts.push([x1 + (x2 - x1) * i / n + jit(1.2), y1 + (y2 - y1) * i / n + jit(1.2)]);
    stroke(pts, c, w);
  };
  const arrow = (x1, y1, x2, y2, c = WHITE) => {
    line(x1, y1, x2, y2, c, 4);
    const a = Math.atan2(y2 - y1, x2 - x1);
    line(x2, y2, x2 - 18 * Math.cos(a - 0.4), y2 - 18 * Math.sin(a - 0.4), c, 4);
    line(x2, y2, x2 - 18 * Math.cos(a + 0.4), y2 - 18 * Math.sin(a + 0.4), c, 4);
  };
  const arc = (cx, cy, r, a0, a1, c = WHITE, w = 5) => {
    const pts = []; const n = Math.max(8, Math.round(Math.abs(a1 - a0) * r / 12));
    for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; pts.push([cx + r * Math.cos(a) + jit(0.8), cy + r * Math.sin(a) + jit(0.8)]); }
    stroke(pts, c, w);
  };
  // text: char by char, jittered; ^{..} and _{..} (and ²) as small raised / lowered text, nested; returns the end x
  const T = (s, x, y, size, c = WHITE, dry = false) => {
    for (let i = 0; i < s.length; i++) {
      const ch = s[i];
      if ((ch === '^' || ch === '_') && s[i + 1] === '{') {
        const j = s.indexOf('}', i), dy = ch === '^' ? -size * 0.42 : size * 0.22;
        x = T(s.slice(i + 2, j), x, y + dy, size * 0.62, c, dry); i = j;
      } else if (ch === '²') {
        x = T('2', x, y - size * 0.42, size * 0.62, c, dry);
      } else {
        g.font = FONT(size);
        if (!dry) for (let p = 0; p < 2; p++) {
          g.save(); g.globalAlpha = 0.55 + rnd() * 0.3; col(c); g.translate(x + jit(1), y + jit(1.5)); g.rotate(jit(0.04));
          g.fillText(ch, 0, 0); g.lineWidth = 1.2; g.strokeText(ch, 0, 0); g.restore();
        }
        x += g.measureText(ch).width * 1.02;
      }
    }
    return x;
  };
  const width = (s, size) => T(s, 0, 0, size, WHITE, true);
  const frac = (num, den, cx, y, size, c = WHITE) => {      // a fraction centred on cx, bar at y
    const wn = width(num, size), wd = width(den, size), w = Math.max(wn, wd) + 16;
    T(num, cx - wn / 2, y - 12, size, c); T(den, cx - wd / 2, y + size * 0.85, size, c);
    line(cx - w / 2, y, cx + w / 2, y, c, 4); return cx + w / 2;
  };

  // ---------- content ---------- (laid out on 2000 x 1184, scaled evenly to the pane's height, centred)
  const s = H / 1184, ox = (W - 2000 * s) / 2;
  g.setTransform(s, 0, 0, s, ox, 0);
  // heading and Euler
  T('Mathe für Frechenlehen', 50, 90, 46, YEL); line(50, 106, 560, 103, YEL, 4);
  T('e^{iπ} + 1 = 0', 800, 110, 80, WHITE); line(800, 140, 1370, 136, PNK, 4);
  T('Euler', 1470, 95, 44, PNK); arrow(1500, 112, 1350, 100, PNK);
  // integral, sum
  T('∫', 50, 300, 150, WHITE); T('_{0}', 100, 345, 48); T('^{∞}', 112, 225, 48);
  T('e^{−x²} dx  =', 170, 285, 62); const fx = frac('√π', '2', 560, 262, 60, WHITE); T('(Gauß)', 330, 360, 40, BLU);
  T('∑', 55, 500, 130, WHITE); T('^{∞}', 62, 385, 46); T('_{n=1}', 56, 545, 42);
  const f1 = frac('1', 'n²', 215, 480, 58); T('=', f1 + 20, 492, 64); const f1b = frac('π²', '6', f1 + 125, 480, 60); T('Basel', f1b + 25, 495, 40, BLU);
  // limit, derivative
  T('lim', 50, 665, 62); T('x→0', 50, 712, 38); const f2 = frac('sin x', 'x', 350, 660, 54); T('= 1', f2 + 18, 678, 62);
  frac('∂f', '∂x', 100, 800, 58); T('= lim', 180, 818, 56); T('_{h→0}', 275, 845, 34); frac('f(x+h) − f(x)', 'h', 590, 800, 52);
  // matrix, determinant
  line(60, 905, 60, 1060, WHITE, 5); line(60, 905, 82, 905, WHITE, 5); line(60, 1060, 82, 1060, WHITE, 5);
  line(290, 905, 290, 1060, WHITE, 5); line(290, 905, 268, 905, WHITE, 5); line(290, 1060, 268, 1060, WHITE, 5);
  T('a', 110, 962, 60); T('b', 190, 962, 60); T('c', 110, 1035, 60); T('d', 190, 1035, 60);
  T('det = ad − bc', 320, 985, 46); T('A ∈ ℝ^{2×2}', 320, 1055, 44, GRN);
  T('∇×F, ∮ F·ds, A ∩ B, A ∪ B, ∃!', 50, 1140, 38, BLU);
  // quadratic formula
  T('x =', 780, 1075, 54); frac('−b ± √(b² − 4ac)', '2a', 1140, 1060, 50); T('ax² + bx + c = 0', 800, 1155, 40, BLU);

  // the √2 proof, the epsilon line, the number sets
  T('Beweis:  √2 ∉ ℚ', 650, 215, 52, GRN); T('√2 = p/q ⇒ p² = 2q²', 650, 280, 46); T('⇒ 2 | p ⇒ 4 | p² ⇒ 2 | q', 650, 345, 46);
  T('Widerspruch!   Q.E.D. ∎', 650, 415, 52, GRN);
  T('∀ε>0 ∃N: n≥N ⇒ |aₙ − a| < ε', 650, 480, 44, PNK);
  T('ℕ ⊂ ℤ ⊂ ℚ ⊂ ℝ ⊂ ℂ', 650, 545, 46, WHITE);
  // sine curve with axes
  const SX = 730, SY = 675, SW = 540, SA = 60;
  arrow(SX - 20, SY, SX + SW + 30, SY, YEL); arrow(SX, SY + 70, SX, SY - 85, YEL);
  const sp = []; for (let i = 0; i <= 120; i++) { const t = i / 120; sp.push([SX + t * SW, SY - SA * Math.sin(t * 4 * Math.PI)]); }
  stroke(sp, YEL, 6);
  T('sin x', SX + 15, SY - 90, 40, YEL); T('π', SX + SW / 4 - 10, SY + 46, 38, YEL); T('2π', SX + SW / 2 - 20, SY + 46, 38, YEL); T('4π', SX + SW - 30, SY + 46, 38, YEL);
  for (const t of [0.25, 0.5, 0.75, 1]) line(SX + t * SW, SY - 8, SX + t * SW, SY + 8, YEL, 3);
  // triangle with angles
  const A = [860, 935], B = [1160, 935], C = [1050, 795];
  line(...A, ...B, BLU, 6); line(...B, ...C, BLU, 6); line(...C, ...A, BLU, 6);
  arc(A[0], A[1], 55, -0.5, 0, BLU, 4); arc(B[0], B[1], 55, Math.PI, Math.PI + 0.9, BLU, 4); arc(C[0], C[1], 45, 1.0, 2.3, BLU, 4);
  T('α', A[0] + 70, A[1] - 12, 44, BLU); T('β', B[0] - 100, B[1] - 12, 44, BLU); T('γ', C[0] - 12, C[1] + 85, 44, BLU);
  T('α + β + γ = 180°', 1170, 835, 34, BLU);

  // right-angled triangle, Pythagoras
  const R0 = [1560, 380], R1 = [1860, 380], R2 = [1560, 200];
  line(...R0, ...R1, WHITE, 5); line(...R1, ...R2, WHITE, 5); line(...R2, ...R0, WHITE, 5);
  line(1560, 355, 1585, 355, WHITE, 3); line(1585, 355, 1585, 380, WHITE, 3);
  T('a', 1520, 295, 44); T('b', 1700, 425, 44); T('c', 1745, 270, 44);
  T('a² + b² = c²', 1560, 485, 50, WHITE);
  // circle with radius and angle
  const O = [1630, 725], r = 150;
  arc(...O, r, 0, Math.PI * 2, WHITE, 5);
  arrow(O[0] - 40, O[1] + 4, O[0] + 150, O[1] + 4, WHITE); arrow(O[0] + 2, O[1] + 190, O[0] + 2, O[1] - 180, WHITE);
  const P = [O[0] + r * Math.cos(-0.9), O[1] + r * Math.sin(-0.9)];
  line(...O, ...P, YEL, 5); arc(...O, 50, -0.9, 0, YEL, 4); T('θ', O[0] + 55, O[1] - 18, 40, YEL); T('r', O[0] + 50, O[1] - 90, 44, YEL);
  line(P[0], P[1], P[0], O[1], PNK, 3);
  T('x', O[0] + 160, O[1] + 40, 38); T('y', O[0] + 14, O[1] - 190, 38);
  T('x² + y² = r²', 1480, 975, 52); T('A = π r²', 1480, 1040, 50, PNK); T('U = 2π r', 1480, 1105, 50, PNK);
  T('∞', 1790, 1130, 100, PNK); T('Δ', 1860, 620, 60, YEL); T('λ', 1860, 700, 60, YEL);

  // chalk texture: knock speckles out of the chalk layer, then lay it on the slate
  const id = g.getImageData(0, 0, W, H), d = id.data;
  for (let i = 3; i < d.length; i += 4) if (d[i] > 0) { const n = rnd(); if (n < 0.28) d[i] *= n * 2.5 / 0.7; }
  g.putImageData(id, 0, 0);
  ctx.save(); ctx.shadowColor = 'rgba(255,255,255,0.25)'; ctx.shadowBlur = 3; ctx.drawImage(chalk, 0, 0); ctx.restore();
  ctx.drawImage(chalk, 0, 0);
  // wiped smudge over part of the chalk
  for (let i = 0; i < 18; i++) {
    ctx.save(); ctx.globalAlpha = 0.03 + rnd() * 0.03;     ctx.strokeStyle = '#e6e6de'; ctx.lineWidth = 60 + rnd() * 50; ctx.lineCap = 'round';
    const x = ox + (1750 + jit(150)) * s, y = (1000 + jit(150)) * s; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 100 + rnd() * 150, y - 40 + rnd() * 30); ctx.stroke(); ctx.restore();
  }
  return cv.toDataURL('image/png');
};

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H } });
await page.setContent(page_html);
const url = await page.evaluate(draw, [W, H]);
fs.mkdirSync('/Users/tgartner/git/frechen_blender/tmp', { recursive: true });
fs.writeFileSync('/Users/tgartner/git/frechen_blender/tmp/tafel.png', Buffer.from(url.split(',')[1], 'base64'));
await browser.close();
