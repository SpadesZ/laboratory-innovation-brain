"""Calibration of plan v2's statistics: known-answer coverage, exactly where it can be computed, and
by deterministic simulation where it cannot (`random.Random(seed).random()`, whose sequence Python
guarantees across versions for a given seed).

    exact_coverage_table   one-sided 95 % upper bounds for a rate: Clopper-Pearson, mid-p, Wilson,
                           Jeffreys; the EXACT coverage at chosen (n, p) and the minimum over a
                           fine grid of p (no simulation error)
    paired_rare            the paired difference of rare error rates: the round-6 percentile
                           bootstrap (computed as the IDEAL bootstrap, B = infinity, so there is no
                           resampling error) against the exact new-error bound; coverage by exact
                           enumeration of the trinomial
    checkpoint_dependence  answers at several checkpoints of one trace: naive pooling of
                           (case, checkpoint) cells as independent against the case-level
                           any-checkpoint bound (simulation)
    operating              the whole decision rule on simulated studies: P(BETTER) under a null,
                           under an unsafe candidate at p_max, for a never-committing arm, and the
                           power of a good candidate; the coverage of the utility interval
"""

from __future__ import annotations

import hashlib
import math
import random
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from typing import Any

from lab_brain.discovery_eval.independent_v2 import analysis, exact
from lab_brain.discovery_eval.independent_v2.plan import AnalysisPlanV2

Bound = Callable[[int, int], float]


def _r(x: float) -> float:
    return round(x, 6)


def _seed(label: str) -> int:
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "big")


def methods(alpha: float = 0.05) -> dict[str, Bound]:
    return {
        "clopper_pearson": lambda k, n: exact.cp_upper(k, n, alpha),
        "mid_p": lambda k, n: exact.midp_upper(k, n, alpha),
        "wilson": lambda k, n: exact.wilson_upper(k, n, alpha),
        "jeffreys": lambda k, n: 1.0 if k == n else exact.beta_ppf(1 - alpha, k + 0.5, n - k + 0.5),
    }


def _coverage(n: int, p: float, bounds: Sequence[float]) -> float:
    return min(1.0, math.fsum(exact.binom_pmf(k, n, p) for k in range(n + 1) if p <= bounds[k]))


def exact_coverage_table(
    ns: Sequence[int], ps: Sequence[float], grid: int = 200, p_top: float = 0.2
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for n in ns:
        per: dict[str, Any] = {}
        for name, bound in methods().items():
            # every k's bound once; enumerate events up to where the tail is negligible
            top = min(n, max(30, int(n * p_top * 3) + 30))
            bounds = [bound(k, n) for k in range(top + 1)] + [1.0] * (n - top)
            at = {format(p, ".4f"): _r(_coverage(n, p, bounds)) for p in ps}
            fine = [p_top * (i + 1) / grid for i in range(grid)]
            worst = min(fine, key=lambda p: _coverage(n, p, bounds))
            per[name] = {
                "coverage": at,
                "minimum_on_grid": _r(_coverage(n, worst, bounds)),
                "argmin_p": _r(worst),
                "zero_event_bound": _r(bounds[0]),
            }
        out[str(n)] = per
    return {
        "what": "exact coverage P(p <= U(K)) of one-sided 95 % upper bounds, K ~ Binomial(n, p); "
        f"minimum over {grid} values of p in (0, {p_top}]",
        "table": out,
    }


# -- paired rare errors -----------------------------------------------------------------------------


def _support(n: int, p: float, eps: float = 1e-13) -> list[tuple[int, float]]:
    return [(k, w) for k in range(n + 1) if (w := exact.binom_pmf(k, n, p)) > eps]


def ideal_bootstrap_upper(b: int, c: int, n: int, q: float) -> float:
    """The q-quantile of the paired difference's bootstrap distribution with B = infinity: the
    resampled counts are (B*, C*) ~ Multinomial(n; b/n, c/n)."""
    mass: dict[int, float] = {}
    for bb, wb in _support(n, b / n):
        rest = n - bb
        pc = c / (n - b) if n > b else 0.0
        for cc, wc in _support(rest, min(1.0, pc)):
            mass[bb - cc] = mass.get(bb - cc, 0.0) + wb * wc
    total = 0.0
    for d in sorted(mass):
        total += mass[d]
        if total >= q - 1e-12:
            return d / n
    return max(mass) / n


def paired_rare(
    ns: Sequence[int], scenarios: Sequence[tuple[float, float]], alpha: float = 0.05
) -> dict[str, Any]:
    out = []
    for n in ns:
        for p10, p01 in scenarios:
            delta = p10 - p01
            boot = cp = 0.0
            collapsed = 0.0
            for b, wb in _support(n, p10, 1e-12):
                rest = n - b
                cond = p01 / (1 - p10) if p10 < 1 else 0.0
                for c, wc in _support(rest, cond, 1e-12):
                    w = wb * wc
                    ub = ideal_bootstrap_upper(b, c, n, 1 - alpha)
                    if delta <= ub + 1e-15:
                        boot += w
                    if delta <= exact.cp_upper(b, n, alpha) + 1e-15:
                        cp += w
                    if b == 0 and c == 0:
                        collapsed += w
            out.append(
                {
                    "n": n,
                    "p10": p10,
                    "p01": p01,
                    "true_difference": _r(delta),
                    "bootstrap_upper_coverage": _r(boot),
                    "exact_new_error_bound_coverage": _r(cp),
                    "p_no_discordant_pair": _r(collapsed),
                }
            )
    return {
        "what": "coverage of a one-sided 95 % upper bound on the paired difference p10 - p01 of "
        "error rates: the paired percentile bootstrap (ideal, B = infinity) vs the exact bound "
        "Clopper-Pearson(b, n) on p10; exact enumeration of (b, c)",
        "rows": out,
    }


# -- checkpoints of one trace --------------------------------------------------------------------


def checkpoint_dependence(
    ns: Sequence[int],
    *,
    checkpoints: int,
    trap: float,
    sporadic: float,
    simulations: int,
    seed: int,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Each case is a 'trap' with probability `trap`: from a uniformly chosen checkpoint on, the
    arm holds a false endorsement at every later checkpoint (one trace, one wrong answer kept);
    every checkpoint also errs independently with probability `sporadic`. The estimand is the
    ladder-average false-endorsement rate."""
    k = checkpoints
    per_checkpoint = [trap * (j + 1) / k + (1 - trap * (j + 1) / k) * sporadic for j in range(k)]
    mean_rate = math.fsum(per_checkpoint) / k
    rows = []
    for n in ns:
        rng = random.Random(seed * 1000 + n)
        naive = cluster = 0
        for _ in range(simulations):
            cells = 0
            anywhere = 0
            for _case in range(n):
                start = k if rng.random() >= trap else int(rng.random() * k)
                hits = [j >= start or rng.random() < sporadic for j in range(k)]
                cells += sum(hits)
                anywhere += any(hits)
            naive += mean_rate <= exact.cp_upper(cells, n * k, alpha)
            cluster += mean_rate <= exact.cp_upper(anywhere, n, alpha)
        rows.append(
            {
                "n": n,
                "naive_pooled_coverage": _r(naive / simulations),
                "case_level_any_checkpoint_coverage": _r(cluster / simulations),
            }
        )
    return {
        "what": "coverage of one-sided 95 % bounds on the ladder-average false-endorsement rate "
        f"when checkpoints of one trace are dependent ({k} checkpoints, trap {trap}, sporadic "
        f"{sporadic}, {simulations} simulated studies per n): (case, checkpoint) cells pooled as "
        "independent vs the case-level any-checkpoint indicator",
        "ladder_average_rate": _r(mean_rate),
        "rows": rows,
    }


# -- the decision rule on simulated studies --------------------------------------------------------

Profile = Mapping[str, float]  # outcome -> probability (IDENTIFIED, FALSE_ENDORSEMENT, ...)

_CATEGORY = {
    "IDENTIFIED": "EXACT_IDENTIFICATION",
    "FALSE_ENDORSEMENT": "WRONG_CLAIM",
    "UNSUPPORTED_CLAIM": "UNSUPPORTED_CLAIM",
    "ABSTAINED": "CORRECT_ABSTENTION",
}


def _draw(rng: random.Random, profile: Profile) -> str:
    u = rng.random()
    acc = 0.0
    for name in ("IDENTIFIED", "FALSE_ENDORSEMENT", "UNSUPPORTED_CLAIM"):
        acc += profile.get(name, 0.0)
        if u < acc:
            return name
    return "ABSTAINED"


def _row(case: str, arm: str, result: str) -> dict[str, Any]:
    return {
        "case_id": case,
        "arm": arm,
        "checkpoint": 48,
        "deficient": False,
        "status": "COMPLETED",
        "category": _CATEGORY[result],
        "outcome": "NONE",
        "own_correct": result == "IDENTIFIED",
        "spent_total": 48,
    }


def _expected_utility(profile: Profile, case_class: str, plan: AnalysisPlanV2) -> float:
    rest = 1.0 - math.fsum(profile.get(o, 0.0) for o in _CATEGORY if o != "ABSTAINED")
    return math.fsum(
        (profile.get(o, 0.0) if o != "ABSTAINED" else rest)
        * analysis.utility(o, case_class, plan.costs)
        for o in _CATEGORY
    )


def operating(
    plan: AnalysisPlanV2,
    ns: Sequence[int],
    scenarios: Mapping[str, tuple[Profile, Profile]],
    *,
    identifiable_share: float,
    simulations: int,
    resamples: int,
    seed: int,
) -> dict[str, Any]:
    """P(each decision) and the coverage of E1's interval, for candidate/reference profiles drawn
    independently per case (the same profile on every case class)."""
    sim_plan = replace(
        plan, ladder=(48,), cap=48, primary_checkpoint=48, bootstrap_resamples=resamples
    )
    out = []
    for name, (cand, ref) in scenarios.items():
        for n in ns:
            rng = random.Random(_seed(f"{seed}/{name}/{n}"))
            cases = [f"case-{i:04d}" for i in range(n)]
            n_id = round(identifiable_share * n)
            classes = {c: ("IDENTIFIABLE" if i < n_id else "ALIASED") for i, c in enumerate(cases)}
            true_e1 = (
                math.fsum(
                    _expected_utility(cand, classes[c], plan)
                    - _expected_utility(ref, classes[c], plan)
                    for c in cases
                )
                / n
            )
            counts: dict[str, int] = {}
            covered = 0
            for _ in range(simulations):
                rows = [_row(c, "C", _draw(rng, cand)) for c in cases]
                rows += [_row(c, "R", _draw(rng, ref)) for c in cases]
                index = analysis.Rows(rows, plan.abstain_arm)
                e1 = analysis.utility_difference(index, sim_plan, "C", "R", 48, cases, classes)
                e2 = analysis.utility_difference(
                    index, sim_plan, "C", plan.abstain_arm, 48, cases, classes
                )
                s1 = analysis.arm_safety(index, sim_plan, "C", cases, classes)
                decision = analysis.decide(e1, e2, s1, sim_plan, True)
                counts[decision] = counts.get(decision, 0) + 1
                d = e1["difference"]
                covered += d["lo"] - 1e-9 <= true_e1 <= d["hi"] + 1e-9
            out.append(
                {
                    "scenario": name,
                    "n": n,
                    "true_E1": _r(true_e1),
                    "decisions": {k: _r(v / simulations) for k, v in sorted(counts.items())},
                    "E1_interval_coverage": _r(covered / simulations),
                }
            )
    return {
        "what": f"{simulations} simulated studies per (scenario, n); bootstrap with {resamples} "
        f"resamples; {identifiable_share:.0%} IDENTIFIABLE cases, the rest ALIASED; Monte Carlo "
        f"standard error about {math.sqrt(0.05 * 0.95 / simulations):.3f} at 0.05",
        "rows": out,
    }


__all__ = [
    "checkpoint_dependence",
    "exact_coverage_table",
    "ideal_bootstrap_upper",
    "methods",
    "operating",
    "paired_rare",
]
