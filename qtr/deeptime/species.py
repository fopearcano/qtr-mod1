"""The projected species spectrum (deep-time framework, diagram 3).

"Billions of years ahead -- possible species in a multi-galactic future."
Diagram 3 pairs science-based constraints with controlled speculation:

* **Core evolutionary rules**: same physics everywhere; energy availability
  drives complexity; gravity shapes anatomy; convergent evolution repeats useful
  forms; regression and simplification also occur.
* **Convergent body plans**: bilateral walkers, swimmers, gliders, modular
  colonies, distributed swarms -- different origins converge on similar solutions.
* **A projected species spectrum** of eight archetypes, each rated for
  plausibility under known physics.
* **From ego to cosmic self-reference**: identity widens from the individual
  self up to universal self-reference, tracking the era ladder.

Here this is a *cognition flavour* layer: it maps a civilization's mind mix
(baseline / post-biological / artificial / collective, guidelines §14) onto the
archetypes, so reports can name who is doing the thinking.
"""

from __future__ import annotations

from dataclasses import dataclass


# Plausibility bands (diagram 3 legend).
PLAUSIBILITY = {
    "HIGH": "plausible under known physics",
    "MEDIUM": "plausible but environment-dependent",
    "LOW-MEDIUM": "speculative but chemically conceivable",
    "LOW": "highly speculative; extreme environments",
    "VERY-LOW": "beyond current physical plausibility",
}

# Convergent body plans (diagram 3, panel 3).
BODY_PLANS = ("bilateral walkers", "swimmers", "gliders",
              "modular colonies", "distributed swarms")

# Core evolutionary rules (diagram 3, panel 1).
EVOLUTIONARY_RULES = (
    "Same physics, similar constraints",
    "Energy availability drives complexity",
    "Gravity shapes anatomy",
    "Convergent evolution repeats useful forms",
    "Regression and simplification also occur",
)


@dataclass(frozen=True)
class Species:
    name: str
    plausibility: str    # key in PLAUSIBILITY
    body_plan: str       # one of BODY_PLANS
    environment: str
    mind_type: str       # baseline | post | artificial | collective (guidelines §14)
    note: str


# The eight projected archetypes (diagram 3, panel 4).
SPECIES: tuple[Species, ...] = (
    Species("Neo-Sapiens Federates", "HIGH", "bilateral walkers",
            "standard worlds", "post",
            "Humanoid descendants; enhanced cognition, social bandwidth, "
            "interstellar culture."),
    Species("Regressive Human Offshoots", "HIGH", "bilateral walkers",
            "harsh / isolated worlds", "baseline",
            "Isolated descendant clades; specialized, simplified, locally adapted."),
    Species("High-Gravity Compact Toolmakers", "HIGH", "bilateral walkers",
            "high-gravity worlds", "baseline",
            "Short, dense, powerful bodies; strong bilateral manipulators."),
    Species("Low-Gravity Tall Gliders", "MEDIUM", "gliders",
            "low-gravity worlds", "baseline",
            "Elongated frames, membrane locomotion; aerial mobility."),
    Species("Oceanic Cephaliform Engineers", "MEDIUM", "swimmers",
            "ocean worlds", "collective",
            "Tentacular manipulators; distributed cognition, sonar and "
            "bioluminescent signalling."),
    Species("Ammonia-World Chemotroph Intellects", "LOW-MEDIUM", "modular colonies",
            "cold / ammonia worlds", "baseline",
            "Cold, slow biochemistry; alternative-solvent life where plausible."),
    Species("Colonial Photosynthetic Minds", "MEDIUM", "modular colonies",
            "reef / forest biomes", "collective",
            "Modular superorganisms; reef- or forest-scale cognition."),
    Species("Bio-Digital Symbionts", "HIGH", "distributed swarms",
            "post-biological substrate", "artificial",
            "Biology merged with computation; distributed identity across "
            "habitats and fleets."),
)

SPECIES_BY_NAME = {s.name: s for s in SPECIES}


# From ego to cosmic self-reference (diagram 3, panel 5) -- tracks the era ladder.
SELF_REFERENCE_SCALE = (
    "individual self",
    "species identity",
    "planetary civilization",
    "galactic network",
    "intergalactic network",
    "universal self-reference",
)


def self_reference_scale(level: float) -> str:
    """The self-reference stage for a civilizational era level (1..7).

    Widens from the individual self up to universal self-reference as the
    civilization climbs the era ladder (diagram 3, panel 5).
    """
    idx = int(min(max((level - 1) / 6.0, 0.0), 1.0) * (len(SELF_REFERENCE_SCALE) - 1))
    return SELF_REFERENCE_SCALE[idx]


def dominant_mind_type(civ) -> str:
    """Which cognition pool dominates a civilization's minds (guidelines §14)."""
    pools = {
        "baseline": getattr(civ, "N_baseline", 0.0),
        "post": getattr(civ, "N_post", 0.0),
        "artificial": getattr(civ, "N_artificial", 0.0),
        "collective": getattr(civ, "N_collective", 0.0),
    }
    return max(pools, key=pools.get)


def profile(civ, environment: str = "standard worlds") -> Species:
    """Pick the species archetype that best fits a civilization's mind mix.

    Uses the dominant cognition pool (baseline / post / artificial / collective)
    and, secondarily, the requested environment.  A late, field-deep civilization
    dominated by collective or artificial minds reads as Bio-Digital Symbionts or
    Cephaliform/Colonial engineers; an early biological one as Neo-Sapiens or a
    regressive offshoot.
    """
    mind = dominant_mind_type(civ)
    candidates = [s for s in SPECIES if s.mind_type == mind]
    if not candidates:
        candidates = list(SPECIES)
    # prefer an environment match when available
    for s in candidates:
        if environment.split()[0].lower() in s.environment.lower():
            return s
    return candidates[0]
