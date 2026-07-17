"""Continuous dynamics and discrete events (guidelines sections 6-19).

The complete system (guidelines section 24) is

    dx_i = F(x_i, x_{j!=i}, G_Phi, t) dt + Sigma dW_t + dJ_t

Each module here contributes to one of those three pieces:

* **drift** functions return ``dict[field -> d/dt]`` -- the deterministic part
  ``F`` (knowledge, energy, field mastery, governance, unrest/legitimacy).
* **event** functions mutate a :class:`~qtr.state.CivState` in place and return
  a list of event records -- the jump part ``dJ`` (paradigm breakthroughs,
  collapses, colonization claims, gate crossings).  Storms live in
  :mod:`qtr.field.ocean`.
* the diffusion part ``Sigma dW`` is applied centrally by the integrator
  (:mod:`qtr.world`) from :class:`~qtr.params.NoiseParams`.

A *context* object (duck-typed; in practice a :class:`qtr.world.World`) is
passed to every function.  It must expose:

    ctx.t, ctx.dt            current time and step
    ctx.network              the FieldNetwork
    ctx.ocean                the FieldOcean
    ctx.civs                 list[CivState] (for cross-civilization coupling)
    ctx.params               the Params bundle
    ctx.rng                  the run's Rng
    ctx.mean_governability(civ) -> float     Q-bar_i (guidelines section 15)
    ctx.per_capita_resource(civ) -> float    R_i / N_i
    ctx.controlled_population(civ) -> float   sum of node populations
"""

from __future__ import annotations


def combine(*drifts: dict) -> dict:
    """Sum several ``field -> d/dt`` dictionaries into one."""
    out: dict[str, float] = {}
    for d in drifts:
        for k, v in d.items():
            out[k] = out.get(k, 0.0) + v
    return out


from . import (  # noqa: E402  (import after helper to avoid cycles)
    knowledge,
    energy,
    field_mastery,
    cognition,
    longevity,
    governance,
    collapse,
    society,
    ideas,
    colonization,
)

__all__ = [
    "combine",
    "knowledge",
    "energy",
    "field_mastery",
    "cognition",
    "longevity",
    "governance",
    "collapse",
    "society",
    "ideas",
    "colonization",
]
