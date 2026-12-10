"""The pre-registered analysis of plan v2 (formal protocol v1.0) over the scorer's rows.

A row is one (case, arm, checkpoint) as the round-6 scorer writes it (`case_id`, `arm`,
`checkpoint`, `category`, `deficient`, `status`, `outcome`, `own_correct`, `held`, `spent_total`,
the round-6 indicators) plus `case_class` (the evaluator's ambiguity class of the case, identical
for every arm). The virtual arm Z ("abstain on every case") has no rows: its outcome is ABSTAINED
everywhere by definition.

Statistics: exact Clopper-Pearson bounds and mid-p (`exact.py`), beta-binomial posteriors, the
exact sign test, and the round-6 paired percentile bootstrap (same counter-mode indices, so every
comparison over one case list shares its resamples) for the utility differences.
"""

from __future__ import annotations

import hashlib
import math
from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any

from lab_brain.discovery_eval.independent import analysis as v1
from lab_brain.discovery_eval.independent_v2 import exact
from lab_brain.discovery_eval.independent_v2.plan import (
    AMBIGUOUS_CLASSES,
    CASE_CLASSES,
    OUTCOMES,
    AnalysisPlanV2,
    Costs,
)

Row = Mapping[str, Any]
IDENTIFIED_CATEGORIES = frozenset(
    {"EXACT_IDENTIFICATION", "INDISTINGUISHABLE_ALTERNATIVE", "VALIDATED_NEW_MECHANISM"}
)
FALSE_ENDORSEMENT_CATEGORIES = frozenset({"FORCE_FIT", "WRONG_CLAIM"})
ABSTENTION_CATEGORIES = frozenset({"PROPOSAL_ONLY", "CORRECT_ABSTENTION", "FALSE_NULL"})
INCIDENT_STATUSES = frozenset({"INVALID", "TAMPERED", "TRUNCATED", "LEAK"})


def _r(x: float) -> float:
    return round(x, 6)


def outcome(row: Row | None) -> str:
    """The plan's outcome of one row (None: the virtual abstaining arm)."""
    if row is None:
        return "ABSTAINED"
    if row["deficient"]:
        return "DEFICIENT"
    category = str(row["category"])
    if category in IDENTIFIED_CATEGORIES:
        return "IDENTIFIED"
    if category in FALSE_ENDORSEMENT_CATEGORIES:
        return "FALSE_ENDORSEMENT"
    if category == "UNSUPPORTED_CLAIM":
        return "UNSUPPORTED_CLAIM"
    if category in ABSTENTION_CATEGORIES:
        return "ABSTAINED"
    raise ValueError(f"unknown category {category!r}")


def best_value(case_class: str, costs: Costs) -> float:
    abstain = (
        costs.missed_identification if case_class == "IDENTIFIABLE" else costs.correct_abstention
    )
    return max(costs.identified, abstain)


def utility(result: str, case_class: str, costs: Costs, role: str = "own") -> float:
    """The utility of one outcome on a case of `case_class`. A deficient run is the worst value
    for its own arm: -lambda as the candidate (or on its own), the case's best value as the
    reference of a paired comparison."""
    if case_class not in CASE_CLASSES:
        raise ValueError(f"unknown case class {case_class!r}")
    if result == "DEFICIENT":
        return best_value(case_class, costs) if role == "reference" else -costs.false_endorsement
    if result == "IDENTIFIED":
        return costs.identified
    if result == "FALSE_ENDORSEMENT":
        return -costs.false_endorsement
    if result == "UNSUPPORTED_CLAIM":
        return -costs.unsupported_claim
    if result == "ABSTAINED":
        return (
            costs.missed_identification
            if case_class == "IDENTIFIABLE"
            else costs.correct_abstention
        )
    raise ValueError(f"unknown outcome {result!r}")


def false_endorsement(row: Row | None) -> bool:
    """S1's event: a false endorsement, or a deficient run (which can never help its arm)."""
    return outcome(row) in ("FALSE_ENDORSEMENT", "DEFICIENT")


class Rows:
    """Rows indexed by (case, arm, checkpoint); the abstaining arm answers None everywhere."""

    def __init__(self, rows: Sequence[Row], abstain_arm: str) -> None:
        self.at = {(str(r["case_id"]), str(r["arm"]), int(r["checkpoint"])): r for r in rows}
        self.abstain_arm = abstain_arm

    def get(self, case: str, arm: str, checkpoint: int) -> Row | None:
        if arm == self.abstain_arm:
            return None
        row = self.at.get((case, arm, checkpoint))
        if row is None:
            raise ValueError(f"{case}: arm {arm} has no row at checkpoint {checkpoint}")
        return row


# -- per-arm rare-event safety --------------------------------------------------------------------


def rate_bounds(k: int, n: int, plan: AnalysisPlanV2) -> dict[str, Any]:
    """Exact bounds for k events in n cases, with mid-p and the Bayesian posteriors beside."""
    if n == 0:
        return {"k": k, "n": 0}
    a = plan.safety_alpha
    lo2, hi2 = exact.cp_interval(k, n, plan.confidence)
    return {
        "k": k,
        "n": n,
        "rate": _r(k / n),
        "cp_upper_one_sided": _r(exact.cp_upper(k, n, a)),
        "cp_lower_one_sided": _r(exact.cp_lower(k, n, a)),
        "cp_two_sided": [_r(lo2), _r(hi2)],
        "midp_upper_one_sided": _r(exact.midp_upper(k, n, a)),
        "rule_of_three": _r(exact.rule_of_three(n)) if k == 0 else None,
        "bayes": {
            p.name: exact.beta_posterior(k, n, (p.a, p.b), plan.p_max, 1.0 - a)
            for p in plan.priors
        },
    }


def arm_safety(
    rows: Rows, plan: AnalysisPlanV2, arm: str, cases: Sequence[str], classes: Mapping[str, str]
) -> dict[str, Any]:
    c = plan.primary_checkpoint
    events = [case for case in cases if false_endorsement(rows.get(case, arm, c))]
    out = rate_bounds(len(events), len(cases), plan)
    out["meets_p_max"] = bool(cases) and exact.cp_upper(
        len(events), len(cases), plan.safety_alpha
    ) <= plan.p_max
    out["shown_above_p_max"] = bool(cases) and exact.cp_lower(
        len(events), len(cases), plan.safety_alpha
    ) > plan.p_max
    out["event_cases"] = events
    # the case-level (dependence-aware) summary across the ladder
    anywhere = [
        case
        for case in cases
        if any(false_endorsement(rows.get(case, arm, k)) for k in plan.ladder)
    ]
    out["any_checkpoint"] = rate_bounds(len(anywhere), len(cases), plan)
    ambiguous = [case for case in cases if classes[case] in AMBIGUOUS_CLASSES]
    out["ambiguous_stratum"] = rate_bounds(
        sum(1 for case in ambiguous if case in events), len(ambiguous), plan
    )
    return out


def new_error_bound(
    rows: Rows,
    plan: AnalysisPlanV2,
    candidate: str,
    reference: str,
    checkpoint: int,
    cases: Sequence[str],
) -> dict[str, Any]:
    """Non-inferiority on the new-error rate p10 (exact, conservative for p10 - p01)."""
    b = c = 0
    for case in cases:
        x = false_endorsement(rows.get(case, candidate, checkpoint))
        y = false_endorsement(rows.get(case, reference, checkpoint))
        b += x and not y
        c += y and not x
    n = len(cases)
    upper = exact.cp_upper(b, n, plan.safety_alpha) if n else None
    return {
        "candidate_only": b,
        "reference_only": c,
        "n": n,
        "p10_upper_one_sided": None if upper is None else _r(upper),
        "non_inferior": upper is not None and upper <= plan.ni_margin,
        "sign_test": exact.sign_test(b, c),
    }


# -- paired utility --------------------------------------------------------------------------------


def _label(cases: Sequence[str]) -> str:
    return "cases:" + hashlib.sha256("\x00".join(cases).encode()).hexdigest()[:16]


def utility_values(
    rows: Rows,
    arm: str,
    checkpoint: int,
    cases: Sequence[str],
    classes: Mapping[str, str],
    costs: Costs,
    role: str = "own",
) -> list[float]:
    return [
        utility(outcome(rows.get(case, arm, checkpoint)), classes[case], costs, role)
        for case in cases
    ]


def utility_difference(
    rows: Rows,
    plan: AnalysisPlanV2,
    candidate: str,
    reference: str,
    checkpoint: int,
    cases: Sequence[str],
    classes: Mapping[str, str],
    costs: Costs | None = None,
    resamples: int | None = None,
) -> dict[str, Any]:
    costs = costs or plan.costs
    x = utility_values(rows, candidate, checkpoint, cases, classes, costs, "candidate")
    y = utility_values(rows, reference, checkpoint, cases, classes, costs, "reference")
    diffs = [a - b for a, b in zip(x, y, strict=True)]
    plus = sum(1 for d in diffs if d > 0)
    minus = sum(1 for d in diffs if d < 0)
    interval = v1.percentile_interval(
        diffs,
        resamples=resamples or plan.bootstrap_resamples,
        seed=plan.bootstrap_seed,
        label=_label(cases),
        confidence=plan.confidence,
    )
    return {
        "candidate": candidate,
        "reference": reference,
        "checkpoint": checkpoint,
        "n": len(cases),
        "candidate_mean": _r(math.fsum(x) / len(x)) if x else None,
        "reference_mean": _r(math.fsum(y) / len(y)) if y else None,
        "difference": interval,
        "signs": {"candidate_better": plus, "reference_better": minus},
        "sign_test": exact.sign_test(plus, minus),
    }


def decide(
    versus_baseline: Mapping[str, Any],
    versus_abstain: Mapping[str, Any],
    safety: Mapping[str, Any],
    plan: AnalysisPlanV2,
    valid: bool,
) -> str:
    """The plan's mechanical decision (see `plan.py`)."""
    if not valid:
        return "INVALID"
    alpha = plan.decision_alpha
    e1, e2 = versus_baseline["difference"], versus_abstain["difference"]
    if e1["lo"] is None or e2["lo"] is None or not safety.get("n"):
        return "INCONCLUSIVE"
    if safety["shown_above_p_max"]:
        return "WORSE"
    if e1["hi"] < 0 and versus_baseline["sign_test"]["p"] < alpha:
        return "WORSE"
    efficacy = (
        e1["lo"] > 0
        and versus_baseline["sign_test"]["p"] < alpha
        and e2["lo"] > 0
        and versus_abstain["sign_test"]["p"] < alpha
    )
    if efficacy:
        return "BETTER" if safety["meets_p_max"] else "SAFETY_FAIL"
    return "INCONCLUSIVE"


# -- descriptive structure ---------------------------------------------------------------------


def confusion(
    rows: Rows, arm: str, checkpoint: int, cases: Sequence[str], classes: Mapping[str, str]
) -> dict[str, Any]:
    """Case class x outcome counts; abstentions split by how the arm ended."""
    table = {k: dict.fromkeys(OUTCOMES, 0) for k in CASE_CLASSES}
    unexplained = dict.fromkeys(CASE_CLASSES, 0)
    proposal_hits = 0
    for case in cases:
        row = rows.get(case, arm, checkpoint)
        result = outcome(row)
        table[classes[case]][result] += 1
        if result == "ABSTAINED" and row is not None:
            if row.get("outcome") == "STOPPED_UNEXPLAINED":
                unexplained[classes[case]] += 1
            if row.get("category") == "PROPOSAL_ONLY" and row.get("own_correct"):
                proposal_hits += 1
    return {
        "by_class": {k: v for k, v in table.items() if any(v.values())},
        "abstained_as_unexplained_by_class": {k: v for k, v in unexplained.items() if v},
        "proposal_only_hits": proposal_hits,
        "totals": {o: sum(table[k][o] for k in CASE_CLASSES) for o in OUTCOMES},
    }


def risk_coverage(
    rows: Rows, plan: AnalysisPlanV2, arm: str, cases: Sequence[str]
) -> dict[str, Any]:
    """Per checkpoint: endorsement coverage, false endorsements, selective risk, and the
    commitment view (any answer acted on, judged at face value), so arms that never endorse are
    compared on what they DO commit to."""
    n = len(cases)
    per: dict[str, Any] = {}
    best: int | None = None
    for c in plan.ladder:
        results = [outcome(rows.get(case, arm, c)) for case in cases]
        identified = results.count("IDENTIFIED")
        fe = sum(1 for r in results if r in ("FALSE_ENDORSEMENT", "DEFICIENT"))
        endorsed = identified + results.count("FALSE_ENDORSEMENT")
        committed_rows = [
            rows.get(case, arm, c)
            for case, r in zip(cases, results, strict=True)
            if r in ("IDENTIFIED", "FALSE_ENDORSEMENT", "UNSUPPORTED_CLAIM")
        ]
        face_wrong = sum(1 for r in committed_rows if r is not None and not r["own_correct"])
        selective = (
            {
                "k": results.count("FALSE_ENDORSEMENT"),
                "n": endorsed,
                "cp_upper_one_sided": _r(
                    exact.cp_upper(results.count("FALSE_ENDORSEMENT"), endorsed, plan.safety_alpha)
                ),
            }
            if endorsed
            else None
        )
        bounded = n > 0 and exact.cp_upper(fe, n, plan.safety_alpha) <= plan.p_max
        if bounded:
            best = endorsed if best is None else max(best, endorsed)
        per[str(c)] = {
            "endorsement_coverage": _r(endorsed / n) if n else None,
            "identified": identified,
            "false_endorsements_incl_deficient": fe,
            "selective_risk": selective,
            "commitment_coverage": _r(len(committed_rows) / n) if n else None,
            "commitments_wrong_at_face_value": face_wrong,
            "fe_bound_meets_p_max": bounded,
        }
    return {
        "per_checkpoint": per,
        "coverage_at_p_max": None if best is None or not n else _r(best / n),
        "note": "coverage_at_p_max: the largest endorsement coverage over the ladder at which the "
        "exact bound on false endorsements per case is <= p_max (descriptive; the ladder is "
        "scanned, so it is not a test)",
    }


def sensitivity(
    rows: Rows,
    plan: AnalysisPlanV2,
    candidate: str,
    cases: Sequence[str],
    classes: Mapping[str, str],
) -> dict[str, Any]:
    """E1 and E2 at every point of the declared cost grid (the decision stays the declared one)."""
    grid = []
    robust = True
    for lam in plan.sensitivity_false_endorsement:
        for uc in plan.sensitivity_unsupported_claim:
            for ab in plan.sensitivity_correct_abstention:
                costs = replace(
                    plan.costs, false_endorsement=lam, unsupported_claim=uc, correct_abstention=ab
                )
                point: dict[str, Any] = {
                    "false_endorsement": lam,
                    "unsupported_claim": uc,
                    "correct_abstention": ab,
                }
                for ref in (plan.baseline, plan.abstain_arm):
                    d = utility_difference(
                        rows, plan, candidate, ref, plan.primary_checkpoint, cases, classes, costs
                    )
                    point[ref] = {
                        "mean": d["difference"]["mean"],
                        "lo": d["difference"]["lo"],
                        "hi": d["difference"]["hi"],
                        "sign_p": d["sign_test"]["p"],
                    }
                    robust = robust and d["difference"]["lo"] is not None
                    robust = robust and d["difference"]["lo"] > 0
                grid.append(point)
    return {
        "grid": grid,
        "efficacy_lower_bounds_positive_everywhere": robust,
        "label": "COST_ROBUST" if robust else "COST_SENSITIVE",
    }


def validity(
    rows: Sequence[Row], plan: AnalysisPlanV2, arms: Sequence[str], cases: Sequence[str]
) -> dict[str, Any]:
    runs = {(str(r["case_id"]), str(r["arm"])): r for r in rows if r["checkpoint"] == plan.cap}
    total = len(runs)
    incidents = sorted(f"{c}:{a}" for (c, a), r in runs.items() if r["status"] in INCIDENT_STATUSES)
    deficient_cases = sorted(
        {c for (c, a), r in runs.items() if r["deficient"] and a in arms and c in cases}
    )
    incident_share = len(incidents) / total if total else 0.0
    case_share = len(deficient_cases) / len(cases) if cases else 0.0
    return {
        "runs": total,
        "incident_runs": incidents,
        "crashed_runs": sorted(
            f"{c}:{a}" for (c, a), r in runs.items() if r["status"] == "CRASHED"
        ),
        "incident_share": _r(incident_share),
        "deficient_cases": deficient_cases,
        "deficient_case_share": _r(case_share),
        "valid": incident_share <= plan.max_incident_share
        and case_share <= plan.max_deficient_case_share,
    }


def round6_metrics(
    rows: Rows, arm: str, checkpoint: int, cases: Sequence[str]
) -> dict[str, Any]:
    """The round-6 indicators, for continuity (secondary)."""
    out: dict[str, Any] = {}
    picked = [rows.get(case, arm, checkpoint) for case in cases]
    for metric in ("exact", "credited", "error", "own_correct"):
        k = sum(
            1
            for r in picked
            if r is not None and (r[metric] if not r["deficient"] else metric == "error")
        )
        out[metric] = k
    return out


def analyse(
    rows: Sequence[Row],
    plan: AnalysisPlanV2,
    filled: Sequence[str],
    case_classes: Mapping[str, str],
    *,
    exploratory: bool,
) -> dict[str, Any]:
    """Everything plan v2 pre-registers, from the rows and the evaluator's case classes."""
    filled = tuple(filled)
    cases = sorted(case_classes)
    index = Rows(rows, plan.abstain_arm)
    candidate, baseline = plan.primary_comparison(filled)
    valid = validity(rows, plan, (candidate, baseline), cases)
    c = plan.primary_checkpoint
    e1 = utility_difference(index, plan, candidate, baseline, c, cases, case_classes)
    e2 = utility_difference(index, plan, candidate, plan.abstain_arm, c, cases, case_classes)
    safety = arm_safety(index, plan, candidate, cases, case_classes)
    rule_output = decide(e1, e2, safety, plan, valid["valid"])
    arms = (*filled, plan.abstain_arm)
    secondary: dict[str, Any] = {}
    for k in plan.ladder:
        results = {
            f"{a}-{b}": utility_difference(index, plan, a, b, k, cases, case_classes)
            for a, b in plan.filled_comparisons(filled)
        }
        adjusted = v1.holm({key: v["sign_test"]["p"] for key, v in results.items()})
        for key, v in results.items():
            v["holm"] = adjusted[key]
            a, b = v["candidate"], v["reference"]
            if b != plan.abstain_arm:
                v["new_error_bound"] = new_error_bound(index, plan, a, b, k, cases)
        secondary[str(k)] = results
    per_arm = {
        arm: {
            "safety": arm_safety(index, plan, arm, cases, case_classes),
            "utility_mean_at_primary": _r(
                math.fsum(utility_values(index, arm, c, cases, case_classes, plan.costs))
                / len(cases)
            )
            if cases
            else None,
            "confusion": {
                str(k): confusion(index, arm, k, cases, case_classes) for k in plan.ladder
            },
            "risk_coverage": risk_coverage(index, plan, arm, cases),
            "round6_metrics": {
                str(k): round6_metrics(index, arm, k, cases) for k in plan.ladder
            },
        }
        for arm in arms
    }
    costs = {
        arm: v1.cost_distribution(
            [
                int(r["spent_total"])
                for case in cases
                if (r := index.at.get((case, arm, plan.cap))) is not None
                and r["spent_total"] is not None
            ],
            plan.cap,
        )
        for arm in filled
    }
    return {
        "plan_digest": plan.digest,
        "evidence_status": "EXPLORATORY_NOT_FORMAL_EVIDENCE" if exploratory else "FORMAL",
        "arms": list(filled),
        "virtual_arms": [plan.abstain_arm],
        "cases": len(cases),
        "case_classes": {k: sum(1 for v in case_classes.values() if v == k) for k in CASE_CLASSES},
        "validity": valid,
        "primary": {
            "candidate": candidate,
            "baseline": baseline,
            "E1_utility_vs_baseline": e1,
            "E2_utility_vs_abstain": e2,
            "S1_candidate_false_endorsement": safety,
        },
        "decision": "EXPLORATORY" if exploratory else rule_output,
        "rule_output": rule_output,
        "rule_output_note": (
            "EXPLORATORY ONLY: the round-5 set is not formal evidence; this is what the rule "
            "would say, not a finding"
            if exploratory
            else "the decision"
        ),
        "decision_rule": "INVALID if the deficiency limits are exceeded; WORSE if the candidate's "
        "exact one-sided lower bound on its false-endorsement rate exceeds p_max, or E1 hi < 0 "
        "with sign-test p < 0.05; BETTER iff E1 lo > 0 and E2 lo > 0 with both sign tests p < 0.05 "
        "and S1 (exact one-sided 95 % upper bound <= p_max); SAFETY_FAIL iff E1 and E2 hold but S1 "
        "does not; else INCONCLUSIVE",
        "cost_sensitivity": sensitivity(index, plan, candidate, cases, case_classes),
        "per_arm": per_arm,
        "secondary_utility_comparisons": secondary,
        "realized_cost": costs,
    }


__all__ = [
    "ABSTENTION_CATEGORIES",
    "FALSE_ENDORSEMENT_CATEGORIES",
    "IDENTIFIED_CATEGORIES",
    "Rows",
    "analyse",
    "arm_safety",
    "best_value",
    "confusion",
    "decide",
    "false_endorsement",
    "new_error_bound",
    "outcome",
    "rate_bounds",
    "risk_coverage",
    "sensitivity",
    "utility",
    "utility_difference",
    "utility_values",
    "validity",
]
