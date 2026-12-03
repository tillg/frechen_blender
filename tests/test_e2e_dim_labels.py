"""The dimension labels the Playwright tests expect on the sub-model pages exist in the core (retro of the /work run
2026-12-03: twice a change renamed a sub-model's dimensions, the e2e specs kept the old labels, and only the full check
caught it, after 12 minutes). Pure Python: every `.dim` label a spec expects to see (`hasText: '…'` with
toBeVisible, and the `for (const t of [...])` lists) must be part of one of the sub-models' dimension texts."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
import house_core  # noqa: E402

PAGES = ("ofen", "desk", "bad", "kueche", "gaeste_wc", "regal", "gaestebad", "elternbad", "schrankbett")
SPECS = sorted((ROOT / "web" / "e2e").glob("*.spec.js")) + sorted((ROOT / "web" / "e2e-preview").glob("*.spec.js"))


def expected_labels(text):
    """The labels a spec expects visible: `.dim` locators with hasText and toBeVisible, and the string lists iterated
    for `.dim` locators."""
    out = set(re.findall(r"'\.dim', \{ hasText: '([^']+)' \}\)\)\.toBeVisible", text))
    for lst, body in re.findall(r"for \(const t of \[([^\]]*)\]\) \{(.{0,200})", text, re.S):
        if ".dim" in body:
            out |= set(re.findall(r"'([^']+)'", lst))
    return out


def test_e2e_dim_labels_exist_in_the_core():
    labels = []
    for p in PAGES:
        labels += [d[-1] for d in getattr(house_core, f"build_{p}")().dims]
    house_core.build()                                                     # restore the registries
    missing = {}
    for spec in SPECS:
        for t in expected_labels(spec.read_text(encoding="utf-8")):
            if not any(t in s for s in labels):
                missing.setdefault(spec.name, []).append(t)
    assert expected_labels("for (const t of ['A 1', 'B 2']) {\n await expect(page.locator('.dim', { hasText: t }))") \
        == {"A 1", "B 2"}                                                   # the parser finds the lists
    assert not missing, f"labels expected by e2e specs but not in any sub-model's dims: {missing}"
