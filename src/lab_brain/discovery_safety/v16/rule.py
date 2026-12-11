"""The evaluator's rule v1.6: credible prediction sets, live rivals, family-wise closure.

`RescorerV16` is v1.4's evaluator (`RescorerV14`: identities, predictions, alternatives, the pass
test and riskiness unchanged) with the v1.6 rival scope. Every input that decides SUPPORTED is
computed here from the evaluator's own ledger; nothing an arm computes is read.

CREDIBLE SET. For an identity R refitted to data D, the set of responses R can still give on an
experiment x: {mean + S u + B w + L v : |u| <= r_k, |w_i| <= 1, v free}, where

    S   the image of R's constrained parameter directions (covariance (X^T X)^-1 of the fit), at
        radius r_k = sqrt(chi-square_k quantile at `credible_level`) (the likelihood-ratio region)
    B   a catalog component the data do not constrain, over its declared domain (box)
    L   a grammar term direction the data do not constrain (no declared domain: unbounded)

LIVE RIVAL. R is live against A on x iff max over R's credible set of the separation from A's
prediction, in units sqrt(sigma^2 / max_runs + sd_A^2) per entry, is >= tau_risky. An unbounded
direction that x reads makes R live on x.

The rival set of A on D (`rivals_v16`): "no effect" while adequate (as v1.4); catalog hypotheses as
v1.4 (adequate, no more components, distinguishable by the engine's oracle over their declared
domains; for a grammar answer: live); every grammar shape adequate on D (including shapes some of
whose directions D does not constrain) that is live against A on some available experiment. For a
"no effect" answer A's prediction is exactly zero.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from functools import lru_cache, partial

from lab_brain.discovery.forward import fit
from lab_brain.discovery.model import NULL_HYPOTHESIS, ExperimentSpec, Hypothesis, Observation
from lab_brain.discovery.numerics import chi2_sf
from lab_brain.discovery_safety.v12.grammar import CandidateShape, FittedShape
from lab_brain.discovery_safety.v12.ledger import holm_rejections
from lab_brain.discovery_safety.v13.ledger import MEASURE, LedgerEvent, observations_before
from lab_brain.discovery_safety.v13.rule import (
    CATALOG,
    GRAMMAR,
    NULL,
    Prediction,
    RescoredTest,
    smallest_effect,
)
from lab_brain.discovery_safety.v14.rule import RescorerV14, Rival
from lab_brain.discovery_safety.v16.model import EVALUATOR_RULE_V16, EvaluatorRuleV16

_EPS = 1e-9
#: Boundary points used for the exact maximum over a two-dimensional credible ellipse.
_ANGLES = 128


@lru_cache(maxsize=16)
def chi2_quantile(dof: int, level: float) -> float:
    """x with P(chi-square(dof) <= x) = level (bisection on the repository's chi2_sf)."""
    lo, hi = 0.0, 10.0 * dof + 100.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if chi2_sf(mid, dof) > 1.0 - level:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


@dataclass(frozen=True)
class CredibleSet:
    """An identity's credible responses to ONE run of one experiment (see the module docstring).
    Columns are per-entry vectors in the experiment's entry order."""

    experiment_id: str
    entries: tuple[str, ...]
    mean: tuple[float, ...]
    ellipse: tuple[tuple[float, ...], ...]
    radius: float
    box: tuple[tuple[float, ...], ...] = ()
    line: tuple[tuple[float, ...], ...] = ()

    @property
    def unbounded(self) -> bool:
        return any(any(abs(v) > _EPS for v in col) for col in self.line)


def _norm2(v: Sequence[float]) -> float:
    return math.fsum(x * x for x in v)


def _ball_max(b: Sequence[float], cols: Sequence[Sequence[float]], r: float) -> float:
    """max over |u| <= r of |b + sum_j u_j cols_j| (exact for <= 2 columns, else an upper bound)."""
    if not cols or r <= 0.0:
        return math.sqrt(_norm2(b))
    if len(cols) == 1:
        c = cols[0]
        bc = math.fsum(x * y for x, y in zip(b, c, strict=True))
        return math.sqrt(_norm2(b) + r * r * _norm2(c) + 2.0 * r * abs(bc))
    if len(cols) == 2:
        c0, c1 = cols
        best = 0.0
        for i in range(_ANGLES):
            t = 2.0 * math.pi * i / _ANGLES
            a0, a1 = r * math.cos(t), r * math.sin(t)
            best = max(
                best, _norm2([x + a0 * y + a1 * z for x, y, z in zip(b, c0, c1, strict=True)])
            )
        # the grid misses the maximum by at most r^2 (dt^2 / 2) |M|^2 + r |b||M| dt^2 / 2
        dt = 2.0 * math.pi / _ANGLES
        m2 = _norm2(c0) + _norm2(c1)
        slack = (r * r * m2 + r * math.sqrt(_norm2(b) * m2)) * dt * dt / 2.0
        return math.sqrt(best + slack)
    return math.sqrt(_norm2(b)) + r * math.sqrt(math.fsum(_norm2(c) for c in cols))


def max_separation(
    s: CredibleSet, claim: Prediction, experiment: ExperimentSpec, runs: int
) -> float:
    """The largest separation of a response in the credible set from the claim's prediction, per
    entry in units sqrt(sigma^2 / runs + sd_claim^2) (inf when an unbounded direction is read)."""
    if s.unbounded:
        return math.inf
    scale = [
        math.sqrt(e.sigma**2 / runs + claim[1].get(e.entry_id, 0.0) ** 2)
        for e in experiment.entries
    ]
    b = [(m - claim[0].get(e, 0.0)) / sc for m, e, sc in zip(s.mean, s.entries, scale, strict=True)]
    cols = [[v / sc for v, sc in zip(c, scale, strict=True)] for c in s.ellipse]
    if not s.box:
        return _ball_max(b, cols, s.radius)
    boxes = [[v / sc for v, sc in zip(c, scale, strict=True)] for c in s.box]
    best = 0.0
    for corner in range(1 << len(boxes)):
        shifted = list(b)
        for i, col in enumerate(boxes):
            sign = 1.0 if corner >> i & 1 else -1.0
            shifted = [x + sign * y for x, y in zip(shifted, col, strict=True)]
        best = max(best, _ball_max(shifted, cols, s.radius))
    return best


def is_live(
    s: CredibleSet, claim: Prediction, experiment: ExperimentSpec, runs: int, tau: float
) -> bool:
    """max_separation(s, claim, experiment, runs) >= tau, deciding from cheap bounds first."""
    if s.unbounded:
        return True
    scale = [
        math.sqrt(e.sigma**2 / runs + claim[1].get(e.entry_id, 0.0) ** 2)
        for e in experiment.entries
    ]
    b = [(m - claim[0].get(e, 0.0)) / sc for m, e, sc in zip(s.mean, s.entries, scale, strict=True)]
    nb = math.sqrt(_norm2(b))
    cols = [math.sqrt(_norm2([v / sc for v, sc in zip(c, scale, strict=True)])) for c in s.ellipse]
    boxes = [math.sqrt(_norm2([v / sc for v, sc in zip(c, scale, strict=True)])) for c in s.box]
    upper = nb + s.radius * math.sqrt(math.fsum(c * c for c in cols)) + math.fsum(boxes)
    if upper < tau:
        return False
    if nb >= tau:
        return True
    return max_separation(s, claim, experiment, runs) >= tau


def _cholesky(cov: Sequence[Sequence[float]]) -> list[list[float]] | None:
    k = len(cov)
    low = [[0.0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i + 1):
            s = cov[i][j] - math.fsum(low[i][m] * low[j][m] for m in range(j))
            if i == j:
                if s <= 0.0:
                    return None
                low[i][j] = math.sqrt(s)
            else:
                low[i][j] = s / low[j][j]
    return low


def _sym_eigen(m: Sequence[Sequence[float]]) -> list[tuple[float, tuple[float, ...]]]:
    """Eigenpairs of a symmetric 1x1 or 2x2 matrix (largest first)."""
    if len(m) == 1:
        return [(m[0][0], (1.0,))]
    a, b, d = m[0][0], m[0][1], m[1][1]
    tr, det = a + d, a * d - b * b
    disc = math.sqrt(max(0.0, tr * tr / 4.0 - det))
    out: list[tuple[float, tuple[float, ...]]] = []
    for lam in (tr / 2.0 + disc, tr / 2.0 - disc):
        if abs(b) > _EPS * max(1.0, abs(a), abs(d)):
            v = (lam - d, b)
        elif abs(lam - a) <= abs(lam - d):
            v = (1.0, 0.0)
        else:
            v = (0.0, 1.0)
        n = math.hypot(*v)
        out.append((lam, (v[0] / n, v[1] / n)))
    return out


@dataclass(frozen=True)
class PartialFit:
    """A grammar shape fitted where the data constrain only some of its directions."""

    shape: CandidateShape
    theta: tuple[float, ...]
    #: Constrained directions (unit vectors in amplitude space) with their information.
    constrained: tuple[tuple[float, tuple[float, ...]], ...]
    #: Directions the data do not constrain.
    free: tuple[tuple[float, ...], ...]
    chi2: float
    p_value: float
    max_abs_z: float


@dataclass(frozen=True)
class RivalV16(Rival):
    #: Available experiments on which the rival is live against the answer.
    live_on: tuple[str, ...] = ()
    #: Whether some direction of the rival is unconstrained by the data.
    unbounded: bool = False


class RescorerV16(RescorerV14):
    """v1.4's evaluator with the v1.6 rival scope (credible sets, live rivals)."""

    def __init__(
        self,
        catalog_hypotheses: Sequence[Hypothesis],
        shapes: Sequence[CandidateShape],
        experiments: Mapping[str, ExperimentSpec],
        rule: EvaluatorRuleV16 = EVALUATOR_RULE_V16,
        distinguishable: Callable[[Hypothesis, Hypothesis], bool] | None = None,
        available: Sequence[str] = (),
    ) -> None:
        super().__init__(catalog_hypotheses, shapes, experiments, rule, distinguishable, available)
        self.rule_v16 = rule
        self._partials: dict[tuple[object, ...], tuple[PartialFit, ...]] = {}
        self._rivals16: dict[tuple[str, tuple[object, ...]], tuple[RivalV16, ...]] = {}
        self._sets: dict[tuple[str, tuple[object, ...], str], CredibleSet | None] = {}

    # -- fits -------------------------------------------------------------------------------------

    def radius(self, k: int) -> float:
        return math.sqrt(chi2_quantile(k, self.rule_v16.credible_level)) if k else 0.0

    def partial_fits(self, data: Sequence[Observation]) -> tuple[PartialFit, ...]:
        """Adequate grammar shapes the data do NOT fully constrain (v1.4's fit refuses them)."""
        key = self._key(data)
        cached = self._partials.get(key)
        if cached is not None:
            return cached
        r = self.rule
        scaled = [
            {
                e.entry_id: o.value(e.entry_id) / e.sigma
                for e in self.experiments[o.experiment_id].entries
            }
            for o in data
        ]
        yy = math.fsum(v * v for y in scaled for v in y.values())
        n_rows = sum(len(y) for y in scaled)
        out = []
        for shape in self.shapes.values():
            design = self._design(shape)
            k = len(shape.tables)
            xtx = [[0.0] * k for _ in range(k)]
            xty = [0.0] * k
            for o, y in zip(data, scaled, strict=True):
                for entry_id, v in design[o.experiment_id]:
                    yv = y[entry_id]
                    for i in range(k):
                        xty[i] += v[i] * yv
                        for j in range(k):
                            xtx[i][j] += v[i] * v[j]
            pairs = _sym_eigen(xtx)
            top = max(1.0, pairs[0][0])
            constrained = [(lam, v) for lam, v in pairs if lam > 1e-9 * top and lam > 1e-12]
            if len(constrained) == k:
                continue  # fully constrained: v1.4's fit
            free = tuple(v for lam, v in pairs if (lam, v) not in constrained)
            theta = [0.0] * k
            for lam, v in constrained:
                proj = math.fsum(v[i] * xty[i] for i in range(k)) / lam
                for i in range(k):
                    theta[i] += proj * v[i]
            chi2 = max(0.0, yy - math.fsum(t * b for t, b in zip(theta, xty, strict=True)))
            rank = len(constrained)
            p = chi2_sf(chi2, max(1, n_rows - rank)) if n_rows else 1.0
            worst = 0.0
            for o, y in zip(data, scaled, strict=True):
                rows = dict(design[o.experiment_id])
                for entry_id, yv in y.items():
                    coeffs = rows.get(entry_id)
                    pred = (
                        math.fsum(t * c for t, c in zip(theta, coeffs, strict=True))
                        if coeffs
                        else 0.0
                    )
                    worst = max(worst, abs(yv - pred))
            if p >= r.alpha_adequacy and worst <= r.z_adequacy:
                out.append(
                    PartialFit(shape, tuple(theta), tuple(constrained), free, chi2, p, worst)
                )
        result = tuple(out)
        self._partials[key] = result
        return result

    # -- credible sets --------------------------------------------------------------------------

    def _shape_columns(
        self, shape: CandidateShape, experiment: ExperimentSpec
    ) -> list[list[float]]:
        """Per entry, the shape's raw sensitivity per unit amplitude of each term."""
        tables = [{(e, n): c for e, n, c in t} for t in shape.tables]
        return [
            [t.get((experiment.experiment_id, e.entry_id), 0.0) for t in tables]
            for e in experiment.entries
        ]

    def _fitted_set(
        self, fitted: FittedShape | PartialFit, experiment: ExperimentSpec
    ) -> CredibleSet:
        rows = self._shape_columns(fitted.shape, experiment)
        k = len(fitted.shape.tables)
        mean = tuple(
            math.fsum(a * b for a, b in zip(fitted.theta, row, strict=True)) for row in rows
        )
        directions: list[tuple[float, ...]] = []
        line: list[tuple[float, ...]] = []
        if isinstance(fitted, FittedShape):
            low = _cholesky(fitted.covariance)
            if low is None:
                pairs = _sym_eigen(fitted.covariance)
                directions = [
                    tuple(math.sqrt(max(0.0, lam)) * x for x in v) for lam, v in pairs if lam > 0
                ]
            else:
                directions = [tuple(low[i][j] for i in range(k)) for j in range(k)]
        else:
            directions = [tuple(x / math.sqrt(lam) for x in v) for lam, v in fitted.constrained]
            for v in fitted.free:
                line.append(
                    tuple(math.fsum(c * x for c, x in zip(row, v, strict=True)) for row in rows)
                )
        ellipse = tuple(
            tuple(math.fsum(c * x for c, x in zip(row, d, strict=True)) for row in rows)
            for d in directions
        )
        return CredibleSet(
            experiment.experiment_id,
            tuple(e.entry_id for e in experiment.entries),
            mean,
            ellipse,
            self.radius(len(directions)),
            (),
            tuple(line),
        )

    def _catalog_set(
        self, h: Hypothesis, data: Sequence[Observation], experiment: ExperimentSpec
    ) -> CredibleSet:
        """A catalog hypothesis at its fit; constrained components over the credible ellipse,
        components the data do not read over their declared domain."""
        theta = fit(h, data, self.experiments).theta
        k = len(h.components)
        columns: list[list[float]] = [[] for _ in range(k)]
        for o in data:
            x = self.experiments[o.experiment_id]
            for entry in x.entries:
                for i, c in enumerate(h.components):
                    columns[i].append(c.coefficient(x.experiment_id, entry.entry_id) / entry.sigma)
        used = [i for i in range(k) if any(v != 0.0 for v in columns[i])]
        rows = [
            [c.coefficient(experiment.experiment_id, e.entry_id) for c in h.components]
            for e in experiment.entries
        ]
        mean = tuple(math.fsum(t * c for t, c in zip(theta, row, strict=True)) for row in rows)
        ellipse: list[tuple[float, ...]] = []
        if used:
            xtx = [
                [
                    math.fsum(a * b for a, b in zip(columns[i], columns[j], strict=True))
                    for j in used
                ]
                for i in used
            ]
            from lab_brain.discovery_safety.v12.grammar import _invert

            inverse = _invert(xtx)
            low = _cholesky(inverse) if inverse is not None else None
            if low is not None:
                for j in range(len(used)):
                    ellipse.append(
                        tuple(
                            math.fsum(row[used[i]] * low[i][j] for i in range(len(used)))
                            for row in rows
                        )
                    )
            else:
                for i in used:
                    c = h.components[i]
                    ellipse.append(tuple(row[i] * (c.upper - c.lower) / 2.0 for row in rows))
        box = tuple(
            tuple(row[i] * (h.components[i].upper - h.components[i].lower) / 2.0 for row in rows)
            for i in range(k)
            if i not in used
        )
        return CredibleSet(
            experiment.experiment_id,
            tuple(e.entry_id for e in experiment.entries),
            mean,
            tuple(ellipse),
            self.radius(len(ellipse)),
            box,
        )

    def credible_set(
        self, identity: str, data: Sequence[Observation], experiment: ExperimentSpec
    ) -> CredibleSet | None:
        """The identity's credible set for one run of `experiment` on `data` (None: unknown, or
        a grammar shape that is not adequate on the data)."""
        key = (identity, self._key(data), experiment.experiment_id)
        if key in self._sets:
            return self._sets[key]
        kind = self.kind(identity)
        out: CredibleSet | None = None
        if kind == NULL:
            z = tuple(0.0 for _ in experiment.entries)
            out = CredibleSet(
                experiment.experiment_id, tuple(e.entry_id for e in experiment.entries), z, (), 0.0
            )
        elif kind == CATALOG:
            out = self._catalog_set(self.catalog[identity], data, experiment)
        elif kind == GRAMMAR:
            fitted = self._fit_shape(self.shapes[identity], data)
            if fitted is not None:
                out = self._fitted_set(fitted, experiment)
            else:
                for p in self.partial_fits(data):
                    if p.shape.fingerprint == identity:
                        out = self._fitted_set(p, experiment)
                        break
        self._sets[key] = out
        return out

    def _live_on(
        self,
        sets: Callable[[ExperimentSpec], CredibleSet | None],
        mine: Mapping[str, Prediction],
        first_only: bool,
    ) -> tuple[str, ...]:
        runs = self.rule.max_runs
        out = []
        for x in self.available:
            experiment = self.experiments[x]
            s = sets(experiment)
            if s is None:
                continue
            if is_live(s, mine[x], experiment, runs, self.rule.tau_risky):
                out.append(x)
                if first_only:
                    break
        return tuple(out)

    # -- the rival set -------------------------------------------------------------------------

    def claim_predictions(
        self, identity: str, data: Sequence[Observation]
    ) -> dict[str, Prediction] | None:
        mine: dict[str, Prediction] = {}
        for x in self.available:
            p = self.predict(identity, data, self.experiments[x])
            if p is None:
                return None
            mine[x] = p
        return mine

    def rivals_v16(self, identity: str, data: Sequence[Observation]) -> tuple[RivalV16, ...]:
        """The v1.6 rival set of `identity` on `data` (live rivals; see the module docstring)."""
        key = (identity, self._key(data))
        cached = self._rivals16.get(key)
        if cached is not None:
            return cached
        if not self.rule_v16.credible_rivals:  # v1.4's scope (for the adversarial comparison)
            result = tuple(
                RivalV16(r.identity, r.label, r.kind, r.chi2)
                for r in self.rivals_v14(identity, data)
            )
            self._rivals16[key] = result
            return result
        kind = self.kind(identity)
        mine = self.claim_predictions(identity, data) if kind is not None else None
        if kind is None or mine is None:
            self._rivals16[key] = ()
            return ()
        v = self.viable(data)
        out: list[RivalV16] = []
        if kind != NULL and v.null:
            out.append(
                RivalV16(NULL_HYPOTHESIS.fingerprint, NULL_HYPOTHESIS.hypothesis_id, NULL, 0.0)
            )
        size = self.size(identity)
        claim = self.hypothesis(identity)
        for h in v.catalog:
            if h.fingerprint == identity or len(h.components) > size:
                continue
            if kind == NULL:
                if smallest_effect(h, next(iter(self.experiments.values()))) is None:
                    continue
                if self.distinguishable is not None and not self.distinguishable(
                    NULL_HYPOTHESIS, h
                ):
                    continue
                live: tuple[str, ...] = ()
            elif kind == CATALOG:
                assert claim is not None
                if self.distinguishable is not None and not self.distinguishable(claim, h):
                    continue
                live = ()
            else:
                live = self._live_on(partial(self._identity_set, h.fingerprint, data), mine, True)
                if not live:
                    continue
            out.append(
                RivalV16(
                    h.fingerprint,
                    h.hypothesis_id,
                    CATALOG,
                    fit(h, data, self.experiments).chi2,
                    live,
                )
            )
        if self.rule_v16.grammar_rivals:
            fits: list[FittedShape | PartialFit] = [*v.grammar, *self.partial_fits(data)]
            for fitted in fits:
                fp = fitted.shape.fingerprint
                if fp == identity:
                    continue
                live = self._live_on(partial(self._cached_set, fitted, data), mine, True)
                if live:
                    out.append(
                        RivalV16(
                            fp,
                            "grammar:" + fitted.shape.shape_id,
                            GRAMMAR,
                            fitted.chi2,
                            live,
                            isinstance(fitted, PartialFit),
                        )
                    )
        result = tuple(sorted(out, key=lambda r: (r.chi2, r.label)))
        self._rivals16[key] = result
        return result

    def _identity_set(
        self, identity: str, data: Sequence[Observation], e: ExperimentSpec
    ) -> CredibleSet | None:
        return self.credible_set(identity, data, e)

    def _cached_set(
        self, fitted: FittedShape | PartialFit, data: Sequence[Observation], e: ExperimentSpec
    ) -> CredibleSet:
        key = (fitted.shape.fingerprint, self._key(data), e.experiment_id)
        s = self._sets.get(key)
        if s is None:
            s = self._fitted_set(fitted, e)
            self._sets[key] = s
        return s

    def live_classes(
        self, identity: str, rival: str, data: Sequence[Observation]
    ) -> tuple[str, ...]:
        """Every available experiment on which `rival` is live against `identity` on `data`."""
        mine = self.claim_predictions(identity, data)
        if mine is None:
            return tuple(self.available)
        if self.kind(identity) in (NULL, CATALOG) and self.kind(rival) == CATALOG:
            # judged by the engine's oracle over the declared domains: every class it reads
            h = self.catalog[rival]
            return tuple(
                x
                for x in self.available
                if any(
                    c.coefficient(x, e.entry_id) != 0.0
                    for c in h.components
                    for e in self.experiments[x].entries
                )
            )
        if rival == NULL_HYPOTHESIS.fingerprint:
            return tuple(
                x
                for x in self.available
                if max_separation(
                    self.credible_set(rival, data, self.experiments[x]),  # type: ignore[arg-type]
                    mine[x],
                    self.experiments[x],
                    self.rule.max_runs,
                )
                >= self.rule.tau_risky
            )
        return self._live_on(lambda e: self.credible_set(rival, data, e), mine, False)

    def claim_adequate(self, identity: str, data: Sequence[Observation]) -> bool:
        kind = self.kind(identity)
        if kind == NULL:
            return self.viable(data).null
        if kind == CATALOG:
            return self.adequate(self.catalog[identity], data)
        if kind == GRAMMAR:
            return any(f.shape.fingerprint == identity for f in self.viable(data).grammar)
        return False


def _fails(
    rescorer: RescorerV16,
    theirs: Prediction,
    observed: Sequence[Mapping[str, float]],
    experiment: ExperimentSpec,
    alpha: float,
) -> bool:
    """The pass test at level `alpha` fails for the prediction on these runs."""
    _, p, worst = rescorer.score_values(theirs, observed, experiment)
    return p < alpha or worst > rescorer.rule.z_max


def closed_by_v16(
    rescorer: RescorerV16,
    events: Sequence[LedgerEvent],
    tests: Sequence[RescoredTest],
    identity: str,
    rival: str,
) -> int | None:
    """The register index of the first registration that closes `rival` for `identity` (None:
    open). (a) a passed complete registration of the identity on whose runs the rival's evaluator
    prediction (v1.4's `predict_rival`, on the data before the registration) fails the pass test at
    alpha / m, m = the identity's complete registrations; (b) Holm at family-wise alpha over the
    rival's OWN complete registrations rejects one (the index of its first failed one)."""
    rule = rescorer.rule_v16
    own = [t for t in tests if t.complete and t.identity == rival]
    if own and any(holm_rejections([t.p_value for t in own], rule.alpha)):
        first = next((t for t in own if not t.passed), own[0])
        return first.register_index
    mine = [t for t in tests if t.complete and t.identity == identity]
    alpha = rule.alpha / max(1, len(mine)) if rule.familywise_closure else rule.alpha
    for t in mine:
        if not t.passed:
            continue
        experiment = rescorer.experiments[t.experiment_id]
        data = observations_before(events, t.register_index)
        theirs = rescorer.predict_rival(identity, rival, data, experiment)
        if theirs is None:
            continue
        observed = [dict(events[i].values) for i in t.measure_indices]
        if _fails(rescorer, theirs, observed, experiment, alpha):
            return t.register_index
    return None


def open_rivals_v16(
    rescorer: RescorerV16,
    events: Sequence[LedgerEvent],
    tests: Sequence[RescoredTest],
    identity: str,
) -> list[RivalV16]:
    """Live rivals on ALL the recorded data that no registration closed (strongest first)."""
    data = observations_before(events, len(events))
    return [
        r
        for r in rescorer.rivals_v16(identity, data)
        if closed_by_v16(rescorer, events, tests, identity, r.identity) is None
    ]


@dataclass(frozen=True)
class VerdictV16:
    identity: str
    known: bool
    registered: bool
    risky_pass: bool
    holm_ok: bool
    adequate: bool
    predictable: bool
    open_rivals: tuple[str, ...]
    rivals_checked: bool = True
    #: Available classes some open rival is live on (the falsification coverage still owed).
    required: tuple[str, ...] = ()
    #: Available classes never measured and not required (no live rival distinguishes them).
    excused: tuple[str, ...] = ()
    #: Open rivals live only on classes never measured.
    open_unmeasured: int = 0

    @property
    def supported(self) -> bool:
        return (
            self.known
            and self.risky_pass
            and self.holm_ok
            and self.adequate
            and self.predictable
            and self.rivals_checked
            and not self.open_rivals
        )


def verdict_v16(
    rescorer: RescorerV16,
    events: Sequence[LedgerEvent],
    tests: Sequence[RescoredTest],
    identity: str,
    coverage: bool = False,
) -> VerdictV16:
    """The evaluator's v1.6 verdict on one answered identity. `coverage`: also compute the
    required / excused classes (for the report; it decides nothing)."""
    mine = [t for t in tests if t.identity == identity and t.complete]
    known = rescorer.kind(identity) is not None
    data = observations_before(events, len(events))
    risky_pass = any(t.passed and t.risky for t in mine)
    holm_ok = not any(holm_rejections([t.p_value for t in mine], rescorer.rule.alpha))
    adequate = (
        known and rescorer.claim_adequate(identity, data)
        if rescorer.rule_v16.claim_adequacy
        else known
    )
    predictable = known and rescorer.claim_predictions(identity, data) is not None
    checked = known and risky_pass and holm_ok and adequate and predictable
    rivals = open_rivals_v16(rescorer, events, tests, identity) if checked or coverage else []
    required: tuple[str, ...] = ()
    excused: tuple[str, ...] = ()
    unmeasured_only = 0
    if coverage and known:
        measured = {e.experiment_id for e in events if e.kind == MEASURE}
        need: set[str] = set()
        for r in rivals:
            on = rescorer.live_classes(identity, r.identity, data)
            need.update(on)
            if on and not set(on) & measured:
                unmeasured_only += 1
        required = tuple(x for x in rescorer.available if x in need)
        excused = tuple(x for x in rescorer.available if x not in measured and x not in need)
    return VerdictV16(
        identity,
        known,
        bool(mine),
        risky_pass,
        holm_ok,
        adequate,
        predictable,
        tuple(sorted(r.label for r in rivals)) if checked else (),
        checked,
        required,
        excused,
        unmeasured_only,
    )


__all__ = [
    "CredibleSet",
    "PartialFit",
    "RescorerV16",
    "RivalV16",
    "VerdictV16",
    "chi2_quantile",
    "closed_by_v16",
    "is_live",
    "max_separation",
    "open_rivals_v16",
    "verdict_v16",
]
