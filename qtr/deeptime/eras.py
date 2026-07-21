"""The seven-level civilizational era ladder (deep-time framework, diagram 1).

The framework diagram *Tempo profondo delle civilta* plots a single
"civilizational-and-cosmological evolution level" (1-7) against logarithmic
future time, and pins each level to an energy-mastery band ``K`` and a
field-mastery band ``Phi``:

    #  era (IT / EN)                         K          Phi     ~time
    1  Terra contemporanea / Terrestrial     0.7        0       today
    2  Civilta solare      / Solar           1 - 2      1       ~1e6 yr
    3  Diaspora            / Diaspora         2          2       ~1e7-1e8 yr
    4  Imperi galattici    / Galactic         2.5 - 3    3       ~1e9 yr
    5  Eta oceanica        / Oceanic          3          3 - 4   ~1e10 yr
    6  Eta eonica          / Eonic            4 - 5      4 - 5   ~1e11 yr
    7  Cronale             / Chronal          5+         6       ~5e11 yr

The two axes (energy ``K``, field ``Phi``) stay distinct (design rule 2) but
advance *together*: deep field mastery is reserved for powers that also command
the energy of their era.  "Superluminale != viaggio nel tempo" -- superluminal
navigation is not time travel; light bounds ordinary spacetime while the Field
is the navigable substrate.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CivEra:
    """One rung of the civilizational era ladder (diagram 1)."""

    level: int          # 1..7 (the y-axis "evolution level")
    key: str            # short machine key
    level_name: str     # y-axis scale label (Planetary, Solar, ... Chronal)
    era_name: str       # stage name (Contemporary Earth, Solar civ, Diaspora, ...)
    k_lo: float         # energy-mastery band, lower
    k_hi: float         # energy-mastery band, upper
    phi_lo: int         # field-mastery band, lower
    phi_hi: int         # field-mastery band, upper
    time_years: float   # characteristic time anchor on the log axis
    glyph: str          # evocative symbol
    attributes: tuple   # descriptive bullets from the diagram


ERAS: tuple[CivEra, ...] = (
    CivEra(1, "terrestrial", "Planetary", "Contemporary Earth",
           0.7, 0.7, 0, 0, 1.0e2, "planet",
           ("Incomplete planetary civilization",
            "Industrial energy and a global network")),
    CivEra(2, "solar", "Solar", "Solar civilization",
           1.0, 2.0, 1, 1, 1.0e6, "sun",
           ("Solar System industrialized",
            "First network structures",
            "First proofs of the Field")),
    CivEra(3, "diaspora", "Interstellar", "Diaspora",
           2.0, 2.0, 2, 2, 5.0e7, "compass",
           ("First interstellar colonies",
            "Formation of networks",
            "Instantaneous communication")),
    CivEra(4, "galactic", "Galactic", "Age of galactic empires",
           2.5, 3.0, 3, 3, 1.0e9, "galaxy",
           ("Networks of vast numbers of systems",
            "Millennial longevity",
            "Imperial cycles and refoundations")),
    CivEra(5, "oceanic", "Oceanic", "Oceanic age",
           3.0, 3.0, 3, 4, 5.0e10, "wave",
           ("Mapping of the quantum currents",
            "Superluminal class navigation",
            "Ecosystems of the Field")),
    CivEra(6, "eonic", "Eonic", "Eonic age",
           4.0, 5.0, 4, 5, 1.0e13, "spiral",
           ("Intergalactic network",
            "Cosmological-scale cognition",
            "Universal self-referential consciousness",
            "Conformal crossovers (one-universe CCC lifecycle)",
            "Cosmological engineering",
            "Apex of universal complexity")),
    CivEra(7, "chronal", "Chronal", "Chronal / universal self-reference",
           5.0, 6.0, 6, 6, 1.0e14, "hourglass",
           ("Culmination of universe-scale consciousness",
            "Trans-universal awareness of the Field")),
)

ERA_BY_KEY = {e.key: e for e in ERAS}
ERA_BY_LEVEL = {e.level: e for e in ERAS}

# The narrative present of the diagram sits between the Oceanic and Eonic ages:
# "human history is fossil mythology; Earth is a relic, archive, or myth".
NARRATIVE_PRESENT_LEVEL = 5.5

# The scale key (diagram legend).
SCALE_KEY = {
    "K": "energy domain (Kardashev index)",
    "Phi": "Field domain (vacuum-navigation mastery)",
    "superluminal": "superluminal navigation is not travel in time",
    "field": "light bounds ordinary spacetime; the Field is the navigable substrate",
}

# The closing principle of the diagram.
PRINCIPLE = "Civilization is a continuous process. The Field is the constant."


# --------------------------------------------------------------------------
# Classifiers
# --------------------------------------------------------------------------
def classify(k: float, phi: float) -> CivEra:
    """Return the era a civilization at energy ``k`` and field mastery ``phi`` is in.

    Field mastery ``phi`` sets the coarse rung; energy ``k`` disambiguates the
    rungs the diagram splits by energy (Galactic vs Oceanic at Phi~3; Oceanic vs
    Eonic at Phi~4).
    """
    if phi < 1.0:
        return ERA_BY_LEVEL[1]
    if phi < 2.0:
        return ERA_BY_LEVEL[2]
    if phi < 3.0:
        return ERA_BY_LEVEL[3]
    if phi < 4.0:
        # Phi_3: galactic empires unless energy has reached the oceanic band
        return ERA_BY_LEVEL[5] if k >= 3.0 else ERA_BY_LEVEL[4]
    if phi < 5.0:
        # Phi_4: oceanic unless energy has reached the eonic band
        return ERA_BY_LEVEL[6] if k >= 4.0 else ERA_BY_LEVEL[5]
    if phi < 6.0:
        return ERA_BY_LEVEL[6]
    return ERA_BY_LEVEL[7]


def level_scalar(k: float, phi: float) -> float:
    """A continuous evolution level in [1, 7] for plotting the trajectory.

    Anchored on the era the state falls in, with a fractional offset from field
    mastery so a smoothly rising ``phi`` traces a smooth curve up the ladder.
    """
    era = classify(k, phi)
    # fractional progress through the field band of this era
    span = max(era.phi_hi - era.phi_lo, 1)
    frac = 0.0 if era.phi_hi == era.phi_lo else \
        min(max((phi - era.phi_lo) / span, 0.0), 1.0)
    return era.level + 0.999 * frac if era.level < 7 else 7.0


def era_target_phi(k: float) -> float:
    """The field mastery the diagram couples to a given energy mastery ``k``.

    Inverts the ladder's K<->Phi coupling: this is roughly the deepest field
    mastery an energy-``k`` power is "entitled" to on the diagram, used to keep
    the two axes advancing together (see :mod:`qtr.kernel`).
    """
    # piecewise-linear through the era anchors (K -> Phi)
    anchors = [(0.7, 0.0), (1.5, 1.0), (2.0, 2.0), (2.75, 3.0),
               (3.0, 3.5), (4.5, 4.5), (5.0, 6.0)]
    if k <= anchors[0][0]:
        return anchors[0][1]
    for (k0, p0), (k1, p1) in zip(anchors, anchors[1:]):
        if k <= k1:
            t = (k - k0) / (k1 - k0) if k1 > k0 else 0.0
            return p0 + t * (p1 - p0)
    return anchors[-1][1]
