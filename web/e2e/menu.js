// The toolbar's drop-downs (toolbar.js): open one by its caption, pick an entry by its label.
export async function choose(page, menu, option) {
  await page.getByRole('button', { name: menu, exact: true }).click();
  await page.getByRole('option', { name: option, exact: true }).click();
}

// the entries of an open drop-down list, separators as '—'
export const entries = (page) => page.evaluate(() => [...document.querySelectorAll('.fl-list:not([hidden]) li')]
  .filter((li) => !li.classList.contains('fl-group'))
  .map((li) => (li.classList.contains('fl-rule') ? '—' : li.textContent)));

// the Ebenen menu (toolbar.js): open it if closed, open the layer's row (if closed), pick a look by its label
export async function chooseLook(page, layer, look) {
  const btn = page.getByRole('button', { name: 'Ebenen', exact: true });
  if ((await btn.getAttribute('aria-expanded')) !== 'true') await btn.click();
  const row = page.locator(`.fl-tools [role="menuitem"][data-layer="${layer}"]`);
  if ((await row.getAttribute('aria-expanded')) !== 'true') await row.click();
  await page.getByRole('menuitemradio', { name: look, exact: true }).click();
}

// every layer of a sub-model page but Wasser to one look (the old Darstellung: Drahtmodell = Skizze, Masse = Massenmodell, Gerendert = Detail);
// the rows exist only while the menu is open
export async function chooseAllLooks(page, look) {
  const btn = page.getByRole('button', { name: 'Ebenen', exact: true });
  if ((await btn.getAttribute('aria-expanded')) !== 'true') await btn.click();
  const layers = await page.locator('.fl-tools [role="menuitem"][data-layer]')
    .evaluateAll((els) => els.map((e) => e.dataset.layer).filter((k) => k !== 'wasser'));
  if (!layers.length) throw new Error('the Ebenen menu lists no layer');
  for (const layer of layers) await chooseLook(page, layer, look);
}
