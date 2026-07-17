"""Tests for the field ocean: network, geodesics, weather, travel (sec 9-11)."""

from __future__ import annotations

import math

from qtr.constants import SPEED_OF_LIGHT
from qtr.field import travel
from qtr.field.network import build_random_network
from qtr.field.ocean import FieldOcean
from qtr.params import Params
from qtr.rng import Rng


def _net(seed=0, n=80):
    rng = Rng(seed)
    net = build_random_network(n, rng)
    ocean = FieldOcean(net, Params.default().field_ocean, rng)
    return net, ocean


def test_network_is_connected():
    net, _ = _net()
    reached = net.field_distances_from(0)
    assert len(reached) == len(net.nodes)  # single component


def test_field_distance_symmetric_and_positive():
    net, _ = _net()
    d_ab = net.field_distance(3, 40)
    d_ba = net.field_distance(40, 3)
    assert d_ab > 0
    assert abs(d_ab - d_ba) < 1e-6


def test_field_path_endpoints():
    net, _ = _net()
    path = net.field_path(5, 60)
    assert path[0] == 5 and path[-1] == 60


def test_topological_channels_shorten_field_distance():
    # at least some far-apart pairs are closer in the field than in space,
    # realizing axiom 4 (field distance != ordinary distance)
    net, _ = _net(seed=2, n=120)
    closer = 0
    for a in range(0, 120, 7):
        for b in range(3, 120, 11):
            if a == b:
                continue
            df = net.field_distance(a, b)
            do = net.ordinary_distance(a, b)
            if math.isfinite(df) and df < do:
                closer += 1
    assert closer > 0


def test_ocean_storm_changes_index():
    net, ocean = _net(seed=3)
    before = [e.index for e in net.edges]
    for t in range(30):
        ocean.step(float(t), 1.0)
    after = [e.index for e in net.edges]
    assert before != after  # weather evolves


def test_ocean_classify_bands():
    _, ocean = _net()
    assert ocean.classify(0.15) == "Casimir Corridor"     # near zero
    assert ocean.classify(1.0e6) == "The Dead Sea"        # divergent barrier


def test_travel_apparent_superluminal():
    net, ocean = _net(seed=4, n=100)
    v = travel.best_vessel(5.0)  # deep-field aeonic vessel
    # find a reachable distant pair
    tr = travel.travel_time(net, ocean, 0, 50, v, Params.default().travel)
    assert tr.reachable
    assert tr.v_app_over_c > 1.0  # effective superluminal (axiom 5)
    # but the vessel never *locally* exceeds c: that is a field-topology effect
    assert tr.tau_total > 0


def test_best_vessel_requires_phi():
    assert travel.best_vessel(0.0) is None or travel.best_vessel(0.0).min_phi <= 0
    assert travel.best_vessel(6.0).name == "Chronal"       # deepest available
    coastal_only = travel.best_vessel(2.0, prefer="safest")
    assert coastal_only is not None and coastal_only.min_phi <= 2


def test_relativistic_proper_time():
    # at rest, proper time == coordinate time
    assert abs(travel.proper_time(100.0, 0.0) - 100.0) < 1e-9
    # at 0.6c, gamma = 1.25 -> proper time = 100 * 0.8 = 80
    pt = travel.proper_time(100.0, 0.6 * SPEED_OF_LIGHT)
    assert abs(pt - 80.0) < 1e-6
    # never imaginary at/above c
    assert travel.proper_time(100.0, 2.0 * SPEED_OF_LIGHT) >= 0.0


def test_lorentz_gamma_monotone():
    g0 = travel.lorentz_gamma(0.0)
    g1 = travel.lorentz_gamma(0.9 * SPEED_OF_LIGHT)
    assert abs(g0 - 1.0) < 1e-9
    assert g1 > g0
