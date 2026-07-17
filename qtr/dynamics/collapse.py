"""Collapse and its aftermath (guidelines section 17).

Collapse is treated as *normal*, not exceptional (design rule 4).  Its hazard is
a proportional-hazards model:

    h_i(t) = h_0 * exp[ b1*C_i/R_i + b2*I_i + b3*U_i + b4*D_i
                        - b5*G_i - b6*R-script_i ]

with per-step probability ``1 - exp(-h_i dt)``.  After a collapse the state is
knocked down multiplicatively (guidelines section 17):

    A -> (1-chi_A)A,  E -> (1-chi_E)E,  Phi -> (1-chi_Phi)Phi,  G -> (1-chi_G)G

This module also carries the slow social bookkeeping the hazard reads from:
disruption ``D`` relaxing after shocks, unrest ``U`` fed by inequality, and
resilience ``R-script`` accumulating from stability and resources.
"""

from __future__ import annotations

import math

from .. import mathx
from ..lore import COLLAPSE_TYPES
from ..state import CivState


def hazard(civ: CivState, p) -> float:
    """Instantaneous collapse hazard ``h_i(t)`` (guidelines section 17)."""
    cp = p.collapse
    cr = civ.C / civ.R if civ.R > 1e-9 else civ.C / 1e-9
    arg = (cp.b1 * cr
           + cp.b2 * civ.I
           + cp.b3 * civ.U
           + cp.b4 * civ.D
           - cp.b5 * civ.G
           - cp.b6 * civ.resilience)
    return cp.h0 * mathx.safe_exp(arg)


def drift(civ: CivState, ctx, p) -> dict:
    """Slow relaxation of disruption, unrest, and resilience (guidelines sec 17)."""
    cp = p.collapse
    dD = -cp.disruption_relax * civ.D
    # Unrest is pushed up by inequality and by weak governance, and relaxes.
    unrest_pressure = cp.unrest_from_inequality * civ.I * (1.0 - civ.G)
    dU = unrest_pressure - cp.unrest_relax * civ.U
    # Resilience accumulates from stability and per-capita resources.
    target_res = mathx.logistic(2.0 * (civ.G - 0.5) + ctx.per_capita_resource(civ))
    dRes = 0.1 * (target_res - civ.resilience)
    return {"D": dD, "U": dU, "resilience": dRes}


def _collapse_type(civ: CivState, ctx, p, rng) -> str:
    """Pick a collapse flavour weighted by the dominant stressor (section 17)."""
    weights = {
        "political": 1.0 + 3.0 * (1.0 - civ.G),
        "industrial": 1.0 + 2.0 * civ.D,
        "demographic": 1.0 + 2.0 * civ.U,
        "ecological": 1.0,
        "informational": 1.0 + 2.0 * civ.C,
        "military": 1.0 + 3.0 * civ.M * civ.I,
        "field-network": 1.0 + 2.0 * max(civ.Phi - 2.0, 0.0),
        "species-level": 0.5,
        "aeonic": 0.3 + 2.0 * max(civ.Phi - 4.0, 0.0),
        "ontological": 0.2 + 2.0 * max(civ.Phi - 5.0, 0.0),
    }
    types = list(weights.keys())
    w = [weights[t] for t in types]
    return rng.choices(types, weights=w, k=1)[0]


def events(civ: CivState, ctx, p, rng, dt) -> list:
    """Sample a collapse and, if it fires, apply the aftermath (section 17)."""
    cp = p.collapse
    h = hazard(civ, p)
    if not rng.poisson_event(h, dt):
        return []

    ctype = _collapse_type(civ, ctx, p, rng)
    civ.A *= (1.0 - cp.chi_A)
    civ.E = max(1.0, civ.E * (1.0 - cp.chi_E))
    civ.Phi *= (1.0 - cp.chi_phi)
    civ.G *= (1.0 - cp.chi_G)
    # Collapse spikes disruption and unrest, and thins the population.
    civ.D = min(5.0, civ.D + 1.0)
    civ.U = min(1.0, civ.U + 0.3)
    civ.N *= (1.0 - 0.5 * cp.chi_E)
    civ.legitimacy *= 0.5
    civ.collapses += 1
    civ.last_collapse_type = ctype

    # A species-level or ontological collapse can end the civilization outright.
    if ctype in ("species-level", "ontological") and rng.bernoulli(0.35):
        civ.alive = False

    return [{
        "type": "collapse",
        "civ": civ.cid,
        "collapse_type": ctype,
        "hazard": h,
        "fatal": not civ.alive,
        "t": ctx.t,
    }]
