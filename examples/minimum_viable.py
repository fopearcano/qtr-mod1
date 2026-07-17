#!/usr/bin/env python3
"""Minimum viable simulation (guidelines section 29).

A first implementation, per the guidelines, uses:

    - 1,000-100,000 star-system nodes  (we use a few hundred for a quick demo)
    - an ordinary-space coordinate graph and a second weighted field graph
    - 10-100 civilizations
    - logistic scientific growth with stochastic breakthroughs
    - stochastic collapse
    - field-dependent travel
    - imperial governability
    - longevity inequality
    - Monte-Carlo runs

Run::

    python examples/minimum_viable.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from qtr.dynamics import longevity  # noqa: E402
from qtr.field import travel
from qtr.params import Params
from qtr.scenarios import build_world
from qtr import simulate


def main() -> None:
    p = Params.default()
    p.sim.t_max = 1200
    p.sim.record_every = 100

    # one alternate history over a small field ocean
    world = build_world(p, seed=7, n_nodes=400, n_civs=12)
    traj = simulate.run(world)

    print("=" * 74)
    print("QTR minimum viable simulation  (guidelines section 29)")
    print("=" * 74)
    print(f"nodes={len(world.network.nodes)}  civs={len(world.civs)}  "
          f"t_max={p.sim.t_max:g}")
    print(f"events: {traj.event_counts()}\n")

    print(f"{'civilization':<22}{'K':>6}{'Phi':>6}{'lvl':>4}{'G':>6}"
          f"{'stars':>7}{'aeon':>6}  status")
    print("-" * 74)
    for c in sorted(traj.final["civs"], key=lambda c: -c["Phi"]):
        status = "active" if c["alive"] else f"lost ({c['collapses']} collapses)"
        print(f"{c['name'][:22]:<22}{c['K']:>6.2f}{c['Phi']:>6.2f}"
              f"{c['phi_level']:>4d}{c['G']:>6.2f}{c['stars']:>7d}"
              f"{c['aeon']:>6d}  {status}")

    # imperial governability + a field route for the leading power
    leader = max(traj.final["civs"], key=lambda c: c["Phi"])
    civ = next(c for c in world.civs if c.cid == leader["cid"])
    print(f"\nLeading power: {civ.name}  (Phi={civ.Phi:.2f}, "
          f"K={civ.kardashev():.2f}, {len(civ.nodes)} systems)")
    print(f"  mean governability Q-bar = {world.mean_governability(civ):.3f}")

    if len(civ.nodes) > 1:
        held = sorted(civ.nodes)
        a, b = held[0], held[-1]
        vessel = travel.best_vessel(civ.Phi)
        tr = travel.travel_time(world.network, world.ocean, a, b, vessel, p.travel)
        if tr.reachable:
            print(f"  route {a} -> {b} by {vessel.name} ({vessel.qtr_class}): "
                  f"tau={tr.tau_total:.2f}, v_app={tr.v_app_over_c:.3g} c, "
                  f"hazard={tr.hazard}")

    # longevity inequality across social classes (guidelines section 13)
    spans = longevity.lifespans_by_class(civ, p)
    print("  expected lifespan by class:",
          ", ".join(f"{k}={v:,.0f}yr" for k, v in spans.items()))


if __name__ == "__main__":
    main()
