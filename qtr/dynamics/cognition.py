"""Cognitive capacity (guidelines section 14).

    H_i(t) = h_b*N_b,i + h_p*N_p,i + h_a*N_a,i + h_c*N_c,i

summing baseline biological, enhanced/post-biological, artificial, and
collective/distributed minds.  Cognition is algebraic in the mind populations,
not an ODE, so this module recomputes ``H`` each step after evolving the mind
mix -- which shifts from purely biological toward artificial and collective
minds as the relevant paradigms (machine intelligence, field immersion, ...)
are unlocked.
"""

from __future__ import annotations

from .. import mathx
from ..state import CivState


def cognitive_capacity(civ: CivState, p) -> float:
    """Weighted sum of mind populations (guidelines section 14)."""
    cp = p.cognition
    return (cp.h_baseline * civ.N_baseline
            + cp.h_post * civ.N_post
            + cp.h_artificial * civ.N_artificial
            + cp.h_collective * civ.N_collective)


def update_minds(civ: CivState, ctx, p) -> None:
    """Evolve the mind mix from population and unlocked paradigms, then set ``H``.

    The baseline pool tracks total population ``N``.  Post-biological, artificial,
    and collective pools switch on as their enabling paradigms unlock and then
    grow with knowledge and field mastery -- the post-biological transition of
    guidelines section 14 and design rule 9.
    """
    n = max(civ.N, 0.0)
    civ.N_baseline = n

    # Fractions of the population (or its cognitive equivalent) that have moved
    # into each advanced substrate.  Gated by paradigm, scaled by knowledge.
    post_frac = 0.0
    art_frac = 0.0
    coll_frac = 0.0

    if "Rejuvenation" in civ.unlocked or "Field immersion" in civ.unlocked:
        post_frac = 0.4 * mathx.logistic(0.5 * (civ.A / max(civ.A_max, 1.0) * 10.0 - 3.0))
    if "Machine intelligence" in civ.unlocked:
        # Artificial minds can outnumber biological ones by orders of magnitude.
        art_frac = 5.0 * mathx.logistic(0.5 * (civ.A / max(civ.A_max, 1.0) * 10.0 - 2.0))
    if civ.Phi >= 3.0 or "Controlled entanglement" in civ.unlocked:
        coll_frac = 2.0 * mathx.logistic(0.5 * (civ.Phi - 2.0))

    civ.N_post = n * post_frac
    civ.N_artificial = n * art_frac
    civ.N_collective = n * coll_frac
    civ.H = cognitive_capacity(civ, p)
