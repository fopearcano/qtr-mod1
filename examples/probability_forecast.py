#!/usr/bin/env python3
"""Probability forecast (guidelines section 24).

The output of the model should be *probability distributions, not one
deterministic future*.  This runs a Monte-Carlo ensemble and prints the
headline curves::

    P(Phi >= 3 by t),  P(K >= 3 by t),  P(stable galactic empire at t)

Run::

    python examples/probability_forecast.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from qtr import montecarlo  # noqa: E402
from qtr.params import Params


def main() -> None:
    p = Params.default()
    p.sim.t_max = 1600
    p.sim.record_every = 200

    print("Running ensemble of alternate histories ...")
    ens = montecarlo.run_ensemble(p, n_runs=24, n_nodes=400, n_civs=10,
                                  progress=lambda i, n: None)

    t = "  ".join(f"{int(x):>5d}" for x in ens.times)
    print(f"\n{'t ->':<28}{t}")

    def row(label, curve):
        print(f"{label:<28}" + "  ".join(f"{v:>5.2f}" for v in curve))

    print("\nP(some civilization reaches ...):")
    row("  Phi>=3  deep-field nav", ens.p_phi_ge[3])
    row("  Phi>=5  universe convert", ens.p_phi_ge[5])
    row("  Phi>=6  chronal mastery", ens.p_phi_ge[6])
    row("  K>=2    stellar", ens.p_k_ge[2.0])
    row("  K>=3    galactic", ens.p_k_ge[3.0])
    print()
    row("P(stable galactic empire)", ens.p_stable_empire)
    row("P(any civilization alive)", ens.p_any_alive)

    print(f"\nBy the deep-time horizon (t={int(ens.times[-1])}):")
    print(f"  P(some civ reaches deep-field navigation, Phi>=3) = "
          f"{ens.prob_phi_ge_by_end(3):.2f}")
    print(f"  P(some civ reaches chronal mastery, Phi>=6)       = "
          f"{ens.prob_phi_ge_by_end(6):.2f}")
    print(f"  P(some civ reaches galactic energy, K>=3)         = "
          f"{ens.prob_k_ge_by_end(3.0):.2f}")
    print(f"  ensemble survival fraction                        = "
          f"{ens.survival_fraction():.2f}")
    print("\nNo civilization is the final form. No empire is permanent.")


if __name__ == "__main__":
    main()
