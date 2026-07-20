"""The QTR kernel -- the deep-time framework driving the simulation engine.

The kernel binds the three layers of the deep-time model (:mod:`qtr.deeptime`)
to the stochastic engine (:mod:`qtr.world`):

* the **civilizational era ladder** (diagram 1) -- it classifies every recorded
  state into its era (Terrestrial .. Chronal) and traces the evolution level over
  cosmic time;
* the **cosmological substrate** (diagrams 2, 4, 5) -- the cosmic clock and
  free-energy ceiling already run inside :class:`qtr.world.World`;
* the **species spectrum** (diagram 3) -- it names who is doing the thinking.

It exposes single histories and ensembles annotated with era / cosmic / species
information, plus the data needed to redraw the era-ladder diagram, and a check
that the simulation's era timing matches the diagram's anchors.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import montecarlo, simulate
from .deeptime import cosmos, eras, species
from .params import Params
from .scenarios import build_world


@dataclass
class DeepTimeHistory:
    """One simulated history annotated with the deep-time framework."""

    trajectory: simulate.Trajectory
    # leading-civilization evolution level over cosmic time (the diagram curve)
    cosmic_years: list = field(default_factory=list)
    level: list = field(default_factory=list)          # max level_scalar across civs
    leader_k: list = field(default_factory=list)
    leader_phi: list = field(default_factory=list)
    era_first_reached: dict = field(default_factory=dict)  # era level -> cosmic year

    def final_era(self):
        civs = self.trajectory.final["civs"]
        best = max(civs, key=lambda c: c["level_scalar"])
        return eras.ERA_BY_LEVEL[best["era_level"]], best


def _leading_level_series(traj: simulate.Trajectory):
    """Leading civilization's level, K, and Phi at each recorded time.

    The leader is the living civilization with the deepest evolution level; its
    K and Phi are captured even when that level is exactly 1.0 (so the diagram
    never carries the sentinel of a never-updated leader).
    """
    n = len(traj.times)
    level = [1.0] * n
    lead_k = [-1.0] * n
    lead_phi = [0.0] * n
    for i in range(n):
        best_lv = None
        for cid, s in traj.series.items():
            if s["alive"][i] < 0.5:
                continue
            lv = eras.level_scalar(s["K"][i], s["Phi"][i])
            if best_lv is None or lv > best_lv:
                best_lv = lv
                level[i] = lv
                lead_k[i] = s["K"][i]
                lead_phi[i] = s["Phi"][i]
    return level, lead_k, lead_phi


class DeepTimeKernel:
    """High-level entry point: run the deep-time model over the QTR engine."""

    def __init__(self, params: Params | None = None, *, n_nodes: int = 400,
                 n_civs: int = 12) -> None:
        self.params = params or Params.default()
        self.n_nodes = n_nodes
        self.n_civs = n_civs

    # -- single history ------------------------------------------------------
    def run_history(self, seed: int = 0) -> DeepTimeHistory:
        world = build_world(self.params, seed=seed, n_nodes=self.n_nodes,
                            n_civs=self.n_civs)
        traj = simulate.run(world)
        level, lead_k, lead_phi = _leading_level_series(traj)

        first: dict[int, float] = {}
        for i, lv in enumerate(level):
            era = eras.ERA_BY_LEVEL[min(7, max(1, int(lv)))]
            if era.level not in first:
                first[era.level] = traj.cosmic_years[i]

        return DeepTimeHistory(
            trajectory=traj, cosmic_years=list(traj.cosmic_years), level=level,
            leader_k=lead_k, leader_phi=lead_phi, era_first_reached=first)

    # -- ensemble ------------------------------------------------------------
    def run_ensemble(self, n_runs: int = 24, base_seed: int = 0,
                     progress=None) -> montecarlo.Ensemble:
        return montecarlo.run_ensemble(
            self.params, n_runs=n_runs, base_seed=base_seed,
            n_nodes=self.n_nodes, n_civs=self.n_civs, progress=progress)

    # -- diagram data --------------------------------------------------------
    def diagram_series(self, history: DeepTimeHistory) -> dict:
        """Data to redraw the era-ladder diagram from a simulated history.

        Returns the leading civilization's evolution-level curve over cosmic
        time, alongside the diagram's era anchors -- so the simulation can be laid
        directly over the reference diagram.
        """
        return {
            "cosmic_years": history.cosmic_years,
            "level": history.level,
            "leader_k": history.leader_k,
            "leader_phi": history.leader_phi,
            "era_anchors": [(e.level, e.time_years, e.era_name) for e in eras.ERAS],
        }

    def alignment(self, history: DeepTimeHistory) -> list:
        """Compare when each era was first reached to the diagram's anchor times.

        Returns rows ``(era, anchor_years, simulated_years, log10_offset)`` -- how
        far, in decades of time, the simulated era timing sits from the diagram.
        """
        rows = []
        import math
        for era in eras.ERAS:
            sim = history.era_first_reached.get(era.level)
            if sim is None:
                rows.append((era.era_name, era.time_years, None, None))
            else:
                off = math.log10(max(sim, 1.0)) - math.log10(max(era.time_years, 1.0))
                rows.append((era.era_name, era.time_years, sim, off))
        return rows

    # -- framework tables (convenience) --------------------------------------
    @staticmethod
    def eras():
        return eras.ERAS

    @staticmethod
    def cosmic_eras():
        return cosmos.COSMIC_ERAS

    @staticmethod
    def species():
        return species.SPECIES

    @staticmethod
    def fates():
        return cosmos.FATES
