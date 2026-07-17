"""Small numerically-safe math helpers (pure standard library).

The model multiplies logistics, exponential hazards, and logistic gates that
can overflow ``math.exp`` for extreme states.  These helpers keep the engine
finite and well-behaved without pulling in numpy.
"""

from __future__ import annotations

import math

# Largest magnitude we let an exponent reach before saturating exp().
# math.exp(700) is ~1e304, comfortably below the float64 overflow at ~1.8e308.
_EXP_CLAMP = 700.0


def clamp(x: float, lo: float, hi: float) -> float:
    """Clamp ``x`` to the closed interval ``[lo, hi]``."""
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


def safe_exp(x: float) -> float:
    """``exp(x)`` with the argument clamped to avoid overflow/underflow."""
    return math.exp(clamp(x, -_EXP_CLAMP, _EXP_CLAMP))


def logistic(x: float) -> float:
    """Numerically stable logistic sigmoid ``sigma(x) = 1 / (1 + exp(-x))``.

    This is the gate function ``sigma`` of guidelines section 20
    (``P_gate``) and the general saturating nonlinearity of the model.
    """
    if x >= 0.0:
        z = safe_exp(-x)
        return 1.0 / (1.0 + z)
    z = safe_exp(x)
    return z / (1.0 + z)


def saturating(value: float, ceiling: float) -> float:
    """Logistic-style headroom factor ``(1 - value / ceiling)`` in ``[0, 1]``.

    Encodes the "no unlimited exponential" rule (guidelines 6.1, design rule
    1): growth slows to zero as a quantity approaches the ceiling of its
    current paradigm, and never pushes the quantity past it.
    """
    if ceiling <= 0.0:
        return 0.0
    return clamp(1.0 - value / ceiling, 0.0, 1.0)


def safe_pow(base: float, exponent: float) -> float:
    """``base ** exponent`` guarding against negative bases and 0**neg.

    Model quantities (knowledge, cognition, ...) are non-negative; a tiny
    floor keeps fractional powers real and finite.
    """
    if base <= 0.0:
        return 0.0
    try:
        return math.exp(clamp(exponent * math.log(base), -_EXP_CLAMP, _EXP_CLAMP))
    except (ValueError, OverflowError):  # pragma: no cover - defensive
        return 0.0


def trapz(values: list[float], dx: float) -> float:
    """Trapezoidal integral of evenly spaced ``values`` with spacing ``dx``.

    Used for survival integrals in the longevity model (guidelines section 13).
    """
    n = len(values)
    if n < 2 or dx <= 0.0:
        return 0.0
    total = 0.5 * (values[0] + values[-1])
    for i in range(1, n - 1):
        total += values[i]
    return total * dx


def mean(values) -> float:
    values = list(values)
    if not values:
        return 0.0
    return math.fsum(values) / len(values)


def quantile(values, q: float) -> float:
    """Linear-interpolated quantile of ``values`` (q in ``[0, 1]``)."""
    data = sorted(values)
    if not data:
        return 0.0
    if len(data) == 1:
        return data[0]
    pos = clamp(q, 0.0, 1.0) * (len(data) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return data[lo]
    frac = pos - lo
    return data[lo] * (1.0 - frac) + data[hi] * frac
