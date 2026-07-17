"""Evolution of ideas (guidelines section 19).

For idea-strain ``m`` in civilization ``i``:

    dp_im/dt = beta_m*p_im*(1 - p_im) - gamma_m*p_im
               + sum_j T_jim + zeta_im(t)

Logistic adoption, ideological decay, cross-civilization transmission weighted by
field proximity, and noise -- together permitting rediscovery, convergence,
ideological extinction, and independent reinvention (guidelines section 19).
Idea strains are stored on ``civ.ideas`` (a list of adoption levels in [0,1]).
"""

from __future__ import annotations

from .. import mathx
from ..state import CivState


def ensure_ideas(civ: CivState, p) -> None:
    """Initialize the idea vector if the civilization has none yet."""
    if len(civ.ideas) < p.ideas.n_ideas:
        civ.ideas = list(civ.ideas) + [0.0] * (p.ideas.n_ideas - len(civ.ideas))


def step(civ: CivState, ctx, p, rng, dt) -> None:
    """Integrate the civilization's idea vector one step in place (section 19)."""
    ip = p.ideas
    ensure_ideas(civ, p)
    n = ip.n_ideas

    # Cross-civilization transmission: field-proximity-weighted pull toward the
    # adoption levels of other civilizations (sum_j T_jim).
    inflow = [0.0] * n
    for other in ctx.civs:
        if other is civ or not other.alive:
            continue
        if len(other.ideas) < n:
            continue
        w = ctx.field_weight(civ, other)
        if w <= 0.0:
            continue
        for m in range(n):
            inflow[m] += ip.transmission * w * (other.ideas[m] - civ.ideas[m])

    for m in range(n):
        p_im = civ.ideas[m]
        logistic_term = ip.beta_m * p_im * (1.0 - p_im)
        decay_term = ip.gamma_m * p_im
        noise = ip.noise * rng.gauss(0.0, 1.0) * (dt ** 0.5)
        dp = (logistic_term - decay_term + inflow[m]) * dt + noise
        civ.ideas[m] = mathx.clamp(p_im + dp, 0.0, 1.0)


def seed_idea(civ: CivState, m: int, level: float, p) -> None:
    """Introduce (or reinforce) idea strain ``m`` at a given adoption ``level``."""
    ensure_ideas(civ, p)
    if 0 <= m < len(civ.ideas):
        civ.ideas[m] = mathx.clamp(max(civ.ideas[m], level), 0.0, 1.0)
