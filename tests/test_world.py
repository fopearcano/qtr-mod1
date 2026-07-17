"""Integration tests: world, simulate, scenarios, montecarlo (sec 24, 25, 29)."""

from __future__ import annotations

from qtr import montecarlo, simulate
from qtr.params import Params
from qtr.scenarios import build_world, preset, PRESETS


def _fast_params(t_max=120):
    p = Params.default()
    p.sim.t_max = t_max
    p.sim.record_every = 20
    return p


def test_world_builds_and_steps():
    p = _fast_params()
    world = build_world(p, seed=0, n_nodes=60, n_civs=5)
    assert len(world.civs) == 5
    assert len(world.network.nodes) == 60
    ev = world.step()
    assert isinstance(ev, list)


def test_population_syncs_from_nodes():
    p = _fast_params()
    world = build_world(p, seed=1, n_nodes=60, n_civs=4)
    civ = world.civs[0]
    world._sync_population(civ)
    assert civ.N > 0  # N derives from controlled node populations


def test_simulation_runs_and_records():
    p = _fast_params()
    world = build_world(p, seed=2, n_nodes=60, n_civs=5)
    traj = simulate.run(world)
    assert len(traj.times) >= 2
    for cid, series in traj.series.items():
        assert len(series["Phi"]) == len(traj.times)
        assert len(series["K"]) == len(traj.times)


def test_run_is_reproducible():
    p = _fast_params()
    w1 = build_world(p, seed=5, n_nodes=60, n_civs=5)
    w2 = build_world(p, seed=5, n_nodes=60, n_civs=5)
    t1 = simulate.run(w1)
    t2 = simulate.run(w2)
    f1 = [(c["cid"], round(c["Phi"], 6), round(c["K"], 6)) for c in t1.final["civs"]]
    f2 = [(c["cid"], round(c["Phi"], 6), round(c["K"], 6)) for c in t2.final["civs"]]
    assert f1 == f2


def test_events_are_produced_over_time():
    p = _fast_params(t_max=400)
    world = build_world(p, seed=3, n_nodes=80, n_civs=6)
    traj = simulate.run(world)
    counts = traj.event_counts()
    # over 400 steps at least breakthroughs should occur
    assert counts.get("breakthrough", 0) > 0


def test_all_presets_build():
    for name in PRESETS:
        p = preset(name)
        p.sim.t_max = 40
        p.sim.record_every = 20
        world = build_world(p, seed=0, n_nodes=40, n_civs=3)
        simulate.run(world)


def test_montecarlo_probabilities_valid():
    p = _fast_params(t_max=200)
    ens = montecarlo.run_ensemble(p, n_runs=6, n_nodes=50, n_civs=4)
    # all probabilities in [0,1]
    for level, curve in ens.p_phi_ge.items():
        assert all(0.0 <= v <= 1.0 for v in curve)
    # "by t" curves are monotone non-decreasing
    for curve in ens.p_phi_ge.values():
        assert all(b >= a - 1e-9 for a, b in zip(curve, curve[1:]))
    assert 0.0 <= ens.survival_fraction() <= 1.0


def test_montecarlo_reproducible():
    p = _fast_params(t_max=150)
    e1 = montecarlo.run_ensemble(p, n_runs=4, base_seed=10, n_nodes=50, n_civs=4)
    e2 = montecarlo.run_ensemble(p, n_runs=4, base_seed=10, n_nodes=50, n_civs=4)
    assert e1.p_phi_ge[2] == e2.p_phi_ge[2]
    assert [r["max_k"] for r in e1.runs] == [r["max_k"] for r in e2.runs]
