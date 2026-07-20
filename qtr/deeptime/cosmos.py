"""The cosmological substrate (deep-time framework, diagrams 2, 4, 5).

Three pieces of the deep-time cosmology:

* **The LCDM timeline** (diagram 5): the universe's eras from the Big Bang to
  heat death -- Early Universe, Stelliferous, Degenerate, Black-Hole, Far-Future.
  Free-energy availability falls across these eras and sets the *cosmic ceiling*
  on what civilizations can command over deep time.
* **The ultimate-fate models** (diagram 4): heat death, big crunch, big bounce,
  big rip, vacuum decay, and Penrose CCC -- how a universe may end.
* **Penrose Conformal Cyclic Cosmology** (diagram 2): the aeon lifecycle
  (hot beginning -> stars -> black holes -> dilution -> conformal crossover ->
  next hot beginning).  The remote future of one aeon is conformally matched to
  the Big Bang of the next -- the physical grounding of the QTR aeon cycle.

Because the civilizational drama of the era ladder plays out within ~5e11 years
(well inside the Stelliferous era), the cosmic ceiling is near unity for most of
a run and only bites in extended deep-time runs -- exactly when migration between
conformal aeons (diagram 2) becomes the way to reset a dying universe's clock.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ..constants import COSMIC_TIME_MAX_YEARS, COSMIC_TIME_MIN_YEARS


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


# Ordered by time.  Availability is a coarse "how much usable free energy the
# cosmos offers" factor: abundant while stars form, collapsing afterward.
COSMIC_ERAS: tuple[CosmicEra, ...] = (
    CosmicEra("Early Universe", 0.0, 1.0e8, 0.3,
              "Big Bang to first stars; structure still forming."),
    CosmicEra("Stelliferous Era", 1.0e8, 1.0e12, 1.0,
              "Star formation active; free energy abundant."),
    CosmicEra("Late Stelliferous", 1.0e12, 1.0e14, 0.6,
              "Star formation declining; red dwarfs dominate."),
    CosmicEra("Degenerate Era", 1.0e14, 1.0e40, 0.12,
              "Stellar remnants dominate; energy from white dwarfs, "
              "neutron stars, and slow accretion."),
    CosmicEra("Black-Hole Era", 1.0e40, 1.0e100, 0.02,
              "Black holes dominate; energy from Hawking radiation and accretion."),
    CosmicEra("Far-Future / Heat Death", 1.0e100, math.inf, 0.0,
              "Maximum entropy; no organized free energy remains."),
)


def cosmic_era(t_years: float) -> CosmicEra:
    """The cosmological era containing cosmic time ``t_years`` (diagram 5)."""
    for era in COSMIC_ERAS:
        if t_years < era.t_end_years:
            return era
    return COSMIC_ERAS[-1]


def energy_availability(t_years: float) -> float:
    """Smooth free-energy availability in ``(0, 1]`` at cosmic time ``t_years``.

    Interpolates log-linearly between era availabilities so the cosmic ceiling on
    energy mastery declines continuously across deep time rather than in steps.
    """
    t = max(t_years, 1.0)
    logt = math.log10(t)
    # (log10 time, availability) knots at the era midpoints/edges
    knots = [
        (2.0, 0.3),    # ~1e2 yr, early
        (8.0, 0.3),    # 1e8, first stars
        (10.0, 1.0),   # 1e10, peak stelliferous
        (12.0, 1.0),   # 1e12
        (14.0, 0.6),   # 1e14, late stelliferous
        (40.0, 0.12),  # degenerate
        (100.0, 0.02), # black-hole
        (110.0, 0.0),  # heat death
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
    """Map cosmic time within an aeon to its Penrose CCC lifecycle stage."""
    era = cosmic_era(t_years)
    return {
        "Early Universe": "hot beginning",
        "Stelliferous Era": "galaxies and stars",
        "Late Stelliferous": "galaxies and stars",
        "Degenerate Era": "black holes",
        "Black-Hole Era": "extreme dilution / massless future",
        "Far-Future / Heat Death": "conformal crossover",
    }[era.name]


# --------------------------------------------------------------------------
# The cosmic clock: model time <-> cosmic years
# --------------------------------------------------------------------------
class CosmicClock:
    """Maps a simulation's model time onto the deep-time cosmic axis.

    Model time ``0..t_max`` is placed log-linearly on the era-ladder window
    (``COSMIC_TIME_MIN_YEARS`` .. ``COSMIC_TIME_MAX_YEARS``), so a run traces the
    diagram's x-axis from ~today out to ~500 billion years.  The clock reports the
    cosmic year, its cosmological era, the free-energy availability there, and the
    Penrose CCC lifecycle stage.
    """

    def __init__(self, t_max: float,
                 start_years: float = COSMIC_TIME_MIN_YEARS,
                 end_years: float = COSMIC_TIME_MAX_YEARS) -> None:
        self.t_max = max(t_max, 1e-9)
        self.log0 = math.log10(max(start_years, 1.0))
        self.log1 = math.log10(max(end_years, 10.0))

    def years(self, t: float) -> float:
        """Cosmic year at model time ``t``."""
        frac = min(max(t / self.t_max, 0.0), 1.0)
        return 10.0 ** (self.log0 + frac * (self.log1 - self.log0))

    def era(self, t: float) -> CosmicEra:
        return cosmic_era(self.years(t))

    def availability(self, t: float) -> float:
        return energy_availability(self.years(t))

    def lifecycle_stage(self, t: float) -> str:
        return aeon_lifecycle_stage(self.years(t))
