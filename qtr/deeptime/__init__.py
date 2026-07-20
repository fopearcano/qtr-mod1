"""The deep-time framework: civilizational eras, cosmology, and species.

This package encodes the *Tempo profondo delle civilta* framework -- the
deep-time model behind the QTR kernel:

* :mod:`qtr.deeptime.eras`    -- the seven-level civilizational era ladder
  (Terrestrial -> Solar -> Diaspora -> Galactic -> Oceanic -> Eonic -> Chronal),
  with its explicit K (energy) <-> Phi (field) coupling and log-time anchors.
* :mod:`qtr.deeptime.cosmos`  -- the cosmological substrate: the LCDM timeline
  (Stelliferous -> Degenerate -> Black-Hole -> Heat-Death eras), the ultimate-fate
  models, and Penrose Conformal Cyclic Cosmology (the aeon lifecycle).
* :mod:`qtr.deeptime.species` -- the projected species spectrum: convergent body
  plans, plausibility bands, and the ego -> cosmic self-reference progression.

The framework is *descriptive data plus classifiers*; the QTR kernel
(:mod:`qtr.kernel`) drives the simulation against it.
"""

from __future__ import annotations

from . import cosmos, eras, species

__all__ = ["eras", "cosmos", "species"]
