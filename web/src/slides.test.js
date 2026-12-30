import { describe, expect, it } from 'vitest';
import { Object3D, Vector3 } from 'three';
import { createSlides, DOOR_PERIOD, DOOR_SWING, BUERO_PERIOD, BUERO_SWING, GAESTEBAD_SWING, SLIDE_WAIT, LIFT_PERIOD, LIFT_ROLL, PERIOD, ROLL, liftingNodes, slidingNodes, swingingNodes } from './slides.js';

describe('createSlides (the Bad sub-model\'s sliding leaves)', () => {
  it('every 4 s one leaf, picked at random, rolls to its other end in 2 s, and back on its next turn', () => {
    expect([PERIOD, ROLL]).toEqual([4, 2]);
    const picks = [0.7, 0.2, 0.9];                       // leaf 1, leaf 0, leaf 1
    const tick = createSlides(2, () => picks.shift());
    for (const t of [0, 2, 3.99]) expect(tick(t)).toEqual([0, 0]);   // nothing before the first 4 s
    const early = tick(4.5)[1];
    expect(early).toBeGreaterThan(0);
    expect(early).toBeLessThan(0.25);                    // eased in: slower than linear at the start
    expect(tick(5)).toEqual([0, 0.5]);
    expect(tick(6)).toEqual([0, 1]);                      // 2 s: at the other end
    expect(tick(7.9)).toEqual([0, 1]);                    // and stays there
    expect(tick(9)).toEqual([0.5, 1]);                    // 8 s: the next pick
    expect(tick(10)).toEqual([1, 1]);
    expect(tick(13)).toEqual([1, 0.5]);                   // 12 s: leaf 1 rolls back
    expect(tick(14)).toEqual([1, 0]);
  });

  it('slidingNodes moves the nodes with extras.slide by their travel, back to as built when off', () => {
    const a = new Object3D(), b = new Object3D();
    a.name = 'a'; a.userData.slide = [-1, 0, 0]; a.position.set(2, 0, 0);
    const s = slidingNodes([a, b], () => 0);      // wait 4 s (#186, #188)
    expect(s.nodes.map((n) => n.obj.name)).toEqual(['a']);
    expect(s.update(0)).toBe(false);                      // nothing moved
    expect(s.update(5)).toBe(true);
    expect(a.position.x).toBeCloseTo(1.5);
    expect(s.state()).toEqual({ a: { pos: 0.5, dx: -0.5 } });
    expect(s.update(5, false)).toBe(true);                // off (house: not Eingerichtet, Rundgang)
    expect(a.position.x).toBe(2);
    expect(s.update(5.5, false)).toBe(false);
    expect(s.update(6)).toBe(true);                       // the clock ran on
    expect(a.position.x).toBe(1);
  });

  it('after a long pause (hidden tab) the next roll starts on the 4 s grid, not in a burst', () => {
    const tick = createSlides(2, () => 0);
    expect(tick(0)).toEqual([0, 0]);
    expect(tick(41)).toEqual([0.5, 0]);                   // the roll of the 40 s slot, half way
    expect(tick(42)).toEqual([1, 0]);
    expect(tick(43)).toEqual([1, 0]);
  });
});

describe('swingingNodes (the doors by the back hall, code/gaeste_wc.py)', () => {
  it('every 3 s one door, picked at random, swings to its other state in 3 s', () => {
    expect([DOOR_PERIOD, DOOR_SWING]).toEqual([3, 3]);
    const tick = createSlides(3, () => 0.5, DOOR_PERIOD, DOOR_SWING);   // always door 1
    expect(tick(2.9)).toEqual([0, 0, 0]);
    expect(tick(4.5)).toEqual([0, 0.5, 0]);
    expect(tick(6)).toEqual([0, 1, 0]);                                 // 3 s: at its other state
    expect(tick(7.5)).toEqual([0, 0.5, 0]);                             // 6 s: the next pick swings it back
    expect(tick(9)).toEqual([0, 0, 0]);
  });

  it('turns the nodes with extras.swing about their origin (the hinge), back to as built when off', () => {
    const a = new Object3D(), b = new Object3D();
    a.name = 'a'; a.userData.swing = Math.PI / 2; a.position.set(1, 0, 2);
    const s = swingingNodes([a, b], () => 0);
    expect(s.nodes.map((n) => n.obj.name)).toEqual(['a']);
    expect(s.update(0)).toBe(false);
    expect(s.update(4.5)).toBe(true);
    expect(a.rotation.y).toBeCloseTo(Math.PI / 4);
    expect(a.position.toArray()).toEqual([1, 0, 2]);                    // turns about its origin
    expect(s.state()).toEqual({ a: { pos: 0.5, yaw: Math.PI / 4 } });
    expect(s.update(4.6, false)).toBe(true);                            // off (film / Rundgang)
    expect(a.rotation.y).toBe(0);
    expect(s.update(6)).toBe(true);
    expect(a.rotation.y).toBeCloseTo(Math.PI / 2);
  });
});

describe('the Büro door (code/regal.py) on its own clock', () => {
  it('it swings in 2 s, rests 4 s open, swings shut in 2 s, rests 4 s, apart from the back hall doors', () => {
    expect([BUERO_PERIOD, BUERO_SWING]).toEqual([6, 2]);
    const a = new Object3D(), b = new Object3D();
    a.name = 'EG_WC_Tuer'; a.userData.swing = Math.PI / 2;
    b.name = 'EG_Buerotuer'; b.userData.swing = Math.PI / 2;
    const s = swingingNodes([a, b], () => 0);
    const at = (t) => { s.update(t); return s.state().EG_Buerotuer.pos; };
    expect(at(0)).toBe(0);
    s.update(4.5);
    expect(s.state().EG_WC_Tuer.pos).toBe(0.5);                         // the back hall's clock: 3 s slot, 3 s swing
    expect(at(5.9)).toBe(0);                                            // at rest the first 6 s
    expect(at(7)).toBe(0.5);                                            // swinging, half way after 1 s
    expect(at(8)).toBe(1);                                              // there after 2 s
    expect(at(11.9)).toBe(1);                                           // rests 4 s
    expect(at(13)).toBe(0.5);                                           // and swings back
    expect(at(14)).toBe(0);
    expect(at(17.9)).toBe(0);                                           // rests 4 s again
  });
});

describe('the Gästebad door (code/gaestebad.py, #190) on a random clock of its own', () => {
  it('it waits 4..6 s like the sliding doors, swings its half turn in 3 s, waits again, swings back; apart from the others', () => {
    expect([SLIDE_WAIT, GAESTEBAD_SWING]).toEqual([[4, 6], 3]);
    const a = new Object3D(), b = new Object3D();
    a.name = 'OG_Gaestebadtuer'; a.userData.swing = Math.PI;
    b.name = 'EG_WC_Tuer'; b.userData.swing = Math.PI / 2;
    const s = swingingNodes([a, b], () => 0.5);          // waits 5 s
    const at = (t) => { s.update(t); return s.state().OG_Gaestebadtuer; };
    expect(at(0).pos).toBe(0);
    expect(at(4.9).pos).toBe(0);                          // still waiting
    expect(at(6.5).pos).toBe(0.5);                        // half way after 1.5 s
    expect(at(8).pos).toBe(1);
    expect(at(8).yaw).toBeCloseTo(Math.PI);
    expect(at(12.9).pos).toBe(1);                         // waits 5 s
    expect(at(14.5).pos).toBe(0.5);                       // and swings back
    expect(at(16).pos).toBe(0);
    const hall = swingingNodes([a, b], () => 0.5);
    hall.update(4.5);
    expect(hall.state().EG_WC_Tuer.pos).toBe(0.5);        // the back hall keeps its 3 s slot (the door waits 5 s)
    expect(hall.state().OG_Gaestebadtuer.pos).toBe(0);
  });
  it('with the layer off it stays as built', () => {
    const a = new Object3D();
    a.name = 'Gaestebad_Gaestebadtuer'; a.userData.swing = -Math.PI;
    const s = swingingNodes([a], () => 0);
    s.update(5.5, false);
    expect(s.state().Gaestebad_Gaestebadtuer.pos).toBe(0);
  });
});

describe('the saloon leaves (#5, #34: EG_Pendeltuer_*) on a clock of their own', () => {
  it('the back hall keeps its rotation; the saloon leaves take no slot of it', () => {
    const mk = (name) => { const o = new Object3D(); o.name = name; o.userData.swing = Math.PI / 2; return o; };
    const hall = [mk('EG_Hintertuer'), mk('EG_WC_Tuer')], saloon = [mk('EG_Pendeltuer_S'), mk('EG_Pendeltuer_N')];
    const picks = () => 0.99;                                           // always the last node of a clock
    const s = swingingNodes([...hall, ...saloon], picks);
    s.update(4.5);
    const st = s.state();
    expect([st.EG_Hintertuer.pos, st.EG_WC_Tuer.pos]).toEqual([0, 0.5]);   // as with the hall alone
    expect([st.EG_Pendeltuer_S.pos, st.EG_Pendeltuer_N.pos]).toEqual([0, 0.5]);           // their own clock
  });
});

describe('liftingNodes (the Büro desk, code/desk.py: #10)', () => {
  it('lifts every extras.lift node together: 3 s up, 4 s rest, 3 s down; the crank turns with it', () => {
    expect([LIFT_PERIOD, LIFT_ROLL]).toEqual([7, 3]);
    const top = new Object3D(), pane = new Object3D(), wheel = new Object3D(), other = new Object3D();
    top.name = 'top'; top.userData.lift = 0.3; top.position.set(1, 0.75, -2);
    pane.name = 'pane'; pane.userData.lift = 0.3; pane.position.set(0, 1, 0);
    wheel.name = 'wheel'; wheel.userData.crank = [1, 0, 0, 16 * Math.PI]; wheel.position.set(2, 0.5, 0);
    const s = liftingNodes([top, other, pane, wheel]);
    expect(s.nodes.map((n) => n.obj.name)).toEqual(['top', 'pane', 'wheel']);
    expect(s.update(0)).toBe(false);
    expect(s.update(6.9)).toBe(false);                    // rests low for the first 7 s
    s.update(8.5);                                        // half way up, all at the same fraction
    expect(top.position.y).toBeCloseTo(0.9);
    expect(pane.position.y).toBeCloseTo(1.15);
    expect(top.position.x).toBe(1);
    expect(s.state().wheel.angle).toBeCloseTo(8 * Math.PI);
    s.update(7.75);                                       // eased: 0.15625 of the stroke = 2.5π, 1.25 turns
    const up = new Vector3(0, 1, 0).applyQuaternion(wheel.quaternion);
    expect(up.x).toBeCloseTo(0); expect(up.y).toBeCloseTo(0); expect(up.z).toBeCloseTo(1);   // a quarter turn about x
    expect(wheel.position.x).toBe(2);                     // turns in place
    s.update(10);
    expect(top.position.y).toBeCloseTo(1.05);             // 30 cm up
    expect(s.state().wheel.angle).toBeCloseTo(16 * Math.PI);   // the crank's full angle
    s.update(13.9);
    expect(top.position.y).toBeCloseTo(1.05);             // rests 4 s
    s.update(15.5);
    expect(top.position.y).toBeCloseTo(0.9);
    s.update(17);
    expect(top.position.y).toBeCloseTo(0.75);             // down again
    expect(s.state()).toEqual({ top: { pos: 0, dy: 0 }, pane: { pos: 0, dy: 0 }, wheel: { pos: 0, angle: 0 } });
    s.update(22.5);                                       // up again ...
    expect(s.update(22.6, false)).toBe(true);             // ... off: back to as built
    expect(top.position.y).toBeCloseTo(0.75);
    expect(wheel.quaternion.w).toBeCloseTo(1);
  });

  it('a node with extras.fold also folds about its own hinge while it cranks: the Schrankbett\'s feet (#7)', () => {
    // the feet turn with the bed about its axis (origin, x) and fold back about their hinge (glTF h, x):
    // folded up, the leg lies flat against the underside instead of standing out
    const feet = new Object3D(), h = [0, -0.08, -1.78];               // hinge: 1.78 towards the foot, 8 cm under the axis
    feet.name = 'feet'; feet.position.set(1, 0.24, -0.37);
    feet.userData.crank = [1, 0, 0, Math.PI / 2];
    feet.userData.fold = [...h, 1, 0, 0, -Math.PI / 2];
    const s = liftingNodes([feet]);
    const world = (p) => new Vector3(...p).applyQuaternion(feet.quaternion).add(feet.position);
    const leg = [0, -0.228, -1.78];                                    // the leg's foot, on the floor, down
    s.update(10);                                                      // folded up
    const hinge = world(h), foot = world(leg);
    expect(hinge.x).toBeCloseTo(1); expect(hinge.y).toBeCloseTo(0.24 + 1.78); expect(hinge.z).toBeCloseTo(-0.37 - 0.08);
    expect(foot.y).toBeCloseTo(hinge.y - 0.148);                      // hangs flat along the upright underside
    expect(foot.z).toBeCloseTo(hinge.z);                              // not standing out into the room
    expect(feet.quaternion.w).toBeCloseTo(1);                          // net: no turn (bed +90, leg -90)
    expect(s.state().feet).toEqual({ pos: 1, angle: Math.PI / 2 });
    s.update(10, false);
    expect(feet.position.toArray()).toEqual([1, 0.24, -0.37]);         // off: as built
  });
});

describe('the Rundgang (and so the film) sees the Schrankbett folded up, the desk as built (2026-12-30)', () => {
  it('update(t, false, true): bed and feet at 1, the lift and the wheel at 0; after it as built again', () => {
    const mk = (name, data) => { const o = new Object3D(); o.name = name; Object.assign(o.userData, data); return o; };
    const bed = mk('OG_Klappbett', { crank: [1, 0, 0, -Math.PI / 2] });
    const feet = mk('OG_Klappfuesse', { crank: [1, 0, 0, -Math.PI / 2], fold: [0, -0.08, 1.78, 1, 0, 0, Math.PI / 2] });
    const s = liftingNodes([mk('EG_Schreibtisch', { lift: 0.3 }), mk('EG_Handrad', { crank: [1, 0, 0, 8 * Math.PI] }), bed, feet]);
    const pos = () => Object.values(s.state()).map((n) => n.pos);
    expect(s.update(1, false, true)).toBe(true);
    expect(pos()).toEqual([0, 0, 1, 1]);
    expect(s.state().OG_Klappbett.angle).toBeCloseTo(-Math.PI / 2);
    expect(s.update(9, false, true)).toBe(false);                      // still: not on the clock
    expect(s.update(9.1, false)).toBe(true);
    expect(pos()).toEqual([0, 0, 0, 0]);
  });
});

describe('slidingNodes: each sliding door on its own clock with a random wait (#186)', () => {
  const mk = (names) => names.map((name, i) => { const o = new Object3D(); o.name = name; o.userData.slide = [-1, 0, 0];
    o.position.set(i, 0, 0); return o; });
  const house = () => mk(['EG_Schiebetuer_1', 'EG_Schiebetuer_2', 'OG_Schiebetuer']);
  // first t >= from where `name` has moved, sampling every 0.05 s
  const sample = (rand, until) => {
    const s = slidingNodes(house(), rand), rows = [];
    for (let t = 0; t <= until + 1e-9; t += 0.05) { s.update(t); rows.push({ t, ...Object.fromEntries(Object.entries(s.state()).map(([k, v]) => [k, v.pos])) }); }
    return rows;
  };
  const starts = (rows, name) => rows.filter((r, i) => i && r[name] !== rows[i - 1][name] && rows[i - 1][name] % 1 === 0).map((r) => r.t);

  it('the two Bad leaves move together at every t, within the first 6 s and in every 8 s window after', () => {
    let seed = 7; const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const rows = sample(rand, 120);
    for (const r of rows) expect(r.EG_Schiebetuer_1).toBe(r.EG_Schiebetuer_2);
    const st = starts(rows, 'EG_Schiebetuer_1');
    expect(st.length).toBeGreaterThan(10);
    expect(st[0]).toBeLessThanOrEqual(6.05);
    st.forEach((t, i) => i && expect(t - st[i - 1]).toBeLessThanOrEqual(8.1));
    expect(rows.some((r) => r.EG_Schiebetuer_1 > 0 && r.EG_Schiebetuer_1 < 1)).toBe(true);
  });

  it('every sliding door waits 4..6 s between moves (roll 2 s)', () => {
    const lo = starts(sample(() => 0, 30), 'EG_Schiebetuer_1'), hi = starts(sample(() => 0.9999, 40), 'EG_Schiebetuer_1');
    expect(lo.map((t) => Math.round(t))).toEqual([4, 10, 16, 22, 28]);        // 4 s waits + 2 s rolls
    expect(hi.map((t) => Math.round(t))).toEqual([6, 14, 22, 30, 38]);        // 6 s waits
    const olo = starts(sample(() => 0, 30), 'OG_Schiebetuer'), ohi = starts(sample(() => 0.9999, 40), 'OG_Schiebetuer');
    expect(olo.map((t) => Math.round(t))).toEqual([4, 10, 16, 22, 28]);      // 4 s waits
    expect(ohi.map((t) => Math.round(t))).toEqual([6, 14, 22, 30, 38]);      // 6 s waits
  });

  it('OG_Schiebetuer has a clock of its own, apart from the Bad door', () => {
    const draws = [0, 0.9999]; let k = 0;                                      // Bad door waits 4 s, OG door 6 s
    const rows = sample(() => draws[k++] ?? 0, 12);
    const at = (t) => rows.find((r) => Math.abs(r.t - t) < 1e-6);
    expect(at(4.5).EG_Schiebetuer_1).toBeGreaterThan(0);
    expect(at(4.5).OG_Schiebetuer).toBe(0);                                    // moves while the Bad door rests
    expect(at(7).OG_Schiebetuer).toBeGreaterThan(0);
  });

  it('the telescopic leaves keep their own travel while moving together', () => {
    const [a, b] = mk(['Bad_Schiebetuer_1', 'Bad_Schiebetuer_2']);
    a.userData.slide = [-1, 0, 0]; b.userData.slide = [-0.5, 0, 0];
    const s = slidingNodes([a, b], () => 0);
    s.update(5);                                                               // 1 s into the roll: half way
    expect(s.state()).toEqual({ Bad_Schiebetuer_1: { pos: 0.5, dx: -0.5 }, Bad_Schiebetuer_2: { pos: 0.5, dx: -0.25 } });
  });
});
