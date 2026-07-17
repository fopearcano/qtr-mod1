"""The field ocean: geometry, weather, and travel (guidelines sections 9-12).

Submodules:

* :mod:`qtr.field.network` -- the ordinary-space and field graphs of star systems.
* :mod:`qtr.field.ocean`   -- the effective refractive index n_Phi, currents,
  storms, and field-distance geodesics (guidelines section 9).
* :mod:`qtr.field.travel`  -- the travel-time model and relativistic proper
  time (guidelines sections 10-11).
"""

from __future__ import annotations

from . import network, ocean, travel

__all__ = ["network", "ocean", "travel"]
