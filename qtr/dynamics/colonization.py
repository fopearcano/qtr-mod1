"""Colonization over the field graph (guidelines section 12).

Preferred graph model (guidelines section 12):

    dn_i/dt = r_i*n_i*(1 - n_i/K_i) + sum_j W_ji*n_j - sum_j W_ij*n_i - eps_i*n_i

with field-weighted migration

    W_ij = W_0 * exp(-d^Phi_ij / ell_q).

Migration is computed across field-graph edges, so political geography follows
field topology rather than ordinary spatial proximity (guidelines section 12).
Civilizations with sufficient field mastery push settlement fronts outward,
claiming reachable frontier systems (the agent-based colonization of section 25).
"""

from __future__ import annotations

import math

from .. import mathx
from ..state import CivState


def advance_nodes(net, p, dt) -> None:
    """One logistic + migration + decay step for every node (section 12).

    Migration uses each field edge's *current* length ``base_length * index``;
    turbulent, high-index routes throttle migration exactly as a barrier should.
    """
    cp = p.colonization
    deltas: dict[int, float] = {}
    for node in net.nodes:
        n_i = node.population
        logistic = node.growth_rate * n_i * (1.0 - n_i / node.capacity) \
            if node.capacity > 0 else 0.0
        decay = node.decay * n_i
        deltas[node.nid] = logistic - decay

    # Symmetric migration across field edges (net flow W_ij*(n_j - n_i)).
    for e in net.edges:
        length = e.base_length * max(e.index, 1e-9)
        w = cp.W0 * math.exp(-length / max(cp.ell_q, 1e-9))
        na = net.node(e.a)
        nb = net.node(e.b)
        flow = w * (nb.population - na.population)
        deltas[e.a] += flow
        deltas[e.b] -= flow

    for node in net.nodes:
        node.population = max(0.0, node.population + deltas[node.nid] * dt)


def claim(civ: CivState, ctx, p, rng, dt) -> list:
    """Frontier expansion: claim reachable unowned systems (guidelines sec 12, 25).

    Requires field mastery >= the settlement threshold (deep enough to sail
    beyond the home system).  New claims are seeded from the field frontier of
    already-held systems, weighted toward short (low-index) field routes.
    """
    cp = p.colonization
    if civ.Phi < cp.settle_threshold_phi:
        return []
    if civ.home_node < 0:
        return []

    net = ctx.network
    held = civ.nodes if civ.nodes else {civ.home_node}
    frontier: dict[int, float] = {}
    for src in held:
        for e in net.adj[src]:
            target = e.b
            node = net.node(target)
            if node.owner == civ.cid or target in held:
                continue
            if node.owner >= 0 and node.owner != civ.cid:
                continue  # occupied by a rival; needs conquest, not settlement
            length = e.base_length * max(e.index, 1e-9)
            weight = math.exp(-length / max(cp.ell_q, 1e-9))
            frontier[target] = max(frontier.get(target, 0.0), weight)

    if not frontier:
        return []

    # Expansion pressure scales with reach (Phi) and good governance, and slows
    # as the empire grows -- administrative reach saturates (guidelines sec 15),
    # so no single civilization trivially engulfs the whole galaxy; frontiers
    # meet and partition it between rivals.
    reach = civ.Phi - cp.settle_threshold_phi + 1.0
    size_brake = 1.0 / (1.0 + len(held) / max(cp.expansion_soft_cap, 1e-6))
    drive = cp.claim_rate * reach * civ.G * size_brake
    events: list = []
    candidates = sorted(frontier.items(), key=lambda kv: -kv[1])
    claims = 0
    for target, weight in candidates:
        if claims >= cp.max_new_claims_per_step:
            break
        prob = mathx.clamp(drive * weight, 0.0, 0.9)
        if not rng.bernoulli(prob):
            continue
        node = net.node(target)
        node.owner = civ.cid
        node.population = max(node.population, cp.claim_threshold * 0.01)
        civ.nodes.add(target)
        claims += 1
        events.append({
            "type": "colonization",
            "civ": civ.cid,
            "node": target,
            "t": ctx.t,
        })
    return events
