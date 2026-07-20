"""qtr -- Deep-Time Civilizational System.

A pure-standard-library simulation engine for the *Deep-Time Civilizational
System* guidelines, themed with the worldbuilding of the QTR codex
(github.com/fopearcano/qtr).

Quickstart::

    from qtr.params import Params
    from qtr.scenarios import build_world
    from qtr import simulate, montecarlo

    traj = simulate.run(build_world(Params.default(), seed=1))
    ens = montecarlo.run_ensemble(Params.default(), n_runs=24)

See :mod:`qtr.world` for the integrator and :mod:`qtr.montecarlo` for ensembles
of alternate histories.
"""

from __future__ import annotations

__version__ = "0.1.0"

# core primitives
from . import constants, epistemic, lore, mathx, params, rng, state
# field ocean
from . import aeon, field
# deep-time framework + kernel
from . import deeptime, kernel
# dynamics + engine
from . import dynamics, montecarlo, scenarios, simulate, world
from .kernel import DeepTimeKernel
from .params import Params
from .state import CivState, NodeState
from .world import World

__all__ = [
    "__version__",
    # modules
    "constants", "epistemic", "lore", "mathx", "params", "rng", "state",
    "aeon", "field", "deeptime", "kernel",
    "dynamics", "montecarlo", "scenarios", "simulate", "world",
    # common classes
    "Params", "CivState", "NodeState", "World", "DeepTimeKernel",
]
