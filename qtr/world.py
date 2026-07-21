"""The World: the complete hybrid stochastic integrator (guidelines section 24).

The full system is

    dx_i = F(x_i, x_{j!=i}, G_Phi, t) dt + Sigma dW_t + dJ_t

integrated by Euler-Maruyama with jump processes (guidelines sections 24-25):

* **F dt**  -- deterministic drifts from every dynamics module, summed and
  applied (knowledge, energy, field mastery, longevity, governance, collapse
  bookkeeping, and the R/C/I/M closure).
* **Sigma dW_t** -- multiplicative Gaussian diffusion per axis.
* **dJ_t** -- discrete events: paradigm breakthroughs, field-mastery jumps,
  collapses, colonization claims, and aeonic gate crossings.

The ``World`` is also the *context* object passed to every dynamics function
(see :mod:`qtr.dynamics`): it provides the cross-civilization couplings the
graph model needs (governability, rival pressure, field-proximity idea flow).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import aeon as aeon_mod
from . import dynamics
from .deeptime import cosmos as cosmos_mod
from .deeptime import eras as eras_mod
from .deeptime import species as species_mod
from .dynamics import (cognition, colonization, collapse, energy, field_mastery,
                       governance, ideas, knowledge, longevity, society)
from .field.network import FieldNetwork
from .field.ocean import FieldOcean
from .params import Params
from .rng import Rng
from .state import CivState

# Reference population used to put per-capita resources on an O(1) scale, so the
# a_R*(R/N) term of guidelines section 16 is comparable to the others.
_POP_REF = 1.0e9


class World:
    """A single instantiated universe: graph + ocean + civilizations + clock."""

    # axes that receive multiplicative diffusion Sigma dW (guidelines sec 24)
    _NOISE_AXES = (
        ("A", "sigma_A"), ("E", "sigma_E"), ("Phi", "sigma_phi"),
        ("R", "sigma_R"), ("M", "sigma_M"), ("I", "sigma_I"),
    )

    def __init__(self, params: Params, network: FieldNetwork, ocean: FieldOcean,
                 civs: list[CivState], rng: Rng,
                 aeon_cycle: aeon_mod.AeonCycle | None = None) -> None:
        self.params = params
        self.network = network
        self.ocean = ocean
        self.civs = civs
        self.rng = rng
        self.aeon_cycle = aeon_cycle or aeon_mod.AeonCycle(params.aeon.cycle_prime)
        self.t = 0.0
        self.dt = params.sim.dt
        self.events: list = []
        self._home_dist: dict[int, dict[int, float]] = {}
        self._steps_since_refresh = 0
        # deep-time cosmological clock: maps model time onto the era-ladder axis
        # (~today .. ~1e14 yr) and reports the cosmic free-energy ceiling that
        # bounds energy mastery over deep time (qtr.deeptime.cosmos).
        self.clock = cosmos_mod.CosmicClock(params.sim.t_max)
        self.cosmic_year = self.clock.years(0.0)
        self.cosmic_era = self.clock.era(0.0)
        self.cosmic_availability = self.clock.availability(0.0)
        # This universe's ultimate fate (diagram 4), drawn from a spawned stream
        # so it does not disturb the main RNG sequence / reproducibility.
        self.fate = cosmos_mod.sample_fate(self.rng.spawn(0x7A1E))
        # seed each civilization's idea vector and initial population sync
        for civ in self.civs:
            ideas.ensure_ideas(civ, params)
        self._recompute_home_distances()
        for civ in self.civs:
            self._sync_population(civ)
            cognition.update_minds(civ, self, params)

    # ======================================================================
    # Context API consumed by qtr.dynamics (duck-typed)
    # ======================================================================
    def _recompute_home_distances(self) -> None:
        """Cache field distances from each civilization's capital (once/step)."""
        self._home_dist = {}
        for civ in self.civs:
            if civ.home_node is not None and civ.home_node >= 0:
                self._home_dist[civ.cid] = \
                    self.network.field_distances_from(civ.home_node)
            else:
                self._home_dist[civ.cid] = {}

    def controlled_population(self, civ: CivState) -> float:
        """Total population across the civilization's held systems."""
        total = 0.0
        ids = civ.nodes if civ.nodes else set()
        if civ.home_node is not None and civ.home_node >= 0:
            ids = ids | {civ.home_node}
        for nid in ids:
            total += self.network.node(nid).population
        return total

    def per_capita_resource(self, civ: CivState) -> float:
        """R_i / N_i on an O(1) scale (guidelines section 16)."""
        pop_scale = max(civ.N / _POP_REF, 1e-9)
        return civ.R / pop_scale

    def mean_governability(self, civ: CivState) -> float:
        """Q-bar_i over held systems using cached field distances (section 15)."""
        gp = self.params.governance
        held = [nid for nid in civ.nodes if nid != civ.home_node]
        if not held or civ.home_node is None or civ.home_node < 0:
            # a single-system polity governs itself almost perfectly
            return governance.link_governability(0.0, 0.0, civ.C * 0.0, self.params)
        dist = self._home_dist.get(civ.cid, {})
        total, count = 0.0, 0
        for nid in held:
            d_phi = dist.get(nid, math.inf)
            node = self.network.node(nid)
            if not math.isfinite(d_phi):
                q = 0.0
            else:
                complexity_gap = civ.C * (1.0 - node.loyalty)
                q = governance.link_governability(0.0, d_phi, complexity_gap,
                                                  self.params)
            total += q
            count += 1
        return total / count if count else 1.0

    def field_weight(self, a: CivState, b: CivState) -> float:
        """Field-proximity coupling W_ij = W0 exp(-d^Phi/ell_q) between capitals."""
        cp = self.params.colonization
        if a.home_node is None or a.home_node < 0:
            return 0.0
        d = self._home_dist.get(a.cid, {}).get(b.home_node, math.inf)
        if not math.isfinite(d):
            return 0.0
        return cp.W0 * math.exp(-d / max(cp.ell_q, 1e-9))

    def rival_pressure(self, civ: CivState) -> float:
        """Field-weighted military pressure from other living civilizations."""
        pressure = 0.0
        for other in self.civs:
            if other is civ or not other.alive:
                continue
            w = self.field_weight(civ, other)
            pressure += w * other.M
        return pressure

    # ======================================================================
    # Integration
    # ======================================================================
    def _sync_population(self, civ: CivState) -> None:
        """Set N from controlled node populations (guidelines sections 12, 14)."""
        pop = self.controlled_population(civ)
        if pop > 0.0:
            civ.N = pop

    def _apply_drift(self, civ: CivState, d: dict, dt: float) -> None:
        for k, v in d.items():
            setattr(civ, k, getattr(civ, k) + v * dt)

    def _apply_diffusion(self, civ: CivState, dt: float) -> None:
        """Multiplicative Gaussian diffusion Sigma dW (guidelines section 24)."""
        npar = self.params.noise
        for axis, sig_name in self._NOISE_AXES:
            sigma = getattr(npar, sig_name)
            if sigma <= 0.0:
                continue
            val = getattr(civ, axis)
            setattr(civ, axis, val + sigma * val * self.rng.wiener(dt))
        # governance-specific diffusion sigma_G dW (guidelines section 16)
        sg = self.params.governance.sigma_G
        if sg > 0.0:
            civ.G = civ.G + sg * self.rng.wiener(dt)

    def step(self) -> list:
        """Advance the whole world by one time step; return this step's events."""
        p = self.params
        dt = self.dt
        rng = self.rng
        self.t += dt

        # 0. advance the deep-time cosmic clock (qtr.deeptime.cosmos)
        self.cosmic_year = self.clock.years(self.t)
        self.cosmic_era = self.clock.era(self.t)
        self.cosmic_availability = self.clock.availability(self.t)

        # 1. field-ocean weather (guidelines section 9)
        self.ocean.step(self.t, dt)
        # 2. colonization spread over the graph (guidelines section 12)
        colonization.advance_nodes(self.network, p, dt)
        # 3. refresh cross-civilization coupling caches periodically -- field
        #    weather drifts slowly, so exact per-step geodesics are unnecessary
        #    (guidelines section 9) and this keeps Monte-Carlo ensembles tractable.
        self._steps_since_refresh += 1
        if self._steps_since_refresh >= max(1, p.sim.coupling_refresh):
            self._recompute_home_distances()
            self._steps_since_refresh = 0

        step_events: list = []
        for civ in self.civs:
            if not civ.alive:
                continue

            # population & cognition are algebraic; refresh before the drifts
            self._sync_population(civ)
            cognition.update_minds(civ, self, p)

            # -- deterministic drift F dt, sub-stepped for stability (sec 24) --
            # Euler-Maruyama in `substeps` sub-steps so a large dt cannot make a
            # growth term overshoot (recomputed each sub-step, drifts re-evaluated).
            nsub = max(1, p.sim.substeps)
            sub_dt = dt / nsub
            for _ in range(nsub):
                drift = dynamics.combine(
                    knowledge.drift(civ, self, p),
                    energy.drift(civ, self, p),
                    field_mastery.drift(civ, self, p),
                    longevity.drift(civ, self, p),
                    governance.drift(civ, self, p),
                    collapse.drift(civ, self, p),
                    society.drift(civ, self, p),
                )
                self._apply_drift(civ, drift, sub_dt)
                self._apply_diffusion(civ, sub_dt)
                civ.clamp_physical()
            # Re-impose the soft field-mastery ceiling: neither drift nor
            # diffusion may push Phi past what the unlocked-paradigm ladder allows
            # (clamp_physical only enforces the hard [0, 6] range, so without this
            # a large step could vault Phi into an era the civ has not earned).
            civ.Phi = min(civ.Phi, field_mastery.phi_ceiling(civ, p))

            # -- jumps dJ_t (guidelines sections 6.2, 8, 12, 17, 20) --
            step_events += knowledge.events(civ, self, p, rng, dt)
            step_events += field_mastery.events(civ, self, p, rng, dt)
            step_events += collapse.events(civ, self, p, rng, dt)
            step_events += colonization.claim(civ, self, p, rng, dt)
            step_events += aeon_mod.attempt_crossing(civ, self, p, rng, dt)

            # -- ideas (guidelines section 19) --
            ideas.step(civ, self, p, rng, dt)

            civ.age += dt
            civ.clamp_physical()

        self.events.extend(step_events)
        return step_events

    # ======================================================================
    # Diagnostics
    # ======================================================================
    def living(self) -> list:
        return [c for c in self.civs if c.alive]

    def civ_era(self, civ: CivState):
        """The deep-time civilizational era of ``civ`` (qtr.deeptime.eras)."""
        return eras_mod.classify(civ.kardashev(), civ.Phi)

    def snapshot(self) -> dict:
        """A compact record of the world state at the current time."""
        civs = []
        for c in self.civs:
            k = c.kardashev()
            era = eras_mod.classify(k, c.Phi)
            civs.append({
                "cid": c.cid, "name": c.name, "alive": c.alive,
                "A": c.A, "E": c.E, "K": k, "Phi": c.Phi,
                "phi_level": c.phi_level(), "G": c.G, "I": c.I, "N": c.N,
                "L": c.L, "aeon": c.aeon, "aeon_count": c.aeon_count,
                "chain": c.chain, "stars": len(c.nodes),
                "collapses": c.collapses, "breakthroughs": c.breakthroughs,
                # deep-time framework fields
                "era_level": era.level, "era_name": era.era_name,
                "level_scalar": eras_mod.level_scalar(k, c.Phi),
                "species": species_mod.profile(c).name,
                "self_reference": species_mod.self_reference_scale(
                    eras_mod.level_scalar(k, c.Phi)),
            })
        return {
            "t": self.t,
            "cosmic_year": self.cosmic_year,
            "cosmic_age": self.clock.cosmic_age(self.t),
            "cosmic_era": self.cosmic_era.name,
            "cosmic_availability": self.cosmic_availability,
            "aeon_stage": self.clock.lifecycle_stage(self.t),
            "fate": self.fate.name,
            "civs": civs,
        }
