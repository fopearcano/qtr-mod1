"""Model parameters -- the open calibration surface (guidelines section 26).

Every constant that shapes the dynamics lives here, grouped by subsystem, so
that "narrative assumptions" are never hidden inside the equations (guidelines
section 26; design rule 12).  Each group carries the guidelines section it
implements.  All values are dimensionless unless noted; time is measured in
model time units (interpret via the log-time scale of guidelines section 27).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import constants


@dataclass
class KnowledgeParams:
    """Scientific growth dA/dt (guidelines section 6)."""

    eta: float = 0.22        # research efficiency
    alpha: float = 0.6       # cognition exponent on H
    theta: float = 0.35      # prior-knowledge exponent on A (<1 => sub-exponential)
    delta_A: float = 0.05    # decay under disruption D
    # Stochastic breakthroughs J(t) (guidelines section 6.2):
    breakthrough_rate: float = 0.006   # base Poisson rate of paradigm jumps
    breakthrough_readiness: float = 0.82  # A/A_max at which jumps become likely
    jump_readiness_gain: float = 9.0   # how sharply readiness gates the rate


@dataclass
class EnergyParams:
    """Energy evolution dE/dt (guidelines section 7)."""

    g_E: float = 0.16        # energy growth coefficient
    mu: float = 0.15         # knowledge exponent driving energy growth
    lambda_E: float = 0.02   # maintenance / dissipation loss
    kappa_0: float = constants.KAPPA_0
    delta_kappa: float = constants.DELTA_KAPPA
    # Each controlled star system adds this many stellar-scale increments to the
    # energy ceiling, so an empire spanning several dozen systems reaches
    # galactic (K~3) energy and only a galaxy-spanning one approaches
    # cosmological (K~4).
    territory_energy_factor: float = 200.0


@dataclass
class FieldMasteryParams:
    """Field-mastery evolution dPhi/dt (guidelines section 8)."""

    g_phi: float = 0.05      # field-mastery growth coefficient
    nu: float = 0.30         # knowledge exponent
    xi: float = 0.22         # cognition exponent
    delta_phi: float = 0.06  # decay under disruption D
    breakthrough_rate: float = 0.006  # rate of field-mastery paradigm jumps J_Phi
    # A civilization needs both knowledge and cognition headroom to climb Phi:
    knowledge_gate: float = 5.0       # A scale required per Phi level
    cognition_gate: float = 2.0       # H scale required per Phi level
    # The knowledge-support curve (used for diagnostics / secondary pacing):
    #   phi_support = (log10(A) - log10(phi_a_ref)) / phi_decades_per_level
    phi_a_ref: float = 3.0            # knowledge at which Phi can first rise
    phi_decades_per_level: float = 1.6  # knowledge decades per Phi level


@dataclass
class CognitionParams:
    """Cognitive capacity H (guidelines section 14)."""

    h_baseline: float = 1.0e-9    # h_b: weight of a baseline biological mind
    h_post: float = 5.0e-9        # h_p: weight of a post-biological mind
    h_artificial: float = 2.0e-8  # h_a: weight of an artificial mind
    h_collective: float = 1.0e-7  # h_c: weight of a collective/distributed mind


@dataclass
class LongevityParams:
    """Longevity and social access (guidelines section 13)."""

    # Gompertz-Makeham baseline hazard mu_0(a) = makeham + gompertz_a*exp(gompertz_b*a)
    makeham: float = 5.0e-4       # age-independent background mortality
    gompertz_a: float = 2.5e-5    # Gompertz scale
    gompertz_b: float = 0.09      # Gompertz rate (per year of age)
    beta_A: float = 0.15          # knowledge suppression of mortality
    beta_L: float = 0.5           # longevity-tech suppression of mortality
    beta_X: float = 1.2           # class-access suppression of mortality
    mu_accident_floor: float = 1.0e-4  # irreducible accidental mortality mu_acc
    max_age: float = 20000.0      # integration ceiling for E[L] (years)
    age_step: float = 5.0         # age integration step (years)
    # Social classes s: (label, access_fraction X_s).  Access scales the
    # beta_X suppression, giving class-based lifespan inequality (sec 13).
    classes: tuple = (
        ("elite", 1.0),
        ("citizen", 0.4),
        ("underclass", 0.05),
    )


@dataclass
class GovernanceParams:
    """Imperial governability Q and institutional stability dG/dt (sec 15, 16)."""

    # Governability Q_ij = exp(-tau_com/T_D - tau_transp/T_M - dC/C0) (sec 15).
    T_D: float = 1.0         # communication-time tolerance (tau_com ~ 0 here)
    T_M: float = 4.0         # transport-time tolerance (tau_transp > 0)
    C0: float = 1.5          # complexity-gap tolerance
    # Institutional stability dG/dt coefficients (guidelines section 16).
    # Instant nonlocal signalling (axiom 3) makes well-run empires governable at
    # scale -- centralized in information, distributed in force (section 15) --
    # so the supporting terms can hold G above collapse for a compact empire.
    a_Q: float = 0.40        # mean governability contribution
    a_R: float = 0.15        # per-capita resource contribution
    a_Lambda: float = 0.22   # legitimacy contribution
    a_C: float = 0.12        # complexity cost
    a_I: float = 0.18        # inequality cost
    a_U: float = 0.22        # unrest cost
    sigma_G: float = 0.05    # governance diffusion (sigma_G dW_t)
    legitimacy_relax: float = 0.05  # rate legitimacy tracks realized stability
    g_relax: float = 0.15    # rate G relaxes toward its drift target (stiffness)


@dataclass
class CollapseParams:
    """Collapse hazard and aftermath (guidelines section 17)."""

    h0: float = 0.004        # baseline hazard
    b1: float = 0.8          # complexity/resource stress  (C/R)
    b2: float = 0.7          # inequality I
    b3: float = 0.9          # unrest U
    b4: float = 1.1          # disruption D
    b5: float = 1.4          # stability G (protective)
    b6: float = 1.0          # resilience R-script (protective)
    # Post-collapse damage fractions chi (guidelines section 17):
    chi_A: float = 0.35      # knowledge lost
    chi_E: float = 0.55      # energy/infrastructure lost
    chi_phi: float = 0.45    # field mastery lost
    chi_G: float = 0.7       # stability lost
    # Recovery / disruption relaxation:
    disruption_relax: float = 0.15   # rate D decays back toward zero
    unrest_from_inequality: float = 0.4  # how strongly I feeds unrest U
    unrest_relax: float = 0.2


@dataclass
class SocietyParams:
    """Supporting dynamics for R, C, I, M (guidelines section 5 axes).

    The guidelines list these axes but do not give them explicit ODEs; these
    are extrapolative closure dynamics (design rule 12: marked, not hidden).
    Each axis relaxes toward a target set by energy, territory, and governance.
    """

    resource_relax: float = 0.05        # rate R tracks its target
    resource_decay: float = 0.03        # disruption erosion of R
    complexity_relax: float = 0.05      # rate C tracks its target
    inequality_relax: float = 0.03      # rate I tracks its target
    inequality_from_complexity: float = 0.4
    inequality_from_legitimacy: float = 0.5
    military_relax: float = 0.05        # rate M tracks its target
    military_base_frac: float = 0.2     # baseline militarization of resources
    military_threat_gain: float = 0.5   # extra militarization under rival pressure


@dataclass
class IdeasParams:
    """Evolution of ideas p_im (guidelines section 19)."""

    beta_m: float = 0.15     # intrinsic adoption (logistic)
    gamma_m: float = 0.05    # abandonment / ideological decay
    transmission: float = 0.05   # base cross-civilization transfer T_jim
    noise: float = 0.01      # zeta_im(t) idea noise amplitude
    n_ideas: int = 6         # number of tracked idea-strains


@dataclass
class ColonizationParams:
    """Colonization over the field graph (guidelines section 12)."""

    W0: float = 0.05         # base migration coupling
    ell_q: float = 3.0       # field-distance decay length (W_ij ~ exp(-d/ell))
    settle_threshold_phi: float = 2.0   # Phi needed to settle beyond the home node
    claim_threshold: float = 1.0e6      # population at which a node is "held"
    max_new_claims_per_step: int = 2
    claim_rate: float = 0.015           # base per-frontier-node claim probability
    expansion_soft_cap: float = 60.0    # size at which administrative reach saturates


@dataclass
class FieldOceanParams:
    """Geometry and weather of the field ocean (guidelines section 9)."""

    base_index: float = 1.0      # baseline effective refractive index n_Phi
    current_strength: float = 0.4  # amplitude of favorable/adverse currents
    storm_rate: float = 0.02     # Poisson rate of field storms per edge per step
    storm_index_gain: float = 4.0  # how much a storm raises n_Phi on an edge
    storm_relax: float = 0.2     # rate storm-inflated indices relax back
    season_period: float = 250.0 # period of slow seasonal index modulation
    season_amplitude: float = 0.3


@dataclass
class TravelParams:
    """Travel-time model (guidelines section 10) and relativity (section 11)."""

    risk_scale: float = 1.0      # multiplies each vessel's tau_risk
    turbulence_penalty: float = 0.5  # extra risk-time per unit of route index
    # Whether to fold relativistic proper time (section 11) into experienced
    # durations for crews riding ordinary-space legs.
    apply_relativity: bool = True


@dataclass
class AeonParams:
    """Aeonic transitions and gate crossing (guidelines sections 20, 22, 23)."""

    cycle_prime: int = constants.DEFAULT_AEON_CYCLE_PRIME  # P (must be prime)
    # Gate-success P_gate = sigma(a1*Phi + a2*E' + a3*A' - a4*I' - a5*S') (sec 20):
    a1_phi: float = 1.4      # weight on field mastery
    a2_energy: float = 0.6   # weight on (scaled) energy
    a3_knowledge: float = 0.5  # weight on (scaled) knowledge
    a4_incompat: float = 1.1   # penalty for target-universe incompatibility I-script
    a5_instab: float = 0.9   # penalty for internal instability S-script
    gate_bias: float = -4.0  # baseline offset (gates are hard to open)
    min_phi_for_gate: int = 4   # Phi_4: topological engineering / aeonic gates
    min_phi_for_conversion: int = 5  # Phi_5: conversion between universes
    incompatibility: float = 1.0    # default target-universe incompatibility
    attempt_rate: float = 0.01   # per-step rate an eligible civ attempts a crossing


@dataclass
class NoiseParams:
    """Diffusion amplitudes Sigma for the SDE part (guidelines section 24).

    ``Sigma dW_t`` -- multiplicative Gaussian shocks applied per axis, scaled
    by the axis value so shocks are proportional, not absolute.
    """

    sigma_A: float = 0.02
    sigma_E: float = 0.02
    sigma_phi: float = 0.015
    sigma_R: float = 0.03
    sigma_M: float = 0.03
    sigma_I: float = 0.01


@dataclass
class SimParams:
    """Top-level integration controls (guidelines sections 24, 25, 27)."""

    dt: float = 1.0          # integration step in model time units
    t_max: float = 2000.0    # total simulated time
    substeps: int = 1        # Euler-Maruyama sub-steps per dt for stability
    seed: int = 0
    record_every: int = 1    # sampling stride for the trajectory record
    coupling_refresh: int = 20  # steps between field-distance cache refreshes
                                # (field weather drifts slowly; see qtr.world)


@dataclass
class Params:
    """The complete parameter set for one simulation."""

    knowledge: KnowledgeParams = field(default_factory=KnowledgeParams)
    energy: EnergyParams = field(default_factory=EnergyParams)
    field_mastery: FieldMasteryParams = field(default_factory=FieldMasteryParams)
    cognition: CognitionParams = field(default_factory=CognitionParams)
    longevity: LongevityParams = field(default_factory=LongevityParams)
    governance: GovernanceParams = field(default_factory=GovernanceParams)
    collapse: CollapseParams = field(default_factory=CollapseParams)
    society: SocietyParams = field(default_factory=SocietyParams)
    ideas: IdeasParams = field(default_factory=IdeasParams)
    colonization: ColonizationParams = field(default_factory=ColonizationParams)
    field_ocean: FieldOceanParams = field(default_factory=FieldOceanParams)
    travel: TravelParams = field(default_factory=TravelParams)
    aeon: AeonParams = field(default_factory=AeonParams)
    noise: NoiseParams = field(default_factory=NoiseParams)
    sim: SimParams = field(default_factory=SimParams)

    @staticmethod
    def default() -> "Params":
        return Params()
