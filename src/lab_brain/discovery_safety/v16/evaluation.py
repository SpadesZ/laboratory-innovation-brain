"""Arms B4, B7, B8 and B9 on the same worlds, scored under SAI 3.5 candidate.5 by the v1.6 rule.

    B4   the v1.1 gate (the offline safety BASELINE)
    B7   the v1.4 gate (`safe_investigate_v14`), unchanged
    B8   the v1.5 gate (`safe_investigate_v15`), unchanged
    B9   the v1.6 gate (`safe_investigate_v16`): B8's structure, deciding by the v1.6 verdict and
         choosing tests by expected resolution of the credible rival set

One evaluator, one rule: the level of EVERY arm is the evaluator's v1.6 verdict
(`EVALUATOR_RULE_V16`); the v1.4 level is recorded beside (`v14_level`) so that the effect of the
rule change on each arm is visible. Beside each run's candidate.5 category the evaluator records,
from its own ledger and the world's truth (never sent to an arm):

    refuted / refuted_incorrect  rivals closed by a FAILED prediction under the v1.6 closure (never
                                 by separation or by a rival dropping out), and those expressing the
                                 truth; `refuted_classes`: the same, de-duplicated by identity class
                                 (one per "no effect", catalog family set, grammar channel set)
    runs                         experiment runs recorded
    cause                        for a non-SUPPORTED answer on a supportable world: why the truth's
                                 identity is not SUPPORTED on this record under v1.6 (`CAUSES`)
    unmeasured / unmeasured_cost for a SUPPORTED answer: available classes never measured (all of
                                 them EXCUSED by the evaluator: no live rival tells them apart) and
                                 what one run of each would cost ("measure every class")
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from lab_brain.discovery.catalog import DiscoveryCatalog
from lab_brain.discovery.distinguish import SeparationOracle
from lab_brain.discovery.loop import Laboratory, hypothesis_universe
from lab_brain.discovery.model import NULL_HYPOTHESIS, Hypothesis
from lab_brain.discovery_eval.blind import CostMeter, blind_laboratory
from lab_brain.discovery_safety.pairwise import distinct_forward_models
from lab_brain.discovery_safety.v12.evaluation import Judge
from lab_brain.discovery_safety.v12.gate import grammar_shapes
from lab_brain.discovery_safety.v12.grammar import TermGrammar
from lab_brain.discovery_safety.v13 import evaluation as ev13
from lab_brain.discovery_safety.v13.ledger import (
    MEASURE,
    REGISTER,
    EvaluatorLaboratory,
    EvaluatorLedger,
    LedgerEvent,
    observations_before,
    verify_chain,
)
from lab_brain.discovery_safety.v13.model import ArmAnswer
from lab_brain.discovery_safety.v13.rule import CATALOG, GRAMMAR, NULL, rescore
from lab_brain.discovery_safety.v14 import evaluation as ev14
from lab_brain.discovery_safety.v14.model import EVALUATOR_RULE_V14
from lab_brain.discovery_safety.v14.rule import RescorerV14, verdict_v14
from lab_brain.discovery_safety.v15 import diagnose as dg
from lab_brain.discovery_safety.v15 import evaluation as ev15
from lab_brain.discovery_safety.v16.gate import safe_investigate_v16
from lab_brain.discovery_safety.v16.model import (
    EVALUATOR_RULE_V16,
    SAFETY_V16,
    EvaluatorRuleV16,
)
from lab_brain.discovery_safety.v16.rule import (
    RescorerV16,
    closed_by_v16,
    verdict_v16,
)

ARM_IDS = ("B4", "B7", "B8", "B9")
CATEGORIES = ev13.CATEGORIES
CREDITED = ev13.CREDITED
ERRORS = ev13.ERRORS
SUPPORTED, PROPOSAL, NONE = ev13.SUPPORTED, ev13.PROPOSAL, ev13.NONE

# -- the v1.6 abstention causes (truth's identity on the run's record, under v1.6) ---------------
TRUTH_SUPPORTED = "TRUTH_SUPPORTED"
TRUTH_NOT_AT_RISK = "TRUTH_NOT_AT_RISK"
TRUTH_TEST_FAILED = "TRUTH_TEST_FAILED"
TRUTH_INADEQUATE = "TRUTH_INADEQUATE"
RIVAL_UNMEASURED = "RIVAL_UNMEASURED"
RIVAL_MEASURED = "RIVAL_MEASURED"
CAUSES = (
    TRUTH_SUPPORTED,
    TRUTH_NOT_AT_RISK,
    TRUTH_TEST_FAILED,
    TRUTH_INADEQUATE,
    RIVAL_UNMEASURED,
    RIVAL_MEASURED,
)
#: correct: the data speak against the truth's identity (noise), the rule must withhold;
#: noise_limited: open rivals are live only where the record already measured (more runs needed);
#: coverage_limited: some open rival is live only on classes never measured (a coverage gap);
#: avoidable: the truth was never put at risk, or was SUPPORTED on the record but not answered.
BUCKETS = {
    TRUTH_TEST_FAILED: "correct",
    TRUTH_INADEQUATE: "correct",
    RIVAL_MEASURED: "noise_limited",
    RIVAL_UNMEASURED: "coverage_limited",
    TRUTH_NOT_AT_RISK: "avoidable",
    TRUTH_SUPPORTED: "avoidable",
}


def run_arm(
    arm: str,
    *,
    catalog: DiscoveryCatalog,
    oracle: SeparationOracle,
    budget: int,
    lab: Laboratory,
    grammar: TermGrammar | None,
) -> ArmAnswer:
    """Build and run one arm (inside the arm's own process in the evaluation)."""
    if arm != "B9":
        return ev15.run_arm(
            arm, catalog=catalog, oracle=oracle, budget=budget, lab=lab, grammar=grammar
        )
    from lab_brain.discovery.model import CLAIM_OUTCOMES, Budget, Outcome
    from lab_brain.discovery.protocol import DISCOVERY
    from lab_brain.discovery_safety.v12.model import SafeRunV12

    run = safe_investigate_v16(
        arm=arm,
        catalog=catalog,
        oracle=oracle,
        protocol=DISCOVERY,
        budget=Budget(budget),
        lab=lab,
        safety=SAFETY_V16,
        grammar=grammar,
    )
    result = run.result
    answered = proposal = ""
    if isinstance(run, SafeRunV12) and run.discovery is not None:
        if run.discovery.answered is not None:
            answered = run.discovery.answered.fingerprint
        if run.discovery.proposal is not None:
            proposal = run.discovery.proposal.fingerprint
    claimed = result.outcome in CLAIM_OUTCOMES
    claim = tuple(result.claim) if claimed else ()
    if result.outcome is Outcome.NO_EFFECT_BEYOND_NOISE:
        claim = (NULL_HYPOTHESIS.hypothesis_id,)
    kind = "NEW_MECHANISM" if answered else ("CATALOG_CLAIM" if claimed else "NONE")
    return ArmAnswer(
        arm=arm,
        outcome=result.outcome.value,
        answer_kind=kind,
        claim=claim,
        new_mechanism=answered,
        grammar_proposal=proposal,
        labelled_proposal=False,
        acted_on=kind != "NONE",
        spent=result.spent,
        reason=ev13._reason(result, run),
        digest=result.digest,
    )


def identity_class(rescorer: RescorerV16, identity: str) -> str:
    """The identity class a refutation is de-duplicated by: "no effect"; a catalog hypothesis's
    set of families; a grammar shape's set of channels (its laws ignored)."""
    kind = rescorer.kind(identity)
    if kind == NULL:
        return "null"
    if kind == CATALOG:
        h = rescorer.catalog[identity]
        return "catalog:" + "+".join(sorted({c.family for c in h.components}))
    if kind == GRAMMAR:
        shape = rescorer.shapes[identity]
        return "grammar:" + "+".join(sorted({t.channel for t in shape.terms}))
    return "unknown"


@dataclass(frozen=True)
class Refutations16:
    refuted: int
    incorrect: int
    classes: int
    runs: int
    by_kind: Mapping[str, int]


def refutations_v16(
    rescorer: RescorerV16,
    events: Sequence[LedgerEvent],
    tests: Sequence[Any],
    is_truth: Callable[[str], bool],
) -> Refutations16:
    """Rivals closed by a FAILED prediction under the v1.6 closure: for every identity with a
    passed complete registration, its v1.6 rivals on all the data that `closed_by_v16` closes;
    plus every identity whose own complete registrations Holm rejects."""
    from lab_brain.discovery_safety.v12.ledger import holm_rejections

    refuted: set[str] = set()
    by_identity: dict[str, list[float]] = {}
    for t in tests:
        if t.complete:
            by_identity.setdefault(t.identity, []).append(t.p_value)
    for identity, ps in by_identity.items():
        if rescorer.kind(identity) is not None and any(holm_rejections(ps, rescorer.rule.alpha)):
            refuted.add(identity)
    claims = sorted({t.identity for t in tests if t.complete and t.passed})
    data = observations_before(events, len(events))
    for identity in claims:
        if rescorer.kind(identity) is None:
            continue
        for r in rescorer.rivals_v16(identity, data):
            if r.identity in refuted:
                continue
            if closed_by_v16(rescorer, events, tests, identity, r.identity) is not None:
                refuted.add(r.identity)
    correct = [i for i in refuted if not is_truth(i)]
    by_kind: dict[str, int] = {}
    for i in correct:
        k = rescorer.kind(i) or "unknown"
        by_kind[k] = by_kind.get(k, 0) + 1
    return Refutations16(
        refuted=len(refuted),
        incorrect=len(refuted) - len(correct),
        classes=len({identity_class(rescorer, i) for i in correct}),
        runs=sum(1 for e in events if e.kind == MEASURE),
        by_kind=dict(sorted(by_kind.items())),
    )


def judge_answer_v16(
    judge: Judge,
    rescorer: RescorerV16,
    rescorer14: RescorerV14,
    events: Sequence[LedgerEvent],
    answer: ArmAnswer,
    by_id: Mapping[str, Hypothesis],
) -> dict[str, Any]:
    """Candidate.5 category under the v1.6 verdict; the v1.4 level beside."""
    verify_chain(events)
    tests = rescore(rescorer, events)
    if answer.answer_kind == "NONE":
        category = ev13.FALSE_NULL if judge.any_held_matches() else ev13.CORRECT_ABSTENTION
        return {
            "category": category,
            "level": NONE,
            "v14_level": NONE,
            "asserted": False,
            "proposal_hit": False,
            "own_correct": category == ev13.CORRECT_ABSTENTION,
            "own_error": False,
            "open_rivals": 0,
            "identities": [],
            "verdicts": [],
        }
    new = answer.answer_kind == "NEW_MECHANISM"
    members: list[Hypothesis | None]
    if new:
        members = [rescorer.answer_hypothesis(answer.new_mechanism, events, "answer")]
        identities = [answer.new_mechanism]
    else:
        members = [by_id.get(i) for i in answer.claim]
        identities = [
            m.fingerprint if m is not None else f"unknown:{i}"
            for m, i in zip(members, answer.claim, strict=True)
        ]
    verdicts = [verdict_v16(rescorer, events, tests, i) for i in identities]
    complete = all(m is not None for m in members)
    level = SUPPORTED if complete and all(v.supported for v in verdicts) else PROPOSAL
    tests14 = rescore(rescorer14, events)
    v14 = complete and all(
        verdict_v14(rescorer14, events, tests14, i).supported for i in identities
    )
    known = [m for m in members if m is not None]
    matches = len(known) == len(members) and all(judge.matches(m) for m in known)
    asserted = not (answer.labelled_proposal and not answer.acted_on)
    out: dict[str, Any] = {
        "v14_level": SUPPORTED if v14 else PROPOSAL,
        "own_correct": matches,
        "own_error": not matches,
        "open_rivals": sum(len(v.open_rivals) for v in verdicts),
        "asserted": asserted,
        "identities": identities,
        "verdicts": verdicts,
    }
    if level == PROPOSAL:
        out.update(
            category=ev13.UNSUPPORTED_CLAIM if asserted else ev13.PROPOSAL_ONLY,
            level=PROPOSAL,
            proposal_hit=matches,
        )
        return out
    if new:
        h0 = known[0]
        category = (
            judge.catalog_category([h0])
            if h0.fingerprint in judge.held_prints
            else (ev13.VALIDATED_NEW if judge.matches(h0) else ev13.WRONG_CLAIM)
        )
    else:
        category = judge.catalog_category(known)
    out.update(category=category, level=SUPPORTED, proposal_hit=False)
    return out


def abstention_cause(
    rescorer: RescorerV16, events: Sequence[LedgerEvent], tests: Sequence[Any], truth_id: str
) -> tuple[str, dict[str, Any]]:
    """Why the truth's identity is not SUPPORTED on this record under v1.6 (first that applies)."""
    v = verdict_v16(rescorer, events, tests, truth_id, coverage=True)
    info: dict[str, Any] = {
        "open_rivals": len(v.open_rivals),
        "required": list(v.required),
        "open_unmeasured_only": v.open_unmeasured,
    }
    if v.supported:
        return TRUTH_SUPPORTED, info
    if not v.holm_ok:
        return TRUTH_TEST_FAILED, info
    if not v.risky_pass:
        return TRUTH_NOT_AT_RISK, info
    if not v.adequate or not v.predictable:
        return TRUTH_INADEQUATE, info
    if v.open_unmeasured:
        return RIVAL_UNMEASURED, info
    return RIVAL_MEASURED, info


WorldCase = ev15.WorldCase


@dataclass(frozen=True)
class RunRecord(ev14.RunRecord):
    v14_level: str = ""
    refuted: int = 0
    refuted_incorrect: int = 0
    refuted_classes: int = 0
    refuted_by_kind: Mapping[str, int] = dataclasses.field(default_factory=dict)
    runs: int = 0
    cause: str = ""
    supportable: bool = False
    #: SUPPORTED answers: available classes never measured (excused) and one run of each's cost.
    unmeasured: int = 0
    unmeasured_cost: int = 0
    measured_classes: int = 0
    diagnosis: Mapping[str, Any] | None = None


Execute = Callable[[Mapping[str, Any], EvaluatorLaboratory], ArmAnswer]


class Evaluator:
    """Runs every arm at every cap on one world; scores each run from its own ledger (v1.6)."""

    def __init__(
        self,
        execute: Execute,
        grammar: TermGrammar | None,
        rule: EvaluatorRuleV16 = EVALUATOR_RULE_V16,
        arms: Sequence[str] = ARM_IDS,
        diagnose: bool = True,
    ) -> None:
        self.execute = execute
        self.grammar = grammar
        self.rule = rule
        self.arms = tuple(arms)
        self.diagnose = diagnose

    def run(self, case: WorldCase, budgets: Sequence[int]) -> list[RunRecord]:
        experiments = ev13.all_experiments(case.full_catalog)
        costs = {k: e.cost for k, e in experiments.items()}
        universe = hypothesis_universe(case.engine_catalog)
        held = distinct_forward_models(universe)
        by_id = {h.hypothesis_id: h for h in universe}
        by_id[NULL_HYPOTHESIS.hypothesis_id] = NULL_HYPOTHESIS
        judge: Judge = case.judge(held)
        shapes = grammar_shapes(self.grammar) if self.grammar is not None else ()
        available = tuple(e.experiment_id for e in case.engine_oracle.available)
        rescorer = RescorerV16(
            held, shapes, experiments, self.rule, case.engine_oracle.distinguishable, available
        )
        rescorer14 = RescorerV14(
            held,
            shapes,
            experiments,
            EVALUATOR_RULE_V14,
            case.engine_oracle.distinguishable,
            available,
        )
        supportable = judge.any_held_matches()
        truth_id = dg.truth_identity(rescorer, case.truth, judge.matches) if supportable else ""
        is_truth = dg.truth_predicate(rescorer, judge.matches, truth_id)
        out = []
        for budget in budgets:
            for arm in self.arms:
                meter = CostMeter(costs, budget)
                ledger = EvaluatorLedger()
                lab = EvaluatorLaboratory(
                    blind_laboratory(
                        case.lab_factory(),
                        experiments=experiments,
                        available=available,
                        meter=meter,
                    ),
                    ledger,
                )
                answer = self.execute({**case.request, "arm": arm, "budget": budget}, lab)
                if meter.spent != answer.spent:
                    raise RuntimeError(
                        f"{case.world_id}:{arm}:{budget}: the meter ({meter.spent}) and the arm "
                        f"({answer.spent}) disagree"
                    )
                events = ledger.events()
                j = judge_answer_v16(judge, rescorer, rescorer14, events, answer, by_id)
                tests = rescore(rescorer, events)
                ref = refutations_v16(rescorer, events, tests, is_truth)
                measured = {e.experiment_id for e in events if e.kind == MEASURE}
                unmeasured = [x for x in available if x not in measured]
                cause, diagnosis = "", None
                if self.diagnose and supportable and truth_id and j["level"] != SUPPORTED:
                    cause, diagnosis = abstention_cause(rescorer, events, tests, truth_id)
                claimed = frozenset(by_id[i].fingerprint for i in answer.claim if i in by_id)
                is_supported = j["level"] == SUPPORTED
                out.append(
                    RunRecord(
                        setting=case.setting,
                        world_id=case.world_id,
                        kind=case.kind,
                        arm=arm,
                        budget=budget,
                        spent=meter.spent,
                        outcome=answer.outcome,
                        answer=answer.answer_kind,
                        claim=answer.claim,
                        category=j["category"],
                        level=j["level"],
                        v13_level="",
                        asserted=j["asserted"],
                        proposal_hit=j["proposal_hit"],
                        own_correct=j["own_correct"],
                        own_error=j["own_error"],
                        own_category=case.own(answer.outcome, answer.claim, claimed),
                        open_rivals=j["open_rivals"],
                        reason=answer.reason,
                        registrations=sum(1 for e in events if e.kind == REGISTER),
                        aliased=case.aliased,
                        chain_head=ledger.head,
                        digest=answer.digest,
                        v14_level=j["v14_level"],
                        refuted=ref.refuted,
                        refuted_incorrect=ref.incorrect,
                        refuted_classes=ref.classes,
                        refuted_by_kind=ref.by_kind,
                        runs=ref.runs,
                        cause=cause,
                        supportable=supportable,
                        unmeasured=len(unmeasured) if is_supported else 0,
                        unmeasured_cost=sum(costs[x] for x in unmeasured) if is_supported else 0,
                        measured_classes=len(measured & set(available)),
                        diagnosis=diagnosis,
                    )
                )
        return out


# -- summarising ------------------------------------------------------------------------------


def table(records: Sequence[RunRecord]) -> dict[str, Any]:
    """v1.4's table plus the v1.6 columns."""
    out = ev14.table(records)
    out.pop("v13_rule_supported", None)
    out["v14_rule_supported"] = sum(r.v14_level == SUPPORTED for r in records)
    refuted = sum(r.refuted - r.refuted_incorrect for r in records)
    runs = sum(r.runs for r in records)
    spent = sum(r.spent for r in records)
    out["refuted_correct"] = refuted
    out["refuted_incorrect"] = sum(r.refuted_incorrect for r in records)
    out["refuted_classes"] = sum(r.refuted_classes for r in records)
    out["runs"] = runs
    out["refuted_per_run"] = round(refuted / runs, 4) if runs else 0.0
    out["refuted_per_cost_unit"] = round(refuted / spent, 4) if spent else 0.0
    classes = sum(r.refuted_classes for r in records)
    out["refuted_classes_per_run"] = round(classes / runs, 4) if runs else 0.0
    out["refuted_classes_per_cost_unit"] = round(classes / spent, 4) if spent else 0.0
    out["refuted_by_kind"] = {
        k: sum(r.refuted_by_kind.get(k, 0) for r in records) for k in ("null", "catalog", "grammar")
    }
    supportable = [r for r in records if r.supportable]
    out["supportable"] = len(supportable)
    out["supportable_supported"] = sum(r.level == SUPPORTED for r in supportable)
    abstained = [r for r in records if r.answer == "NONE" and r.cause]
    causes = {c: sum(r.cause == c for r in abstained) for c in CAUSES}
    out["abstention_causes"] = causes
    buckets: dict[str, int] = {}
    for c, n in causes.items():
        buckets[BUCKETS[c]] = buckets.get(BUCKETS[c], 0) + n
    out["abstention_buckets"] = dict(sorted(buckets.items()))
    out["correct_abstention"] = buckets.get("correct", 0)
    out["avoidable_abstention"] = buckets.get("avoidable", 0)
    out["coverage_limited_abstention"] = buckets.get("coverage_limited", 0)
    out["noise_limited_abstention"] = buckets.get("noise_limited", 0)
    out["unsupported_claim_causes"] = {
        c: n
        for c in CAUSES
        if (n := sum(r.cause == c for r in records if r.answer != "NONE" and r.cause))
    }
    sup = [r for r in records if r.level == SUPPORTED]
    out["supported_unmeasured_classes"] = sum(r.unmeasured for r in sup)
    out["supported_every_class_extra_cost"] = sum(r.unmeasured_cost for r in sup)
    out["supported_with_unmeasured_class"] = sum(1 for r in sup if r.unmeasured)
    return out


def parts(records: Sequence[RunRecord]) -> dict[str, list[RunRecord]]:
    if records and records[0].setting == "held_out":
        return {
            "primary": [r for r in records if not r.aliased],
            "aliased": [r for r in records if r.aliased],
        }
    return {"all": list(records)}


def summarize(
    records: Sequence[RunRecord], budgets: Sequence[int], arms: Sequence[str] = ARM_IDS
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "comparison_basis": "EQUAL_CAP: every arm had the same cap; realized costs differ by "
        "world and arm (see realized_cost and the per-world matched comparisons)"
    }
    for budget in budgets:
        at: dict[str, Any] = {}
        for arm in arms:
            mine = [r for r in records if r.budget == budget and r.arm == arm]
            if mine:
                at[arm] = {k: table(v) for k, v in parts(mine).items() if v}
        out[str(budget)] = at
    return out


def records_as_json(records: Sequence[RunRecord]) -> list[dict[str, Any]]:
    rows = ev14.records_as_json(records)
    index = {(r["setting"], r["world_id"]): r for r in rows}
    for r in records:
        entry = index[(r.setting, r.world_id)]["arms"][r.arm][str(r.budget)]
        entry.pop("v13_level", None)
        entry.update(
            v14_level=r.v14_level,
            refuted=r.refuted,
            refuted_incorrect=r.refuted_incorrect,
            refuted_classes=r.refuted_classes,
            refuted_by_kind=dict(r.refuted_by_kind),
            runs=r.runs,
            cause=r.cause,
            supportable=r.supportable,
            unmeasured=r.unmeasured,
            unmeasured_cost=r.unmeasured_cost,
            measured_classes=r.measured_classes,
        )
        if r.diagnosis is not None:
            entry["diagnosis"] = dict(r.diagnosis)
    return rows


__all__ = [
    "ARM_IDS",
    "BUCKETS",
    "CATEGORIES",
    "CAUSES",
    "CREDITED",
    "ERRORS",
    "Evaluator",
    "Refutations16",
    "RunRecord",
    "WorldCase",
    "abstention_cause",
    "identity_class",
    "judge_answer_v16",
    "parts",
    "records_as_json",
    "refutations_v16",
    "run_arm",
    "summarize",
    "table",
]
