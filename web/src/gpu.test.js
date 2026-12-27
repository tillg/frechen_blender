import { expect, test } from 'vitest';
import { gpuArgs } from '../gpu.js';

test('headless Chromium gets the graphics backend of its platform', () => {
  expect(gpuArgs('darwin')).toEqual(['--use-angle=metal', '--enable-gpu']);
  const linux = gpuArgs('linux');
  expect(linux).toContain('--use-angle=vulkan');
  expect(linux).toContain('--enable-gpu');
  expect(linux).not.toContain('--use-angle=metal');       // no Metal on Linux: the page never draws
});
