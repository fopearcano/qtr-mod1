"""Command-line interface for the QTR deep-time simulation.

Subcommands::

    qtr run       run one alternate history and print a summary
    qtr mc        run a Monte-Carlo ensemble and print probability curves
    qtr report    run an ensemble and write a self-contained HTML codex report
    qtr route     show the current field route between two star systems
    qtr ladder    print the Phi / Kardashev / vessel-class ladders (lore)
    qtr manifest  print the epistemic manifest (empirical/extrapolative/speculative)
"""

from __future__ import annotations

import argparse
import sys

from . import __version__, epistemic, lore, montecarlo, scenarios, simulate
from .params import Params


def _apply_common(p: Params, args) -> Params:
    if args.t_max is not None:
        p.sim.t_max = args.t_max
    if args.seed is not None:
        p.sim.seed = args.seed
    return p


# --------------------------------------------------------------------------
def cmd_run(args) -> int:
    p = scenarios.preset(args.preset)
    p = _apply_common(p, args)
    p.sim.record_every = max(1, int(p.sim.t_max / 20))
    world = scenarios.build_world(p, n_nodes=args.nodes, n_civs=args.civs)
    traj = simulate.run(world)

    print(f"QTR history  (preset={args.preset}, seed={p.sim.seed}, "
          f"nodes={args.nodes}, civs={args.civs}, t_max={p.sim.t_max:g})")
    print(f"events: {traj.event_counts()}")
    print()
    header = (f"{'civilization':<22} {'alive':<5} {'K':>5} {'Phi':>5} {'lvl':>3} "
              f"{'G':>4} {'I':>4} {'stars':>6} {'brk':>3} {'col':>3} {'aeon':>4}")
    print(header)
    print("-" * len(header))
    for c in sorted(traj.final["civs"], key=lambda c: -c["Phi"]):
        print(f"{c['name'][:22]:<22} {str(c['alive']):<5} {c['K']:>5.2f} "
              f"{c['Phi']:>5.2f} {c['phi_level']:>3d} {c['G']:>4.2f} "
              f"{c['I']:>4.2f} {c['stars']:>6d} {c['breakthroughs']:>3d} "
              f"{c['collapses']:>3d} {c['aeon']:>4d}")
    return 0


def cmd_mc(args) -> int:
    p = scenarios.preset(args.preset)
    p = _apply_common(p, args)
    p.sim.record_every = max(1, int(p.sim.t_max / 12))

    def progress(i, n):
        print(f"\r  running history {i}/{n} ...", end="", file=sys.stderr, flush=True)

    ens = montecarlo.run_ensemble(p, n_runs=args.runs, base_seed=p.sim.seed,
                                  n_nodes=args.nodes, n_civs=args.civs,
                                  progress=progress)
    print("", file=sys.stderr)
    print(f"QTR ensemble  (preset={args.preset}, runs={ens.n_runs}, "
          f"nodes={args.nodes}, civs={args.civs}, t_max={p.sim.t_max:g})")
    times = " ".join(f"{int(t):>6d}" for t in ens.times)
    print(f"\n{'t ->':<26}{times}")

    def row(label, values, fmt="{:>6.2f}"):
        print(f"{label:<26}" + " ".join(fmt.format(v) for v in values))

    print("\nP(some civ reaches Phi >= L, by t):")
    for lvl in (2, 3, 4, 5, 6):
        row(f"  Phi >= {lvl} ({lore.PHI_LEVELS[lvl].qtr_name[:14]})",
            ens.p_phi_ge[lvl])
    print("\nP(some civ reaches K >= k, by t):")
    for k in (1.0, 2.0, 3.0, 4.0):
        row(f"  K >= {k:g} ({lore.k_domain(k)[:14]})", ens.p_k_ge[k])
    print()
    row("P(stable galactic empire)", ens.p_stable_empire)
    row("P(any civ alive)", ens.p_any_alive)
    row("mean deepest Phi level", ens.mean_max_phi)
    row("mean highest K", ens.mean_max_k)
    print(f"\nsurvival fraction: {ens.survival_fraction():.2f}   "
          f"P(Phi>=3 by end): {ens.prob_phi_ge_by_end(3):.2f}   "
          f"P(K>=3 by end): {ens.prob_k_ge_by_end(3.0):.2f}")
    return 0


def cmd_report(args) -> int:
    from . import report
    p = scenarios.preset(args.preset)
    p = _apply_common(p, args)
    p.sim.record_every = max(1, int(p.sim.t_max / 16))

    def progress(i, n):
        print(f"\r  running history {i}/{n} ...", end="", file=sys.stderr, flush=True)

    ens = montecarlo.run_ensemble(p, n_runs=args.runs, base_seed=p.sim.seed,
                                  n_nodes=args.nodes, n_civs=args.civs,
                                  progress=progress)
    # one representative example history for the narrative section
    world = scenarios.build_world(p, n_nodes=args.nodes, n_civs=args.civs)
    example = simulate.run(world)
    print("", file=sys.stderr)

    html = report.build_report(ens, example, p, preset=args.preset,
                               nodes=args.nodes, civs=args.civs)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"wrote {args.out}  ({len(html):,} bytes)")
    return 0


def cmd_route(args) -> int:
    p = scenarios.preset("default")
    world = scenarios.build_world(p, seed=args.seed or 0, n_nodes=args.nodes,
                                  n_civs=1)
    for _ in range(args.warm):
        world.ocean.step(world.t, 1.0)
        world.t += 1.0
    from .field import travel
    a = args.a % args.nodes
    b = args.b % args.nodes
    rep = world.ocean.route_report(a, b)
    print(f"field route  system-{a:04d} -> system-{b:04d}")
    print(f"  reachable        : {rep['reachable']}")
    print(f"  ordinary distance: {rep['ordinary_distance']:.2f} ly")
    print(f"  field distance   : {rep['field_distance']:.3f}")
    print(f"  hops             : {len(rep['path'])}")
    print(f"  mean index n_Phi : {rep['mean_index']:.3f}  ({rep['hazard']})")
    print("\n  by vessel class (guidelines section 10):")
    for phi in (2, 3, 4, 5, 6):
        v = travel.best_vessel(float(phi))
        if v is None:
            continue
        tr = travel.travel_time(world.network, world.ocean, a, b, v, p.travel)
        if tr.reachable:
            print(f"    {v.name:<8} ({v.qtr_class:<18}) tau={tr.tau_total:>9.3f}  "
                  f"v_app={tr.v_app_over_c:>10.3g} c  fail={tr.failure_prob:.3f}")
    return 0


def cmd_ladder(args) -> int:
    print("Field-mastery ladder (guidelines section 8  <->  QTR codex):")
    for lv in lore.PHI_LEVELS:
        print(f"  Phi_{lv.level}: {lv.capability}")
        print(f"         QTR: {lv.qtr_name} -- {lv.note}")
    print("\nKardashev ladder (guidelines section 7):")
    for kl in lore.K_LEVELS:
        print(f"  K ~ {kl.level:>3.0f}: {kl.domain}")
    print("\nVessel / ship classes (guidelines section 10  <->  QTR ship classes):")
    for v in lore.VESSEL_CLASSES:
        print(f"  {v.name:<8} | {v.qtr_class:<18} | {v.archetype:<22} | "
              f"Phi>={v.min_phi} | {v.function}")
    print("\nHazard spine (guidelines section 9 refractive index  <->  QTR):")
    for h in lore.HAZARD_SPINE:
        print(f"  n_Phi~{h.n_phi:<10g} {h.index_band:<10} {h.name} -- {h.note}")
    return 0


def cmd_manifest(args) -> int:
    print("Epistemic manifest (guidelines section 2; design rule 12):\n")
    current = None
    for tag in epistemic.manifest():
        if tag.layer is not current:
            current = tag.layer
            print(f"[{str(tag.layer).upper()}]")
        print(f"  - {tag.name}: {tag.note}")
    return 0


def cmd_eras(args) -> int:
    from .deeptime import eras
    print("The civilizational era ladder (deep-time framework, diagram 1):\n")
    for e in eras.ERAS:
        krange = f"{e.k_lo:g}" if e.k_lo == e.k_hi else f"{e.k_lo:g}-{e.k_hi:g}"
        prange = f"{e.phi_lo}" if e.phi_lo == e.phi_hi else f"{e.phi_lo}-{e.phi_hi}"
        yr = (f"{e.time_years/1e9:g} Gyr" if e.time_years >= 1e9
              else f"{e.time_years/1e6:g} Myr" if e.time_years >= 1e6
              else f"{e.time_years:g} yr")
        print(f"  {e.level}. {e.level_name:<12} {e.era_name}")
        print(f"       K {krange:<8} Phi {prange:<6} ~{yr}")
        for a in e.attributes:
            print(f"         - {a}")
    print(f"\n  {eras.PRINCIPLE}")
    return 0


def cmd_cosmos(args) -> int:
    from .deeptime import cosmos
    print("Cosmological substrate (deep-time framework, diagrams 2, 4, 5):\n")
    print("LCDM timeline (era | time span | free-energy availability):")
    for ce in cosmos.COSMIC_ERAS:
        end = "inf" if ce.t_end_years == float("inf") else f"{ce.t_end_years:.0e}"
        print(f"  {ce.name:<26} {ce.t_start_years:.0e} - {end:<8} "
              f"avail={ce.availability:.2f}  {ce.note}")
    print("\nUltimate-fate models (diagram 4):")
    for f in cosmos.FATES:
        print(f"  {f.name:<28} begin={f.beginning}; end={f.end_state}")
    print("\nPenrose CCC aeon lifecycle (diagram 2):")
    print("  " + " -> ".join(cosmos.AEON_LIFECYCLE))
    return 0


def cmd_species(args) -> int:
    from .deeptime import species
    print("Projected species spectrum (deep-time framework, diagram 3):\n")
    for s in species.SPECIES:
        print(f"  [{s.plausibility:<10}] {s.name}")
        print(f"       {s.body_plan} | {s.environment} | {s.mind_type} minds")
        print(f"       {s.note}")
    print("\nFrom ego to cosmic self-reference:")
    print("  " + " -> ".join(species.SELF_REFERENCE_SCALE))
    return 0


def cmd_deeptime(args) -> int:
    from .kernel import DeepTimeKernel
    p = scenarios.preset(args.preset)
    p = _apply_common(p, args)
    p.sim.record_every = max(1, int(p.sim.t_max / 24))
    k = DeepTimeKernel(p, n_nodes=args.nodes, n_civs=args.civs)
    h = k.run_history(seed=p.sim.seed)
    era, best = h.final_era()
    print(f"QTR deep-time history  (seed={p.sim.seed}, nodes={args.nodes}, "
          f"civs={args.civs})")
    print(f"\nleading civilization: {best['name']}")
    print(f"  final era : {era.level}. {era.era_name}")
    print(f"  K={best['K']:.2f}  Phi={best['Phi']:.2f}  level={best['level_scalar']:.2f}"
          f"  species={best['species']}")
    print(f"  self-reference: {best['self_reference']}")
    print(f"  cosmic era: {h.trajectory.final['cosmic_era']} "
          f"(~{h.trajectory.final['cosmic_year']:.1e} yr, "
          f"aeon stage: {h.trajectory.final['aeon_stage']})")
    print("\nera alignment (era | diagram anchor | simulated | log10 offset):")
    for name, anchor, sim, off in k.alignment(h):
        sim_s = f"{sim:.1e}yr" if sim else "  not reached"
        off_s = f"{off:+.1f} dec" if off is not None else ""
        print(f"  {name:<34} {anchor:.0e}yr   {sim_s:<14} {off_s}")
    return 0


# --------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="qtr",
        description="Deep-Time Civilizational System -- QTR universe simulator.")
    ap.add_argument("--version", action="version", version=f"qtr {__version__}")
    sub = ap.add_subparsers(dest="command", required=True)

    def add_common(sp, with_preset=True):
        if with_preset:
            sp.add_argument("--preset", default="default",
                            choices=scenarios.PRESETS, help="calibration preset")
        sp.add_argument("--seed", type=int, default=None, help="base random seed")
        sp.add_argument("--nodes", type=int, default=300, help="star-system nodes")
        sp.add_argument("--civs", type=int, default=12, help="civilizations")
        sp.add_argument("--t-max", dest="t_max", type=float, default=None,
                        help="total simulated time")

    sp = sub.add_parser("run", help="run one alternate history")
    add_common(sp)
    sp.set_defaults(func=cmd_run)

    sp = sub.add_parser("mc", help="run a Monte-Carlo ensemble")
    add_common(sp)
    sp.add_argument("--runs", type=int, default=24, help="number of histories")
    sp.set_defaults(func=cmd_mc)

    sp = sub.add_parser("report", help="write a self-contained HTML report")
    add_common(sp)
    sp.add_argument("--runs", type=int, default=24, help="number of histories")
    sp.add_argument("--out", default="qtr_report.html", help="output HTML path")
    sp.set_defaults(func=cmd_report)

    sp = sub.add_parser("route", help="show a field route between two systems")
    sp.add_argument("a", type=int, nargs="?", default=0, help="source system id")
    sp.add_argument("b", type=int, nargs="?", default=1, help="target system id")
    sp.add_argument("--seed", type=int, default=0)
    sp.add_argument("--nodes", type=int, default=400)
    sp.add_argument("--warm", type=int, default=20,
                    help="weather steps to evolve before routing")
    sp.set_defaults(func=cmd_route)

    sp = sub.add_parser("ladder", help="print the Phi/K/vessel/hazard ladders")
    sp.set_defaults(func=cmd_ladder)

    sp = sub.add_parser("manifest", help="print the epistemic manifest")
    sp.set_defaults(func=cmd_manifest)

    # -- deep-time framework --
    sp = sub.add_parser("eras", help="print the civilizational era ladder (diagram 1)")
    sp.set_defaults(func=cmd_eras)

    sp = sub.add_parser("cosmos", help="print the cosmological substrate (diagrams 2,4,5)")
    sp.set_defaults(func=cmd_cosmos)

    sp = sub.add_parser("species", help="print the projected species spectrum (diagram 3)")
    sp.set_defaults(func=cmd_species)

    sp = sub.add_parser("deeptime", help="run one history and show its era progression")
    add_common(sp)
    sp.set_defaults(func=cmd_deeptime)

    return ap


def main(argv=None) -> int:
    ap = build_parser()
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
