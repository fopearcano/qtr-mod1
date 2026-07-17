"""Epistemic layering (guidelines section 2 and design rule 12).

Every quantity, equation, and mechanism in this system is tagged as one of
three epistemic types so that narrative assumptions are never hidden inside
numerical constants (guidelines section 26, "Do not hide narrative
assumptions inside numerical constants").

    EMPIRICAL       potentially calibratable against real data
    EXTRAPOLATIVE   physically plausible but unobserved at the required scale
    SPECULATIVE     new fictional laws (axiomatic-speculative)

The tags are informational metadata: they document the standing of a piece of
the model and are surfaced in reports, but they do not change the numerics.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass


class Layer(enum.Enum):
    """The three epistemic layers of guidelines section 2."""

    EMPIRICAL = "empirical"
    EXTRAPOLATIVE = "extrapolative"
    SPECULATIVE = "speculative"

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.value


# Convenient short aliases used throughout the model.
EMPIRICAL = Layer.EMPIRICAL
EXTRAPOLATIVE = Layer.EXTRAPOLATIVE
SPECULATIVE = Layer.SPECULATIVE


@dataclass(frozen=True)
class Tagged:
    """A named model element with an epistemic classification.

    Used to build the model manifest (see :func:`qtr.epistemic.manifest`) so a
    report can list which mechanisms are calibratable and which are invented.
    """

    name: str
    layer: Layer
    note: str = ""


# Registry describing where every major mechanism sits.  This is the machine
# readable form of guidelines section 2 and the design-rule-12 requirement to
# "mark every assumption as empirical, extrapolative, or speculative".
_REGISTRY: dict[str, Tagged] = {}


def register(name: str, layer: Layer, note: str = "") -> Tagged:
    """Register a model element under an epistemic layer and return it."""
    tag = Tagged(name=name, layer=layer, note=note)
    _REGISTRY[name] = tag
    return tag


def manifest() -> list[Tagged]:
    """Return all registered model elements, grouped stably by layer."""
    order = {Layer.EMPIRICAL: 0, Layer.EXTRAPOLATIVE: 1, Layer.SPECULATIVE: 2}
    return sorted(_REGISTRY.values(), key=lambda t: (order[t.layer], t.name))


# --- Standing of each subsystem (guidelines sections 6-23) -------------------
register("knowledge_growth", EMPIRICAL,
         "Bounded logistic scientific growth with stochastic breakthroughs (sec 6).")
register("energy_growth", EMPIRICAL,
         "Kardashev-indexed energy logistic (sec 7).")
register("longevity", EMPIRICAL,
         "Gompertz-Makeham mortality with class-based access (sec 13).")
register("cognition", EMPIRICAL,
         "Weighted sum of biological/post-biological/artificial minds (sec 14).")
register("institutional_stability", EMPIRICAL,
         "Stochastic governance dynamics (sec 16).")
register("collapse", EMPIRICAL,
         "Proportional-hazard collapse model (sec 17).")
register("ideas", EMPIRICAL,
         "Logistic idea adoption with cross-civilization transmission (sec 19).")
register("colonization", EXTRAPOLATIVE,
         "Metapopulation spread over a field-weighted graph (sec 12).")
register("kardashev_scale", EXTRAPOLATIVE,
         "Continuous energy-mastery index up to aeonic engineering (sec 7).")
register("field_mastery", SPECULATIVE,
         "Mastery of the quantum-field ocean, axes 1-6 (sec 8).")
register("field_ocean_geometry", SPECULATIVE,
         "Navigable field topology and effective refractive index (sec 9).")
register("effective_superluminal_travel", SPECULATIVE,
         "Topological shortcut travel; no local faster-than-light motion (sec 5, 10).")
register("aeonic_transition", SPECULATIVE,
         "Prime-length conformal aeon cycle and gate crossing (sec 20).")
register("ontological_conversion", SPECULATIVE,
         "Identity-preserving translation between incompatible universes (sec 22).")
register("chronal_domain", SPECULATIVE,
         "Universal causal ordering; time travel requires chronal access (sec 3.3, axiom 6).")
register("leaving_closed_universe", SPECULATIVE,
         "Delocalization and topological disconnection (sec 23).")
