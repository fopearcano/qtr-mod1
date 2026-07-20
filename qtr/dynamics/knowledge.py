"""Scientific growth (guidelines section 6).

    dA_i/dt = eta_i * H_i^alpha * A_i^theta * (1 - A_i / A_max,z)
              - delta_A * D_i * A_i
              + J_i(t)

Progress is a succession of S-curves, never one unlimited exponential
(guidelines 6.1, design rule 1): the logistic ``(1 - A/A_max,z)`` term saturates
each paradigm ``z``, and stochastic paradigm jumps ``J_i(t)`` (guidelines 6.2)
raise the ceiling and inject a burst of knowledge to start the next curve.
"""

from __future__ import annotations

from .. import mathx
from ..lore import PARADIGMS
from ..state import CivState


def drift(civ: CivState, ctx, p) -> dict:
    """Continuous part of dA/dt (the jump term ``J`` is applied in :func:`events`)."""
    kp = p.knowledge
    growth = (kp.eta
              * mathx.safe_pow(civ.H, kp.alpha)
              * mathx.safe_pow(civ.A, kp.theta)
              * mathx.saturating(civ.A, civ.A_max))
    decay = kp.delta_A * civ.D * civ.A
    return {"A": growth - decay}


def readiness(civ: CivState, p) -> float:
    """How ripe the current paradigm is for a jump: a logistic in ``A/A_max``.

    Breakthroughs become likely only as knowledge saturates its paradigm
    ceiling (guidelines 6.1: maturation -> saturation -> new breakthrough).
    """
    kp = p.knowledge
    frac = civ.A / civ.A_max if civ.A_max > 0 else 0.0
    return mathx.logistic(kp.jump_readiness_gain * (frac - kp.breakthrough_readiness))


def _next_paradigm(civ: CivState):
    """The next locked paradigm whose prerequisites the civilization meets.

    Paradigms are climbed in list order; a paradigm can only be reached once the
    civilization's field mastery has reached its ``requires_phi`` rung.  This is
    what breaks the coastal -> deep -> aeonic -> chronal ladder into a genuine
    sequence and paces the deep ones into deep time.
    """
    for para in PARADIGMS:
        if para.name in civ.unlocked:
            continue
        if civ.Phi + 1e-9 < para.requires_phi:
            return None
        if civ.kardashev() + 1e-9 < para.requires_k:
            # the next rung needs more energy mastery than the civ commands yet;
            # it is not skipped, only deferred until energy catches up.
            return None
        return para
    return None


def events(civ: CivState, ctx, p, rng, dt) -> list:
    """Stochastic paradigm jumps ``J_i(t)`` (guidelines section 6.2).

    A jump unlocks the next paradigm, raises the knowledge and energy ceilings,
    lifts the field-mastery ceiling toward what the paradigm enables, and injects
    a burst ``Delta A`` -- launching the next S-curve.
    """
    kp = p.knowledge
    rate = kp.breakthrough_rate * readiness(civ, p)
    if not rng.poisson_event(rate, dt):
        return []
    para = _next_paradigm(civ)
    if para is None:
        return []

    a_before = civ.A_max
    delta_a = para.knowledge_gain * a_before
    civ.A_max = a_before * para.ceiling_multiplier
    # Deep breakthroughs open new energy *regimes* (fusion -> field extraction ->
    # galaxy-scale harvesting -> cosmological engineering), lifting E_max so the
    # Oceanic/Eonic/Chronal eras command the energy the era diagram assigns them.
    civ.E_max = civ.E_max * para.energy_multiplier
    civ.A += delta_a
    # (Field-mastery ceiling is derived from accumulated knowledge and the
    #  unlocked-paradigm ladder in qtr.dynamics.field_mastery.phi_ceiling.)
    civ.unlocked.add(para.name)
    civ.paradigm += 1
    civ.breakthroughs += 1
    return [{
        "type": "breakthrough",
        "civ": civ.cid,
        "paradigm": para.name,
        "delta_A": delta_a,
        "new_A_max": civ.A_max,
        "unlocks_phi": para.unlocks_phi,
        "t": ctx.t,
    }]
