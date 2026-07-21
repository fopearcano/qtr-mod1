"""Civilization and node state vectors (guidelines sections 5, 14, 29).

The canonical civilization state vector (guidelines section 5) is

    x_i = [A, E, H, Phi, L, R, C, G, I, M, N]

Auxiliary fields (disruption, unrest, legitimacy, resilience, paradigm
bookkeeping, mind populations) carry the extra quantities the dynamics of
sections 6-20 reference.  They are part of the civilization's state but are
not among the eleven canonical axes.
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass, field, fields

from . import constants


@dataclass
class CivState:
    """The mutable state of a single civilization ``i`` (guidelines section 5)."""

    # -- identity ------------------------------------------------------------
    cid: int = 0
    name: str = "civilization"
    alive: bool = True
    aeon: int = 0            # index into the prime aeon ring U_k (guidelines sec 20)
    aeon_count: int = 0      # unbounded count of aeons crossed ("infinitely many")
    chain: int = 0           # parallel aeon chain (POSSIBLE EXTENSION; disabled -- single universe)
    age: float = 0.0         # time alive in model time units

    # -- canonical state vector x_i (guidelines section 5) -------------------
    A: float = 1.0    # accumulated scientific knowledge
    E: float = 1.0e12 # controllable energy and infrastructure (watts, nominal)
    H: float = 1.0    # effective cognitive capacity (derived from minds)
    Phi: float = 0.0  # mastery of the field ocean (0..6)
    L: float = 80.0   # longevity / biological repair (expected lifespan)
    R: float = 1.0    # resources and productive capacity
    C: float = 0.5    # administrative complexity
    G: float = 0.6    # institutional stability (0..1)
    I: float = 0.3    # inequality / unequal access (0..1)
    M: float = 0.3    # military capacity
    N: float = 1.0e9  # population or active minds

    # -- auxiliary drivers referenced by the dynamics -----------------------
    D: float = 0.0          # disruption: war, censorship, destruction, decay
    U: float = 0.1          # social unrest
    legitimacy: float = 0.5 # Lambda: institutional legitimacy (guidelines sec 16)
    resilience: float = 0.3 # R-script: redundancy that resists collapse (sec 17)

    # -- mind populations for cognition H (guidelines section 14) ------------
    N_baseline: float = 1.0e9  # baseline biological minds
    N_post: float = 0.0        # enhanced / post-biological minds
    N_artificial: float = 0.0  # artificial minds
    N_collective: float = 0.0  # collective / distributed minds

    # -- paradigm bookkeeping (guidelines sections 6, 6.1, 6.2) --------------
    paradigm: int = 0            # index z of the current knowledge paradigm
    A_max: float = 100.0         # ceiling A_max,z of the current paradigm
    Phi_max: float = 1.0         # ceiling of the current field-mastery paradigm
    E_max: float = 1.0e26        # energy ceiling E_max,i (guidelines section 7)
    unlocked: set = field(default_factory=set)  # names of unlocked paradigms

    # -- idea strains p_im (guidelines section 19) ---------------------------
    ideas: list = field(default_factory=list)  # adoption level of each idea, 0..1

    # -- territory (graph coupling, guidelines sections 12, 15) --------------
    home_node: int = -1
    nodes: set = field(default_factory=set)  # ids of controlled star systems

    # -- running counters ----------------------------------------------------
    breakthroughs: int = 0
    collapses: int = 0
    last_collapse_type: str = ""
    gate_crossings: int = 0

    # -- canonical axis order (guidelines section 5) -------------------------
    VECTOR_KEYS = ("A", "E", "H", "Phi", "L", "R", "C", "G", "I", "M", "N")

    def as_vector(self) -> list[float]:
        """Return the eleven canonical axes in guidelines-section-5 order."""
        return [getattr(self, k) for k in self.VECTOR_KEYS]

    def kardashev(self) -> float:
        """Continuous Kardashev index K (guidelines section 7).

            K = (log10(E) - kappa_0) / delta_kappa
        """
        e = max(self.E, 1.0)
        return (math.log10(e) - constants.KAPPA_0) / constants.DELTA_KAPPA

    def phi_level(self) -> int:
        """Integer field-mastery level Phi_0..Phi_6 (guidelines section 8)."""
        return max(0, min(constants.PHI_MAX_LEVEL, int(math.floor(self.Phi))))

    def clone(self) -> "CivState":
        """Deep-ish copy safe for Monte-Carlo branching."""
        new = copy.copy(self)
        new.unlocked = set(self.unlocked)
        new.nodes = set(self.nodes)
        new.ideas = list(self.ideas)
        return new

    def clamp_physical(self) -> None:
        """Keep every axis inside its physically meaningful range.

        Called after each integration step so numerical noise never pushes a
        quantity negative or a bounded ratio outside ``[0, 1]``.
        """
        self.A = max(self.A, 0.0)
        self.E = max(self.E, 1.0)
        self.H = max(self.H, 0.0)
        self.Phi = min(max(self.Phi, 0.0), float(constants.PHI_MAX_LEVEL))
        self.L = max(self.L, 0.0)
        self.R = max(self.R, 0.0)
        self.C = max(self.C, 0.0)
        self.G = min(max(self.G, 0.0), 1.0)
        self.I = min(max(self.I, 0.0), 1.0)
        self.M = max(self.M, 0.0)
        self.N = max(self.N, 0.0)
        self.D = max(self.D, 0.0)
        self.U = min(max(self.U, 0.0), 1.0)
        self.legitimacy = min(max(self.legitimacy, 0.0), 1.0)
        self.resilience = min(max(self.resilience, 0.0), 1.0)


@dataclass
class NodeState:
    """A star-system node in the field/ordinary graphs (guidelines sec 12, 29).

    Minimum node state (guidelines section 29) is
    ``[population, resources, loyalty, field access]``; ordinary-space
    coordinates and current field access are carried alongside.
    """

    nid: int = 0
    name: str = "node"

    population: float = 0.0
    resources: float = 1.0
    loyalty: float = 0.5      # allegiance to its controlling civilization
    field_access: float = 0.5 # ease of reaching the field ocean here (0..1)

    capacity: float = 1.0e10  # carrying capacity K_s of the node
    growth_rate: float = 0.02 # intrinsic colonization growth r_i (sec 12)
    decay: float = 0.001      # local extinction / attrition eps_i (sec 12)

    owner: int = -1           # controlling civilization id, or -1 if unclaimed

    # ordinary-space coordinates (light-years); field coordinates are implied
    # by the field-graph edge weights, not by these positions (axiom 4).
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    def position(self) -> tuple[float, float, float]:
        return (self.x, self.y, self.z)

    def clone(self) -> "NodeState":
        return copy.copy(self)


def zero_like(state: CivState) -> dict[str, float]:
    """A zero-initialized derivative dict keyed by the numeric fields.

    Handy for accumulating ``dx/dt`` contributions from several dynamics
    modules before a single Euler-Maruyama update.
    """
    out: dict[str, float] = {}
    for f in fields(state):
        if f.type in ("float", float) or isinstance(getattr(state, f.name), float):
            out[f.name] = 0.0
    return out
