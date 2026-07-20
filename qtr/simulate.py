"""Single-history integration and trajectory recording (guidelines section 25).

Runs a :class:`~qtr.world.World` forward to ``t_max`` and records a trajectory:
per-civilization time series of the key axes plus the full event log.  One call
is one *alternate history*; :mod:`qtr.montecarlo` runs many.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .world import World


@dataclass
class Trajectory:
    """Recorded output of one simulated history."""

    times: list = field(default_factory=list)
    cosmic_years: list = field(default_factory=list)  # deep-time year at each sample
    # per-civilization series keyed by cid -> {axis -> [values]}
    series: dict = field(default_factory=dict)
    events: list = field(default_factory=list)
    final: dict = field(default_factory=dict)
    params_seed: int = 0

    def civ_series(self, cid: int, axis: str) -> list:
        return self.series.get(cid, {}).get(axis, [])

    def event_counts(self) -> dict:
        counts: dict[str, int] = {}
        for e in self.events:
            counts[e["type"]] = counts.get(e["type"], 0) + 1
        return counts


_RECORDED_AXES = ("A", "E", "K", "Phi", "phi_level", "G", "I", "L", "N",
                  "stars", "aeon", "alive")


def run(world: World, *, record: bool = True) -> Trajectory:
    """Integrate ``world`` to ``t_max`` and return its :class:`Trajectory`."""
    p = world.params
    n_steps = int(round(p.sim.t_max / p.sim.dt))
    stride = max(1, p.sim.record_every)

    traj = Trajectory(params_seed=p.sim.seed)
    if record:
        for c in world.civs:
            traj.series[c.cid] = {ax: [] for ax in _RECORDED_AXES}

    def _record() -> None:
        traj.times.append(world.t)
        traj.cosmic_years.append(world.cosmic_year)
        for c in world.civs:
            s = traj.series[c.cid]
            s["A"].append(c.A)
            s["E"].append(c.E)
            s["K"].append(c.kardashev())
            s["Phi"].append(c.Phi)
            s["phi_level"].append(c.phi_level())
            s["G"].append(c.G)
            s["I"].append(c.I)
            s["L"].append(c.L)
            s["N"].append(c.N)
            s["stars"].append(len(c.nodes))
            s["aeon"].append(c.aeon)
            s["alive"].append(1.0 if c.alive else 0.0)

    if record:
        _record()
    for step in range(n_steps):
        world.step()
        if record and ((step + 1) % stride == 0):
            _record()

    traj.events = list(world.events)
    traj.final = world.snapshot()
    return traj
