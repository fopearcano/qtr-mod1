"""JSON serialization of the engine for the interactive web interface.

Turns a :class:`~qtr.world.World` history and a Monte-Carlo ensemble into the
compact JSON shapes the browser front-end renders. Uses only the public engine
API; no numpy.
"""

from __future__ import annotations

import math
from dataclasses import replace
from typing import Any, Dict, List

from . import lore, constants
from .deeptime import eras, cosmos, species
from .params import Params
from .scenarios import build_world
from . import simulate, montecarlo, webmeta


# --- helpers -----------------------------------------------------------------
def _downsample(idx: List[int], cap: int = 140) -> List[int]:
    n = len(idx)
    if n <= cap:
        return idx
    step = n / cap
    return [idx[min(n - 1, int(i * step))] for i in range(cap)]


def _interp(xs: List[float], ys: List[float], x: float) -> float:
    if not xs:
        return 0.0
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            x0, x1 = xs[i - 1], xs[i]
            y0, y1 = ys[i - 1], ys[i]
            f = (x - x0) / (x1 - x0) if x1 > x0 else 0.0
            return y0 + f * (y1 - y0)
    return ys[-1]


# --- config payload ----------------------------------------------------------
def config_payload(default_nodes: int = 120, default_civs: int = 6) -> Dict[str, Any]:
    p = Params.default()
    defaults = webmeta.params_to_flat(p)
    defaults["n_nodes"] = default_nodes
    defaults["n_civs"] = default_civs
    return {
        "defaults": defaults,
        "meta": webmeta.PARAM_META,
        "tags": webmeta.TAG_MEANING,
        "phi_ladder": [{"level": l.level, "capability": l.capability, "qtr_name": l.qtr_name, "note": l.note}
                       for l in lore.PHI_LEVELS],
        "k_ladder": [{"level": k.level, "domain": k.domain} for k in lore.K_LEVELS],
        "vessel_classes": [{"name": v.name, "qtr_class": v.qtr_class, "archetype": v.archetype,
                            "function": v.function, "min_phi": v.min_phi} for v in lore.VESSEL_CLASSES],
        "oct_ladder": [{"phi_min": pmin, "oct": oct_l, "class": cl, "name": nm, "reach": reach}
                       for pmin, oct_l, cl, nm, reach in webmeta.OCT_LADDER],
        "civ_eras": [{"level": e.level, "name": e.level_name, "era_name": e.era_name,
                      "k_lo": e.k_lo, "k_hi": e.k_hi, "phi_lo": e.phi_lo, "phi_hi": e.phi_hi,
                      "time_years": e.time_years, "attributes": list(e.attributes)}
                     for e in eras.ERAS],
        "cosmo_eras": [{"name": c.name, "start": c.t_start_years,
                        "end": (None if math.isinf(c.t_end_years) else c.t_end_years),
                        "availability": c.availability, "note": c.note} for c in cosmos.COSMIC_ERAS],
        "cosmic_fates": [{"name": f.name, "weight": cosmos._FATE_WEIGHTS.get(f.name, 0.0),
                          "end_state": f.end_state} for f in cosmos.FATES],
        "species": [{"name": s.name, "plausibility": s.plausibility, "body_plan": s.body_plan,
                     "environment": s.environment, "mind_type": s.mind_type, "note": s.note}
                    for s in species.SPECIES],
        "self_reference_scale": list(species.SELF_REFERENCE_SCALE),
        "qtr_layers": [{"key": k, "name": n, "answers": a} for k, n, a in webmeta.QTR_LAYERS],
        "qtr_postulates": [{"key": k, "name": n, "text": t} for k, n, t in webmeta.QTR_POSTULATES],
        "lambda_l": [{"sym": s, "meaning": m} for s, m in lore.FIVE_VALUED_LOGIC],
        "nav_doors": [{"axis": ax, "door": d, "text": t, "phi": ph} for ax, d, t, ph in webmeta.NAV_DOORS],
        "kappa_verdicts": [{"name": v.name, "survives": v.survives, "note": v.note}
                           for v in lore.KAPPA_VERDICTS],
        "cosmic": {
            "year0": constants.COSMIC_TIME_MIN_YEARS,
            "year_end": constants.COSMIC_TIME_MAX_YEARS,
            "narrative_year": constants.DEEP_NARRATIVE_PRESENT_YEARS,
            "self_ref_year": getattr(constants, "SELF_REFERENCE_YEARS", 1.0e13),
            "trans_year": getattr(constants, "TRANS_UNIVERSAL_YEARS", 1.0e14),
            "universe_age_now": constants.PRESENT_UNIVERSE_AGE_YEARS,
        },
        "questions": ["P(K>=1)", "P(K>=2)", "P(K>=3)", "P(K>=4)", "P(K>=5)",
                      "P(Phi>=3)", "P(Phi>=5)", "P(Phi>=6 chronal)",
                      "P(stable galactic empire)", "P(survival)"],
    }


# --- single run --------------------------------------------------------------
def run_snapshot(flat: Dict[str, Any], n_nodes: int, n_civs: int,
                 record_every: int = 20) -> Dict[str, Any]:
    p = webmeta.apply_overrides(Params.default(), flat)
    p = replace(p, sim=replace(p.sim, record_every=record_every))
    world = build_world(p, n_nodes=n_nodes, n_civs=n_civs)
    traj = simulate.run(world)

    times = traj.times
    cyears = traj.cosmic_years
    idx = _downsample(list(range(len(times))))

    # per-sample frontier aggregates
    n = len(times)
    Kmax = [0.0] * n; Phimax = [0.0] * n; Lmax = [1.0] * n
    Ntot = [0.0] * n; Atot = [0.0] * n; nalive = [0] * n; stars = [0] * n
    per_civ: Dict[int, List[list]] = {}
    for cid, s in traj.series.items():
        pc = []
        for i in range(n):
            if s["alive"][i] > 0.5:
                k = s["K"][i]; ph = s["Phi"][i]
                lvl = eras.level_scalar(k, ph)
                Kmax[i] = max(Kmax[i], k); Phimax[i] = max(Phimax[i], ph); Lmax[i] = max(Lmax[i], lvl)
                Ntot[i] += s["N"][i]; Atot[i] += s["A"][i]; nalive[i] += 1; stars[i] += s["stars"][i]
                pc.append([cyears[i], lvl])
        if pc:
            per_civ[cid] = [pc[j] for j in _downsample(list(range(len(pc))), 100)]

    def col(arr):
        return [round(arr[i], 4) for i in idx]
    series = {
        "t": [round(times[i], 2) for i in idx],
        "cosmic_year": [cyears[i] for i in idx],
        "K_max": col(Kmax), "Phi_max": col(Phimax), "level_max": col(Lmax),
        "N_total": col(Ntot), "A_mean": [round(Atot[i] / max(nalive[i], 1), 3) for i in idx],
        "n_civ": [nalive[i] for i in idx], "stars_total": [stars[i] for i in idx],
    }
    ladder_frontier = [[cyears[i], round(Lmax[i], 3)] for i in idx]

    # events -> attach cosmic_year
    events = []
    for e in traj.events:
        et = e.get("t", 0.0)
        events.append({"kind": e.get("type", "?"), "t": et,
                       "cosmic_year": _interp(times, cyears, et),
                       "civ": e.get("civ", e.get("cid", -1)),
                       "detail": e.get("conversion") or e.get("to_aeon") or ""})

    # civ table from final snapshot
    fin = traj.final
    civ_table = []
    for c in fin["civs"]:
        if not c["alive"]:
            continue
        oct_l, vclass, vname = webmeta.oct_reach(int(c["phi_level"]))
        civ_table.append({
            "civ": c["cid"], "name": c.get("name", "civ"), "era_level": c["era_level"],
            "era": c["era_name"], "K": round(c["K"], 2), "Phi": round(c["Phi"], 2),
            "phi_level": c["phi_level"], "oct": oct_l, "vessel": vclass, "vessel_name": vname,
            "stars": c["stars"], "aeon": c["aeon"], "species": c.get("species", ""),
            "self_reference": c.get("self_reference", ""),
        })
    civ_table.sort(key=lambda r: (-r["era_level"], -r["stars"]))

    graph = _graph_snapshot(world)

    return {
        "series": series,
        "ladder": {"frontier": ladder_frontier, "per_civ": per_civ,
                   "year0": constants.COSMIC_TIME_MIN_YEARS,
                   "year_end": constants.COSMIC_TIME_MAX_YEARS,
                   "narrative_year": constants.DEEP_NARRATIVE_PRESENT_YEARS},
        "events": events, "n_events": len(events),
        "civ_table": civ_table,
        "cosmos": {"cosmic_year": fin["cosmic_year"], "cosmo_era": fin["cosmic_era"],
                   "aeon_stage": fin.get("aeon_stage", ""), "fate": fin["fate"],
                   "max_aeon": max((c["aeon"] for c in fin["civs"]), default=0)},
        "graph": graph,
        "params": {**flat, "n_nodes": n_nodes, "n_civs": n_civs},
    }


def _graph_snapshot(world, max_edges: int = 360) -> Dict[str, Any]:
    nodes = world.network.nodes
    if not nodes:
        return {"nodes": [], "edges": []}
    xs = [n.x for n in nodes]; ys = [n.y for n in nodes]
    span = max(max(abs(v) for v in xs), max(abs(v) for v in ys), 1.0)
    occupant = {}
    for c in world.civs:
        if not c.alive:
            continue
        for nid in c.nodes:
            occupant[nid] = c.cid
    id2i = {n.nid: i for i, n in enumerate(nodes)}
    out_nodes = []
    pmax = max((getattr(n, "population", 0.0) for n in nodes), default=1.0) or 1.0
    for n in nodes:
        out_nodes.append({
            "id": id2i[n.nid], "x": n.x / span, "y": n.y / span,
            "civ": occupant.get(n.nid, -1),
            "pop": getattr(n, "population", 0.0),
            "capital": any(c.alive and c.home_node == n.nid for c in world.civs),
        })
    # edges: nearest neighbours by ordinary distance (visual field graph)
    edges = []
    k = 3
    for n in nodes:
        d = sorted(((math.dist((n.x, n.y, n.z), (m.x, m.y, m.z)), m.nid)
                    for m in nodes if m.nid != n.nid))[:k]
        for dist, mid in d:
            a, b = id2i[n.nid], id2i[mid]
            if a < b:
                edges.append({"s": a, "t": b, "w": 1.0})
        if len(edges) >= max_edges:
            break
    return {"nodes": out_nodes, "edges": edges[:max_edges]}


# --- ensemble ----------------------------------------------------------------
def ensemble_summary(flat: Dict[str, Any], n_runs: int, n_nodes: int, n_civs: int,
                     progress=None) -> Dict[str, Any]:
    p = webmeta.apply_overrides(Params.default(), flat)
    ens = montecarlo.run_ensemble(p, n_runs=n_runs, n_nodes=n_nodes, n_civs=n_civs,
                                  progress=progress)
    idx = _downsample(list(range(len(ens.times))))
    cy = [ens.cosmic_years[i] for i in idx]

    def curve(arr):
        return [round(arr[i], 4) for i in idx]

    probs = {
        "P(K>=1)": ens.prob_k_ge_by_end(1.0), "P(K>=2)": ens.prob_k_ge_by_end(2.0),
        "P(K>=3)": ens.prob_k_ge_by_end(3.0), "P(K>=4)": ens.prob_k_ge_by_end(4.0),
        "P(K>=5)": ens.prob_k_ge_by_end(5.0),
        "P(Phi>=3)": ens.prob_phi_ge_by_end(3), "P(Phi>=5)": ens.prob_phi_ge_by_end(5),
        "P(Phi>=6 chronal)": ens.prob_phi_ge_by_end(6),
        "P(stable galactic empire)": ens.p_stable_empire[-1] if ens.p_stable_empire else 0.0,
        "P(survival)": ens.p_any_alive[-1] if ens.p_any_alive else 0.0,
    }
    stderr = {q: round(math.sqrt(max(v * (1 - v), 0.0) / max(n_runs, 1)), 4) for q, v in probs.items()}

    return {
        "n_runs": n_runs,
        "probabilities": {q: round(v, 4) for q, v in probs.items()},
        "stderr": stderr,
        "cosmic_year": cy,
        "mean_series": {
            "level_max": curve(ens.mean_level),
            "K_max": curve(ens.mean_max_k),
            "Phi_max": curve(ens.mean_max_phi),
            "survival": curve(ens.p_any_alive),
            "empire": curve(ens.p_stable_empire),
        },
        "year0": constants.COSMIC_TIME_MIN_YEARS,
        "year_end": constants.COSMIC_TIME_MAX_YEARS,
        "narrative_year": constants.DEEP_NARRATIVE_PRESENT_YEARS,
    }
