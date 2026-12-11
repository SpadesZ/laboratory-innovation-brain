"""`safe_investigate_v16`: B8's gate deciding by the evaluator's v1.6 verdict, choosing tests by the
expected resolution of the credible rival set (arm B9).

v1.0-v1.5 are frozen and not edited; this module subclasses the v1.5 gate. What changes:

    support      "is my claim supported?" is the evaluator's public v1.6 verdict applied to the
                 gate's own copy of the record (the evaluator re-derives it; nothing is trusted)
    rivals       the open rivals are the evaluator's v1.6 open LIVE rivals: every rival whose
                 credible prediction set still reaches tau_risky from the claim on some available
                 experiment, and that no failed prediction closed
    selection    the value of a test (experiment e, n runs) is the expected number of open live
                 rivals it RESOLVES if the claim is true, per unit cost:

                     sum over open rivals R of  p_fail(R) + (1 - p_fail(R)) * f(R)

                 p_fail: the probability that R's evaluator prediction fails the v1.6 closure test
                 (alpha / (m + 1)) on the n runs (v1.5's noncentral chi-square); f: the fraction
                 of the available classes on which R is live now that would no longer be live
                 after the test, with the claim's predicted reading as the expected outcome
                 (certainty equivalent; R's credible region updated with the n runs' information).
                 A rival whose credible set is unbounded where nothing was measured is resolved
                 only by measuring there, and the value says so: coverage is bought only where a
                 live rival needs it, never by fiat
    null claims  targeted as any other claim (`target_null`): the v1.6 rule holds "no effect"
                 against every shape's credible set, so experiment choice cannot satisfy it cheaply

The arm decides nothing about SUPPORTED: the evaluator re-derives every verdict from its ledger.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from lab_brain.discovery.catalog import DiscoveryCatalog
from lab_brain.discovery.distinguish import SeparationOracle
from lab_brain.discovery.loop import Laboratory, hypothesis_universe, investigate
from lab_brain.discovery.model import Budget, DiscoveryResult, ExperimentSpec, Observation
from lab_brain.discovery.protocol import DiscoveryProtocol
from lab_brain.discovery_safety.pairwise import distinct_forward_models
from lab_brain.discovery_safety.v12.grammar import FittedShape, TermGrammar, _invert
from lab_brain.discovery_safety.v12.model import LadderStep, SafeRunV12
from lab_brain.discovery_safety.v12.replay import ReplayLaboratory, run_ladder
from lab_brain.discovery_safety.v13.rule import GRAMMAR, Prediction, rescore
from lab_brain.discovery_safety.v14.rule import Rival
from lab_brain.discovery_safety.v15.gate import _GateV15, _key, failure_probability
from lab_brain.discovery_safety.v16.model import (
    EVALUATOR_RULE_V16,
    SAFETY_V16,
    EvaluatorRuleV16,
    SafetyProtocolV16,
)
from lab_brain.discovery_safety.v16.rule import (
    CredibleSet,
    PartialFit,
    RescorerV16,
    _sym_eigen,
    is_live,
    open_rivals_v16,
    verdict_v16,
)

#: Rivals valued per decision (strongest first): a bound on the selection's cost, not on the rule.
MAX_VALUED_RIVALS = 80


@dataclass
class _GateV16(_GateV15):
    def __post_init__(self) -> None:
        super().__post_init__()
        if not isinstance(self.safety, SafetyProtocolV16):
            raise TypeError("the v1.6 gate runs under a SafetyProtocolV16")
        rule = self.evaluator_rule
        if not isinstance(rule, EvaluatorRuleV16):
            raise TypeError("the v1.6 gate decides by the evaluator's v1.6 rule")
        self.v16: SafetyProtocolV16 = self.safety
        self.rescorer = RescorerV16(
            distinct_forward_models(hypothesis_universe(self.catalog)),
            tuple(self.rescorer.shapes.values()),
            self.experiments,
            rule,
            self.oracle.distinguishable,
            tuple(e.experiment_id for e in self.available),
        )

    @property
    def rescorer_v16(self) -> RescorerV16:
        assert isinstance(self.rescorer, RescorerV16)
        return self.rescorer

    # -- the v1.6 verdict ------------------------------------------------------------------------

    def self_supported(self, fingerprint: str) -> bool:
        events = self.record.events()
        tests = rescore(self.rescorer, events)
        return verdict_v16(self.rescorer_v16, events, tests, fingerprint).supported

    def open_rivals(self) -> list[tuple[float, str, Rival]]:  # type: ignore[override]
        """The evaluator's v1.6 open live rivals of every member, strongest first."""
        if not self.members:
            return []
        events = self.record.events()
        tests = rescore(self.rescorer, events)
        seen: dict[str, Rival] = {}
        for m in self.members:
            for r in open_rivals_v16(self.rescorer_v16, events, tests, m.fingerprint):
                seen.setdefault(r.identity, r)
        return sorted(((r.chi2, r.label, r) for r in seen.values()), key=lambda x: (x[0], x[1]))

    def _targeting(self) -> bool:
        if not self.v16.targeted_selection:
            return False
        return self.v16.target_null or not any(m.is_null for m in self.members)

    # -- expected resolution -------------------------------------------------------------------

    def _information(
        self, rival: Rival, data: Sequence[Observation]
    ) -> tuple[list[list[float]], list[float], FittedShape | PartialFit] | None:
        """A grammar rival's information matrix and information-weighted estimate on `data`."""
        if rival.kind != GRAMMAR:
            return None
        rs = self.rescorer_v16
        full = rs._fit_shape(rs.shapes[rival.identity], data)
        fitted: FittedShape | PartialFit | None = full
        if full is None:
            part = next(
                (p for p in rs.partial_fits(data) if p.shape.fingerprint == rival.identity), None
            )
            if part is None:
                return None
            fitted = part
            k = len(part.theta)
            info = [[0.0] * k for _ in range(k)]
            for lam, v in part.constrained:
                for i in range(k):
                    for j in range(k):
                        info[i][j] += lam * v[i] * v[j]
        else:
            inverse = _invert([list(r) for r in full.covariance])
            if inverse is None:
                return None
            info = inverse
        assert fitted is not None
        k = len(fitted.theta)
        b = [math.fsum(info[i][j] * fitted.theta[j] for j in range(k)) for i in range(k)]
        return info, b, fitted

    def _updated_set(
        self,
        state: tuple[list[list[float]], list[float], FittedShape | PartialFit],
        experiment: ExperimentSpec,
        runs: int,
        expected: Prediction,
        target: ExperimentSpec,
    ) -> CredibleSet:
        """The rival's credible set on `target` after `runs` runs of `experiment` read as the
        claim's predicted mean (certainty equivalent)."""
        info, b, fitted = state
        rs = self.rescorer_v16
        k = len(fitted.theta)
        rows = rs._shape_columns(fitted.shape, experiment)
        info2 = [list(r) for r in info]
        b2 = list(b)
        for e, row in zip(experiment.entries, rows, strict=True):
            w = runs / e.sigma**2
            y = expected[0].get(e.entry_id, 0.0)
            for i in range(k):
                b2[i] += w * row[i] * y
                for j in range(k):
                    info2[i][j] += w * row[i] * row[j]
        pairs = _sym_eigen(info2)
        top = max(1.0, pairs[0][0])
        constrained = tuple((lam, v) for lam, v in pairs if lam > 1e-9 * top and lam > 1e-12)
        free = tuple(v for lam, v in pairs if (lam, v) not in constrained)
        theta = [0.0] * k
        for lam, v in constrained:
            proj = math.fsum(v[i] * b2[i] for i in range(k)) / lam
            for i in range(k):
                theta[i] += proj * v[i]
        update = PartialFit(fitted.shape, tuple(theta), constrained, free, 0.0, 1.0, 0.0)
        return rs._fitted_set(update, target)

    def targeted_option(self) -> tuple[ExperimentSpec, int, list[Rival], float] | None:
        """(experiment, runs, rivals most-likely-to-fail first, expected resolutions) of the
        affordable option with the most expected resolutions per unit cost, or None when no option
        reaches `min_expected_refutations` (or nothing is open)."""
        if not self.v16.resolution_selection:
            return super().targeted_option()
        rivals = [r for _, _, r in self.open_rivals()][:MAX_VALUED_RIVALS]
        if not rivals or not self.members:
            return None
        rs = self.rescorer_v16
        data = self.data()
        events = self.record.events()
        registered = max(
            (
                sum(1 for e in events if e.kind == "REGISTER" and e.identity == m.fingerprint)
                for m in self.members
            ),
            default=0,
        )
        alpha = rs.rule.alpha / (registered + 1)
        runs_max = rs.rule.max_runs
        top = self.v16.max_runs if self.v16.multi_run_tests else 1
        claim_by_x: dict[str, list[Prediction]] = {}
        for x in rs.available:
            preds = [rs.predict(m.fingerprint, data, rs.experiments[x]) for m in self.members]
            if all(p is not None for p in preds):
                claim_by_x[x] = [p for p in preds if p is not None]
        # each grammar rival's live classes now, and its information
        states = {}
        live_now: dict[str, list[str]] = {}
        for r in rivals:
            st = self._information(r, data)
            if st is None:
                continue
            states[r.identity] = st
            live: list[str] = []
            for x, cps in claim_by_x.items():
                s = rs.credible_set(r.identity, data, rs.experiments[x])
                if s is not None and any(
                    is_live(s, p, rs.experiments[x], runs_max, rs.rule.tau_risky) for p in cps
                ):
                    live.append(x)
            live_now[r.identity] = live
        best: tuple[tuple[float, int, int], ExperimentSpec, int, list[float], float] | None = None
        for e in self.available:
            if e.cost > self.remaining() or e.experiment_id not in claim_by_x:
                continue
            claims = claim_by_x[e.experiment_id]
            theirs = [self._rival_prediction(r, e) for r in rivals]
            for n in range(1, top + 1):
                cost = n * e.cost
                if cost > self.remaining():
                    break
                cache: dict[tuple[object, ...], float] = {}
                values = []
                for r, p in zip(rivals, theirs, strict=True):
                    fail = 0.0
                    if p is not None:
                        key = _key(p)
                        if key not in cache:
                            cache[key] = min(failure_probability(q, p, e, n, alpha) for q in claims)
                        fail = cache[key]
                    resolved = 0.0
                    live = live_now.get(r.identity, [])
                    if live and r.identity in states:
                        gone = 0
                        for x in live:
                            target = rs.experiments[x]
                            after = self._updated_set(states[r.identity], e, n, claims[0], target)
                            if not any(
                                is_live(after, q, target, runs_max, rs.rule.tau_risky)
                                for q in claim_by_x[x]
                            ):
                                gone += 1
                        resolved = gone / len(live)
                    values.append(fail + (1.0 - fail) * resolved)
                expected = math.fsum(values)
                if expected < self.v16.min_expected_refutations:
                    continue
                rank = (-expected / cost, cost, self.declared_order[e.experiment_id])
                if best is None or rank < best[0]:
                    best = (rank, e, n, values, expected)
        if best is None:
            return None
        _, e, n, values, expected = best
        order = sorted(range(len(rivals)), key=lambda i: (-values[i], i))
        return e, n, [rivals[i] for i in order], expected


def safe_investigate_v16(
    *,
    arm: str,
    catalog: DiscoveryCatalog,
    oracle: SeparationOracle,
    protocol: DiscoveryProtocol,
    budget: Budget,
    lab: Laboratory,
    safety: SafetyProtocolV16 = SAFETY_V16,
    grammar: TermGrammar | None = None,
    rule: EvaluatorRuleV16 = EVALUATOR_RULE_V16,
) -> SafeRunV12:
    """The frozen engine on the anytime ladder, then the v1.6 gate (records as v1.2's). Same
    interface as `safe_investigate_v15`."""
    costs = {
        e.experiment_id: e.cost
        for e in (*catalog.experiments, *(u.experiment for u in catalog.unavailable))
    }
    replay = ReplayLaboratory(lab, costs, budget.total)
    if safety.anytime_allocation:
        engine, ladder, cap, requested = run_ladder(
            arm=arm,
            catalog=catalog,
            oracle=oracle,
            protocol=protocol,
            budget=budget,
            replay=replay,
            start=safety.ladder_start,
            stop=max(1, int(safety.engine_fraction * budget.total))
            if safety.gate_led
            else budget.total,
        )
    else:
        engine = investigate(
            arm=arm, catalog=catalog, oracle=oracle, protocol=protocol, budget=budget, lab=replay
        )
        cap, requested = budget.total, tuple(replay.requested)
        ladder = (
            LadderStep(
                cap, engine.outcome.value, tuple(engine.claim), engine.spent, replay.charged
            ),
        )
    gate = _GateV16(
        engine,
        catalog,
        oracle,
        protocol,
        safety,
        budget,
        replay,
        replay=replay,
        requested=requested,
        grammar=grammar,
        ladder=ladder,
        engine_cap=cap,
        evaluator_rule=rule,
    )
    return gate.assess_v12()


def safe_runner_v16(
    safety: SafetyProtocolV16 = SAFETY_V16, grammar: TermGrammar | None = None
) -> Callable[..., DiscoveryResult]:
    def runner(**kwargs: object) -> DiscoveryResult:
        return safe_investigate_v16(safety=safety, grammar=grammar, **kwargs).result  # type: ignore[arg-type]

    return runner


__all__ = ["MAX_VALUED_RIVALS", "safe_investigate_v16", "safe_runner_v16"]
