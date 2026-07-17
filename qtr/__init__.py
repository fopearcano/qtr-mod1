"""qtr -- Deep-Time Civilizational System.

A pure-standard-library simulation engine for the *Deep-Time Civilizational
System* guidelines, themed with the worldbuilding of the QTR codex
(github.com/fopearcano/qtr).

The public API is assembled at the bottom of the package once all submodules
are importable; see :mod:`qtr.world` for the integrator and :mod:`qtr.montecarlo`
for ensembles of alternate histories.
"""

from __future__ import annotations

__version__ = "0.1.0"

from . import constants, epistemic, lore, mathx, params, rng, state

__all__ = [
    "__version__",
    "constants",
    "epistemic",
    "lore",
    "mathx",
    "params",
    "rng",
    "state",
]
