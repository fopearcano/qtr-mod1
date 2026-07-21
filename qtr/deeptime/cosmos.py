"""The cosmological substrate (deep-time framework, diagrams 2, 4, 5).

Three pieces of the deep-time cosmology:

* **The LCDM timeline** (diagram 5): the universe's eras from the Big Bang to
  heat death.  Free-energy availability falls across these eras and sets the
  *cosmic ceiling* on what civilizations can command over deep time.
* **The ultimate-fate models** (diagram 4): heat death, big crunch, big bounce,
  big rip, vacuum decay, and Penrose CCC -- competing, stochastic scenarios for
  how THIS one universe may end (not an already-existing multiverse container).
* **Penrose Conformal Cyclic Cosmology** (diagram 2): the aeon lifecycle
  (hot beginning -> stars -> black holes -> dilution -> conformal crossover ->
  next hot beginning); a linked succession of aeons of one universe (parallel
  chains are a POSSIBLE EXTENSION), and the "infinity of
  infinities".  The remote future of one aeon is conformally matched to the Big
  Bang of the next -- the physical grounding of the QTR aeon cycle.

The era-ladder axis is time *into the future from today*; absolute cosmic age is
``PRESENT_UNIVERSE_AGE_YEARS`` plus that future time, and it is the absolute age
that selects the cosmological era and its free-energy ceiling.  Because the
civilizational drama plays out largely inside the Stelliferous era, the ceiling
is ~1 for most runs and only bites in the deepest runs -- exactly when conformal
crossovers (CCC) become the way to continue a dying universe's own lifecycle.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ..constants import (COSMIC_TIME_MAX_YEARS, COSMIC_TIME_MIN_YEARS,
                         PRESENT_UNIVERSE_AGE_YEARS)


# --------------------------------------------------------------------------
# The LCDM timeline (diagram 5) and cosmic energy availability
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class CosmicEra:
    name: str
    t_start_years: float
    t_end_years: float
    availability: float   # relative free-energy / star-formation availability
    note: str


# Ordered by absolute cosmic age.  The pre-stelliferous eras of diagram 5
# (recombination/CMB, dark ages, reionization/first stars) precede the
# Stelliferous era; star formation ends by the Degenerate Era, after which free
# energy collapses toward heat death.
COSMIC_ERAS: tuple[CosmicEra, ...] = (
    CosmicEra("Primordial Universe", 0.0, 3.8e5, 0.0,
              "Big Bang through recombination; radiation-dominated, no structure."),
    CosmicEra("Cosmic Dark Ages", 3.8e5, 1.0e8, 0.05,
              "Neutral hydrogen; dark-matter halos grow; no stars yet."),
    CosmicEra("Reionization / First Stars", 1.0e8, 1.0e9, 0.6,
              "First stars ignite and reionize the intergalactic medium."),
    CosmicEra("Stelliferous Era", 1.0e9, 1.0e12, 1.0,
              "Star formation active; free energy abundant. (Present ~13.8 Gyr.)"),
    CosmicEra("Late Stelliferous", 1.0e12, 1.0e14, 0.6,
              "Star formation declining to its end; red dwarfs dominate."),
    CosmicEra("Degenerate Era", 1.0e14, 1.0e40, 0.12,
              "Star formation has ended; energy from white dwarfs, neutron "
              "stars, and slow accretion onto remnants."),
    CosmicEra("Black-Hole Era", 1.0e40, 1.0e100, 0.02,
              "Black holes dominate; energy from Hawking radiation and accretion."),
    CosmicEra("Far-Future / Heat Death", 1.0e100, math.inf, 0.0,
              "Maximum entropy; the massless future; no organized free energy."),
)


def cosmic_era(t_years: float) -> CosmicEra:
    """The cosmological era containing *absolute* cosmic age ``t_years``."""
    for era in COSMIC_ERAS:
        if t_years < era.t_end_years:
            return era
    return COSMIC_ERAS[-1]


def energy_availability(t_years: float) -> float:
    """Free-energy availability in ``[0, 1]`` at *absolute* cosmic age ``t_years``.

    Rises as star formation switches on, plateaus at ~1 through the Stelliferous
    era (which contains the present and the whole civilizational window), then
    falls across the Degenerate and Black-Hole eras toward zero at heat death.
    Interpolated log-linearly between knots so the ceiling changes continuously.
    """
    t = max(t_years, 1.0)
    logt = math.log10(t)
    # (log10 absolute-age, availability) knots
    knots = [
        (5.58, 0.0),    # recombination (~3.8e5 yr): no stars
        (8.0, 0.05),    # dark ages
        (9.0, 0.6),     # first stars / reionization
        (10.0, 1.0),    # 1e10 yr, peak stelliferous (present is 1.38e10)
        (12.0, 1.0),    # 1e12
        (14.0, 0.6),    # late stelliferous, star formation ending
        (40.0, 0.12),   # degenerate
        (100.0, 0.02),  # black-hole
        (110.0, 0.0),   # heat death
    ]
    if logt <= knots[0][0]:
        return knots[0][1]
    for (l0, a0), (l1, a1) in zip(knots, knots[1:]):
        if logt <= l1:
            f = (logt - l0) / (l1 - l0) if l1 > l0 else 0.0
            return a0 + f * (a1 - a0)
    return knots[-1][1]


# --------------------------------------------------------------------------
# Ultimate-fate models (diagram 4)
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class FateModel:
    name: str
    beginning: str
    expansion: str
    dark_energy: str
    end_state: str


FATES: tuple[FateModel, ...] = (
    FateModel("Heat Death / Big Freeze", "one beginning", "eternal",
              "stabilizing (positive)", "freeze"),
    FateModel("Big Crunch", "one beginning", "reversing",
              "weak or turns negative", "crunch"),
    FateModel("Big Bounce / Oscillatory", "bounce (no first beginning)", "cyclic",
              "may vary; often small / cyclic", "rebirth"),
    FateModel("Big Rip", "one beginning", "runaway (accelerating)",
              "strengthens over time", "rip"),
    FateModel("Vacuum Decay / False Vacuum", "one beginning", "eternal until transition",
              "irrelevant; local transition", "transition"),
    FateModel("Penrose CCC", "previous aeon", "eternal (each aeon)",
              "not central; geometry drives transition", "next aeon"),
)

FATE_BY_NAME = {f.name: f for f in FATES}
# The baseline observational model is LCDM -> heat death; CCC provides the escape.
DEFAULT_FATE = "Heat Death / Big Freeze"
AEON_FATE = "Penrose CCC"

# Observationally-weighted prior over fates (LCDM heat death most likely; the
# exotic fates rarer).  Used to sample a universe's fate (diagram 4).
_FATE_WEIGHTS = {
    "Heat Death / Big Freeze": 0.45,
    "Penrose CCC": 0.25,
    "Big Rip": 0.10,
    "Big Bounce / Oscillatory": 0.10,
    "Big Crunch": 0.05,
    "Vacuum Decay / False Vacuum": 0.05,
}


def sample_fate(rng) -> FateModel:
    """Sample a universe's ultimate fate from the observational prior (diagram 4)."""
    names = [f.name for f in FATES]
    weights = [_FATE_WEIGHTS[n] for n in names]
    return FATE_BY_NAME[rng.choices(names, weights=weights, k=1)[0]]


# Other universes: an OPEN QUESTION at the horizon of knowledge (QTR v2). They
# are never a destination, route, map coordinate, or container. Eternal inflation
# *may* produce other regions, but the fates and aeon crossovers here are
# scenarios for THIS one universe's lifecycle, not a catalogue of pocket universes.
@dataclass(frozen=True)
class Multiverse:
    name: str
    note: str


MULTIVERSE = Multiverse(
    "Other universes -- an OPEN QUESTION",
    "Whether eternal inflation produces other regions with different histories is "
    "an open question at the horizon of knowledge -- never a destination, route, "
    "or container. The fates and aeon crossovers here are scenarios for THIS universe.")


# --------------------------------------------------------------------------
# Penrose Conformal Cyclic Cosmology -- the aeon lifecycle (diagram 2)
# --------------------------------------------------------------------------
# Within one aeon (proper time infinite, conformal description finite), the
# lifecycle passes through these stages before the conformal crossover matches it
# to the hot beginning of the next aeon (T(U_k) -> U_{k+1}; see qtr.aeon).
AEON_LIFECYCLE: tuple[str, ...] = (
    "hot beginning",
    "galaxies and stars",
    "black holes",
    "extreme dilution / massless future",
    "conformal crossover",
    "next hot beginning",
)


def aeon_lifecycle_stage(t_years: float) -> str:
    """Map *absolute* cosmic age to its Penrose CCC lifecycle stage (diagram 2).

    Black holes come to dominate through the Degenerate and Black-Hole eras; the
    extreme-dilution / massless future is the post-evaporation heat death, after
    which the conformal crossover matches this aeon to the next hot beginning.
    """
    era = cosmic_era(t_years)
    return {
        "Primordial Universe": "hot beginning",
        "Cosmic Dark Ages": "hot beginning",
        "Reionization / First Stars": "galaxies and stars",
        "Stelliferous Era": "galaxies and stars",
        "Late Stelliferous": "galaxies and stars",
        "Degenerate Era": "black holes",
        "Black-Hole Era": "black holes",
        "Far-Future / Heat Death": "extreme dilution / massless future",
    }[era.name]


# The "infinity of infinities" (diagram 2): CCC preserves a universe lifecycle
# but makes it recurrent, and the framework layers four kinds of infinity on top.
INFINITY_TAXONOMY: tuple[tuple[str, str], ...] = (
    ("infinite future within each aeon",
     "proper time of each aeon is infinite (its conformal description is finite)"),
    ("infinitely many successive aeons",
     "one linked chain U... -> U_k -> U_{k+1} -> ... without end"),
    ("infinitely many parallel chains -- POSSIBLE EXTENSION",
     "independent CCC-like sequences (alpha, beta, gamma, ...) are a speculative "
     "extrapolation, not established QTR physics"),
    ("infinite spatial extent within universes",
     "each universe may be spatially unbounded"),
)


# --------------------------------------------------------------------------
# The cosmic clock: model time <-> cosmic years
# --------------------------------------------------------------------------
class CosmicClock:
    """Maps a simulation's model time onto the deep-time cosmic axis.

    ``years(t)`` is time *into the future from today* -- the era-ladder x-axis,
    placed log-linearly on the window ``COSMIC_TIME_MIN_YEARS`` ..
    ``COSMIC_TIME_MAX_YEARS`` (~today .. ~1e14 yr).  ``cosmic_age(t)`` adds the
    present age of the universe to give the *absolute* age, which selects the
    cosmological era, its free-energy ceiling, and the CCC lifecycle stage.
    """

    def __init__(self, t_max: float,
                 start_years: float = COSMIC_TIME_MIN_YEARS,
                 end_years: float = COSMIC_TIME_MAX_YEARS,
                 present_age: float = PRESENT_UNIVERSE_AGE_YEARS) -> None:
        self.t_max = max(t_max, 1e-9)
        self.log0 = math.log10(max(start_years, 1.0))
        self.log1 = math.log10(max(end_years, 10.0))
        self.present_age = present_age

    def years(self, t: float) -> float:
        """Future years from today at model time ``t`` (the era-ladder x-axis)."""
        frac = min(max(t / self.t_max, 0.0), 1.0)
        return 10.0 ** (self.log0 + frac * (self.log1 - self.log0))

    def cosmic_age(self, t: float) -> float:
        """Absolute cosmic age (present + future) at model time ``t``."""
        return self.present_age + self.years(t)

    def era(self, t: float) -> CosmicEra:
        return cosmic_era(self.cosmic_age(t))

    def availability(self, t: float) -> float:
        return energy_availability(self.cosmic_age(t))

    def lifecycle_stage(self, t: float) -> str:
        return aeon_lifecycle_stage(self.cosmic_age(t))
