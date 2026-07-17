"""Field-mastery evolution (guidelines section 8).

    dPhi_i/dt = g_Phi * A_i^nu * H_i^xi * (1 - Phi_i / Phi_max,z)
                - delta_Phi * D_i * Phi_i
                + J_Phi,i(t)

Field mastery (mastery of the quantum-field ocean, axes Phi_0..Phi_6) is a
*separate axis* from energy mastery ``K`` (design rule 2).  Knowledge ``A`` and
cognition ``H`` drive it; disruption ``D`` erodes it; and rare field-mastery
jumps ``J_Phi`` mark the crossings between navigational eras (coastal -> deep
-> aeonic -> chronal).
"""

from __future__ import annotations

import math

from .. import mathx
from ..lore import PARADIGMS
from ..state import CivState


def phi_support_from_knowledge(a: float, fp) -> float:
    """Field-mastery ceiling that accumulated knowledge ``A`` can sustain.

    Each Phi level costs ``phi_decades_per_level`` decades of knowledge, so deep
    (Phi_3), aeonic (Phi_4-5), and chronal (Phi_6) mastery only become reachable
    deep in a civilization's knowledge history (guidelines sections 8, 27).
    """
    lv = (math.log10(max(a, 1.0)) - math.log10(fp.phi_a_ref)) \
        / max(fp.phi_decades_per_level, 1e-6)
    return mathx.clamp(lv, 0.0, 6.0)


def paradigm_cap(civ: CivState) -> float:
    """Field-mastery ceiling the unlocked paradigm ladder allows.

    Each unlocked paradigm opens the rung one above what it enables, so mastery
    climbs the coastal -> deep -> aeonic -> chronal ladder in narrative order.
    """
    reach = 1.0  # Phi_0-Phi_1 (observation, basic entanglement) are always open
    for para in PARADIGMS:
        if para.name in civ.unlocked:
            reach = max(reach, float(para.unlocks_phi))
    return min(6.0, reach)


def phi_ceiling(civ: CivState, p) -> float:
    """The reachable field mastery, capped by the unlocked-paradigm ladder.

    A civilization can only climb as deep as its breakthroughs have opened the
    way (``paradigm_cap``).  Knowledge does not impose a *second* hard ceiling
    (that would deadlock the ladder, since deep paradigms in turn require deep
    mastery); instead knowledge paces mastery through the ``A^nu`` driver in
    :func:`drift`, and the paradigm ladder only advances once mastery has
    reached each rung (see :func:`qtr.dynamics.knowledge.events`).  The two
    therefore climb together, coastal -> deep -> aeonic -> chronal.
    """
    return paradigm_cap(civ)


def drift(civ: CivState, ctx, p) -> dict:
    """Continuous part of dPhi/dt (jumps ``J_Phi`` are applied in :func:`events`)."""
    fp = p.field_mastery
    ceiling = phi_ceiling(civ, p)
    civ.Phi_max = ceiling  # keep the reported ceiling in sync for diagnostics
    growth = (fp.g_phi
              * mathx.safe_pow(civ.A, fp.nu)
              * mathx.safe_pow(civ.H, fp.xi)
              * mathx.saturating(civ.Phi, ceiling))
    decay = fp.delta_phi * civ.D * civ.Phi
    return {"Phi": growth - decay}


def _highest_reachable_phi(civ: CivState, p) -> int:
    """The deepest field-mastery level currently reachable (integer floor)."""
    return int(math.floor(phi_ceiling(civ, p)))


def events(civ: CivState, ctx, p, rng, dt) -> list:
    """Field-mastery jumps ``J_Phi,i(t)`` (guidelines section 8).

    When a civilization has the knowledge and cognition to support a deeper
    navigational era but has not yet climbed to it, a rare jump nudges ``Phi``
    upward -- the discrete transition from, say, coastal to deep-field sailing.
    """
    fp = p.field_mastery
    target = _highest_reachable_phi(civ, p)
    if civ.Phi >= target:
        return []
    # Enough accumulated knowledge and cognition to support the next level?
    next_level = civ.phi_level() + 1
    if civ.A < fp.knowledge_gate * next_level:
        return []
    if civ.H < fp.cognition_gate * next_level:
        return []
    if not rng.poisson_event(fp.breakthrough_rate, dt):
        return []
    step = min(0.5, target - civ.Phi)
    civ.Phi = min(civ.Phi_max, civ.Phi + step)
    return [{
        "type": "field_jump",
        "civ": civ.cid,
        "delta_Phi": step,
        "new_Phi": civ.Phi,
        "level": civ.phi_level(),
        "t": ctx.t,
    }]
