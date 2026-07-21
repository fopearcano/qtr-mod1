"""The QTR universe, encoded as data.

This module binds the abstract mathematics of the *Deep-Time Civilizational
System* guidelines to the worldbuilding of the QTR codex
(github.com/fopearcano/qtr).  Nothing here changes the numerics; it gives the
model authentic names and ladders so reports read as dispatches from the
NERV // Pelagian Assembly rather than as bare arrays.

Correspondence (guidelines  <->  QTR codex):

    quantum-field ocean          <->  the structured quantum vacuum / OCT
    field mastery  Phi           <->  vacuum-navigation mastery (NAV)
    field distance d^Phi         <->  vacuum route length (longitudinal + depth)
    effective refractive index   <->  the hazard spine
    vessel classes Coastal..Chronal <-> ship classes 0..omega (Crawlers..Formless)
    aeonic gate / conformal edge <->  the Seam  J  and phase-lock crossing
    ontological conversion       <->  the curvature limit  Kappa  and its verdicts
    chronal domain  T_Phi        <->  becoming-time (postulate P4, "growth")
"""

from __future__ import annotations

from dataclasses import dataclass, field


# --------------------------------------------------------------------------
# Field-mastery ladder  (guidelines section 8, Phi_0 .. Phi_6)
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class PhiLevel:
    level: int
    capability: str      # guidelines wording
    qtr_name: str        # QTR-codex wording
    note: str = ""


PHI_LEVELS: tuple[PhiLevel, ...] = (
    PhiLevel(0, "Observation of quantum fluctuations",
             "Effective layer / OCT-0 surface",
             "Field language holds; the vacuum is only watched, not sailed."),
    PhiLevel(1, "Industrial entanglement and nonlocal communication",
             "ER=EPR signalling",
             "Entangled regions treated as one field state (axioms 2-3)."),
    PhiLevel(2, "Field propulsion and coastal navigation",
             "Casimir-corridor sailing",
             "Surface-interface craft work the calm vacuum."),
    PhiLevel(3, "Deep-field superluminal navigation",
             "The dive (deep OCT rungs)",
             "Abyssal currents; apparent velocity far exceeds c (axiom 5)."),
    PhiLevel(4, "Large-scale topological engineering (one universe)",
             "Kindled seam-wells / Idrenes Bridge",
             "A black hole lit into a held-open intra-universal gate."),
    PhiLevel(5, "Cosmological Field integration and universe-scale cognition",
             "Intergalactic Field integration (the Eonic proto-universal self)",
             "Universe-scale cognitive networking -- NOT conversion between universes."),
    PhiLevel(6, "Universal self-reference and possible trans-universal awareness",
             "Distributed self-modelling of the whole universe",
             "Recognition, not travel; becoming-time (P4) stays conditional and "
             "frame-bound -- no universal clock, and no routine time-travel."),
)


# --------------------------------------------------------------------------
# Energy / Kardashev ladder  (guidelines section 7)
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class KLevel:
    level: float
    domain: str


K_LEVELS: tuple[KLevel, ...] = (
    KLevel(0.0, "Partial planetary control"),
    KLevel(1.0, "Planetary civilization"),
    KLevel(2.0, "Stellar civilization"),
    KLevel(3.0, "Galactic civilization"),
    KLevel(4.0, "Cosmological civilization"),
    KLevel(5.0, "Aeonic engineering"),
)


# --------------------------------------------------------------------------
# Vessel / ship classes  (guidelines section 10  <->  QTR ship classes)
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class VesselClass:
    """A class of field-going vessel.

    Numeric attributes are *nominal* defaults; :mod:`qtr.params` may override
    them per scenario.  ``field_speed`` is the in-field speed ``v_q`` used in
    the travel-time model (guidelines section 10); it is expressed as a
    multiple of ``c`` to make the effective-superluminal character explicit.
    """

    name: str            # guidelines nautical name
    qtr_class: str       # QTR ship-class label
    archetype: str       # QTR ship archetype
    function: str        # guidelines "Function" column
    field_depth: str     # guidelines "Field Depth" column
    min_phi: int         # field mastery required to operate the class
    field_speed: float   # v_q, in multiples of c
    tau_entry: float     # entry cost (time units)
    tau_exit: float      # exit cost (time units)
    tau_risk: float      # nominal risk-time penalty
    failure_prob: float  # per-transit failure probability
    coherent_mass: float # relative coherent mass the hull can hold


VESSEL_CLASSES: tuple[VesselClass, ...] = (
    VesselClass("Coastal", "Class 0 - Crawler", "Casimir Sailer",
                "Nearby systems", "Surface interface",
                min_phi=2, field_speed=1.0e1, tau_entry=0.02, tau_exit=0.02,
                tau_risk=0.01, failure_prob=0.001, coherent_mass=1.0),
    VesselClass("Pelagic", "Class I - Bridge", "Unruh Catamaran",
                "Regional transport", "Intermediate field",
                min_phi=3, field_speed=1.0e5, tau_entry=0.05, tau_exit=0.05,
                tau_risk=0.03, failure_prob=0.004, coherent_mass=5.0),
    VesselClass("Abyssal", "Class II - Wanderer", "Squeezing Bathyscaphe",
                "Galactic travel", "Deep currents",
                min_phi=3, field_speed=1.0e10, tau_entry=0.10, tau_exit=0.10,
                tau_risk=0.08, failure_prob=0.012, coherent_mass=20.0),
    VesselClass("Bathyal", "Class II - Wanderer", "Parker Drifter",
                "Rapid long-distance transit", "Topological channels",
                min_phi=4, field_speed=1.0e15, tau_entry=0.20, tau_exit=0.20,
                tau_risk=0.15, failure_prob=0.03, coherent_mass=50.0),
    VesselClass("Aeonic", "Class III - Sovereign", "Penrose Frontier Ship",
                "Conformal-boundary transit (same universe)", "Conformal boundary",
                min_phi=5, field_speed=1.0e30, tau_entry=1.0, tau_exit=1.0,
                tau_risk=0.60, failure_prob=0.12, coherent_mass=200.0),
    VesselClass("Chronal", "Class omega - Formless", "Idrenes Composite",
                "Asymptotic depth integration (theoretical)", "Causal substrate",
                min_phi=6, field_speed=1.0e45, tau_entry=5.0, tau_exit=5.0,
                tau_risk=2.0, failure_prob=0.35, coherent_mass=1000.0),
)

VESSEL_BY_NAME = {v.name: v for v in VESSEL_CLASSES}


# --------------------------------------------------------------------------
# The hazard spine  (guidelines section 9 refractive-index table <-> QTR)
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Hazard:
    name: str
    index_band: str      # guidelines n_Phi interpretation
    n_phi: float         # nominal effective refractive index
    note: str


# n_Phi behaves like an effective refractive index: low = favorable current,
# high = turbulence, divergent = topological barrier, near-zero = a very short
# field route (guidelines section 9).
HAZARD_SPINE: tuple[Hazard, ...] = (
    Hazard("Casimir Corridor", "Near zero", 0.15,
           "Benign favorable current; the shortest field routes."),
    Hazard("Calm Vacuum", "Low", 0.6,
           "Baseline safe navigable field."),
    Hazard("The Great Drift", "Low", 0.8,
           "Laminar Parker current; invisible but fast."),
    Hazard("Correlation Shear", "Moderate", 1.2,
           "Kelvin-Helmholtz billows at field boundaries."),
    Hazard("Horizon Surf", "High", 2.5,
           "Standing storm at a black-hole edge; a reef break."),
    Hazard("Sub-Vacuum Undertow", "High", 3.0,
           "Compression debt; squeezed sub-vacuum rebound."),
    Hazard("The Cavitation Squall", "High", 4.0,
           "Real quanta precipitate out of the field; upward rain."),
    Hazard("Scarred Water", "High", 5.0,
           "Persistent wake-memory; the map is never the same twice."),
    Hazard("Horizon Lock", "Divergent", 50.0,
           "Viscous capture; a Sargasso the field will not release."),
    Hazard("The Dead Sea", "Divergent", 1.0e6,
           "Absolute stillness where motion itself dies; a topological barrier."),
)

HAZARD_BY_NAME = {h.name: h for h in HAZARD_SPINE}


# --------------------------------------------------------------------------
# Curvature-limit verdicts  (guidelines section 22, ontological conversion)
# --------------------------------------------------------------------------
# The curvature limit Kappa is the internal limit of QTR's own description --
# approached, but never confirmed crossed (single universe; not a route to
# another universe).  The contested Kappa5 clause holds three competing verdicts
# for what, if anything, survives a hard conformal crossover of the seam.
@dataclass(frozen=True)
class KappaVerdict:
    name: str
    identity_retained: float  # fraction of identity information preserved
    survives: bool
    note: str


KAPPA_VERDICTS: tuple[KappaVerdict, ...] = (
    KappaVerdict("Absolute Verdict", 0.0, False,
                 "Nothing survives; annihilation-into-genesis."),
    KappaVerdict("Tragic Truth", 0.5, True,
                 "Substance cannot cross, but pattern is re-encoded (I_before ~ I_after)."),
    KappaVerdict("Madman's Theorem", 1.0, True,
                 "Imagined intact passage -- the only falsifier is a returning witness; none exists."),
)


# --------------------------------------------------------------------------
# Five-valued logic  Lambda-L  (QTR: the logic of the limit)
# --------------------------------------------------------------------------
# Used to label the qualitative state of a seam / gate crossing.
FIVE_VALUED_LOGIC: tuple[tuple[str, str], ...] = (
    ("T", "Classical true -- calm regime, far from any limit."),
    ("T-", "Left-approach / IR -- approaching the seam from below."),
    ("T*", "Seam-truth -- self-dual value at the threshold J (phase-lock)."),
    ("T+", "Right-approach / UV -- approaching the seam from above."),
    ("F", "Classical false -- superseded models; failed condensation."),
)


# --------------------------------------------------------------------------
# Paradigm-jump catalogue  (guidelines section 6.2)
# --------------------------------------------------------------------------
# The stochastic breakthroughs that punctuate the S-curves of progress.  Each
# is gated by prerequisites so revolutions arrive in a plausible order.
@dataclass(frozen=True)
class Paradigm:
    name: str
    requires_phi: int          # field mastery needed to *reach* this breakthrough
    unlocks_phi: int           # field-mastery level this breakthrough enables
    knowledge_gain: float      # relative Delta A injected on arrival
    ceiling_multiplier: float  # how much it raises the knowledge ceiling A_max
    requires_k: float = -9.0   # energy (Kardashev) mastery needed to reach it
    energy_multiplier: float = 1.0  # how much it opens a new energy *regime* (E_max)


# The ladder is climbed in order, coupling the energy (K) and field (Phi) axes as
# the deep-time era diagram does.  Each field-mastery rung requires at least the
# *lower edge* of its era's energy band (``requires_k``); the full band is reached
# after the breakthrough opens a new *energy regime* (``energy_multiplier``) --
# fusion (planetary/stellar), field immersion (efficient field extraction),
# topological navigation (galaxy-scale harvesting), aeonic engineering
# (cosmological engineering), chronal manipulation.  So Oceanic mastery (Phi_4)
# requires galactic-scale energy (K>=2.5, climbing to ~3) and Eonic/Chronal
# (Phi_5-6) require the cosmological-engineering regime (K>=3-4, climbing to 4-5),
# reserving the top of the ladder for genuine galactic-to-cosmological powers.
PARADIGMS: tuple[Paradigm, ...] = (
    Paradigm("Fusion", 0, 1, 0.15, 2.2, requires_k=-9.0, energy_multiplier=3.0),
    Paradigm("Machine intelligence", 0, 1, 0.20, 3.0, energy_multiplier=1.0),
    Paradigm("Rejuvenation", 0, 1, 0.15, 2.2, energy_multiplier=1.0),
    Paradigm("Controlled entanglement", 1, 2, 0.25, 3.0, requires_k=1.5, energy_multiplier=2.0),
    Paradigm("Field immersion", 2, 3, 0.30, 4.0, requires_k=2.0, energy_multiplier=10.0),
    Paradigm("Topological navigation", 3, 4, 0.35, 6.0, requires_k=2.5, energy_multiplier=1.0e3),
    Paradigm("Cosmological Field integration", 4, 5, 0.45, 10.0, requires_k=3.0, energy_multiplier=1.0e8),
    Paradigm("Universal self-reference", 5, 6, 0.60, 16.0, requires_k=4.0, energy_multiplier=1.0e5),
)


# --------------------------------------------------------------------------
# Collapse taxonomy  (guidelines section 17)
# --------------------------------------------------------------------------
COLLAPSE_TYPES: tuple[str, ...] = (
    "political", "industrial", "demographic", "ecological", "informational",
    "military", "field-network", "species-level", "aeonic", "ontological",
)


# Deep-time survival forms (guidelines section 18): what a fallen civilization
# may persist as.  Purely narrative colour for reports.
SURVIVAL_FORMS: tuple[str, ...] = (
    "altered stars", "artificial planets", "engineered species",
    "field currents", "black-hole ports", "topological scars",
    "living archives", "rituals and myths",
)


# --------------------------------------------------------------------------
# Factions  (QTR codex)
# --------------------------------------------------------------------------
FACTIONS: tuple[tuple[str, str], ...] = (
    ("NERV", "Operational authority maintaining the navigation codex."),
    ("Pelagian Assembly", "Teaching authority on Kappa-crossing doctrine (the Absolute Verdict)."),
)


# --------------------------------------------------------------------------
# Helper lookups
# --------------------------------------------------------------------------
def phi_level(value: float) -> PhiLevel:
    """Return the :class:`PhiLevel` a continuous mastery ``value`` has reached."""
    idx = max(0, min(len(PHI_LEVELS) - 1, int(value)))
    return PHI_LEVELS[idx]


def vessels_for_phi(phi: float) -> list[VesselClass]:
    """Vessel classes a civilization at mastery ``phi`` can operate."""
    return [v for v in VESSEL_CLASSES if v.min_phi <= phi]


def k_domain(k: float) -> str:
    """Name the energy domain for a continuous Kardashev index ``k``."""
    label = K_LEVELS[0].domain
    for lvl in K_LEVELS:
        if k >= lvl.level:
            label = lvl.domain
        else:
            break
    return label
