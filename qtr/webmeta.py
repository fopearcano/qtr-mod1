"""Metadata for the interactive web interface.

Exposes a curated set of the engine's (deeply nested) parameters as flat,
slider-friendly paths, plus the QTR reference ladders the Model tab documents.
Kept separate from the engine so the simulation core stays UI-agnostic.
"""

from __future__ import annotations

import dataclasses
from typing import Any, Dict, Tuple

from .params import Params
from . import lore, constants


# --- curated parameters: flat "group.field" path -> UI metadata --------------
# n_nodes / n_civs are build_world() arguments, handled specially by the server.
PARAM_META: Dict[str, Dict[str, Any]] = {
    "n_nodes":                         {"group": "Scenario", "label": "Star systems", "tag": "E", "min": 20, "max": 400, "step": 10, "int": True},
    "n_civs":                          {"group": "Scenario", "label": "Civilizations", "tag": "E", "min": 1, "max": 20, "step": 1, "int": True},
    "sim.t_max":                       {"group": "Scenario", "label": "Sim time", "tag": "E", "min": 500, "max": 4000, "step": 100},
    "sim.seed":                        {"group": "Scenario", "label": "Random seed", "tag": "E", "min": 0, "max": 100000, "step": 1, "int": True},

    "knowledge.eta":                   {"group": "Knowledge", "label": "Research efficiency η", "tag": "E", "min": 0.05, "max": 0.6, "step": 0.01},
    "knowledge.breakthrough_rate":     {"group": "Knowledge", "label": "Breakthrough rate", "tag": "S", "min": 0.0, "max": 0.03, "step": 0.001},

    "energy.g_E":                      {"group": "Energy", "label": "Energy growth g_E", "tag": "X", "min": 0.02, "max": 0.5, "step": 0.01},
    "energy.territory_energy_factor":  {"group": "Energy", "label": "Territory energy factor", "tag": "X", "min": 20, "max": 600, "step": 10},

    "field_mastery.g_phi":             {"group": "Field", "label": "Field-mastery growth g_Φ", "tag": "S", "min": 0.01, "max": 0.2, "step": 0.005},
    "field_mastery.breakthrough_rate": {"group": "Field", "label": "Field paradigm rate", "tag": "S", "min": 0.0, "max": 0.03, "step": 0.001},

    "collapse.h0":                     {"group": "Collapse", "label": "Base collapse hazard", "tag": "E", "min": 0.0, "max": 0.03, "step": 0.001},
    "collapse.b5":                     {"group": "Collapse", "label": "Institutional shield", "tag": "E", "min": 0.0, "max": 3.0, "step": 0.05},

    "aeon.gate_bias":                  {"group": "Aeonic (CCC)", "label": "Crossover baseline logit", "tag": "S", "min": -8.0, "max": 0.0, "step": 0.2},
    "aeon.attempt_rate":               {"group": "Aeonic (CCC)", "label": "Crossover attempt rate", "tag": "S", "min": 0.0, "max": 0.05, "step": 0.002},
}

TAG_MEANING = {
    "E": "Empirical / calibratable from real data",
    "X": "Extrapolative but compatible with known physics",
    "S": "Speculative axiom of the fictional universe",
}


def _get(obj: Any, path: str) -> Any:
    for part in path.split("."):
        obj = getattr(obj, part)
    return obj


def params_to_flat(p: Params) -> Dict[str, Any]:
    """Current value of every curated parameter (excluding build_world args)."""
    out: Dict[str, Any] = {}
    for path in PARAM_META:
        if path in ("n_nodes", "n_civs"):
            continue
        out[path] = _get(p, path)
    return out


def apply_overrides(base: Params, flat: Dict[str, Any]) -> Params:
    """Return a copy of ``base`` with the given ``group.field`` overrides applied."""
    groups: Dict[str, Dict[str, Any]] = {}
    for path, val in (flat or {}).items():
        if path not in PARAM_META or path in ("n_nodes", "n_civs") or "." not in path:
            continue
        grp, fld = path.split(".", 1)
        groups.setdefault(grp, {})[fld] = val
    kwargs = {}
    for grp, fields in groups.items():
        sub = getattr(base, grp)
        clean = {k: v for k, v in fields.items() if hasattr(sub, k)}
        kwargs[grp] = dataclasses.replace(sub, **clean)
    return dataclasses.replace(base, **kwargs)


# --- QTR reference (single universe) for the Model tab -----------------------
QTR_LAYERS = [
    ("QTR", "Quantum Theory of Relativity", "What is the universe made of? Spacetime is emergent -- it grows from a partial order of relational quantum events."),
    ("ΛL", "Five-valued logic of the limit", "How do we reason at its edges?"),
    ("PIIU", "Physics of Intra-Universe Infinities", "How are the depths of the one universe arranged?"),
    ("NAV", "Navigating the quantum vacuum", "What does a pilot actually do?"),
]
QTR_POSTULATES = [
    ("P1", "Atomicity", "History is a locally finite partial order of events."),
    ("P2", "Amplitude", "Every finite sub-history carries a complex amplitude."),
    ("P3", "Frames", "No amplitude is absolute; all are relative to an internal quantum reference frame."),
    ("P4", "Growth", "The order is grown one event at a time (‘becoming’)."),
]
NAV_DOORS = [
    ("Depth", "The seam \U0001D50D / Idrenes Bridge", "A vertical dive to a deeper OCT rung and back -- the daily basis of FTL. A transition in state-depth, not a border between universes.", "Φ₃"),
    ("Adjacency", "The Penrose bridge", "A one-way, asymmetric throat (black-hole → white-hole) joining two remote regions of the same universe.", "Φ₄"),
    ("Constitution", "The curvature limit Κ", "The internal limit of QTR's own description. Approached, never confirmed crossed; the Κ5 verdicts are competing interpretations, not a route to another universe.", "—"),
]
# OCT depth reached by Field-mastery tier (single universe).
OCT_LADDER = [
    (0, "OCT-0", "Class 0", "Crawlers", "Sub-light; intra-stellar"),
    (2, "OCT-0", "Class I", "Bridges", "Any point in the home universe (~1e10 c)"),
    (3, "OCT-1", "Class II", "Wanderers", "Remote galactic & intergalactic regions"),
    (4, "OCT-2", "Class III", "Sovereigns", "Remote cosmological causal domains"),
    (6, "OCT-ω", "Class ω", "the Formless", "Asymptotic depth of the one universe"),
]


def oct_reach(phi_level: int) -> Tuple[str, str, str]:
    """Return (oct_level, class_label, class_name) for a Field-mastery level."""
    lvl, cl, nm = OCT_LADDER[0][1], OCT_LADDER[0][2], OCT_LADDER[0][3]
    for pmin, oct_level, class_label, class_name, _reach in OCT_LADDER:
        if phi_level >= pmin:
            lvl, cl, nm = oct_level, class_label, class_name
    return lvl, cl, nm
