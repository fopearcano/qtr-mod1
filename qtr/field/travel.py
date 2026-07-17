"""Travel-time model and relativistic proper time (guidelines sections 10-11).

For a vessel class ``q`` (guidelines section 10):

    tau_ij^(q) = d^Phi_ij / v_q + tau_entry^(q) + tau_exit^(q) + tau_risk^(q)

and the apparent spacetime velocity is

    v_app = d_ij / tau_ij^(q).

A ship never locally exceeds ``c`` (axiom 5); ``v_app`` is large only because
the field route ``d^Phi`` is topologically short.  Outside the field, crews may
also ride relativistic legs whose proper time is
``dtau = dT * sqrt(1 - v^2/c^2)`` (guidelines section 11); both mechanisms may
coexist.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ..constants import SPEED_OF_LIGHT
from ..lore import VesselClass, vessels_for_phi
from ..params import TravelParams
from ..rng import Rng
from .network import FieldNetwork
from .ocean import FieldOcean


@dataclass
class Transit:
    """The outcome of routing one vessel between two systems."""

    source: int
    target: int
    vessel: str
    field_distance: float
    ordinary_distance: float
    tau_field: float       # d^Phi / v_q
    tau_entry: float
    tau_exit: float
    tau_risk: float
    tau_total: float
    v_app_over_c: float    # apparent velocity as a multiple of c
    mean_index: float
    hazard: str
    failure_prob: float
    reachable: bool


def travel_time(net: FieldNetwork, ocean: FieldOcean, source: int, target: int,
                vessel: VesselClass, params: TravelParams) -> Transit:
    """Compute the full travel-time breakdown for one transit (section 10)."""
    report = ocean.route_report(source, target)
    d_phi = report["field_distance"]
    d_ord = report["ordinary_distance"]
    mean_index = report["mean_index"]

    if not report["reachable"] or not math.isfinite(d_phi):
        return Transit(
            source=source, target=target, vessel=vessel.name,
            field_distance=math.inf, ordinary_distance=d_ord,
            tau_field=math.inf, tau_entry=vessel.tau_entry,
            tau_exit=vessel.tau_exit, tau_risk=math.inf, tau_total=math.inf,
            v_app_over_c=0.0, mean_index=mean_index, hazard=report["hazard"],
            failure_prob=1.0, reachable=False,
        )

    tau_field = d_phi / max(vessel.field_speed, 1e-9)
    # Risk time grows with route turbulence (mean effective index).
    tau_risk = (vessel.tau_risk
                + params.turbulence_penalty * max(mean_index - 1.0, 0.0)) \
        * params.risk_scale
    tau_total = tau_field + vessel.tau_entry + vessel.tau_exit + tau_risk

    # Apparent velocity: ordinary separation over experienced transit time,
    # expressed as a multiple of c (with d in light-years and tau in years,
    # c = 1 ly/yr, so the ratio is already in units of c).
    v_app = d_ord / tau_total if tau_total > 0 else math.inf

    # Failure probability rises with turbulence on the route.
    fail = min(1.0, vessel.failure_prob * (1.0 + 0.5 * max(mean_index - 1.0, 0.0)))

    return Transit(
        source=source, target=target, vessel=vessel.name,
        field_distance=d_phi, ordinary_distance=d_ord,
        tau_field=tau_field, tau_entry=vessel.tau_entry,
        tau_exit=vessel.tau_exit, tau_risk=tau_risk, tau_total=tau_total,
        v_app_over_c=v_app, mean_index=mean_index, hazard=report["hazard"],
        failure_prob=fail, reachable=True,
    )


def best_vessel(phi: float, prefer: str = "fastest") -> VesselClass | None:
    """Pick a vessel class a civilization at mastery ``phi`` can fly.

    ``prefer='fastest'`` returns the deepest-field class available (highest
    ``v_q``); ``prefer='safest'`` returns the lowest-failure class.
    """
    options = vessels_for_phi(phi)
    if not options:
        return None
    if prefer == "safest":
        return min(options, key=lambda v: v.failure_prob)
    return max(options, key=lambda v: v.field_speed)


def sample_transit_failure(transit: Transit, rng: Rng) -> bool:
    """Sample whether a transit fails, given its failure probability."""
    return rng.bernoulli(transit.failure_prob)


# --------------------------------------------------------------------------
# Relativistic proper time (guidelines section 11)
# --------------------------------------------------------------------------
def proper_time(coordinate_time: float, velocity: float,
                c: float = SPEED_OF_LIGHT) -> float:
    """Proper time experienced over ``coordinate_time`` at speed ``velocity``.

        dtau = dT * sqrt(1 - v^2 / c^2)

    Relativity stays valid locally (design rule 6): ``velocity`` must be below
    ``c``.  Values at or above ``c`` are clamped just below it.
    """
    beta = min(abs(velocity) / c, 1.0 - 1e-12)
    return coordinate_time * math.sqrt(1.0 - beta * beta)


def lorentz_gamma(velocity: float, c: float = SPEED_OF_LIGHT) -> float:
    """Lorentz factor gamma = 1 / sqrt(1 - v^2/c^2) (guidelines section 11)."""
    beta = min(abs(velocity) / c, 1.0 - 1e-12)
    return 1.0 / math.sqrt(1.0 - beta * beta)
