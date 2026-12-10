"""Exact small-sample statistics for rare events (standard library only, deterministic).

Why these and not a bootstrap: the safety endpoint counts false endorsements, which are rare (0-7 in
thousands of runs so far). A percentile bootstrap of a proportion with 0 events is the point [0, 0]
and with 1 event barely moves; it claims a precision the data do not have. The methods here are
valid at 0 events, and their coverage is checked EXACTLY by enumeration (`exact_coverage`) and by
simulation (`calibration.py`).

    binomial            pmf / cdf / sf from log-gamma; exact sums (`math.fsum`)
    clopper_pearson     exact (conservative) bounds: the upper bound for k of n at level alpha is
                        the p with P(K <= k | n, p) = alpha (one-sided). Guaranteed coverage >= 1 -
                        alpha for every p and n. At k = 0 it is 1 - alpha^(1/n) (~ 3/n at 95 %,
                        the rule of three)
    mid_p               the mid-p bound: P(K < k) + P(K = k)/2 = alpha. Closer to nominal on
                        average, NOT guaranteed (it dips below 1 - alpha for some p): reported
                        beside, never decisive
    beta                regularized incomplete beta (Lentz continued fraction) and its inverse:
                        used for the Bayesian beta-binomial posterior and as an independent check
                        of Clopper-Pearson (upper = Beta^-1(1 - alpha; k + 1, n - k))
    sign test           exact conditional test on discordant pairs (McNemar), two-sided, with mid-p
    planning            the smallest n for which k events still give an upper bound <= p_max; the
                        probability that the bound passes when the true rate is p
"""

from __future__ import annotations

import math
from collections.abc import Callable

_ITERATIONS = 200


def _r(x: float) -> float:
    return round(x, 6)


# -- the binomial ---------------------------------------------------------------------------------


def binom_logpmf(k: int, n: int, p: float) -> float:
    if not 0 <= k <= n:
        return -math.inf
    if p <= 0.0:
        return 0.0 if k == 0 else -math.inf
    if p >= 1.0:
        return 0.0 if k == n else -math.inf
    return (
        math.lgamma(n + 1)
        - math.lgamma(k + 1)
        - math.lgamma(n - k + 1)
        + k * math.log(p)
        + (n - k) * math.log1p(-p)
    )


def binom_pmf(k: int, n: int, p: float) -> float:
    value = binom_logpmf(k, n, p)
    return 0.0 if value == -math.inf else math.exp(value)


def binom_cdf(k: int, n: int, p: float) -> float:
    """P(K <= k)."""
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    return min(1.0, math.fsum(binom_pmf(j, n, p) for j in range(k + 1)))


def binom_sf(k: int, n: int, p: float) -> float:
    """P(K >= k)."""
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    return min(1.0, math.fsum(binom_pmf(j, n, p) for j in range(k, n + 1)))


def _bisect(f: Callable[[float], float], lo: float, hi: float) -> float:
    """The root of a function that is >= 0 at lo and < 0 at hi (monotone in between)."""
    for _ in range(_ITERATIONS):
        mid = (lo + hi) / 2
        if mid in (lo, hi):
            break
        if f(mid) >= 0:
            lo = mid
        else:
            hi = mid
    return lo


def _check(k: int, n: int, alpha: float) -> None:
    if n < 1 or not 0 <= k <= n:
        raise ValueError(f"need 0 <= k <= n and n >= 1, got k={k}, n={n}")
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha is in (0, 1)")


# -- Clopper-Pearson and mid-p --------------------------------------------------------------------


def cp_upper(k: int, n: int, alpha: float = 0.05) -> float:
    """One-sided exact upper bound at confidence 1 - alpha."""
    _check(k, n, alpha)
    if k == n:
        return 1.0
    if k == 0:
        return 1.0 - alpha ** (1.0 / n)
    return _bisect(lambda p: binom_cdf(k, n, p) - alpha, 0.0, 1.0)


def cp_lower(k: int, n: int, alpha: float = 0.05) -> float:
    """One-sided exact lower bound at confidence 1 - alpha."""
    _check(k, n, alpha)
    if k == 0:
        return 0.0
    if k == n:
        return alpha ** (1.0 / n)
    return _bisect(lambda p: alpha - binom_sf(k, n, p), 0.0, 1.0)


def cp_interval(k: int, n: int, confidence: float = 0.95) -> tuple[float, float]:
    """Two-sided exact interval (alpha / 2 in each tail)."""
    a = (1.0 - confidence) / 2
    return cp_lower(k, n, a), cp_upper(k, n, a)


def midp_upper(k: int, n: int, alpha: float = 0.05) -> float:
    """One-sided mid-p upper bound: P(K < k) + P(K = k) / 2 = alpha."""
    _check(k, n, alpha)
    if k == n:
        return 1.0
    return _bisect(
        lambda p: binom_cdf(k - 1, n, p) + binom_pmf(k, n, p) / 2 - alpha, 0.0, 1.0
    )


def midp_lower(k: int, n: int, alpha: float = 0.05) -> float:
    _check(k, n, alpha)
    if k == 0:
        return 0.0
    return _bisect(
        lambda p: alpha - (binom_sf(k + 1, n, p) + binom_pmf(k, n, p) / 2), 0.0, 1.0
    )


def wilson_upper(k: int, n: int, alpha: float = 0.05) -> float:
    """One-sided Wilson score upper bound (an approximation; reported in the calibration only)."""
    _check(k, n, alpha)
    z = normal_ppf(1.0 - alpha)
    p = k / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return min(1.0, centre + half)


def normal_ppf(q: float) -> float:
    """Inverse standard normal CDF by bisection on erfc (exact to double precision)."""
    if not 0.0 < q < 1.0:
        raise ValueError("q is in (0, 1)")
    return _bisect(lambda x: q - 0.5 * math.erfc(-x / math.sqrt(2)), -40.0, 40.0)


def rule_of_three(n: int) -> float:
    return 3.0 / n


# -- the beta function ----------------------------------------------------------------------------


def _betacf(a: float, b: float, x: float) -> float:
    """The continued fraction of the incomplete beta function (modified Lentz)."""
    tiny = 1e-300

    def guard(v: float) -> float:
        return v if abs(v) > tiny else tiny

    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 / guard(1.0 - qab * x / qap)
    h = d
    for m in range(1, 10_000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 / guard(1.0 + aa * d)
        c = guard(1.0 + aa / c)
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 / guard(1.0 + aa * d)
        c = guard(1.0 + aa / c)
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return h


def beta_cdf(x: float, a: float, b: float) -> float:
    """The regularized incomplete beta function I_x(a, b)."""
    if a <= 0 or b <= 0:
        raise ValueError("beta parameters are positive")
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def beta_ppf(q: float, a: float, b: float) -> float:
    if not 0.0 < q < 1.0:
        raise ValueError("q is in (0, 1)")
    return _bisect(lambda x: q - beta_cdf(x, a, b), 0.0, 1.0)


def beta_posterior(
    k: int, n: int, prior: tuple[float, float], p_max: float, credibility: float = 0.95
) -> dict[str, float]:
    """Beta-binomial posterior of a rate: mean, the one-sided upper credible bound and the
    posterior probability that the rate is at most `p_max`."""
    a, b = prior[0] + k, prior[1] + n - k
    return {
        "posterior_a": _r(a),
        "posterior_b": _r(b),
        "mean": _r(a / (a + b)),
        "upper": _r(beta_ppf(credibility, a, b)),
        "p_at_most_p_max": _r(beta_cdf(p_max, a, b)),
    }


# -- paired, conditional ------------------------------------------------------------------------


def sign_test(b: int, c: int) -> dict[str, float]:
    """Exact two-sided sign (McNemar) test on b and c discordant pairs, and its mid-p."""
    m = b + c
    if m == 0:
        return {"p": 1.0, "mid_p": 1.0}
    k = min(b, c)
    tail = math.fsum(math.comb(m, i) for i in range(k + 1)) / 2**m
    point = math.comb(m, k) / 2**m
    return {"p": _r(min(1.0, 2.0 * tail)), "mid_p": _r(min(1.0, 2.0 * (tail - point / 2)))}


# -- planning -------------------------------------------------------------------------------------


def smallest_n(p_max: float, events: int = 0, alpha: float = 0.05, limit: int = 100_000) -> int:
    """The smallest number of cases for which `events` false endorsements still give an exact
    one-sided upper bound <= p_max (events = 0: ceil(ln alpha / ln(1 - p_max)))."""
    if not 0.0 < p_max < 1.0:
        raise ValueError("p_max is in (0, 1)")
    if events == 0:
        n = math.ceil(math.log(alpha) / math.log1p(-p_max))
        while n > 1 and cp_upper(0, n - 1, alpha) <= p_max:
            n -= 1
        while cp_upper(0, n, alpha) > p_max:
            n += 1
        return n
    lo, hi = events + 1, events + 2
    while cp_upper(events, hi, alpha) > p_max:
        hi *= 2
        if hi > limit:
            raise ValueError("n beyond the planning limit")
    while lo < hi:
        mid = (lo + hi) // 2
        if cp_upper(events, mid, alpha) <= p_max:
            hi = mid
        else:
            lo = mid + 1
    return lo


def allowed_events(n: int, p_max: float, alpha: float = 0.05) -> int:
    """The largest k with an exact upper bound <= p_max for n cases (-1: not even zero)."""
    k = -1
    while k + 1 <= n and cp_upper(k + 1, n, alpha) <= p_max:
        k += 1
    return k


def pass_probability(n: int, p_true: float, p_max: float, alpha: float = 0.05) -> float:
    """P(the exact upper bound is <= p_max) when the true rate is p_true: exact."""
    k = allowed_events(n, p_max, alpha)
    return 0.0 if k < 0 else binom_cdf(k, n, p_true)


def exact_coverage(n: int, p: float, bound: Callable[[int, int], float]) -> float:
    """P(p <= bound(K, n)) for K ~ Binomial(n, p): the exact coverage of a one-sided upper bound."""
    return min(1.0, math.fsum(binom_pmf(k, n, p) for k in range(n + 1) if p <= bound(k, n)))


__all__ = [
    "allowed_events",
    "beta_cdf",
    "beta_posterior",
    "beta_ppf",
    "binom_cdf",
    "binom_logpmf",
    "binom_pmf",
    "binom_sf",
    "cp_interval",
    "cp_lower",
    "cp_upper",
    "exact_coverage",
    "midp_lower",
    "midp_upper",
    "normal_ppf",
    "pass_probability",
    "rule_of_three",
    "sign_test",
    "smallest_n",
    "wilson_upper",
]
