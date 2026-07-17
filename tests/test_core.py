"""Tests for core primitives: state, mathx, rng, epistemic (guidelines sec 2, 5)."""

from __future__ import annotations

import math

from qtr import epistemic, mathx
from qtr.rng import Rng
from qtr.state import CivState, NodeState


def test_state_vector_order():
    s = CivState()
    assert s.VECTOR_KEYS == ("A", "E", "H", "Phi", "L", "R", "C", "G", "I", "M", "N")
    assert len(s.as_vector()) == 11


def test_kardashev_index():
    s = CivState(E=1.0e22)  # log10 = 22 -> (22-16)/6 = 1.0
    assert abs(s.kardashev() - 1.0) < 1e-9
    s.E = 1.0e28  # (28-16)/6 = 2.0
    assert abs(s.kardashev() - 2.0) < 1e-9


def test_clone_is_independent():
    s = CivState(cid=1)
    s.unlocked.add("Fusion")
    s.nodes.add(5)
    s.ideas = [0.1, 0.2]
    c = s.clone()
    c.unlocked.add("Rejuvenation")
    c.nodes.add(9)
    c.ideas[0] = 0.9
    assert s.unlocked == {"Fusion"}
    assert s.nodes == {5}
    assert s.ideas == [0.1, 0.2]


def test_clamp_physical_bounds():
    s = CivState(G=5.0, I=-1.0, Phi=99.0, E=-3.0, N=-10.0)
    s.clamp_physical()
    assert 0.0 <= s.G <= 1.0
    assert 0.0 <= s.I <= 1.0
    assert 0.0 <= s.Phi <= 6.0
    assert s.E >= 1.0
    assert s.N >= 0.0


def test_mathx_logistic():
    assert abs(mathx.logistic(0.0) - 0.5) < 1e-12
    assert mathx.logistic(1000.0) > 0.999
    assert mathx.logistic(-1000.0) < 0.001
    # never overflows
    assert 0.0 <= mathx.logistic(1e9) <= 1.0


def test_mathx_saturating():
    assert abs(mathx.saturating(0.0, 100.0) - 1.0) < 1e-12
    assert abs(mathx.saturating(100.0, 100.0)) < 1e-12
    assert mathx.saturating(150.0, 100.0) == 0.0  # clamped, never negative
    assert mathx.saturating(1.0, 0.0) == 0.0


def test_mathx_safe_exp_no_overflow():
    assert math.isfinite(mathx.safe_exp(1e6))
    assert mathx.safe_exp(-1e6) >= 0.0


def test_mathx_trapz():
    # integral of a constant 1 over [0, 10] with step 1 == 10
    vals = [1.0] * 11
    assert abs(mathx.trapz(vals, 1.0) - 10.0) < 1e-9


def test_rng_reproducible():
    a = Rng(123)
    b = Rng(123)
    seq_a = [a.gauss() for _ in range(50)]
    seq_b = [b.gauss() for _ in range(50)]
    assert seq_a == seq_b


def test_rng_poisson_event_bounds():
    r = Rng(1)
    assert r.poisson_event(0.0, 1.0) is False
    assert r.poisson_event(5.0, 0.0) is False
    # very high rate over a big step almost always fires
    fires = sum(r.poisson_event(10.0, 1.0) for _ in range(200))
    assert fires > 180


def test_rng_spawn_determinism():
    r = Rng(7)
    c1 = r.spawn(3)
    c2 = Rng(7).spawn(3)
    assert [c1.random() for _ in range(10)] == [c2.random() for _ in range(10)]


def test_rng_poisson_mean():
    r = Rng(2)
    n = 4000
    total = sum(r.poisson(3.0) for _ in range(n))
    assert 2.7 < total / n < 3.3  # mean ~ 3


def test_epistemic_manifest():
    m = epistemic.manifest()
    assert len(m) >= 10
    layers = {str(t.layer) for t in m}
    assert layers == {"empirical", "extrapolative", "speculative"}
    # speculative items include the field ocean and aeonic machinery
    names = {t.name for t in m}
    assert "field_mastery" in names
    assert "aeonic_transition" in names
