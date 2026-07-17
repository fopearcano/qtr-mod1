"""The field ocean's geometry and weather (guidelines section 9).

The effective refractive index ``n_Phi`` behaves like an optical index over
the field graph (guidelines section 9):

    Low       favorable current
    Moderate  normal navigable field
    High      turbulence
    Divergent topological barrier
    Near zero extremely short field route

Field geography changes over time -- seasons, storms, currents, chokepoints,
and moving political frontiers (guidelines section 9).  This module gives every
field edge a slowly varying seasonal current plus transient storms drawn from a
Poisson process, then reports the geodesic field distances those indices imply.
"""

from __future__ import annotations

import math

from ..lore import HAZARD_SPINE
from ..params import FieldOceanParams
from ..rng import Rng
from .network import Edge, FieldNetwork


class FieldOcean:
    """Time-varying weather over a :class:`FieldNetwork`'s field edges."""

    def __init__(self, net: FieldNetwork, params: FieldOceanParams,
                 rng: Rng) -> None:
        self.net = net
        self.p = params
        self.rng = rng
        # Give each forward edge a persistent baseline current and phase, plus a
        # transient storm level.  Channels tend to run favorable (low index).
        for e in net.edges:
            favor = 0.5 if e.is_channel else 1.0
            e.current = favor * max(0.05, params.base_index
                                    + rng.gauss(0.0, params.current_strength))
            e.phase = rng.uniform(0.0, 2.0 * math.pi)
            e.storm = 0.0
        self._apply_indices(0.0)

    # -- evolution -----------------------------------------------------------
    def step(self, t: float, dt: float) -> list[tuple[int, int]]:
        """Advance the weather by ``dt``; return edges that newly stormed.

        Storms are a per-edge Poisson process (guidelines section 9's storms and
        chokepoints); existing storms relax exponentially back toward calm.
        """
        newly_stormed: list[tuple[int, int]] = []
        for e in self.net.edges:
            # relax any existing storm
            e.storm *= math.exp(-self.p.storm_relax * dt)
            # possibly ignite a new storm on this edge
            if self.rng.poisson_event(self.p.storm_rate, dt):
                e.storm += self.p.storm_index_gain * self.rng.uniform(0.5, 1.5)
                newly_stormed.append((e.a, e.b))
        self._apply_indices(t)
        return newly_stormed

    def _apply_indices(self, t: float) -> None:
        """Recompute every edge's live index from current + season + storm."""
        two_pi = 2.0 * math.pi
        for e in self.net.edges:
            season = self.p.season_amplitude * math.sin(
                two_pi * t / max(self.p.season_period, 1e-6) + e.phase)
            index = max(1e-6, e.current * (1.0 + season) + e.storm)
            e.index = index
            rev = getattr(e, "_reverse", None)
            if rev is not None:
                rev.index = index

    # -- queries -------------------------------------------------------------
    def field_distance(self, a: int, b: int) -> float:
        return self.net.field_distance(a, b)

    @staticmethod
    def classify(index: float) -> str:
        """Name the hazard band an index value falls in (guidelines section 9).

        Maps a numeric ``n_Phi`` onto the nearest hazard on the QTR hazard
        spine, from Casimir Corridor (near zero) to the Dead Sea (divergent).
        """
        best = HAZARD_SPINE[0]
        best_gap = abs(math.log10(max(index, 1e-6)) - math.log10(max(best.n_phi, 1e-6)))
        for h in HAZARD_SPINE[1:]:
            gap = abs(math.log10(max(index, 1e-6)) - math.log10(max(h.n_phi, 1e-6)))
            if gap < best_gap:
                best, best_gap = h, gap
        return best.name

    def route_report(self, a: int, b: int) -> dict:
        """A human-facing summary of the current best field route ``a -> b``."""
        path = self.net.field_path(a, b)
        d_phi = self.net.field_distance(a, b)
        d_ord = self.net.ordinary_distance(a, b)
        mean_index = self.net.route_mean_index(path)
        return {
            "path": path,
            "field_distance": d_phi,
            "ordinary_distance": d_ord,
            "mean_index": mean_index,
            "hazard": self.classify(mean_index),
            "reachable": math.isfinite(d_phi),
        }
