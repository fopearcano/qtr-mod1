"""Longevity and social access (guidelines section 13).

The state axis ``L`` is the civilization's longevity *technology* (biological
repair capability); it grows with knowledge and the rejuvenation paradigm.  The
*realized* lifespan of a social class ``s`` follows from a Gompertz-Makeham
mortality that ``L`` (and knowledge, and class access) suppresses:

    mu_s(a,t) = mu_0(a) * exp[-beta_A*A - beta_L*L - beta_X*X_s] + mu_acc
    S_s(a,t)  = exp(-integral_0^a mu_s(u,t) du)
    E[L_s]    = integral_0^inf S_s(a,t) da

This produces privileged millennial dynasties, class-based lifespan inequality,
and loss of longevity after collapse (guidelines section 13; design rule 9).
"""

from __future__ import annotations

import math

from .. import mathx
from ..state import CivState


def drift(civ: CivState, ctx, p) -> dict:
    """Evolution of the longevity axis ``L`` (bounded growth, eroded by ``D``).

    The rejuvenation paradigm sharply raises the achievable ceiling, opening the
    door to biological immortality without invulnerability (guidelines sec 13).
    """
    lp = p.longevity
    ceiling = 200.0
    if "Rejuvenation" in civ.unlocked:
        ceiling = 200000.0  # millennial dynasties become physically possible
    g_L = 0.05
    growth = g_L * mathx.safe_pow(civ.A, 0.2) * mathx.saturating(civ.L, ceiling)
    decay = 0.02 * civ.D * civ.L  # infrastructure collapse costs longevity
    return {"L": growth - decay}


def baseline_mortality(age: float, lp) -> float:
    """Gompertz-Makeham baseline hazard ``mu_0(a)`` (guidelines section 13).

    ``safe_exp`` keeps the Gompertz term finite at extreme ages (survival there
    is already ~0, so saturating the hazard is harmless).
    """
    return lp.makeham + lp.gompertz_a * mathx.safe_exp(lp.gompertz_b * age)


def mortality(age: float, civ: CivState, class_access: float, p) -> float:
    """Class- and time-dependent mortality ``mu_s(a,t)`` (guidelines section 13)."""
    lp = p.longevity
    suppression = mathx.safe_exp(
        -lp.beta_A * _norm_knowledge(civ)
        - lp.beta_L * _norm_longevity(civ)
        - lp.beta_X * class_access)
    return baseline_mortality(age, lp) * suppression + lp.mu_accident_floor


def _norm_knowledge(civ: CivState) -> float:
    """Knowledge on a saturating 0..~a-few scale so beta_A stays interpretable."""
    return math.log10(max(civ.A, 1.0))


def _norm_longevity(civ: CivState) -> float:
    return math.log10(max(civ.L, 1.0))


def survival_curve(civ: CivState, class_access: float, p):
    """Return ``(ages, S)`` -- the survival function ``S_s(a,t)`` sampled on a grid."""
    lp = p.longevity
    ages: list[float] = []
    surv: list[float] = []
    cum = 0.0
    a = 0.0
    step = lp.age_step
    while a <= lp.max_age:
        cum += mortality(a, civ, class_access, p) * step
        ages.append(a)
        surv.append(math.exp(-cum))
        a += step
    return ages, surv


def expected_lifespan(civ: CivState, class_access: float, p) -> float:
    """Expected lifespan ``E[L_s]`` = integral of the survival curve (section 13)."""
    lp = p.longevity
    _, surv = survival_curve(civ, class_access, p)
    return mathx.trapz(surv, lp.age_step)


def lifespans_by_class(civ: CivState, p) -> dict:
    """Expected lifespan per social class -- the inequality of longevity."""
    lp = p.longevity
    # Access is modulated by the civilization's inequality I: high inequality
    # widens the gap between elite and underclass access.
    out: dict[str, float] = {}
    for label, base_access in lp.classes:
        access = base_access * (1.0 - 0.5 * civ.I) if label != "elite" else base_access
        out[label] = expected_lifespan(civ, access, p)
    return out
