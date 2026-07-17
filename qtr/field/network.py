"""Star-system graphs: ordinary space and the field ocean (guidelines sec 12, 25).

Two graphs share the same nodes (guidelines section 25, 29):

* the **ordinary** graph, whose distances are Euclidean in light-years and set
  the physical separation ``d_ij`` used for apparent-velocity checks;
* the **field** graph, whose edge lengths are *topological* -- distance in the
  field is not equivalent to ordinary spatial distance (axiom 4).  A handful of
  long-range "topological channels" connect systems that are far apart in
  ordinary space but close in the field, so political geography follows field
  topology rather than spatial proximity (guidelines section 12).

Field-distance geodesics are computed by Dijkstra over the field graph with
edge weights modulated by the effective refractive index ``n_Phi`` supplied by
:mod:`qtr.field.ocean` (guidelines section 9).
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field

from ..rng import Rng
from ..state import NodeState


@dataclass
class Edge:
    """A field-graph edge with a base topological length and a live index.

    ``base_length`` is the intrinsic field length of the channel; ``index`` is
    the current effective refractive index n_Phi on it (updated by the ocean
    weather).  The traversal weight is ``base_length * index`` (guidelines
    section 9: ``d^Phi = inf_gamma integral n_Phi ds``).
    """

    a: int
    b: int
    base_length: float
    index: float = 1.0
    is_channel: bool = False  # True for long topological shortcuts


class FieldNetwork:
    """Ordinary + field graphs over a shared set of star-system nodes."""

    def __init__(self, nodes: list[NodeState]) -> None:
        self.nodes: list[NodeState] = nodes
        self._by_id = {n.nid: n for n in nodes}
        # adjacency: nid -> list of Edge (field graph, undirected stored once
        # per direction for O(1) neighbour iteration)
        self.adj: dict[int, list[Edge]] = {n.nid: [] for n in nodes}
        self.edges: list[Edge] = []

    # -- construction --------------------------------------------------------
    def add_edge(self, a: int, b: int, base_length: float,
                 is_channel: bool = False) -> Edge:
        e = Edge(a=a, b=b, base_length=max(base_length, 1e-6),
                 index=1.0, is_channel=is_channel)
        self.edges.append(e)
        self.adj[a].append(e)
        # store the reverse view sharing the same live index object semantics
        rev = Edge(a=b, b=a, base_length=e.base_length, index=1.0,
                   is_channel=is_channel)
        self.adj[b].append(rev)
        # keep the two directions' indices in lockstep via a shared updater;
        # we link them so ocean weather only needs to touch ``self.edges``.
        e._reverse = rev  # type: ignore[attr-defined]
        return e

    def node(self, nid: int) -> NodeState:
        return self._by_id[nid]

    # -- ordinary space ------------------------------------------------------
    def ordinary_distance(self, a: int, b: int) -> float:
        """Euclidean separation ``d_ij`` in ordinary space (light-years)."""
        na, nb = self._by_id[a], self._by_id[b]
        return math.dist((na.x, na.y, na.z), (nb.x, nb.y, nb.z))

    # -- field geodesics (guidelines section 9) ------------------------------
    def field_distance(self, source: int, target: int) -> float:
        """Shortest field distance ``d^Phi_{source,target}`` via Dijkstra.

        Edge weight is ``base_length * index`` -- the discretized form of
        ``inf_gamma integral n_Phi ds``.  Returns ``inf`` if unreachable
        (a topological barrier fully separates the two, guidelines section 9).
        """
        dist = self.field_distances_from(source, target)
        return dist.get(target, math.inf)

    def field_distances_from(self, source: int,
                             target: int | None = None) -> dict[int, float]:
        """Dijkstra field distances from ``source`` to all nodes (or ``target``).

        Stops early once ``target`` is finalized when one is given.
        """
        dist: dict[int, float] = {source: 0.0}
        visited: set[int] = set()
        pq: list[tuple[float, int]] = [(0.0, source)]
        while pq:
            d, u = heapq.heappop(pq)
            if u in visited:
                continue
            visited.add(u)
            if target is not None and u == target:
                break
            for e in self.adj[u]:
                w = e.base_length * max(e.index, 1e-9)
                nd = d + w
                if nd < dist.get(e.b, math.inf):
                    dist[e.b] = nd
                    heapq.heappush(pq, (nd, e.b))
        return dist

    def field_path(self, source: int, target: int) -> list[int]:
        """Return the node sequence of the shortest field route (empty if none)."""
        prev: dict[int, int] = {}
        dist: dict[int, float] = {source: 0.0}
        visited: set[int] = set()
        pq: list[tuple[float, int]] = [(0.0, source)]
        while pq:
            d, u = heapq.heappop(pq)
            if u in visited:
                continue
            visited.add(u)
            if u == target:
                break
            for e in self.adj[u]:
                w = e.base_length * max(e.index, 1e-9)
                nd = d + w
                if nd < dist.get(e.b, math.inf):
                    dist[e.b] = nd
                    prev[e.b] = u
                    heapq.heappush(pq, (nd, e.b))
        if target not in dist:
            return []
        path = [target]
        while path[-1] != source:
            if path[-1] not in prev:
                return []
            path.append(prev[path[-1]])
        path.reverse()
        return path

    def route_mean_index(self, path: list[int]) -> float:
        """Mean effective refractive index along a node ``path`` (for risk)."""
        if len(path) < 2:
            return 1.0
        total, n = 0.0, 0
        for a, b in zip(path, path[1:]):
            for e in self.adj[a]:
                if e.b == b:
                    total += e.index
                    n += 1
                    break
        return total / n if n else 1.0


# --------------------------------------------------------------------------
# Generators
# --------------------------------------------------------------------------
def build_random_network(n_nodes: int, rng: Rng, *, extent: float = 100.0,
                         k_neighbors: int = 4, n_channels: int | None = None,
                         capacity_mean: float = 1.0e10) -> FieldNetwork:
    """Build a random star-system network (guidelines sections 25, 29).

    Nodes are scattered in a cubic volume; each links to its ``k_neighbors``
    nearest neighbours in ordinary space (field length proportional to spatial
    distance for these "coastal" edges).  A sparse set of long **topological
    channels** then links distant nodes with a *short* field length, realizing
    axiom 4 (field distance != spatial distance).
    """
    nodes: list[NodeState] = []
    for i in range(n_nodes):
        nodes.append(NodeState(
            nid=i,
            name=f"system-{i:04d}",
            population=0.0,
            resources=max(0.1, rng.lognormal(0.0, 0.5)),
            loyalty=rng.uniform(0.3, 0.7),
            field_access=rng.uniform(0.2, 0.9),
            capacity=capacity_mean * rng.lognormal(0.0, 0.4),
            growth_rate=rng.uniform(0.01, 0.04),
            decay=rng.uniform(0.0005, 0.002),
            x=rng.uniform(-extent, extent),
            y=rng.uniform(-extent, extent),
            z=rng.uniform(-extent, extent),
        ))

    net = FieldNetwork(nodes)
    seen: set[tuple[int, int]] = set()

    # k-nearest-neighbour coastal edges
    for a in range(n_nodes):
        na = nodes[a]
        dists = sorted(
            ((math.dist((na.x, na.y, na.z), (nb.x, nb.y, nb.z)), nb.nid)
             for nb in nodes if nb.nid != a),
            key=lambda t: t[0],
        )
        for d, b in dists[:k_neighbors]:
            key = (min(a, b), max(a, b))
            if key in seen:
                continue
            seen.add(key)
            # field length of a coastal edge tracks spatial distance
            net.add_edge(a, b, base_length=max(d, 1e-3) * 0.1, is_channel=False)

    # long topological channels: distant in space, short in the field
    if n_channels is None:
        n_channels = max(1, n_nodes // 12)
    for _ in range(n_channels):
        a = rng.choice(range(n_nodes))
        b = rng.choice(range(n_nodes))
        if a == b:
            continue
        key = (min(a, b), max(a, b))
        if key in seen:
            continue
        seen.add(key)
        # deliberately short field length regardless of spatial separation
        net.add_edge(a, b, base_length=rng.uniform(0.2, 1.0), is_channel=True)

    _ensure_connected(net, rng)
    return net


def _ensure_connected(net: FieldNetwork, rng: Rng) -> None:
    """Add bridging edges until the field graph is a single component."""
    if not net.nodes:
        return
    ids = [n.nid for n in net.nodes]
    while True:
        reached = net.field_distances_from(ids[0])
        missing = [nid for nid in ids if nid not in reached]
        if not missing:
            return
        a = rng.choice(list(reached.keys()))
        b = rng.choice(missing)
        d = net.ordinary_distance(a, b)
        net.add_edge(a, b, base_length=max(d, 1e-3) * 0.1, is_channel=False)
