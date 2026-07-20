"""Monte-Carlo ensembles of alternate histories (guidelines sections 24-25).

The output of the model should be *probability distributions, not one
deterministic future* (guidelines section 24, design rule 5)::

    P(Phi >= 3 by t),   P(K >= 3 by t),   P(stable galactic empire at t)

This module runs many independent histories -- each a pure function of its seed
(see :mod:`qtr.rng`) -- and aggregates them onto a common time grid.  Runs are
independent, so an ensemble parallelizes trivially; the default implementation
is a simple sequential loop to stay dependency-free.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

from . import simulate
from .deeptime import eras
from .params import Params
from .scenarios import build_world

# thresholds that define the headline probability curves
_PHI_LEVELS = (1, 2, 3, 4, 5, 6)
_K_LEVELS = (1.0, 2.0, 3.0, 4.0, 5.0)

# "stable galactic empire" (guidelines section 24): a living civilization with
# galactic-scale energy, real territory, and functioning institutions.
_EMPIRE_MIN_K = 3.0
_EMPIRE_MIN_STARS = 20
_EMPIRE_MIN_G = 0.5


@dataclass
class Ensemble:
    """Aggregated results of a Monte-Carlo ensemble."""

    n_runs: int
    times: list = field(default_factory=list)
    # probability-over-time curves (fraction of runs meeting the condition)
    p_phi_ge: dict = field(default_factory=dict)   # level -> [P(t)]
    p_k_ge: dict = field(default_factory=dict)      # k -> [P(t)]
    p_stable_empire: list = field(default_factory=list)
    p_any_alive: list = field(default_factory=list)
    mean_max_phi: list = field(default_factory=list)
    mean_max_k: list = field(default_factory=list)
    # deep-time evolution level (1..7) frontier over time (diagram 1)
    mean_level: list = field(default_factory=list)   # mean deepest era across runs
    cosmic_years: list = field(default_factory=list) # ens.times mapped to cosmic yr
    # per-run final summaries
    runs: list = field(default_factory=list)

    # -- convenience queries -------------------------------------------------
    def prob_phi_ge_by_end(self, level: int) -> float:
        return self.p_phi_ge.get(level, [0.0])[-1]

    def prob_k_ge_by_end(self, k: float) -> float:
        return self.p_k_ge.get(k, [0.0])[-1]

    def survival_fraction(self) -> float:
        if not self.runs:
            return 0.0
        return sum(1 for r in self.runs if r["n_alive"] > 0) / len(self.runs)


def _run_metrics_over_time(traj: simulate.Trajectory) -> dict:
    """Per-recorded-time booleans/maxima for one history."""
    n = len(traj.times)
    max_phi = [0 for _ in range(n)]
    max_k = [-9.0 for _ in range(n)]
    max_level = [1.0 for _ in range(n)]
    empire = [0 for _ in range(n)]
    any_alive = [0 for _ in range(n)]
    for cid, s in traj.series.items():
        for i in range(n):
            alive = s["alive"][i] > 0.5
            if not alive:
                continue
            any_alive[i] = 1
            pl = int(s["phi_level"][i])
            if pl > max_phi[i]:
                max_phi[i] = pl
            k = s["K"][i]
            if k > max_k[i]:
                max_k[i] = k
            lvl = eras.level_scalar(k, s["Phi"][i])
            if lvl > max_level[i]:
                max_level[i] = lvl
            if (k >= _EMPIRE_MIN_K and s["stars"][i] >= _EMPIRE_MIN_STARS
                    and s["G"][i] >= _EMPIRE_MIN_G):
                empire[i] = 1
    return {"max_phi": max_phi, "max_k": max_k, "max_level": max_level,
            "empire": empire, "any_alive": any_alive}


def run_ensemble(params: Params | None = None, *, n_runs: int = 50,
                 base_seed: int = 0, n_nodes: int = 400, n_civs: int = 12,
                 progress=None) -> Ensemble:
    """Run ``n_runs`` histories and aggregate the headline probability curves.

    Each run uses seed ``base_seed + i`` so the whole ensemble is reproducible.
    ``progress`` is an optional callback ``progress(i, n_runs)``.
    """
    params = params or Params.default()

    times: list = []
    # running sums for once-reached-by-t probabilities (monotone within a run)
    sum_phi = {lvl: None for lvl in _PHI_LEVELS}
    sum_k = {k: None for k in _K_LEVELS}
    sum_empire = None
    sum_alive = None
    sum_maxphi = None
    sum_maxk = None
    sum_level = None
    runs: list = []

    for i in range(n_runs):
        p = replace(params, sim=replace(params.sim, seed=base_seed + i))
        world = build_world(p, n_nodes=n_nodes, n_civs=n_civs)
        traj = simulate.run(world)
        if not times:
            times = list(traj.times)
            n = len(times)
            for lvl in _PHI_LEVELS:
                sum_phi[lvl] = [0.0] * n
            for k in _K_LEVELS:
                sum_k[k] = [0.0] * n
            sum_empire = [0.0] * n
            sum_alive = [0.0] * n
            sum_maxphi = [0.0] * n
            sum_maxk = [0.0] * n
            sum_level = [0.0] * n

        m = _run_metrics_over_time(traj)
        n = len(times)
        # "by t" = ever reached at or before t (monotone non-decreasing)
        reached_phi = {lvl: False for lvl in _PHI_LEVELS}
        reached_k = {k: False for k in _K_LEVELS}
        for t_idx in range(n):
            for lvl in _PHI_LEVELS:
                if m["max_phi"][t_idx] >= lvl:
                    reached_phi[lvl] = True
                if reached_phi[lvl]:
                    sum_phi[lvl][t_idx] += 1.0
            for k in _K_LEVELS:
                if m["max_k"][t_idx] >= k:
                    reached_k[k] = True
                if reached_k[k]:
                    sum_k[k][t_idx] += 1.0
            sum_empire[t_idx] += m["empire"][t_idx]
            sum_alive[t_idx] += m["any_alive"][t_idx]
            # depth means are taken over *living* runs only, so all-dead
            # timesteps do not drag them down with sentinel values.
            if m["any_alive"][t_idx]:
                sum_maxphi[t_idx] += m["max_phi"][t_idx]
                sum_maxk[t_idx] += m["max_k"][t_idx]
                sum_level[t_idx] += m["max_level"][t_idx]

        runs.append(_final_summary(traj))
        if progress:
            progress(i + 1, n_runs)

    n = len(times)
    inv = 1.0 / n_runs if n_runs else 0.0
    ens = Ensemble(n_runs=n_runs, times=times)
    ens.p_phi_ge = {lvl: [v * inv for v in sum_phi[lvl]] for lvl in _PHI_LEVELS}
    ens.p_k_ge = {k: [v * inv for v in sum_k[k]] for k in _K_LEVELS}
    ens.p_stable_empire = [v * inv for v in sum_empire]
    ens.p_any_alive = [v * inv for v in sum_alive]

    def _mean_over_alive(sums):
        return [(s / a if a > 0 else 0.0) for s, a in zip(sums, sum_alive)]

    ens.mean_max_phi = _mean_over_alive(sum_maxphi)
    ens.mean_max_k = _mean_over_alive(sum_maxk)
    ens.mean_level = _mean_over_alive(sum_level)
    # map the model-time grid onto the deep-time cosmic axis (diagram 1)
    from .deeptime.cosmos import CosmicClock
    clock = CosmicClock(params.sim.t_max)
    ens.cosmic_years = [clock.years(t) for t in times]
    ens.runs = runs
    return ens


def _final_summary(traj: simulate.Trajectory) -> dict:
    civs = traj.final["civs"]
    alive = [c for c in civs if c["alive"]]
    return {
        "seed": traj.params_seed,
        "n_alive": len(alive),
        "max_phi": max((c["phi_level"] for c in civs), default=0),
        "max_k": max((c["K"] for c in civs), default=0.0),
        "total_collapses": sum(c["collapses"] for c in civs),
        "total_breakthroughs": sum(c["breakthroughs"] for c in civs),
        "max_aeon": max((c["aeon"] for c in civs), default=0),
        "event_counts": traj.event_counts(),
    }
