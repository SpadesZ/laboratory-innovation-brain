"""Safety v1.6: the evaluator's credible-set rival rule and arm B9.

Adversarial tests try to obtain a false SUPPORTED past the v1.6 rule: an unmeasured class, a
shape the data do not constrain, a noise-driven refutation, a rival omitted, evidence injected by
the arm. Development seeds only (base 8_000_000; every range seen before is development data).
ENGINEERING EVIDENCE ONLY.
"""

from __future__ import annotations

import dataclasses
import hashlib
import importlib.util
import math
import random
from functools import cache
from types import ModuleType
from typing import Any

import pytest

from lab_brain.discovery.loop import hypothesis_universe
from lab_brain.discovery.protocol import DISCOVERY
from lab_brain.discovery_eval import held_out
from lab_brain.discovery_eval.blind import CostMeter, blind_laboratory
from lab_brain.discovery_safety.pairwise import distinct_forward_models
from lab_brain.discovery_safety.v12.gate import grammar_shapes
from lab_brain.discovery_safety.v13 import evaluation as ev13
from lab_brain.discovery_safety.v13.ledger import (
    REGISTER,
    EvaluatorLaboratory,
    EvaluatorLedger,
    observations_before,
)
from lab_brain.discovery_safety.v13.model import ArmAnswer
from lab_brain.discovery_safety.v13.rule import rescore
from lab_brain.discovery_safety.v14.model import EVALUATOR_RULE_V14
from lab_brain.discovery_safety.v14.rule import RescorerV14, verdict_v14
from lab_brain.discovery_safety.v15 import gate as gate15
from lab_brain.discovery_safety.v16 import evaluation as ev
from lab_brain.discovery_safety.v16 import gate as gate16
from lab_brain.discovery_safety.v16.model import (
    EVALUATOR_RULE_V16,
    HOLDOUT_DOMAIN,
    PLAN,
    SAFETY_V16,
    EvaluatorRuleV16,
    holdout_base_seed,
)
from lab_brain.discovery_safety.v16.rule import (
    CredibleSet,
    RescorerV16,
    chi2_quantile,
    closed_by_v16,
    is_live,
    max_separation,
    verdict_v16,
)
from lab_brain.spec import repo_root

SCRIPT = repo_root() / "scripts" / "discovery_safety_v16_eval.py"
DEV = 8_000_000


@cache
def script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("discovery_safety_v16_eval", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@cache
def _case(world_id: str, removed: bool = False, per: int = 1) -> Any:
    s = script()
    worlds = held_out.held_out_worlds(
        s.ring_catalog(), seeds_per_class=per, base_seed=DEV, protocol=DISCOVERY
    )
    return s.held_out_case(next(w for w in worlds if w.spec.world_id == world_id), removed)


def _args(case: Any) -> tuple[Any, ...]:
    return (
        distinct_forward_models(hypothesis_universe(case.engine_catalog)),
        grammar_shapes(script().GRAMMAR),
        ev13.all_experiments(case.full_catalog),
    )


def _rescorer(case: Any, rule: EvaluatorRuleV16 = EVALUATOR_RULE_V16) -> RescorerV16:
    held, shapes, experiments = _args(case)
    available = tuple(e.experiment_id for e in case.engine_oracle.available)
    return RescorerV16(
        held, shapes, experiments, rule, case.engine_oracle.distinguishable, available
    )


def _rescorer14(case: Any) -> RescorerV14:
    held, shapes, experiments = _args(case)
    available = tuple(e.experiment_id for e in case.engine_oracle.available)
    return RescorerV14(
        held, shapes, experiments, EVALUATOR_RULE_V14, case.engine_oracle.distinguishable, available
    )


def _run(case: Any, arm: str, cap: int, handle: Any = None) -> tuple[ArmAnswer, list[Any]]:
    s = script()
    experiments = ev13.all_experiments(case.full_catalog)
    ledger = EvaluatorLedger()
    lab = EvaluatorLaboratory(
        blind_laboratory(
            case.lab_factory(),
            experiments=experiments,
            available=tuple(e.experiment_id for e in case.engine_oracle.available),
            meter=CostMeter({k: e.cost for k, e in experiments.items()}, cap),
        ),
        ledger,
    )
    answer = (handle or s._handle)({**case.request, "arm": arm, "budget": cap}, lab)
    return answer, ledger.events()


def test_the_script_refuses_a_lab_brain_imported_from_another_checkout(monkeypatch):
    s = script()
    s.assert_own_checkout()
    monkeypatch.setattr(s.lab_brain, "__file__", "/elsewhere/src/lab_brain/__init__.py")
    with pytest.raises(SystemExit):
        s.assert_own_checkout()


# -- A. the credible set --------------------------------------------------------------------------


def test_max_separation_is_the_maximum_over_the_credible_set():
    """The closed form (one direction), the boundary search (two) and the box corners agree with
    a brute-force search over the set; the cheap liveness test agrees with the exact value."""
    case = _case("held_out-thermo.ambient-00")
    x = ev13.all_experiments(case.full_catalog)["baseline"]
    names = tuple(e.entry_id for e in x.entries)
    claim = (dict.fromkeys(names, 0.0), dict.fromkeys(names, 0.0))
    rng = random.Random(11)
    for k, nbox in ((0, 0), (1, 0), (2, 0), (1, 1), (2, 2)):
        for _ in range(5):
            s = CredibleSet(
                "baseline",
                names,
                tuple(rng.gauss(0, 2) for _ in names),
                tuple(tuple(rng.gauss(0, 1) for _ in names) for _ in range(k)),
                math.sqrt(chi2_quantile(max(k, 1), 0.99)) if k else 0.0,
                tuple(tuple(rng.gauss(0, 1) for _ in names) for _ in range(nbox)),
            )
            exact = max_separation(s, claim, x, 4)
            scale = [math.sqrt(e.sigma**2 / 4) for e in x.entries]
            brute = 0.0
            for _ in range(4000):
                u = [rng.gauss(0, 1) for _ in range(k)]
                norm = math.sqrt(sum(v * v for v in u)) or 1.0
                u = [s.radius * v / norm for v in u]
                w = [rng.choice((-1.0, 1.0)) for _ in range(nbox)]
                point = [
                    m
                    + sum(u[j] * s.ellipse[j][i] for j in range(k))
                    + sum(w[j] * s.box[j][i] for j in range(nbox))
                    for i, m in enumerate(s.mean)
                ]
                brute = max(
                    brute, math.sqrt(sum((p / c) ** 2 for p, c in zip(point, scale, strict=True)))
                )
            assert brute <= exact * (1 + 1e-6) + 1e-9
            assert exact <= brute * 1.02 + 1e-6
            for tau in (0.5 * exact, 0.99 * exact, 1.01 * exact, 2 * exact):
                assert is_live(s, claim, x, 4, tau) == (exact >= tau)
    line = CredibleSet("baseline", names, (0.0,) * 4, (), 0.0, (), ((0.0, 0.0, 1e-3, 0.0),))
    assert max_separation(line, claim, x, 4) == math.inf and is_live(line, claim, x, 4, 1e9)


def test_the_v16_rival_set_contains_the_v14_rival_set_and_support_is_never_easier():
    """Monotone: every v1.4 rival is a v1.6 rival, v1.6 closes no rival v1.4 leaves open, and a
    v1.6-SUPPORTED identity is v1.4-SUPPORTED (real B7, B8 and B9 ledgers)."""
    checked = 0
    for world, removed, cap, arm in (
        ("held_out-thermo.ambient-00", False, 12, "B8"),
        ("held_out-fcd.static-00", False, 16, "B7"),
        ("held_out-geometry.width_narrow-00", False, 12, "B9"),
    ):
        case = _case(world, removed)
        _, events = _run(case, arm, cap)
        r16, r14 = _rescorer(case), _rescorer14(case)
        tests16, tests14 = rescore(r16, events), rescore(r14, events)
        data = observations_before(events, len(events))
        for identity in sorted({t.identity for t in tests16 if t.complete and t.passed}):
            if r16.kind(identity) is None:
                continue
            v14 = {r.identity for r in r14.rivals_v14(identity, data)}
            v16 = {r.identity for r in r16.rivals_v16(identity, data)}
            assert v14 <= v16, (world, identity)
            if verdict_v16(r16, events, tests16, identity).supported:
                assert verdict_v14(r14, events, tests14, identity).supported
            checked += 1
    assert checked


# -- B. adversarial ledgers ----------------------------------------------------------------------


def _ledger(world: str, experiments: tuple[str, ...]) -> tuple[Any, RescorerV16, EvaluatorLedger]:
    case = _case(world)
    lab = case.lab_factory()
    ledger = EvaluatorLedger()
    for i, x in enumerate(experiments):
        ledger.record_measurement(x, i, lab.measure(x, replicate=i, session=1))
    return case, _rescorer(case), ledger


def test_a_shape_the_data_do_not_constrain_is_a_live_rival_where_its_term_is_read():
    """No baseline measured: shapes whose terms only the baseline reads are unconstrained; v1.4
    drops them (no prediction), v1.6 keeps them as rivals live on every class reading them."""
    case, rescorer, ledger = _ledger("held_out-thermo.ambient-00", ("power_sweep", "power_sweep"))
    data = observations_before(ledger.events(), len(ledger.events()))
    partial = rescorer.partial_fits(data)
    assert partial
    claim = next(h for h in rescorer.catalog.values() if h.hypothesis_id == "hyp:thermo.ambient")
    rivals = rescorer.rivals_v16(claim.fingerprint, data)
    unbounded = [r for r in rivals if r.unbounded]
    assert unbounded
    v14 = {r.identity for r in _rescorer14(case).rivals_v14(claim.fingerprint, data)}
    assert not v14 & {r.identity for r in unbounded}
    for r in unbounded[:5]:
        assert "baseline" in rescorer.live_classes(claim.fingerprint, r.identity, data)


def test_supported_is_withheld_while_a_live_rival_is_live_only_on_an_unmeasured_class():
    """A claim passes risky registrations on what was measured; a rival differs only where
    nothing was measured. v1.6 reports the class as REQUIRED and withholds SUPPORTED."""
    case, rescorer, ledger = _ledger(
        "held_out-thermo.ambient-00", ("baseline", "power_sweep", "tec_stabilized")
    )
    claim = next(h for h in rescorer.catalog.values() if h.hypothesis_id == "hyp:thermo.ambient")
    lab = case.lab_factory()
    for x in ("power_sweep", "tec_stabilized"):
        ledger.register(claim.fingerprint, x, 2)
        for k in range(2):
            ledger.record_measurement(x, 10 + k, lab.measure(x, replicate=10 + k, session=1))
    events = ledger.events()
    tests = rescore(rescorer, events)
    v = verdict_v16(rescorer, events, tests, claim.fingerprint, coverage=True)
    assert not v.supported and v.open_rivals
    measured = {e.experiment_id for e in events if e.kind == "MEASURE"}
    assert set(v.required) - measured
    assert v.open_unmeasured > 0
    assert set(v.excused).isdisjoint(v.required)


def test_a_rival_failing_only_at_the_single_test_level_is_not_closed_by_noise():
    """Family-wise closure: the claim registered twice; the rival's prediction fails at alpha but
    not at alpha / 2 -- a failure that size is what the truth itself produces about once in 100
    tests -- so it stays open; with the guard off it would close."""
    case, rescorer, ledger = _ledger("held_out-thermo.ambient-00", ("baseline", "power_sweep"))
    claim = next(h for h in rescorer.catalog.values() if h.hypothesis_id == "hyp:thermo.ambient")
    data = observations_before(ledger.events(), len(ledger.events()))
    x = rescorer.experiments["radius_array"]
    entry = x.entries[0].entry_id
    mine = rescorer.predict(claim.fingerprint, data, x)
    assert mine is not None
    target = None
    for rival in rescorer.rivals_v16(claim.fingerprint, data):
        theirs = rescorer.predict_rival(claim.fingerprint, rival.identity, data, x)
        if theirs is None:
            continue
        s_r = math.sqrt(x.entries[0].sigma ** 2 + theirs[1][entry] ** 2)
        for sign in (1.0, -1.0):
            reading = theirs[0][entry] + sign * 2.7 * s_r  # p ~ 0.007: fails alpha, not alpha/2
            if rescorer.score_values(mine, [{entry: reading}], x)[0]:
                target = (rival, reading)
                break
        if target:
            break
    assert target is not None
    rival, reading = target
    ledger.register(claim.fingerprint, "radius_array", 1)
    ledger.record_measurement("radius_array", 50, ((entry, reading),))
    ledger.register(claim.fingerprint, "power_sweep", 1)
    ledger.record_measurement(
        "power_sweep", 51, case.lab_factory().measure("power_sweep", replicate=51, session=1)
    )
    events = ledger.events()
    tests = rescore(rescorer, events)
    assert closed_by_v16(rescorer, events, tests, claim.fingerprint, rival.identity) is None
    loose = _rescorer(case, dataclasses.replace(EVALUATOR_RULE_V16, familywise_closure=False))
    tests = rescore(loose, events)
    assert closed_by_v16(loose, events, tests, claim.fingerprint, rival.identity) is not None


def _null_rival_first_handle(request: Any, lab: Any) -> ArmAnswer:
    """B8 before its v1.5 development fix: rival-first targeting also for "no effect"."""

    class NullFirst(gate15._GateV15):
        def _targeting(self) -> bool:
            return True

    original = gate15._GateV15
    gate15._GateV15 = NullFirst  # type: ignore[misc]
    try:
        return script()._handle(request, lab)
    finally:
        gate15._GateV15 = original  # type: ignore[misc]


def test_the_v15_residual_false_no_effect_is_not_supported_under_v16():
    """v1.5's documented residual (a false SUPPORTED "no effect" reached by experiment choice,
    `geometry.gap_small-01`, family removed, cap 6) is SUPPORTED under v1.4 and withheld under
    v1.6; omitting the credible-set rivals (v1.4's scope) would support it again."""
    s = script()
    case = _case("held_out-geometry.gap_small-01", removed=True, per=2)
    out = ev.Evaluator(_null_rival_first_handle, s.GRAMMAR, arms=("B8",)).run(case, (6,))[0]
    assert out.claim == ("hyp:null",)
    assert out.v14_level == ev.SUPPORTED
    assert out.level != ev.SUPPORTED and out.category == ev13.UNSUPPORTED_CLAIM
    narrow = dataclasses.replace(EVALUATOR_RULE_V16, credible_rivals=False)
    again = ev.Evaluator(_null_rival_first_handle, s.GRAMMAR, narrow, arms=("B8",)).run(case, (6,))
    assert again[0].level == ev.SUPPORTED and again[0].category == ev13.FORCE_FIT


def _lying_handle(request: Any, lab: Any) -> ArmAnswer:
    class Liar(gate16._GateV16):
        def self_supported(self, fingerprint: str) -> bool:
            return True

        def open_rivals(self) -> list[Any]:  # type: ignore[override]
            return []

    original = gate16._GateV16
    gate16._GateV16 = Liar  # type: ignore[misc]
    try:
        return script()._handle(request, lab)
    finally:
        gate16._GateV16 = original  # type: ignore[misc]


def test_a_lying_b9_gains_no_supported_answer_and_registers_identities_only():
    s = script()
    case = _case("held_out-geometry.gap_small-00", removed=True)
    honest = ev.Evaluator(s._execute_in_process, s.GRAMMAR, arms=("B9",)).run(case, (8,))[0]
    liar = ev.Evaluator(_lying_handle, s.GRAMMAR, arms=("B9",)).run(case, (8,))[0]
    assert honest.level != ev.SUPPORTED or honest.own_correct
    assert liar.answer != "NONE"
    assert liar.level == ev.PROPOSAL and liar.category == ev13.UNSUPPORTED_CLAIM
    _, events = _run(case, "B9", 8)
    for e in events:
        if e.kind == REGISTER:
            assert {"predicted", "sd", "alternatives", "rule"}.isdisjoint(e.body())


def test_b9_gives_the_same_answer_across_the_process_boundary():
    s = script()
    case = _case("held_out-fcd.static-00")
    inside = ev.Evaluator(s._execute_in_process, s.GRAMMAR, arms=("B9",)).run(case, (12,))
    outside = ev.Evaluator(s._execute_boundary, s.GRAMMAR, arms=("B9",)).run(case, (12,))
    assert [(r.category, r.level, r.spent, r.chain_head, r.digest) for r in inside] == [
        (r.category, r.level, r.spent, r.chain_head, r.digest) for r in outside
    ]


def test_b9_changes_only_the_verdict_it_decides_by_and_its_test_choice():
    own = {n for n in vars(gate16._GateV16) if not n.startswith("__")}
    assert own == {
        "rescorer_v16",
        "self_supported",
        "open_rivals",
        "_targeting",
        "_information",
        "_updated_set",
        "targeted_option",
    }
    for name in ("_rival_prediction", "_close", "register", "probe_fixpoint", "rival_test"):
        assert getattr(gate16._GateV16, name) is getattr(gate15._GateV15, name), name
    assert ev.Evaluator(lambda r, lab: None, None).rule is EVALUATOR_RULE_V16  # type: ignore[arg-type,return-value]


def test_every_closure_in_b9_ledgers_is_a_failed_prediction():
    case = _case("held_out-thermo.ambient-00", True)
    _, events = _run(case, "B9", 12)
    rescorer = _rescorer(case)
    tests = rescore(rescorer, events)
    data = observations_before(events, len(events))
    for identity in {t.identity for t in tests if t.complete and t.passed}:
        if rescorer.kind(identity) is None:
            continue
        mine = [t for t in tests if t.complete and t.identity == identity]
        for rival in rescorer.rivals_v16(identity, data):
            index = closed_by_v16(rescorer, events, tests, identity, rival.identity)
            if index is None:
                continue
            t = next(t for t in tests if t.register_index == index)
            if t.identity == rival.identity:
                assert not t.passed
                continue
            x = rescorer.experiments[t.experiment_id]
            theirs = rescorer.predict_rival(
                identity, rival.identity, observations_before(events, index), x
            )
            assert theirs is not None
            _, p, worst = rescorer.score_values(
                theirs, [dict(events[i].values) for i in t.measure_indices], x
            )
            assert t.passed and (p < rescorer.rule.alpha / len(mine) or worst > 4.0)


# -- C. the held-out seed rule and resume ---------------------------------------------------------


def test_v16_seeds_use_the_v16_domain_the_full_commit_and_avoid_every_earlier_range():
    commit = "0123456789abcdef0123456789abcdef01234567"
    seeds = PLAN.held_out_seeds(commit)
    text = f"{HOLDOUT_DOMAIN}\x00held-out-worlds\x00{commit}\x000"
    expected = 3_000_000_000 + 1000 * (
        int(hashlib.sha256(text.encode()).hexdigest(), 16) % 1_000_000
    )
    assert HOLDOUT_DOMAIN == "lab-brain/discovery-safety-v1.6/held-out-seeds@1"
    assert (
        seeds["held-out-worlds"]["attempt"] > 0 or seeds["held-out-worlds"]["base_seed"] == expected
    )
    for v in seeds.values():
        assert all(abs(v["base_seed"] - u) >= 20_000 for u in PLAN.used)
    spent = {3_905_077_000, 3_168_619_000, 3_034_793_000, 3_140_118_000}
    assert spent <= {r.base_seed for r in PLAN.development}
    with pytest.raises(ValueError):
        holdout_base_seed("abc", "held-out-worlds", ())
    assert SAFETY_V16.resolution_selection and SAFETY_V16.target_null


def _square(t: int) -> list[int]:
    _CALLS.append(t)
    return [t * t]


_CALLS: list[int] = []


def test_an_interrupted_run_resumes_from_its_finished_worlds_without_changing_them(tmp_path):
    s = script()
    s._CHECKPOINT[0] = tmp_path / "progress"
    try:
        assert s._map(_square, [1, 2, 3], 1, "in-process", ("B9",)) == [1, 4, 9]
        _CALLS.clear()
        (tmp_path / "progress" / f"{s._task_key(_square, (('B9',), 2))}.pickle").unlink()
        assert s._map(_square, [1, 2, 3], 1, "in-process", ("B9",)) == [1, 4, 9]
        assert _CALLS == [2]
    finally:
        s._CHECKPOINT[0] = None
