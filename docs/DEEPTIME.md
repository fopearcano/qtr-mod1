# DEEPTIME — the deep-time framework

The *Tempo profondo delle civilta* framework — the deep-time model behind the
QTR kernel — encoded in `qtr/deeptime/` and driven by `qtr/kernel.py`. It has
three layers, each drawn from the framework diagrams.

## 1. The civilizational era ladder (`qtr/deeptime/eras.py`)

A single "civilizational-and-cosmological evolution level" (1–7) plotted against
logarithmic future time, with each level pinned to an energy band `K` and a
field band `Φ`:

| # | era | K | Φ | ~time | signature |
|---|---|---|---|---|---|
| 1 | Terrestrial (Contemporary Earth) | 0.7 | 0 | today | industrial energy, global network |
| 2 | Solar | 1–2 | 1 | ~1 Myr | Solar System industrialized, first Field proofs |
| 3 | Diaspora | 2 | 2 | ~10–100 Myr | interstellar colonies, instant communication |
| 4 | Galactic empires | 2.5–3 | 3 | ~1 Gyr | vast system networks, millennial longevity, imperial cycles |
| 5 | Oceanic | 3 | 3–4 | ~50 Gyr | quantum-current mapping, superluminal navigation, Field ecosystems |
| 6 | Eonic | 4–5 | 4–5 | ~10 Tyr | intergalactic network, cosmological cognition, conformal crossovers (CCC) |
| 7 | Chronal | 5+ | 6 | ~100 Tyr | universe-scale consciousness, trans-universal awareness of the Field |

**The K↔Φ coupling is the core of the model.** The two axes stay distinct
(design rule 2) but advance *together*: deep field mastery is reserved for
powers that also command the energy of their era. The engine enforces this in
two places:

- `lore.PARADIGMS` — each field-mastery breakthrough carries a `requires_k`
  (the energy mastery needed to reach it) and an `energy_multiplier` (the new
  *energy regime* it opens: fusion → field extraction → galaxy-scale harvesting →
  cosmological engineering). So Oceanic mastery (Φ₄) needs galactic energy (K≈3),
  and Eonic/Chronal (Φ₅–₆) need the cosmological-engineering regime (K≈4–5).
- `eras.classify(k, phi)` maps a state to its era; `eras.level_scalar(k, phi)`
  gives the continuous 1–7 level plotted in the report's era-ladder diagram.

Scale key (diagram legend): **K** = energy domain, **Φ** = Field domain,
*superluminal navigation is not travel in time*, and *light bounds ordinary
spacetime while the Field is the navigable substrate*.

> Civilization is a continuous process. The Field is the constant.

## 2. The cosmological substrate (`qtr/deeptime/cosmos.py`)

The universe civilizations run against (ΛCDM timeline; the fate models; Penrose
CCC).

- **`COSMIC_ERAS`** — Early Universe → Stelliferous → Late Stelliferous →
  Degenerate → Black-Hole → Far-Future/Heat-Death, each with a free-energy
  `availability`. `energy_availability(t)` interpolates it smoothly; it feeds
  `energy.effective_ceiling` as the **cosmic ceiling** on energy mastery. The
  civilizational drama (≤ ~5×10¹¹ yr) plays out inside the Stelliferous era, so
  the ceiling is ~1 for most of a run and only bites in extended deep-time runs.
- **`FATES` + `sample_fate`** — heat death, big crunch, big bounce, big rip,
  vacuum decay, and Penrose CCC. Each `World` samples one from an
  observationally-weighted prior (ΛCDM → heat death most likely; CCC the escape),
  surfaced in reports. Framed by **`MULTIVERSE`** — eternal inflation as the
  container of pocket universes.
- **`AEON_LIFECYCLE` + `INFINITY_TAXONOMY`** — hot beginning → galaxies and stars
  → black holes → extreme dilution → conformal crossover → next hot beginning.
  The remote future of one aeon is conformally matched to the Big Bang of the
  next (`T(U_k) → U_{k+1}`; see `qtr/aeon.py`). The **infinity of infinities** —
  infinite future per aeon, infinitely many successive aeons of one universe,
  (parallel chains and infinite spatial extent are a POSSIBLE EXTENSION) — is
  represented descriptively (`INFINITY_TAXONOMY`) and mechanically: a civilization
  carries an unbounded `aeon_count` (aeon = count mod P). The `chain` index is
  retained but disabled (single universe); conformal crossovers only occur when
  the universe's sampled fate is Penrose CCC.
- **`CosmicClock`** — maps model time onto the era-ladder axis
  (future time ~today … ~5×10¹¹ yr) via `years(t)`, and to *absolute* cosmic age
  (present + future) via `cosmic_age(t)`; it is the absolute age that selects the
  cosmological era and its free-energy ceiling. Lives inside `World`, exposing
  `cosmic_year`, `cosmic_era`, `cosmic_availability`, and the sampled `fate`.

## 3. The projected species spectrum (`qtr/deeptime/species.py`)

Who is doing the thinking. Eight convergent archetypes rated for plausibility —
Neo-Sapiens Federates, Regressive Human Offshoots, High-Gravity Compact
Toolmakers, Low-Gravity Tall Gliders, Oceanic Cephaliform Engineers,
Ammonia-World Chemotroph Intellects, Colonial Photosynthetic Minds, Bio-Digital
Symbionts — over five convergent body plans (bilateral walkers, swimmers,
gliders, modular colonies, distributed swarms). `species.profile(civ)` maps a
civilization's mind mix (baseline / post / artificial / collective, guidelines
§14) onto an archetype. Identity widens from the individual self to universal
self-reference as the era ladder is climbed (`self_reference_scale`).

## The kernel (`qtr/kernel.py`)

`DeepTimeKernel` ties the layers to the engine:

```python
from qtr import DeepTimeKernel
k = DeepTimeKernel()
h = k.run_history(seed=1)          # a history annotated with eras/species/cosmos
era, leader = h.final_era()        # e.g. (Eonic age, {...})
k.alignment(h)                      # simulated era timing vs the diagram anchors
ens = k.run_ensemble(n_runs=24)     # ensemble; ens.mean_level traces the ascent
```

The report (`qtr report`) redraws the era-ladder diagram from the ensemble — the
simulated ensemble-mean ascent laid over the reference diagram's era anchors —
plus the cosmological timeline and the species spectrum.

## Correspondence to the framework diagrams

| Diagram | Encoded in |
|---|---|
| 1 · *Tempo profondo delle civilta* (era ladder) | `deeptime/eras.py`, `kernel.py`, report era-ladder chart |
| 2 · Universe Lifecycles (CCC, infinity of infinities) | `deeptime/cosmos.py` (`AEON_LIFECYCLE`, `INFINITY_TAXONOMY`), `aeon.py` (unbounded `aeon_count`, parallel `chain`) |
| 3 · Billions of Years Ahead (species spectrum) | `deeptime/species.py` (`SPECIES`, `complexity_from_energy`) |
| 4 · Major Cosmological Models (fates) | `deeptime/cosmos.py` (`FATES`, `sample_fate`, `MULTIVERSE`) |
| 5 · Cosmological Timeline (LCDM eras) | `deeptime/cosmos.py` (`COSMIC_ERAS`, `energy_availability`) |

## Calibration outcome

A default ensemble now reproduces the diagram's shape: the full seven-era ladder
is reachable, with K and Φ co-advancing — P(K≥3 galactic) ≈ 0.85, P(K≥4 Eonic) ≈
0.6–0.7 via the cosmological-engineering regime, P(K≥5) ≈ 0.1, and Chronal (Φ₆)
rare. Most histories culminate in the **Eonic age**; some reach **Chronal**; a
few stall at **Galactic** — an ecology of histories climbing the ladder, not one
inevitable ascent.
