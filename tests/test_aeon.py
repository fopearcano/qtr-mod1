"""Tests for aeonic transitions and ontological conversion (sec 20, 22, 23)."""

from __future__ import annotations

from qtr import aeon
from qtr.params import Params
from qtr.rng import Rng
from qtr.state import CivState


def test_is_prime():
    assert aeon.is_prime(13)
    assert aeon.is_prime(2)
    assert not aeon.is_prime(1)
    assert not aeon.is_prime(15)
    assert aeon.is_prime(31)


def test_aeon_cycle_requires_prime():
    AeonCycle = aeon.AeonCycle
    AeonCycle(7)  # ok
    try:
        AeonCycle(8)
        assert False, "expected ValueError for non-prime cycle length"
    except ValueError:
        pass


def test_aeon_cycle_wraps_after_P():
    c = aeon.AeonCycle(13)
    assert c.successor(12) == 0                 # wrap
    assert c.apply(0, 13) == 0                  # T^P(U_0) = U_0
    assert c.returns_to_origin(5)


def test_gate_success_monotone_in_phi():
    p = Params.default()
    low = CivState(Phi=4.0, E=1e30, A=1e6, G=0.8, U=0.1, D=0.0)
    high = CivState(Phi=6.0, E=1e30, A=1e6, G=0.8, U=0.1, D=0.0)
    assert aeon.gate_success(high, p) > aeon.gate_success(low, p)


def test_gate_success_penalized_by_instability():
    p = Params.default()
    stable = CivState(Phi=5.0, E=1e30, A=1e6, G=0.9, U=0.0, D=0.0)
    unstable = CivState(Phi=5.0, E=1e30, A=1e6, G=0.1, U=0.9, D=2.0)
    assert aeon.gate_success(stable, p) > aeon.gate_success(unstable, p)


def test_gate_success_is_probability():
    p = Params.default()
    c = CivState(Phi=5.0, E=1e34, A=1e8)
    v = aeon.gate_success(c, p)
    assert 0.0 <= v <= 1.0


def test_kappa_verdict_sampling():
    rng = Rng(1)
    # a low-mastery civ mostly meets the Absolute Verdict (nothing survives)
    low = CivState(Phi=4.0)
    verdicts = [aeon.resolve_kappa_verdict(low, rng).name for _ in range(200)]
    assert verdicts.count("Absolute Verdict") > verdicts.count("Madman's Theorem")


def test_internal_instability():
    calm = CivState(G=0.9, U=0.0, D=0.0)
    chaos = CivState(G=0.1, U=0.9, D=2.0)
    assert aeon.internal_instability(chaos) > aeon.internal_instability(calm)
