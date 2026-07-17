# MODEL — equations to code

Every equation of the *Deep-Time Civilizational System* guidelines, mapped to
where it lives in the engine and its epistemic standing (guidelines §2; design
rule 12). Symbols follow the guidelines. `E` = empirical, `X` = extrapolative,
`S` = speculative.

## State (§5) — `qtr/state.py`

The civilization state vector is `x_i = [A, E, H, Φ, L, R, C, G, I, M, N]`
(`CivState.VECTOR_KEYS`). Node state `[population, resources, loyalty, field
access]` is `NodeState` (§29). Auxiliary drivers `D` (disruption), `U` (unrest),
`Λ` (legitimacy), `𝓡` (resilience), the mind pools `N_b/N_p/N_a/N_c`, paradigm
bookkeeping (`A_max`, `E_max`, `Phi_max`, `unlocked`), and the idea vector
`p_im` are carried alongside.

## Scientific growth (§6) — `qtr/dynamics/knowledge.py` · `E`

```
dA/dt = η·H^α·A^θ·(1 − A/A_max,z) − δ_A·D·A + J(t)
```

`drift()` returns the continuous part; `events()` fires the paradigm jumps
`J(t) = Σ_k ΔA_ik·δ(t − T_ik)` (§6.2). Jumps require knowledge to have matured
(`readiness()`, a logistic in `A/A_max`), raise the ceiling `A_max,z` (successive
S-curves, §6.1), and are gated by the field-mastery / energy ladder so
revolutions arrive in order.

## Energy (§7) — `qtr/dynamics/energy.py` · `E` / `X`

```
dE/dt = g_E·A^μ·E·(1 − E/E_max,i) − λ_E·E
K = (log10 E − κ0)/Δκ
```

`drift()` integrates `E`; `kardashev()` is the continuous index. The ceiling
`E_max,i` (`effective_ceiling()`) adds a stellar-scale increment per controlled
star system, so galactic energy (K≈3) requires actually settling a galactic
sector (extrapolative).

## Field mastery (§8) — `qtr/dynamics/field_mastery.py` · `S`

```
dΦ/dt = g_Φ·A^ν·H^ξ·(1 − Φ/Φ_max,z) − δ_Φ·D·Φ + J_Φ(t)
```

`drift()` integrates `Φ` toward `phi_ceiling()` — the level the unlocked-paradigm
ladder has opened (`paradigm_cap()`). `events()` fires the discrete jumps
`J_Φ(t)`. Levels Φ₀…Φ₆ are the ladder in `qtr/lore.py` (`PHI_LEVELS`).

## Field ocean geometry (§9) — `qtr/field/ocean.py`, `qtr/field/network.py` · `S`

```
d^Φ_ij(t) = inf_γ ∫_γ n_Φ(x,t) ds
```

`FieldNetwork.field_distance()` is a Dijkstra geodesic with edge weight
`base_length · n_Φ`. `FieldOcean` evolves `n_Φ` with seasonal currents and
Poisson storms; `classify()` maps a value onto the QTR hazard spine (Casimir
Corridor … the Dead Sea).

## Travel (§10) & relativity (§11) — `qtr/field/travel.py` · `S` / `E`

```
τ_ij^(q) = d^Φ_ij/v_q + τ_entry + τ_exit + τ_risk
v_app    = d_ij / τ_ij^(q)
dτ       = dT·sqrt(1 − v²/c²)
```

`travel_time()` returns the full breakdown and the apparent velocity
`v_app` (which may exceed `c` — a topology effect, not local motion, axiom 5).
`proper_time()` / `lorentz_gamma()` keep relativity valid locally (§11, design
rule 6). Vessel classes are `qtr/lore.py::VESSEL_CLASSES`.

## Colonization (§12) — `qtr/dynamics/colonization.py` · `X`

```
dn_i/dt = r_i·n_i·(1 − n_i/K_i) + Σ_j W_ji·n_j − Σ_j W_ij·n_i − ε_i·n_i
W_ij    = W_0·exp(−d^Φ_ij / ℓ_q)
```

`advance_nodes()` integrates the metapopulation over field edges;
`claim()` is the agent-based settlement front. Political geography follows field
topology (short field routes), not ordinary distance.

## Longevity (§13) — `qtr/dynamics/longevity.py` · `E`

```
μ_s(a,t) = μ_0(a)·exp[−β_A·A − β_L·L − β_X·X_s] + μ_acc
S_s(a,t) = exp(−∫_0^a μ_s du)
E[L_s]   = ∫_0^∞ S_s da
```

`mortality()`, `survival_curve()`, `expected_lifespan()`, and
`lifespans_by_class()` give class-based lifespan inequality (design rule 9);
`drift()` evolves the longevity-tech axis `L`.

## Cognition (§14) — `qtr/dynamics/cognition.py` · `E`

```
H = h_b·N_b + h_p·N_p + h_a·N_a + h_c·N_c
```

`cognitive_capacity()` is the weighted sum; `update_minds()` shifts the mix from
biological toward artificial and collective minds as paradigms unlock.

## Governability (§15) & stability (§16) — `qtr/dynamics/governance.py` · `E`

```
Q_ij = exp[−τ_com/T_D − τ_transp/T_M − ΔC/C0]          (τ_com ≈ 0, axiom 3)
dG/dt = a_Q·Q̄ + a_R·(R/N) + a_Λ·Λ − a_C·C − a_I·I − a_U·U + σ_G dW
```

`link_governability()` / `World.mean_governability()` give `Q̄_i`. `drift()`
realizes `dG/dt` in a bounded logistic form so `G` stays in `[0,1]` with an
interior equilibrium; `σ_G dW` is applied by the integrator. The empire is
centralized in information (instant signalling) and distributed in force.

## Collapse (§17) — `qtr/dynamics/collapse.py` · `E`

```
h_i(t) = h_0·exp[b1·C/R + b2·I + b3·U + b4·D − b5·G − b6·𝓡]
A→(1−χ_A)A,  E→(1−χ_E)E,  Φ→(1−χ_Φ)Φ,  G→(1−χ_G)G
```

`hazard()` is the proportional-hazards rate (per-step probability
`1 − exp(−h·dt)`); `events()` applies the multiplicative knockdown and samples a
collapse type from the §17 taxonomy. `drift()` carries the slow relaxation of
`D`, `U`, and `𝓡`.

## Supporting axes R, C, I, M — `qtr/dynamics/society.py` · `X`

The guidelines list these axes (§5) without explicit ODEs. Each relaxes toward a
target set by energy, territory, governance, and rival pressure — marked
extrapolative, not hidden in constants (design rule 12).

## Ideas (§19) — `qtr/dynamics/ideas.py` · `E`

```
dp_im/dt = β_m·p_im·(1 − p_im) − γ_m·p_im + Σ_j T_jim + ζ_im(t)
```

`step()` integrates the idea vector with field-proximity-weighted transmission
`T_jim` and noise — rediscovery, convergence, ideological extinction.

## Aeonic transitions (§20), conversion (§22), leaving (§23) — `qtr/aeon.py` · `S`

```
U = {U_0…U_{P−1}},  T(U_k)=U_{(k+1) mod P},  T^P(U_0)=U_0     (P prime, axiom 8)
P_gate = σ[a1·Φ + a2·E' + a3·A' − a4·𝓘 − a5·𝓢]
C : S_{U_a} → S_{U_b},  I_before ~ I_after
```

`AeonCycle` is the prime cycle; `gate_success()` is `P_gate`;
`attempt_crossing()` performs a crossing, invoking an ontological conversion
whose curvature-limit verdict (`resolve_kappa_verdict()`: Absolute / Tragic /
Madman) decides how much identity survives.

## The complete system (§24) — `qtr/world.py` · integrator

```
dx_i = F(x_i, x_{j≠i}, G_Φ, t) dt + Σ dW_t + dJ_t
```

`World.step()` is Euler–Maruyama with jump processes: it sums every module's
`drift()` (`F`), applies multiplicative diffusion (`Σ dW`), then fires the
discrete `events()` (`dJ`). The `World` is also the cross-civilization *context*
(governability, rival pressure, field-proximity idea flow).

## Chronal protection (§3.3, axiom 6) — `qtr/constants.py`

The universal causal parameter `T_Φ` must be non-decreasing (`dT_Φ/dλ > 0`), so
ordinary field navigation never becomes travel into the past. True time travel
requires chronal-domain mastery (Φ₆).

## Time scale (§27) — `qtr/constants.py`

Log-time (`years_to_logtime()`); the narrative present sits ~312,000,000 years
out — many cycles of expansion, extinction, and reconstruction.
