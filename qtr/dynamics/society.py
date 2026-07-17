"""Closure dynamics for the R, C, I, M axes (guidelines section 5).

The state vector (guidelines section 5) includes resources ``R``, administrative
complexity ``C``, inequality ``I``, and military capacity ``M``, but the
guidelines give explicit ODEs only for the other axes.  These are *extrapolative*
closure dynamics (design rule 12: marked as such, not hidden): each axis relaxes
toward a target set by energy, territory, governance, and rival pressure.
"""

from __future__ import annotations

import math

from .. import mathx
from ..state import CivState


def _resource_target(civ: CivState, ctx) -> float:
    """Productive capacity target: rises with energy mastery and territory."""
    k = max(civ.kardashev(), 0.0)
    stars = len(civ.nodes)
    return 1.0 + 0.5 * k + 0.2 * math.log10(1.0 + stars)


def _complexity_target(civ: CivState, ctx) -> float:
    """Administrative complexity target: rises with territory and energy reach."""
    stars = len(civ.nodes)
    k = max(civ.kardashev(), 0.0)
    return 0.3 + 0.18 * math.log10(1.0 + stars) + 0.08 * k


def _inequality_target(civ: CivState, p) -> float:
    """Inequality target: complexity widens it, legitimacy narrows it (sec 13, 16)."""
    sp = p.society
    val = (0.2
           + sp.inequality_from_complexity * mathx.clamp(civ.C, 0.0, 3.0) / 3.0
           - sp.inequality_from_legitimacy * civ.legitimacy
           + 0.3 * (1.0 - civ.G))
    return mathx.clamp(val, 0.0, 1.0)


def _military_target(civ: CivState, ctx, p) -> float:
    """Militarization target: a fraction of resources, amplified by threat."""
    sp = p.society
    threat = ctx.rival_pressure(civ)
    frac = sp.military_base_frac + sp.military_threat_gain * (threat + civ.I)
    return frac * civ.R


def drift(civ: CivState, ctx, p) -> dict:
    """Relaxation drifts for R, C, I, M (guidelines section 5 axes)."""
    sp = p.society
    dR = sp.resource_relax * (_resource_target(civ, ctx) - civ.R) \
        - sp.resource_decay * civ.D * civ.R
    dC = sp.complexity_relax * (_complexity_target(civ, ctx) - civ.C)
    dI = sp.inequality_relax * (_inequality_target(civ, p) - civ.I)
    dM = sp.military_relax * (_military_target(civ, ctx, p) - civ.M)
    return {"R": dR, "C": dC, "I": dI, "M": dM}
