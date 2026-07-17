"""Scenario construction and calibration presets (guidelines sections 26, 29).

A *scenario* wires together a field network, its ocean weather, and a set of
seeded civilizations into a ready-to-run :class:`~qtr.world.World`.  The default
scenario follows the "minimum viable simulation" of guidelines section 29:
1,000-100,000 star-system nodes, an ordinary-space graph plus a weighted field
graph, and 10-100 civilizations.
"""

from __future__ import annotations

from dataclasses import replace

from .aeon import AeonCycle
from .field.network import build_random_network
from .field.ocean import FieldOcean
from .params import Params
from .rng import Rng
from .state import CivState
from .world import World

# QTR-flavored civilization names (evocative of the codex; purely cosmetic).
_CIV_NAMES = (
    "Pelagian Concord", "Casimir League", "Unruh Dominion", "Idrenes Compact",
    "Penrose Sodality", "Solaris Choir", "Abyssal Hegemony", "Bathyal Reach",
    "Seam-Wardens", "Correlation Isles", "Great Drift Polity", "Horizon Sur Union",
    "Lattice-Web Assembly", "Amplitude Twins", "Formless Seekers", "Kindled Wells",
    "Depth-Well Fellowship", "Bridge-Mouth Cartel", "Refusal-Zone Enclave",
    "Law-Shard Remnant", "Sorn Vanguard", "Beacon-Cycle Estate", "Dark-Time Nomads",
    "Resurrection Order", "Yield-Point Compact", "Mutual-Info Trust",
)


def _seed_population(node, cid: int, pop: float) -> None:
    node.owner = cid
    node.population = pop


def build_world(params: Params | None = None, *, seed: int | None = None,
                n_nodes: int = 800, n_civs: int = 12,
                home_population: float = 1.0e9) -> World:
    """Construct a runnable world (guidelines section 29 minimum viable sim)."""
    params = params or Params.default()
    if seed is not None:
        params = replace(params, sim=replace(params.sim, seed=seed))
    rng = Rng(params.sim.seed)

    net = build_random_network(n_nodes, rng)
    ocean = FieldOcean(net, params.field_ocean, rng)

    # choose distinct capitals spread across the network
    n_civs = min(n_civs, n_nodes)
    capitals = rng.sample(range(n_nodes), n_civs)
    civs: list[CivState] = []
    for i, home in enumerate(capitals):
        name = _CIV_NAMES[i % len(_CIV_NAMES)]
        if i >= len(_CIV_NAMES):
            name = f"{name} {i // len(_CIV_NAMES) + 1}"
        civ = CivState(
            cid=i, name=name,
            A=rng.uniform(0.8, 1.5),
            E=10.0 ** rng.uniform(11.5, 12.5),
            Phi=0.0, G=rng.uniform(0.5, 0.7), I=rng.uniform(0.2, 0.4),
            home_node=home,
        )
        civ.nodes = {home}
        _seed_population(net.node(home), civ.cid, home_population)
        civs.append(civ)

    return World(params, net, ocean, civs, rng, AeonCycle(params.aeon.cycle_prime))


# --------------------------------------------------------------------------
# Named calibration presets (guidelines section 26)
# --------------------------------------------------------------------------
def preset(name: str) -> Params:
    """Return a named parameter preset (scenario calibration, section 26)."""
    p = Params.default()
    if name == "default":
        return p
    if name == "flourishing":
        # gentler collapse, faster breakthroughs: empires get further
        p.collapse.h0 = 0.002
        p.knowledge.breakthrough_rate = 0.009
        p.field_ocean.storm_rate = 0.01
        return p
    if name == "turbulent":
        # violent field weather and fragile institutions
        p.collapse.h0 = 0.008
        p.field_ocean.storm_rate = 0.05
        p.field_ocean.current_strength = 0.7
        p.governance.sigma_G = 0.09
        return p
    if name == "stagnant":
        # slow science, hard to climb the Phi ladder
        p.knowledge.eta = 0.12
        p.knowledge.breakthrough_rate = 0.003
        p.field_mastery.g_phi = 0.03
        return p
    raise ValueError(f"unknown preset: {name!r}")


PRESETS = ("default", "flourishing", "turbulent", "stagnant")
