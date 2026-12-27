// Chromium flags for the real GPU in headless runs (playwright.config.js, shot.js, film.mjs):
// ANGLE on Metal on the Mac, on Vulkan elsewhere (Linux: the user must be in the group `render`,
// else Vulkan falls back to the CPU at about 1 frame per second).
export const gpuArgs = (platform = process.platform) => (platform === 'darwin'
  ? ['--use-angle=metal', '--enable-gpu']
  : ['--use-angle=vulkan', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-features=Vulkan']);
