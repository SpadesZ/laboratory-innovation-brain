"""The evaluator's rule v1.6, the B9 protocol, the plan, and the held-out seed rule.

WHAT v1.6 CHANGES, AND WHY (root cause: docs/reports/discovery-safety-v1.5.md §4.2-4.3; the v1.5
held-out ranges 3034793000 / 3140118000 were seen in round 6 and are SPENT development data now):

    rival scope     v1.4 held an answer A against a grammar shape R only when R's FITTED prediction
                    was >= tau_risky combined SD from A's on some available experiment, with R's own
                    predictive SD in the denominator. A rival the data barely constrain therefore
                    counts as "far from nothing": the wider its uncertainty, the LESS it was a
                    rival; and a shape whose term the data do not constrain at all predicted nothing
                    and was no rival. An arm could reach SUPPORTED without measuring where a wrong
                    answer would show (B8 `geometry.width_narrow-02`: the gap array never measured;
                    the index + coupling composition that expresses the truth was no rival).
                    v1.6: a rival's prediction is a SET -- every response of R whose parameters lie
                    in R's credible region on the data (likelihood-ratio region at
                    `credible_level`; directions the data do not constrain are unbounded for a
                    grammar shape, bounded by the declared domain for a catalog hypothesis). R is a
                    LIVE rival of A iff R is adequate on all the data and its credible set contains
                    a response >= tau_risky (noise sigma^2/max_runs plus A's own predictive
                    variance) from A's prediction on some available experiment. "No effect" is
                    held against every grammar shape in the same way (its credible set against
                    zero), not at the shape's fit
    closure         as v1.4, by a FAILED prediction only, with a family-wise guard: a rival's
                    evaluator prediction must fail on a passed registration of A at alpha / m (m =
                    A's complete registrations: the truth, if it is the rival, is checked m times),
                    or Holm over the rival's OWN complete registrations rejects one. A rival whose
                    prediction is unbounded on the tested experiment cannot be closed by that test
    claim adequacy  A itself must be adequate on ALL the recorded data (global test, as for rivals)
    coverage        no class is required by fiat. The evaluator reports, per verdict, which
                    available experiment classes a still-open rival is live on (REQUIRED) and which
                    unmeasured classes no live rival distinguishes from A (EXCUSED, with the reason
                    computed); a SUPPORTED verdict has no required class left

Everything else is v1.4's (identities, registrations, the evaluator's own predictions, the pass
test, risky, Holm over the claim's registrations, parsimony: a grammar shape is one cause).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any

from lab_brain.discovery.model import stable_digest
from lab_brain.discovery_safety.v12.model import DEVELOPMENT, SeedRange
from lab_brain.discovery_safety.v14.model import EvaluatorRuleV14
from lab_brain.discovery_safety.v15.model import PLAN as PLAN_V15
from lab_brain.discovery_safety.v15.model import SafetyProtocolV15


@dataclass(frozen=True)
class EvaluatorRuleV16(EvaluatorRuleV14):
    """v1.4's rule, plus (see the module docstring):

    credible_level      the likelihood-ratio level of a rival's credible parameter region (a
                        k-dimensional region at chi-square(k) quantile `credible_level`)
    credible_rivals     rivals are judged by their credible prediction SETS (live rivals)
    familywise_closure  closure by failed prediction at alpha / m; own refutation by Holm
    claim_adequacy      the answer must be adequate on all the recorded data
    """

    version: str = "1.6.0"
    credible_level: float = 0.99
    credible_rivals: bool = True
    familywise_closure: bool = True
    claim_adequacy: bool = True


EVALUATOR_RULE_V16 = EvaluatorRuleV16()


@dataclass(frozen=True)
class SafetyProtocolV16(SafetyProtocolV15):
    """B8's switches (v1.5), deciding by the v1.6 verdict, plus:

    resolution_selection  a test's value is the expected number of OPEN live rivals it RESOLVES
                          under the v1.6 rule if the claim is true: the probability that the
                          rival's prediction fails (closure) plus, for a rival live on the tested
                          experiment, whether the rival's credible set there shrinks below
                          tau_risky (certainty-equivalent update with the claim's prediction as
                          the expected reading), per unit cost
    target_null           rival-targeted tests also for a claim of "no effect" (v1.5 excluded it
                          because the v1.4 rule could be satisfied by experiment choice; v1.6
                          holds "no effect" against every shape's credible set)
    """

    version: str = "1.6.0"
    resolution_selection: bool = True
    target_null: bool = True
    min_expected_refutations: float = 0.5
    max_targeted_tests: int = 8


SAFETY_V16 = SafetyProtocolV16()


# -- the held-out seed rule -----------------------------------------------------------------------

#: The domain string of the held-out seed derivation (fixed before the design freeze).
HOLDOUT_DOMAIN = "lab-brain/discovery-safety-v1.6/held-out-seeds@1"
HELD_OUT_V16 = "HELD_OUT_FOR_V1_6"
HOLDOUT_ROLES = ("held-out-worlds", "benchmark-worlds")


def holdout_base_seed(
    commit: str, role: str, used: tuple[int, ...], first_attempt: int = 0
) -> tuple[int, int]:
    """(base seed, attempt) for `role`, derived from the design-freeze commit's FULL id:

        attempt k = first_attempt, first_attempt + 1, ...: digest = SHA-256(HOLDOUT_DOMAIN ||
        0x00 || role || 0x00 || commit || 0x00 || k (decimal)); base = 3_000_000_000 + 1000 *
        (int(digest) mod 1_000_000); the first attempt whose base lies at least 20_000 from every
        range in `used` is taken.

    v1.5's rule with the v1.6 domain."""
    if len(commit) != 40 or any(c not in "0123456789abcdef" for c in commit):
        raise ValueError("the held-out seeds are derived from a full 40-hex commit id")
    for attempt in range(first_attempt, first_attempt + 1000):
        text = f"{HOLDOUT_DOMAIN}\x00{role}\x00{commit}\x00{attempt}"
        digest = int(hashlib.sha256(text.encode("utf-8")).hexdigest(), 16)
        base = 3_000_000_000 + 1000 * (digest % 1_000_000)
        if all(abs(base - u) >= 20_000 for u in used):
            return base, attempt
    raise ValueError("no non-overlapping seed range found")  # pragma: no cover


@dataclass(frozen=True)
class EvaluationPlanV16:
    """Everything the v1.6 evaluation runs and how it is scored, declared before it runs (the
    pre-registration in docs/reports/discovery-safety-v1.6-preregistration.md restates it)."""

    plan_id: str = "lab-brain/discovery-safety-v1.6-evaluation"
    arms: tuple[tuple[str, str], ...] = (
        ("B4", "frozen engine + safety gate v1.1 (the current offline safety BASELINE)"),
        ("B7", "safety gate v1.4, unchanged"),
        ("B8", "safety gate v1.5 (rival-targeted experiment choice), unchanged"),
        ("B9", "safety gate v1.6 (selection by expected resolution of the credible rival set)"),
    )
    budgets: tuple[int, ...] = (6, 8, 10, 12, 16, 24, 48)
    scoring: str = (
        "sai35-candidate.5 classify_outcome+verified_evidence+assertion_status (61af6ef); "
        "evaluator-computed EvaluatorRuleV16 for every arm (EvaluatorRuleV14 level recorded beside)"
    )
    per_world_tolerance: int = 1
    bootstrap_resamples: int = 2000
    #: (Y, X): differences are Y - X, paired on identical worlds. B4 IS the v1.1 baseline.
    comparisons: tuple[tuple[str, str], ...] = (
        ("B9", "B8"),
        ("B9", "B7"),
        ("B9", "B4"),
        ("B8", "B7"),
    )
    primary: tuple[str, str] = ("B9", "B8")
    #: Credited = SUPPORTED and correct under the v1.6 rule (B7/B8 face-value answers do not change
    #: with the rule; what the rule changes is which of them are credited).
    primary_metric: str = "credited"
    primary_anchors: tuple[int, ...] = (12, 16, 24)
    held_out_per_class: int = 8
    benchmark_per_kind: int = 12
    #: Every range seen before v1.6 is development data now, including v1.5's held-out (3034793000)
    #: and benchmark (3140118000) ranges (SPENT: never again clean held-out evidence).
    development: tuple[SeedRange, ...] = (
        *PLAN_V15.development,
        SeedRange("v1.5 held-out worlds (seen in round 6, spent)", 3_034_793_000, 8, DEVELOPMENT),
        SeedRange("v1.5 benchmark worlds (seen in round 6, spent)", 3_140_118_000, 12, DEVELOPMENT),
    )
    seeds_used_before: tuple[int, ...] = (
        *PLAN_V15.seeds_used_before,
        3_034_793_000,
        3_140_118_000,
    )

    def __post_init__(self) -> None:
        if list(self.budgets) != sorted(set(self.budgets)):
            raise ValueError("caps increase")
        if not set(self.primary_anchors) <= set(self.budgets):
            raise ValueError("anchors are caps of the plan")

    @property
    def used(self) -> tuple[int, ...]:
        return tuple(sorted({*self.seeds_used_before, *(r.base_seed for r in self.development)}))

    def held_out_seeds(self, commit: str, first_attempt: int = 0) -> dict[str, dict[str, Any]]:
        out: dict[str, dict[str, Any]] = {}
        used = self.used
        for role in HOLDOUT_ROLES:
            base, attempt = holdout_base_seed(commit, role, used, first_attempt)
            out[role] = {"base_seed": base, "attempt": attempt}
            used = (*used, base)
        return out

    @property
    def digest(self) -> str:
        return stable_digest(self)


PLAN = EvaluationPlanV16()


__all__ = [
    "EVALUATOR_RULE_V16",
    "HELD_OUT_V16",
    "HOLDOUT_DOMAIN",
    "HOLDOUT_ROLES",
    "PLAN",
    "SAFETY_V16",
    "EvaluationPlanV16",
    "EvaluatorRuleV16",
    "SafetyProtocolV16",
    "holdout_base_seed",
]
