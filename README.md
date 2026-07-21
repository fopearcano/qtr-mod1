# QTR — Deep-Time Civilizational System

A simulation engine for the **QTR universe** — the deep-time cosmology of the
[`fopearcano/qtr-v2`](https://github.com/fopearcano/qtr-v2) codex — implementing the
mathematics of the *Deep-Time Civilizational System* guidelines.

It models civilizations evolving over **millions to billions of years**:
scientific progress, energy growth (Kardashev), longevity, interstellar
expansion, mastery of a navigable **quantum-field ocean**, effective
superluminal travel, galactic empires, collapse, and **Penrose-CCC
conformal crossovers** of this one universe's own recurrent lifecycle. QTR v2 is
**single-universe**: ships dive the depths of the Ontological Cantor Tower and
cross the Seam 𝔍, but they do not travel to other universes.

The output is **not one inevitable future** but an *ecology of possible
histories* — probability distributions over deep time.

> No civilization is the final form. No empire is permanent. No scientific
> paradigm is complete. The Field is continuous; civilizations are temporary
> configurations within it.

---

## What "QTR" is

The reference repository is a worldbuilding **codex** — QTR ("Quantum Theory of
Relativity"): a substrate of relational quantum events, the five-valued logic
ΛL, the Ontological Cantor Tower, and *NAV*, the discipline of navigating the
quantum vacuum. Its ships sail a structured vacuum, cross the **Seam 𝔍**, and
face the curvature limit **Κ**.

This repository is the codex's **mathematical layer**: a runnable engine that
turns that world into dynamics you can simulate. The abstract mathematics of the
guidelines is bound to the codex's names:

| Guidelines mathematics | QTR codex |
|---|---|
| Quantum-field ocean · field mastery Φ | the structured vacuum · vacuum-navigation (NAV) |
| Field distance `d^Φ`, refractive index `n_Φ` | vacuum route length · the hazard spine |
| Vessel classes Coastal→Chronal | ship classes 0→ω (Crawlers→Formless) |
| Aeonic gate / conformal edge | the Seam 𝔍 · phase-lock · the Idrenes Bridge |
| Ontological conversion | the curvature limit Κ and its verdicts |
| Chronal domain `T_Φ` | becoming-time (postulate P4, "growth") |

See [`docs/LORE.md`](docs/LORE.md) for the full mapping and
[`docs/MODEL.md`](docs/MODEL.md) for every equation → code correspondence.

## The deep-time framework

On top of the guidelines' mathematics sits the *Tempo profondo delle civilta*
framework ([`docs/DEEPTIME.md`](docs/DEEPTIME.md), `qtr/deeptime/` + `qtr/kernel.py`):

- **A seven-level era ladder** — Terrestrial → Solar → Diaspora → Galactic →
  Oceanic → Eonic → Chronal — that couples energy mastery `K` and field mastery
  `Φ` (deep field mastery requires the energy of its era) and pins each era to a
  logarithmic time anchor from today out to ~10¹⁴ years.
- **A cosmological substrate** — the ΛCDM timeline (Stelliferous → Degenerate →
  Black-Hole → Heat-Death), the ultimate-fate models, and Penrose Conformal
  Cyclic Cosmology (the aeon lifecycle) — that caps energy over deep time and
  makes conformal crossovers (CCC) — the continuation of this universe's own lifecycle — worthwhile.
- **A projected species spectrum** — eight convergent archetypes over five body
  plans — mapping who is doing the thinking as identity widens from the
  individual self to universal self-reference.

The kernel classifies every simulated state into its era and redraws the
era-ladder diagram from the ensemble: the simulated mean ascent laid over the
reference diagram's anchors.

---

## Install / run

Pure Python **3.10+**, **no dependencies** (standard library only) — it runs
anywhere.

```bash
git clone <this repo> && cd qtr-mod1

# one alternate history
python -m qtr.cli run --preset default --seed 1

# a Monte-Carlo ensemble → probability curves
python -m qtr.cli mc --runs 24 --nodes 400 --civs 10

# a self-contained HTML report (era-ladder diagram + probabilities)
python -m qtr.cli report --out qtr_report.html

# field route between two systems (effective-superluminal travel)
python -m qtr.cli route 0 250

# the deep-time framework
python -m qtr.cli eras       # the 7-level civilizational era ladder (diagram 1)
python -m qtr.cli cosmos     # ΛCDM timeline, fates, CCC aeon lifecycle (2,4,5)
python -m qtr.cli species    # the projected species spectrum (diagram 3)
python -m qtr.cli deeptime --seed 1   # one history's era progression + alignment

# the Φ / Kardashev / vessel / hazard ladders, and the epistemic manifest
python -m qtr.cli ladder
python -m qtr.cli manifest
```

Or install it (`pip install -e .`) to get the `qtr` console script.

### As a library

```python
from qtr.params import Params
from qtr.scenarios import build_world
from qtr import simulate, montecarlo

# one history
world = build_world(Params.default(), seed=7, n_nodes=400, n_civs=12)
traj = simulate.run(world)
print(traj.event_counts())

# an ensemble of alternate histories
ens = montecarlo.run_ensemble(Params.default(), n_runs=24)
print("P(some civ reaches galactic energy K>=3):", ens.prob_k_ge_by_end(3.0))
print("P(some civ reaches chronal mastery Phi>=6):", ens.prob_phi_ge_by_end(6))
```

---

## Architecture (guidelines §25)

Four interacting methods, as the guidelines prescribe:

```
differential equations   knowledge, energy, field mastery, longevity, stability
graph dynamics           star systems, field routes, colonization, administration
agent-based modeling     civilizations, empires, dynasties, fleets, ideologies
Monte-Carlo simulation   ensembles of alternate histories → probabilities
```

The engine is a **hybrid stochastic dynamical model** (guidelines §24):

```
dx_i = F(x_i, x_{j≠i}, G_Φ, t) dt  +  Σ dW_t  +  dJ_t
        └ deterministic drift ┘      └ shocks ┘   └ jumps: breakthroughs,
                                                   collapses, gate crossings ┘
```

| Package | Role | Guidelines § |
|---|---|---|
| `qtr.state`, `qtr.params`, `qtr.epistemic`, `qtr.lore` | 11-axis state vector, calibration surface, epistemic tags, QTR ladders | 2, 5, 26 |
| `qtr.field.network` / `.ocean` / `.travel` | field + ordinary graphs, `n_Φ` weather, travel-time & relativity | 9, 10, 11 |
| `qtr.dynamics.*` | knowledge, energy, field mastery, cognition, longevity, governance, collapse, society, ideas, colonization | 6–8, 12–17, 19 |
| `qtr.aeon` | prime aeon cycle, gate success `P_gate`, Κ-verdicts | 20, 22, 23 |
| `qtr.world`, `qtr.simulate`, `qtr.montecarlo`, `qtr.scenarios` | integrator, single runs, ensembles, world construction | 24, 25, 29 |
| `qtr.report`, `qtr.cli` | self-contained HTML report, command line | — |

---

## What emerges

A representative ensemble (24 histories, 400 systems, 10 civilizations, to the
deep-time horizon) produces the staged ascent and punctuated collapse the
guidelines call for:

- **Energy** climbs to stellar (K≈2) reliably; **galactic (K≈3)** is common only
  for empires that actually settle a galactic sector; **cosmological (K≈4)**
  stays mythical.
- **Field mastery** climbs the ladder in order — coastal → deep-field → aeonic —
  as successive S-curves; **chronal mastery (Φ₆)** is a rare, late achievement
  reserved for galactic powers.
- **Stable galactic empires rise and fall**: their probability peaks and then
  decays — no empire is permanent.

The two mastery axes (energy `K`, field `Φ`) are kept **separate** (design rule
2); collapse is treated as **normal** (design rule 4); relativity stays valid
**locally** while FTL is purely a **field-topology** effect (design rules 6–7).

---

## Design-rule compliance (guidelines §28)

1. No single unlimited exponential — progress is successive S-curves ✔
2. Energy mastery `K` separate from field mastery `Φ` ✔
3. Communication time (`τ_com ≈ 0`) separate from transport time (`τ_transp > 0`) ✔
4. Collapse is normal ✔
5. Outputs are probability distributions ✔
6. Relativity valid locally ✔
7. Effective FTL via field topology ✔
8. Chronal access required for real time travel ✔
9. Longevity socially distributed ✔
10. Symbols survive after their meanings disappear (survival forms) ✔
11. Deep time as civilizational geology ✔
12. Every assumption marked empirical / extrapolative / speculative ✔ (`qtr.epistemic`)

---

## Tests

Dependency-free — no pytest required:

```bash
python -m tests.run_tests      # 52 tests
# or, if pytest is installed:
pytest
```

---

## License

MIT. The QTR worldbuilding it draws on is the work of
[`fopearcano/qtr-v2`](https://github.com/fopearcano/qtr-v2).
