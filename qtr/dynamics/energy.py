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


def effective_ceiling(civ: CivState, p, availability: float = 1.0) -> float:
    """Energy ceiling ``E_max,i`` including territory and the cosmic ceiling.

    The paradigm-driven base ``civ.E_max`` covers a home system's energy regime.
    Reaching galactic energy (K~3) requires *territory* -- each controlled star
    system beyond the capital adds ``territory_energy_factor`` stellar-scale
    increments -- while the cosmological-engineering regimes (aeonic/chronal
    paradigms) lift the base itself toward K~4-5 (deep-time era diagram).

    ``availability`` (in ``(0, 1]``) is the cosmic free-energy ceiling of the
    current cosmological era (Stelliferous ~1, Degenerate/Black-Hole far lower;
    :mod:`qtr.deeptime.cosmos`): a dying universe caps what any civilization can
    command, which is what makes migration between conformal aeons worthwhile.
    """
    extra_stars = max(0, len(civ.nodes) - 1)
    territory = 1.0 + p.energy.territory_energy_factor * float(extra_stars)
    return civ.E_max * territory * max(availability, 1e-6)


def drift(civ: CivState, ctx, p) -> dict:
    """Continuous dE/dt (guidelines section 7)."""
    ep = p.energy
    availability = getattr(ctx, "cosmic_availability", 1.0)
    ceiling = effective_ceiling(civ, p, availability)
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
