// Swap groups (#131): objects whose node extras name a group (`swap`, code/house_core.py SWAP) show one side of it,
// the base objects (swap_alt false) or the alternative (swap_alt true); a click on a shown one swaps the whole group
// (the dining table: 2.00 across, 8 chairs <-> 3.00 north-south, 10 chairs).
export function swapGroups(objects) {
  const alt = {};                                                    // group -> showing the alternative?
  for (const o of objects) if (o.userData.swap) alt[o.userData.swap] = false;
  const groupOf = (obj) => {
    for (let p = obj; p; p = p.parent) if (p.userData?.swap) return p.userData.swap;
    return null;
  };
  return {
    alt,
    groupOf,
    shown: (o) => !o.userData.swap || !!o.userData.swap_alt === alt[o.userData.swap],
    swap(group) { alt[group] = !alt[group]; },
  };
}
