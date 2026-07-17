"""Energy evolution (guidelines section 7).

    dE_i/dt = g_E * A_i^mu * E_i * (1 - E_i / E_max,i) - lambda_E * E_i

A continuous Kardashev-like index (guidelines section 7) is

    K_i = (log10(E_i) - kappa_0) / delta_kappa

with K = 1 planetary, 2 stellar, 3 galactic, 4 cosmological, 5 aeonic.  Energy
mastery ``K`` is a *separate axis* from field mastery ``Phi`` (design rule 2):
this module only moves ``E``.  The ceiling ``E_max`` is raised by paradigm jumps
(see :mod:`qtr.dynamics.knowledge`), so energy too advances as successive
S-curves rather than one runaway exponential.
"""

from __future__ import annotations

import math

from .. import mathx
from ..state import CivState


def effective_ceiling(civ: CivState, p) -> float:
    """Energy ceiling ``E_max,i`` including harvestable territory.

    The paradigm-driven base ``civ.E_max`` (raised by fusion, field immersion,
    aeonic engineering, ...) covers a single system's Dyson-scale budget -- good
    for roughly planetary-to-stellar mastery (K <= 2).  Reaching galactic and
    cosmological energy (K = 3-5) requires *territory*: each controlled star
    system adds ``territory_energy_factor`` stellar-scale increments, so a
    Kardashev-III civilization must actually settle a galactic sector, and only
    a galaxy-spanning one nears cosmological energy (guidelines sections 7, 12;
    extrapolative layer).
    """
    stars = len(civ.nodes)
    return civ.E_max * (1.0 + p.energy.territory_energy_factor * float(stars))


def drift(civ: CivState, ctx, p) -> dict:
    """Continuous dE/dt (guidelines section 7)."""
    ep = p.energy
    ceiling = effective_ceiling(civ, p)
    growth = (ep.g_E
              * mathx.safe_pow(civ.A, ep.mu)
              * civ.E
              * mathx.saturating(civ.E, ceiling))
    loss = ep.lambda_E * civ.E
    return {"E": growth - loss}


def kardashev(e: float, p) -> float:
    """Continuous Kardashev index K from an energy budget ``e``."""
    ep = p.energy
    return (math.log10(max(e, 1.0)) - ep.kappa_0) / ep.delta_kappa
