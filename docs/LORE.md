# LORE — the QTR universe, bound to the mathematics

This engine is the mathematical layer of the
[`fopearcano/qtr`](https://github.com/fopearcano/qtr) codex. The codex is
worldbuilding — cosmology, cartography, a bestiary of phenomena, a time codex,
and constructed languages. Nothing here changes the numerics; `qtr/lore.py`
gives the model authentic names so its output reads as a dispatch from the
**NERV // Pelagian Assembly**, not a bare array.

## The four-layer codex

- **QTR — Quantum Theory of Relativity.** Reality is a partial order of
  *relational quantum events* decorated by spin-foam amplitudes and quantum
  reference frames (postulates P1–P4: Atomicity, Amplitude, Frames, Growth).
  Spacetime and curvature are coarse statistics of that substrate.
- **ΛL — the logic of the limit.** A five-valued truth algebra
  `{T, T⁻, T•, T⁺, F}` for reasoning at, across, and beyond boundaries. `T•` is
  the self-dual *seam-truth* at the threshold. (`qtr/lore.py::FIVE_VALUED_LOGIC`.)
- **PIIU / OCT — the Ontological Cantor Tower.** State-depths of one universe
  nested by mutual information; `OCT-Ω` is the fixed point at the top.
- **NAV — navigating the quantum vacuum.** The operational discipline of sailing
  the structured vacuum along two axes: longitudinal (route) and vertical
  (state-depth, the *dive*).

## Correspondences (guidelines ⇄ codex)

| Guidelines mathematics | QTR codex | Code |
|---|---|---|
| quantum-field ocean · field mastery Φ | the structured vacuum · NAV | `dynamics/field_mastery.py`, `lore.PHI_LEVELS` |
| field distance `d^Φ`, refractive index `n_Φ` | vacuum route length · hazard spine | `field/ocean.py`, `lore.HAZARD_SPINE` |
| vessel classes Coastal→Chronal | ship classes 0→ω (Crawlers→Formless) | `lore.VESSEL_CLASSES`, `field/travel.py` |
| aeonic gate / conformal edge | the Seam 𝔍 · phase-lock · Idrenes Bridge | `aeon.py` |
| ontological conversion | the curvature limit Κ and its verdicts | `aeon.resolve_kappa_verdict`, `lore.KAPPA_VERDICTS` |
| chronal domain `T_Φ` | becoming-time (postulate P4, "growth") | `constants.py` |
| prime aeon cycle `P` | OCT levels / the finite accessible cycle | `aeon.AeonCycle` |

## The field-mastery ladder Φ₀…Φ₆

The guidelines' §8 capabilities, paired with the codex era each names:

| Level | Capability (guidelines) | QTR codex |
|---|---|---|
| Φ₀ | Observation of quantum fluctuations | Effective layer / OCT-0 surface |
| Φ₁ | Industrial entanglement, nonlocal comms | ER=EPR signalling |
| Φ₂ | Field propulsion, coastal navigation | Casimir-corridor sailing |
| Φ₃ | Deep-field superluminal navigation | The dive (deep OCT rungs) |
| Φ₄ | Large-scale topological engineering (one universe) | Kindled seam-wells / Idrenes Bridge |
| Φ₅ | Cosmological Field integration & universe-scale cognition | Intergalactic Field integration |
| Φ₆ | Universal self-reference & possible trans-universal awareness | Distributed self-modelling (recognition, not travel) |

## Vessel classes (guidelines §10 ⇄ codex ship classes)

| Guidelines | QTR ship class | Archetype | Depth |
|---|---|---|---|
| Coastal | Class 0 — Crawler | Casimir Sailer | Surface interface |
| Pelagic | Class I — Bridge | Unruh Catamaran | Intermediate field |
| Abyssal | Class II — Wanderer | Squeezing Bathyscaphe | Deep currents |
| Bathyal | Class II — Wanderer | Parker Drifter | Topological channels |
| Aeonic | Class III — Sovereign | Penrose Frontier Ship | Conformal boundary |
| Chronal | Class ω — Formless | Idrenes Composite | Causal substrate |

The `field_speed` `v_q` of each class is expressed as a multiple of `c` to make
the effective-superluminal character explicit — a ship never *locally* exceeds
`c` (axiom 5); its apparent velocity is large only because the field route is
topologically short.

## The hazard spine (guidelines §9 `n_Φ` bands ⇄ codex)

`n_Φ` behaves like an optical index over the field graph. The codex's hazard
spine gives each band a name, from **Casimir Corridor** (near zero — the shortest
routes) through **Correlation Shear** and **Horizon Surf** (turbulence) to the
**Horizon Lock** and the **Dead Sea** (divergent — topological barriers where
motion dies). `FieldOcean.classify()` maps any `n_Φ` value onto this spine.

## The curvature limit Κ and its verdicts (guidelines §22)

The curvature limit Κ is approached but never confirmed crossed; the coherence of a hard conformal crossover is read off the
codex's contested **Κ5** clause — three verdicts on what survives:

- **The Absolute Verdict** — nothing survives; annihilation-into-genesis.
- **The Tragic Truth** — substance cannot cross, but pattern is re-encoded
  (`I_before ~ I_after`).
- **The Madman's Theorem** — a ship holds the fracture open and passes intact.

Higher field mastery biases the sampled verdict away from annihilation
(`aeon.resolve_kappa_verdict`).

## Paradigm jumps (guidelines §6.2)

The breakthroughs that punctuate the S-curves — fusion, machine intelligence,
rejuvenation, controlled entanglement, field immersion, topological navigation,
aeonic engineering, chronal manipulation — form the ordered ladder in
`lore.PARADIGMS`. Each has prerequisites (field mastery, and for the deepest,
galactic-scale energy) so revolutions arrive in a plausible sequence.

## Deep-time survival forms (guidelines §18)

A fallen civilization may persist as altered stars, artificial planets,
engineered species, field currents, black-hole ports, topological scars, living
archives, or rituals and myths (`lore.SURVIVAL_FORMS`) — allowing symbols to
survive after their meanings disappear (design rule 10).

## Factions

- **NERV** — the operational authority maintaining the navigation codex.
- **The Pelagian Assembly** — the teaching authority on Κ-crossing doctrine,
  keepers of the Absolute Verdict.

Civilization names in the default scenario (`scenarios._CIV_NAMES`) are drawn
from codex vocabulary — Casimir League, Penrose Sodality, Seam-Wardens, Formless
Seekers — purely as cosmetic colour.
