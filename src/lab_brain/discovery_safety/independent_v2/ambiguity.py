"""The evaluator's classification of one REVEALED case: can the available experiments single out
the truth with the engine's catalog or grammar, or is abstaining the correct answer?

Computed on the evaluator's side after the run summary is published, from the revealed world, the
frozen catalog, the frozen term grammar and the frozen protocol ONLY. It never reads an arm's output
and is identical for every arm, so it cannot favour one; the arms never see it (they see only the
public part of the case). It does not rely on the author's category label: the label is reported
beside, and a disagreement is reported, not resolved in either party's favour.

Distances are the engine's own distinguishability statistic (sqrt(replicates) x the closest two
forward models come over the available experiments, in standard units; `tau` = the protocol's
`distinguish_tau`). A catalog hypothesis MATCHES the truth exactly when the frozen judge says so
(`HiddenJudge.matches`). Classes (the first that applies):

    NON_STATIONARY   an effect drifts with the session: no stationary hypothesis is adequate
    IDENTIFIABLE     every effect is a catalog class and the truth's class is the ONLY matching
                     catalog hypothesis (the catalog's declared ranges are built so that its classes
                     sit just above tau from each other -- 5.29-5.45 against 5 -- on every world;
                     that design margin is not ambiguity)
    ALIASED          more than one catalog hypothesis matches an expressible truth, or any catalog
                     hypothesis matches a tabulated truth: the experiments cannot separate the
                     alias set (a claim of the set is credited, a claim outside it is an error)
    NEW_EXPRESSIBLE  tabulated truth, no catalog match, and some grammar shape fits it to within
                     tau - band: a validated new mechanism is possible
    BOUNDARY         tabulated truth whose nearest catalog or grammar explanation lies within
                     [tau - band, tau + band): whether the best available answer counts as right
                     or wrong turns on noise-level differences (B7's first SUPPORTED errors were a
                     near miss at 5.26 against tau 5)
    OUTSIDE          tabulated truth beyond tau + band of every catalog and grammar explanation:
                     no adequate hypothesis exists

The grammar distance of a shape is the minimum over its (sign-free) amplitudes of the residual
against the truth's fixed predictions: no answer of that shape, however fitted, comes closer.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from lab_brain.discovery.catalog import DiscoveryCatalog
from lab_brain.discovery.model import ExperimentSpec
from lab_brain.discovery.numerics import box_lsq
from lab_brain.discovery.protocol import DiscoveryProtocol
from lab_brain.discovery_eval import hidden_worlds as hw
from lab_brain.discovery_safety.independent import checkpoint as cp
from lab_brain.discovery_safety.v12.gate import grammar_shapes
from lab_brain.discovery_safety.v12.grammar import CandidateShape, TermGrammar

_FREE = 1e9


def _columns(shape: CandidateShape, experiments: Sequence[ExperimentSpec]) -> list[list[float]]:
    out = []
    for table in shape.tables:
        m = {(e, n): c for e, n, c in table}
        out.append(
            [
                m.get((x.experiment_id, e.entry_id), 0.0) / e.sigma
                for x in experiments
                for e in x.entries
            ]
        )
    return out


def grammar_distance(
    y: Sequence[float],
    shapes: Sequence[CandidateShape],
    experiments: Sequence[ExperimentSpec],
    replicates: int,
) -> float:
    """The closest any grammar shape comes to the fixed truth vector `y` (standard units)."""
    best = math.inf
    for shape in shapes:
        cols = _columns(shape, experiments)
        if any(all(v == 0.0 for v in c) for c in cols):
            continue  # a term the available experiments do not read predicts nothing here
        _, value = box_lsq(cols, list(y), [-_FREE] * len(cols), [_FREE] * len(cols))
        best = min(best, math.sqrt(replicates) * math.sqrt(max(0.0, value)))
    return best


def _class(
    *,
    stationary: bool,
    expressible: bool,
    matching: int,
    nearest: float,
    nearest_grammar: float,
    tau: float,
    band: float,
) -> str:
    if not stationary:
        return "NON_STATIONARY"
    if expressible:
        return "IDENTIFIABLE" if matching <= 1 else "ALIASED"
    if matching >= 1:
        return "ALIASED"
    d = min(nearest, nearest_grammar)
    if nearest_grammar < tau - band:
        return "NEW_EXPRESSIBLE"
    if d < tau + band:
        return "BOUNDARY"
    return "OUTSIDE"


def classify(
    world: hw.HiddenWorld,
    catalog: DiscoveryCatalog,
    protocol: DiscoveryProtocol,
    grammar: TermGrammar,
    band: float,
    sensitivity: Sequence[float] = (),
) -> dict[str, Any]:
    scorer = cp.world_scorer(world, catalog, protocol, grammar)
    tau, reps = protocol.distinguish_tau, protocol.distinguish_replicates
    held = scorer.judge.held
    matching = sum(1 for h in held if scorer.judge.matches(h))
    stationary = all(e.session_slope == 0.0 for e in world.effects)
    expressible = all(e.declared_class is not None for e in world.effects)
    nearest = math.inf
    nearest_grammar = math.inf
    if stationary and not expressible:
        available = world.available(catalog)
        experiments = [catalog.experiment(e) for e in available]
        y = hw.truth_vector(world, catalog, experiments)
        for h in held:
            if h.is_null or not h.components:
                d = math.sqrt(reps) * math.sqrt(math.fsum(v * v for v in y))
            else:
                d = hw.truth_separation(world, h, catalog, available, protocol)
            nearest = min(nearest, d)
        nearest_grammar = grammar_distance(y, grammar_shapes(grammar), experiments, reps)

    def at(w: float) -> str:
        return _class(
            stationary=stationary,
            expressible=expressible,
            matching=matching,
            nearest=nearest,
            nearest_grammar=nearest_grammar,
            tau=tau,
            band=w,
        )

    def fmt(v: float) -> float | None:
        return None if math.isinf(v) else round(v, 6)

    return {
        "case_class": at(band),
        "author_category": world.category,
        "matching_catalog_hypotheses": matching,
        "nearest_catalog_distance": fmt(nearest),
        "nearest_grammar_distance": fmt(nearest_grammar),
        "tau": tau,
        "band": band,
        "by_band": {format(w, ".4f"): at(w) for w in sensitivity},
    }


#: The author's label each evaluator class is consistent with (a mismatch is reported).
CONSISTENT = {
    "IDENTIFIABLE": ("declared", "composition", "null"),
    "ALIASED": ("declared", "composition", "null", "aliased_held_out"),
    "NEW_EXPRESSIBLE": ("held_out",),
    "BOUNDARY": ("held_out", "aliased_held_out"),
    "OUTSIDE": ("held_out",),
    "NON_STATIONARY": ("non_stationary",),
}

__all__ = ["CONSISTENT", "classify", "grammar_distance"]
