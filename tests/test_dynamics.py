"""Tests for the dynamics modules (guidelines sections 6-19)."""

from __future__ import annotations

from qtr.dynamics import (cognition, collapse, energy, field_mastery,
                          governance, ideas, knowledge, longevity, society)
from qtr.params import Params
from qtr.rng import Rng
from qtr.state import CivState


class Ctx:
    """Minimal duck-typed context for unit-testing single-civ dynamics."""
    t = 0.0
    dt = 1.0

    def __init__(self, civ):
        self.civs = [civ]
        self.params = Params.default()
        self.rng = Rng(0)
        self.network = None

    def mean_governability(self, civ):
        return 0.7

    def per_capita_resource(self, civ):
        return 1.0

    def rival_pressure(self, civ):
        return 0.0

    def field_weight(self, a, b):
        return 0.0


def _civ(A=100.0, E=1e18, N=1e9, **kw):
    c = CivState(cid=0, A=A, E=E, N=N, **kw)
    cognition.update_minds(c, None, Params.default())
    return c


def test_knowledge_growth_positive_and_saturates():
    p = Params.default()
    c = _civ(A=10.0)
    c.A_max = 100.0
    d_low = knowledge.drift(c, Ctx(c), p)["A"]
    c.A = 99.0
    d_high = knowledge.drift(c, Ctx(c), p)["A"]
    assert d_low > 0
    assert d_high < d_low  # growth slows near the paradigm ceiling (design rule 1)


def test_knowledge_readiness_monotone():
    p = Params.default()
    c = _civ(A=10.0)
    c.A_max = 100.0
    r_low = knowledge.readiness(c, p)
    c.A = 95.0
    r_high = knowledge.readiness(c, p)
    assert r_high > r_low


def test_energy_kardashev_monotone():
    p = Params.default()
    assert energy.kardashev(1e22, p) < energy.kardashev(1e28, p)


def test_energy_territory_raises_ceiling():
    p = Params.default()
    c = _civ()
    base = energy.effective_ceiling(c, p)
    c.nodes = set(range(50))
    with_terr = energy.effective_ceiling(c, p)
    assert with_terr > base


def test_field_mastery_ladder_cap():
    c = _civ()
    # no paradigms unlocked -> can only reach Phi ~ 1
    assert field_mastery.paradigm_cap(c) <= 1.0
    c.unlocked = {"Fusion", "Controlled entanglement", "Field immersion"}
    assert field_mastery.paradigm_cap(c) == 3.0  # Field immersion unlocks Phi_3
    c.unlocked.add("Universal self-reference")
    assert field_mastery.paradigm_cap(c) == 6.0


def test_cognition_weighted_sum():
    p = Params.default()
    c = CivState(N=1e9)
    c.N_baseline = 1e9
    c.N_artificial = 2e9
    c.N_post = 0.0
    c.N_collective = 0.0
    expected = p.cognition.h_baseline * 1e9 + p.cognition.h_artificial * 2e9
    assert abs(cognition.cognitive_capacity(c, p) - expected) < 1e-6


def test_longevity_increases_with_tech():
    p = Params.default()
    poor = _civ(A=10.0, L=80.0)
    rich = _civ(A=1e6, L=5000.0)
    lp = poor  # ensure same class access baseline
    assert (longevity.expected_lifespan(rich, 1.0, p)
            > longevity.expected_lifespan(poor, 1.0, p))


def test_longevity_class_inequality():
    p = Params.default()
    c = _civ(A=1e5, L=2000.0, I=0.6)
    spans = longevity.lifespans_by_class(c, p)
    assert spans["elite"] > spans["underclass"]  # class-based lifespan gap


def test_governance_bounded_equilibrium():
    p = Params.default()
    c = _civ(G=0.5, C=0.5, I=0.3, U=0.1, legitimacy=0.5)
    d = governance.drift(c, Ctx(c), p)
    # integrate a few steps; G must stay within [0,1]
    for _ in range(200):
        c.G += governance.drift(c, Ctx(c), p)["G"]
        c.clamp_physical()
    assert 0.0 <= c.G <= 1.0


def test_collapse_hazard_increases_with_stress():
    p = Params.default()
    calm = _civ(C=0.3, R=2.0, I=0.1, U=0.05, D=0.0, G=0.9, resilience=0.6)
    stressed = _civ(C=2.0, R=0.5, I=0.8, U=0.9, D=2.0, G=0.1, resilience=0.0)
    assert collapse.hazard(stressed, p) > collapse.hazard(calm, p)


def test_collapse_damage_applied():
    p = Params.default()
    p.collapse.h0 = 1e6  # force a collapse this step
    c = _civ(A=1000.0, E=1e20, Phi=4.0, G=0.8)
    a0, e0, phi0 = c.A, c.E, c.Phi
    events = collapse.events(c, Ctx(c), p, Rng(1), 1.0)
    assert events and events[0]["type"] == "collapse"
    assert c.A < a0 and c.E < e0 and c.Phi < phi0  # multiplicative knockdown


def test_ideas_bounded():
    p = Params.default()
    c = _civ()
    ideas.ensure_ideas(c, p)
    c.ideas[0] = 0.5
    for _ in range(100):
        ideas.step(c, Ctx(c), p, Rng(3), 1.0)
    assert all(0.0 <= v <= 1.0 for v in c.ideas)


def test_society_targets_move_axes():
    p = Params.default()
    c = _civ(R=0.0, C=0.0)
    c.nodes = set(range(30))
    d = society.drift(c, Ctx(c), p)
    assert d["R"] > 0  # resources grow toward their territory-scaled target
    assert d["C"] > 0  # complexity grows with territory
