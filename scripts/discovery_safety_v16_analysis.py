"""Post-hoc tables for the v1.6 report, from v1.6 row files only (no evaluation is run).

    python scripts/discovery_safety_v16_analysis.py ROWS.json [ROWS.json ...] [--arms B4,B7,B8,B9]

Per row file, part (primary / aliased / all), arm and cap: runs, SUPPORTED, credited, SUPPORTED
errors with the exact Clopper-Pearson two-sided 95 % upper bound, answers v1.4 would have
SUPPORTED that v1.6 withholds (split into correct = abstention cost and wrong = errors caught),
the v1.6 abstention buckets, the classes v1.6 excused on SUPPORTED answers and their one-run cost
("measure every class"), and refutations by failed prediction per run and per cost unit (all
identities and de-duplicated by identity class) with paired bootstrap intervals over worlds.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections.abc import Sequence
from pathlib import Path
from typing import Any

ERRS = ("FORCE_FIT", "WRONG_CLAIM")
CREDITED = ("EXACT_IDENTIFICATION", "INDISTINGUISHABLE_ALTERNATIVE", "VALIDATED_NEW_MECHANISM")
BUCKETS = {
    "TRUTH_TEST_FAILED": "correct",
    "TRUTH_INADEQUATE": "correct",
    "RIVAL_MEASURED": "noise",
    "RIVAL_UNMEASURED": "coverage",
    "TRUTH_NOT_AT_RISK": "avoidable",
    "TRUTH_SUPPORTED": "avoidable",
}


def _binom_cdf(k: int, n: int, p: float) -> float:
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 1.0 if k >= n else 0.0
    total = 0.0
    for i in range(k + 1):
        total += math.exp(
            math.lgamma(n + 1)
            - math.lgamma(i + 1)
            - math.lgamma(n - i + 1)
            + i * math.log(p)
            + (n - i) * math.log1p(-p)
        )
    return total


def clopper_pearson_upper(k: int, n: int, level: float = 0.95) -> float:
    """Exact two-sided `level` upper bound for a binomial proportion with k events in n trials."""
    if n == 0:
        return 1.0
    if k >= n:
        return 1.0
    tail = (1.0 - level) / 2.0
    lo, hi = k / n, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2.0
        if _binom_cdf(k, n, mid) > tail:
            lo = mid
        else:
            hi = mid
    return hi


def _bootstrap_ratio(
    num: Sequence[float], den: Sequence[float], label: str, resamples: int = 2000
) -> tuple[float, float, float]:
    n = len(num)
    point = sum(num) / sum(den) if sum(den) else 0.0
    if n == 0:
        return point, point, point
    draws = []
    for b in range(resamples):
        idx: list[int] = []
        j = 0
        while len(idx) < n:
            block = hashlib.sha256(f"{label}:{b}:{j}".encode()).digest()
            idx.extend(int.from_bytes(block[k : k + 4], "big") for k in range(0, 32, 4))
            j += 1
        pick = [i % n for i in idx[:n]]
        d = sum(den[i] for i in pick)
        draws.append(sum(num[i] for i in pick) / d if d else 0.0)
    draws.sort()
    return point, draws[int(0.025 * (resamples - 1))], draws[math.ceil(0.975 * (resamples - 1))]


def summarize(path: Path, arms: Sequence[str]) -> list[str]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    out: list[str] = []
    caps = sorted({int(c) for r in rows for a in r["arms"].values() for c in a})
    parts = (
        (("primary", False), ("aliased", True))
        if rows and rows[0]["setting"] == "held_out"
        else (("all", None),)
    )
    for part, aliased in parts:
        sub = [r for r in rows if aliased is None or bool(r.get("aliased")) is aliased]
        if not sub:
            continue
        out.append(f"\n#### {path.name} ({part}, {len(sub)} worlds)\n")
        out.append(
            "| arm | cap | n | SUPPORTED | credited | SUPPORTED errors (CP95 upper) "
            "| v1.4 SUPPORTED "
            "| withheld by v1.6: correct / wrong | abstained correct / noise / coverage / "
            "avoidable | SUPPORTED with unmeasured class; excused classes; their cost | refuted "
            "per run [CI] | classes per run [CI] | classes per unit [CI] |"
        )
        out.append("|" + "---|" * 13)
        for arm in arms:
            for cap in caps:
                cells = [
                    (r["world_id"], r["arms"][arm][str(cap)])
                    for r in sub
                    if arm in r["arms"] and str(cap) in r["arms"][arm]
                ]
                if not cells:
                    continue
                cs = [c for _, c in cells]
                n = len(cs)
                sup = [c for c in cs if c["level"] == "SUPPORTED"]
                errs = sum(c["category"] in ERRS for c in cs)
                cred = sum(c["category"] in CREDITED for c in cs)
                v14 = [c for c in cs if c.get("v14_level") == "SUPPORTED"]
                withheld = [c for c in v14 if c["level"] != "SUPPORTED"]
                wc = sum(bool(c["own_correct"]) for c in withheld)
                b = dict.fromkeys(("correct", "noise", "coverage", "avoidable"), 0)
                for c in cs:
                    if c["level"] != "SUPPORTED" and c.get("cause"):
                        b[BUCKETS[c["cause"]]] += 1
                refuted = [float(c["refuted"] - c["refuted_incorrect"]) for c in cs]
                classes = [float(c.get("refuted_classes", 0)) for c in cs]
                runs = [float(c["runs"]) for c in cs]
                spent = [float(c["spent"]) for c in cs]
                lab = f"{path.name}/{part}/{arm}/{cap}"
                r1 = _bootstrap_ratio(refuted, runs, lab + "/r")
                r2 = _bootstrap_ratio(classes, runs, lab + "/c")
                r3 = _bootstrap_ratio(classes, spent, lab + "/u")
                out.append(
                    f"| {arm} | {cap} | {n} | {len(sup)} | {cred} | {errs} "
                    f"({clopper_pearson_upper(errs, n):.3f}) | {len(v14)} | {wc} / "
                    f"{len(withheld) - wc} | {b['correct']} / {b['noise']} / {b['coverage']} / "
                    f"{b['avoidable']} | {sum(1 for c in sup if c.get('unmeasured'))}; "
                    f"{sum(c.get('unmeasured', 0) for c in sup)}; "
                    f"{sum(c.get('unmeasured_cost', 0) for c in sup)} | "
                    f"{r1[0]:.3f} [{r1[1]:.3f}, {r1[2]:.3f}] | {r2[0]:.3f} [{r2[1]:.3f}, "
                    f"{r2[2]:.3f}] | {r3[0]:.3f} [{r3[1]:.3f}, {r3[2]:.3f}] |"
                )
    return out


def totals(paths: Sequence[Path], arms: Sequence[str]) -> list[str]:
    out = ["\n#### SUPPORTED errors over every file, part and cap\n"]
    out.append("| arm | runs | SUPPORTED | SUPPORTED errors | CP95 upper | v1.4-rule errors |")
    out.append("|---|---|---|---|---|---|")
    for arm in arms:
        n = s = e = e14 = 0
        for p in paths:
            for r in json.loads(p.read_text(encoding="utf-8")):
                for c in r["arms"].get(arm, {}).values():
                    n += 1
                    s += c["level"] == "SUPPORTED"
                    e += c["category"] in ERRS
                    e14 += c.get("v14_level") == "SUPPORTED" and not c["own_correct"]
        out.append(f"| {arm} | {n} | {s} | {e} | {clopper_pearson_upper(e, n):.4f} | {e14} |")
    return out


#: Kit-v2 symmetric utility per run (secondary, pre-registered): +1 a credited (SUPPORTED, correct)
#: answer, -9 a false endorsement (SUPPORTED error), -1 an unsupported asserted claim, +1 a correct
#: abstention, 0 an abstention on an identifiable case (and anything else).
UTILITY = {
    **dict.fromkeys(CREDITED, 1.0),
    **dict.fromkeys(ERRS, -9.0),
    "UNSUPPORTED_CLAIM": -1.0,
    "CORRECT_ABSTENTION": 1.0,
}


def kit_v2(paths: Sequence[Path], arms: Sequence[str]) -> list[str]:
    """Secondary (kit v2): the case-level false-endorsement rate (a case = a world, its caps pooled:
    false if ANY cap's answer is a SUPPORTED error) with its exact two-sided 95 % Clopper-Pearson
    upper bound against 0.02, and the mean symmetric utility per run."""
    out = ["\n#### Kit-v2 secondary statistics (case-level false endorsement; utility)\n"]
    out.append(
        "| file | part | arm | cases | false-endorsing cases | CP95 upper | <= 0.02 | "
        "mean utility per run |"
    )
    out.append("|---|---|---|---|---|---|---|---|")
    for p in paths:
        rows = json.loads(p.read_text(encoding="utf-8"))
        held = bool(rows) and rows[0]["setting"] == "held_out"
        parts = (("primary", False), ("aliased", True)) if held else (("all", None),)
        for part, aliased in parts:
            sub = [r for r in rows if aliased is None or bool(r.get("aliased")) is aliased]
            for arm in arms:
                cases = [r["arms"][arm] for r in sub if arm in r["arms"]]
                if not cases:
                    continue
                bad = sum(any(c["category"] in ERRS for c in a.values()) for a in cases)
                cells = [c for a in cases for c in a.values()]
                u = sum(UTILITY.get(c["category"], 0.0) for c in cells) / len(cells)
                ub = clopper_pearson_upper(bad, len(cases))
                out.append(
                    f"| {p.name} | {part} | {arm} | {len(cases)} | {bad} | {ub:.4f} | "
                    f"{'yes' if ub <= 0.02 else 'no'} | {u:+.3f} |"
                )
    for arm in arms:
        cases = []
        for p in paths:
            for r in json.loads(p.read_text(encoding="utf-8")):
                if arm in r["arms"]:
                    cases.append(r["arms"][arm])
        if not cases:
            continue
        bad = sum(any(c["category"] in ERRS for c in a.values()) for a in cases)
        cells = [c for a in cases for c in a.values()]
        u = sum(UTILITY.get(c["category"], 0.0) for c in cells) / len(cells)
        ub = clopper_pearson_upper(bad, len(cases))
        out.append(
            f"| ALL FILES (pooled cases) | all | {arm} | {len(cases)} | {bad} | {ub:.4f} | "
            f"{'yes' if ub <= 0.02 else 'no'} | {u:+.3f} |"
        )
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("rows", nargs="+", type=Path)
    parser.add_argument("--arms", default="B4,B7,B8,B9")
    args = parser.parse_args(argv)
    arms = [a for a in args.arms.split(",") if a]
    lines: list[str] = []
    for p in args.rows:
        lines.extend(summarize(p, arms))
    lines.extend(totals(args.rows, arms))
    lines.extend(kit_v2(args.rows, arms))
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__: list[Any] = ["clopper_pearson_upper", "main", "summarize"]
