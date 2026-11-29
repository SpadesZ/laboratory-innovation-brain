"""Refutation efficiency with 95 % intervals, from the held-out row files (post hoc, read only).

Per arm, setting and cap: rivals closed by a FAILED prediction (truth-matching refutations
excluded) per experiment run and per cost unit, as a ratio of sums over worlds, with a paired
bootstrap over worlds (2000 resamples, fixed seed); also catalog + "no effect" refutations only,
and the B8 - B7 difference of each ratio on the same resampled worlds.

    python docs/audit/discovery-safety-v1.5-2026-11-25/analysis/efficiency_ci.py EVIDENCE_DIR
"""

import json
import random
import sys
from pathlib import Path

ev = Path(sys.argv[1])
files = (
    ("held-out primary", "held_out_3034793000_rows.json", False),
    ("held-out aliased", "held_out_3034793000_rows.json", True),
    ("control", "control_3034793000_rows.json", None),
    ("benchmark", "benchmark_3140118000_rows.json", None),
)
CAPS = ("6", "8", "10", "12", "16", "24", "48")


def values(cell, kinds):
    k = cell.get("refuted_by_kind", {})
    ref = sum(k.get(x, 0) for x in kinds) if kinds else cell["refuted"] - cell["refuted_incorrect"]
    return ref, cell["runs"], cell["spent"]


def ratio(cells, idx, kinds, denom):
    num = sum(values(cells[i], kinds)[0] for i in idx)
    den = sum(values(cells[i], kinds)[denom] for i in idx)
    return num / den if den else 0.0


def ci(draws):
    d = sorted(draws)
    return d[int(0.025 * (len(d) - 1))], d[-(int(0.025 * (len(d) - 1))) - 1]


print("| setting | cap | measure | B7 | B8 | B8 - B7 |")
print("|---|---|---|---|---|---|")
for name, fname, aliased in files:
    rows = json.loads((ev / fname).read_text())
    if aliased is not None:
        rows = [r for r in rows if r["aliased"] is aliased]
    for cap in CAPS:
        b7 = [r["arms"]["B7"][cap] for r in rows]
        b8 = [r["arms"]["B8"][cap] for r in rows]
        n = len(rows)
        for label, kinds, denom in (
            ("all / run", (), 1),
            ("all / unit", (), 2),
            ("catalog+null / run", ("catalog", "null"), 1),
            ("catalog+null / unit", ("catalog", "null"), 2),
        ):
            rng = random.Random(f"lab-brain/v1.5/efficiency/{name}/{cap}/{label}")
            full = list(range(n))
            p7, p8 = ratio(b7, full, kinds, denom), ratio(b8, full, kinds, denom)
            d7, d8, dd = [], [], []
            for _ in range(2000):
                idx = [rng.randrange(n) for _ in range(n)]
                a, b = ratio(b7, idx, kinds, denom), ratio(b8, idx, kinds, denom)
                d7.append(a)
                d8.append(b)
                dd.append(b - a)
            c7, c8, cd = ci(d7), ci(d8), ci(dd)
            print(
                f"| {name} | {cap} | {label} | {p7:.3f} [{c7[0]:.3f}, {c7[1]:.3f}] | "
                f"{p8:.3f} [{c8[0]:.3f}, {c8[1]:.3f}] | {p8 - p7:+.3f} [{cd[0]:+.3f}, {cd[1]:+.3f}] |"
            )
