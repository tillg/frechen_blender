import { describe, expect, it } from 'vitest';
import { backdropLook, beyondRoom, defaultLooks, objectDraw, pageDraw } from './submodel-looks.js';

const FULL = ['skizze', 'massen', 'detail'];
const HAUS = { key: 'haus', title: 'Haus', default: 'skizze', looks: FULL };
const EIN = { key: 'einbauten', title: 'Einbauten', default: 'skizze', looks: FULL };
const MOEBEL = { key: 'moebel', title: 'Möbel', default: 'skizze', looks: FULL };
const WASSER = { key: 'wasser', title: 'Wasser', default: 'aus', looks: ['ein'] };
const ALL = [HAUS, EIN, MOEBEL, WASSER];

describe('sub-model looks per layer (#148)', () => {
  it('defaults come from extras.layers: the list carries them', () => {
    expect(defaultLooks(ALL)).toEqual({ haus: 'skizze', einbauten: 'skizze', moebel: 'skizze', wasser: 'aus' });
  });

  it('an object draws by its layer look: Skizze = see-through surface + lines, Massenmodell = clay, Detail = real, Aus = nothing', () => {
    expect(objectDraw('skizze')).toEqual({ visible: true, set: 'surface', lines: true, solid: false });
    expect(objectDraw('massen')).toEqual({ visible: true, set: 'massen', lines: false, solid: true });   // no ink: today's Masse had none
    expect(objectDraw('detail')).toEqual({ visible: true, set: 'detail', lines: false, solid: true });
    expect(objectDraw('aus')).toEqual({ visible: false, set: null, lines: false, solid: false });
  });

  it('grid, floor and plane walls follow the Haus look; Aus hides all three', () => {
    const draw = (haus) => pageDraw({ ...defaultLooks(ALL), haus });
    expect(draw('skizze')).toMatchObject({ grid: true, floor: false, planes: 'line' });
    expect(draw('massen')).toMatchObject({ grid: false, floor: true, planes: 'solid' });
    expect(draw('detail')).toMatchObject({ grid: false, floor: true, planes: 'solid' });
    expect(draw('aus')).toMatchObject({ grid: false, floor: false, planes: null });
  });

  it('the fire shows iff Einbauten is Detail', () => {
    expect(pageDraw({ ...defaultLooks(ALL), einbauten: 'detail' }).fire).toBe(true);
    for (const look of ['aus', 'skizze', 'massen']) expect(pageDraw({ ...defaultLooks(ALL), einbauten: look }).fire).toBe(false);
    expect(pageDraw({ ...defaultLooks(ALL), haus: 'detail' }).fire).toBe(false);
  });

  it('the backdrop is the Haus look', () => {
    expect(backdropLook({ haus: 'massen', einbauten: 'detail' })).toBe('massen');
  });
});

describe('beyondRoom (#182)', () => {
  const room = [[0, 3], [0, 4]];
  it('culls a wall-hung frame 2.5 cm deep with the camera west, keeps a room-side triangle', () => {
    expect(beyondRoom([-1, 0], room, [0, 0], [0.025, 1])).toBe(true);
    expect(beyondRoom([-1, 0], room, [0.1, 0], [0.1, 1])).toBe(false);
  });
  it('culls on the east and north sides likewise, nothing when the camera is within', () => {
    expect(beyondRoom([1, 0], room, [2.975, 0], [3, 1])).toBe(true);
    expect(beyondRoom([0, 1], room, [0, 3.975], [1, 4])).toBe(true);
    expect(beyondRoom([0, 0], room, [0, 0], [0.025, 1])).toBe(false);
  });
});
