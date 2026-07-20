"""Tests for the deep-time framework: eras, cosmos, species, kernel."""

from __future__ import annotations

import math

from qtr.deeptime import cosmos, eras, species
from qtr.kernel import DeepTimeKernel
from qtr.params import Params
from qtr.state import CivState


# -- eras (diagram 1) -------------------------------------------------------
def test_seven_eras_ordered():
    assert len(eras.ERAS) == 7
    levels = [e.level for e in eras.ERAS]
    assert levels == [1, 2, 3, 4, 5, 6, 7]
    # time anchors strictly increase along the ladder
    times = [e.time_years for e in eras.ERAS]
    assert times == sorted(times)


def test_era_classification_matches_ladder():
    assert eras.classify(0.7, 0.0).level == 1     # contemporary Earth
    assert eras.classify(1.5, 1.0).level == 2     # solar
    assert eras.classify(2.0, 2.0).level == 3     # diaspora
    assert eras.classify(2.7, 3.0).level == 4     # galactic empires (K<3)
    assert eras.classify(3.2, 3.5).level == 5     # oceanic (K>=3 at Phi~3)
    assert eras.classify(4.5, 4.5).level == 6     # eonic (K>=4 at Phi~4)
    assert eras.classify(5.0, 6.0).level == 7     # chronal


def test_level_scalar_monotone_in_phi():
    lo = eras.level_scalar(3.0, 2.0)
    hi = eras.level_scalar(3.0, 4.0)
    assert 1.0 <= lo <= hi <= 7.0


def test_k_phi_coupling_target():
    # deeper energy mastery entitles deeper field mastery (co-advancement)
    assert eras.era_target_phi(1.0) < eras.era_target_phi(3.0) \
        < eras.era_target_phi(5.0)


# -- cosmos (diagrams 2, 4, 5) ---------------------------------------------
def test_cosmic_eras_cover_timeline():
    # eras are contiguous and ordered from the Big Bang outward
    assert cosmos.COSMIC_ERAS[0].t_start_years == 0.0
    assert cosmos.COSMIC_ERAS[-1].t_end_years == math.inf
    for a, b in zip(cosmos.COSMIC_ERAS, cosmos.COSMIC_ERAS[1:]):
        assert a.t_end_years == b.t_start_years


def test_energy_availability_declines():
    # abundant during the stelliferous era, near zero at heat death
    assert cosmos.energy_availability(1.0e10) > 0.8
    assert cosmos.energy_availability(1.0e10) > cosmos.energy_availability(1.0e40)
    assert cosmos.energy_availability(1.0e105) < 0.05


def test_fates_include_ccc():
    names = {f.name for f in cosmos.FATES}
    assert "Penrose CCC" in names
    assert "Heat Death / Big Freeze" in names
    assert len(cosmos.FATES) == 6


def test_aeon_lifecycle_stage():
    assert cosmos.aeon_lifecycle_stage(1.0e10) == "galaxies and stars"
    assert cosmos.aeon_lifecycle_stage(1.0e50) in cosmos.AEON_LIFECYCLE


def test_cosmic_clock_maps_time():
    clock = cosmos.CosmicClock(t_max=1000.0)
    y0 = clock.years(0.0)
    y1 = clock.years(1000.0)
    assert y0 < y1
    assert y0 >= 1.0e2 - 1
    assert y1 <= 5.0e11 + 1


# -- species (diagram 3) ----------------------------------------------------
def test_eight_species_with_valid_plausibility():
    assert len(species.SPECIES) == 8
    for s in species.SPECIES:
        assert s.plausibility in species.PLAUSIBILITY
        assert s.body_plan in species.BODY_PLANS


def test_species_profile_follows_mind_mix():
    c = CivState()
    c.N_baseline, c.N_artificial = 1e9, 0.0
    assert species.profile(c).mind_type == "baseline"
    c.N_artificial = 1e12
    assert species.profile(c).mind_type == "artificial"


def test_self_reference_widens_with_level():
    assert species.self_reference_scale(1.0) == "individual self"
    assert species.self_reference_scale(7.0) == "universal self-reference"


# -- kernel -----------------------------------------------------------------
def test_kernel_runs_history_with_eras():
    p = Params.default()
    p.sim.t_max = 200
    p.sim.record_every = 40
    k = DeepTimeKernel(p, n_nodes=60, n_civs=5)
    h = k.run_history(seed=1)
    assert len(h.level) == len(h.cosmic_years)
    assert all(1.0 <= v <= 7.0 for v in h.level)
    era, best = h.final_era()
    assert 1 <= era.level <= 7
    # alignment rows exist for all seven eras
    assert len(k.alignment(h)) == 7


def test_snapshot_carries_deeptime_fields():
    from qtr.scenarios import build_world
    from qtr import simulate
    p = Params.default()
    p.sim.t_max = 120
    p.sim.record_every = 60
    world = build_world(p, seed=2, n_nodes=50, n_civs=4)
    traj = simulate.run(world)
    for c in traj.final["civs"]:
        assert "era_level" in c and 1 <= c["era_level"] <= 7
        assert "species" in c
        assert "self_reference" in c
    assert "cosmic_era" in traj.final
    assert len(traj.cosmic_years) == len(traj.times)
