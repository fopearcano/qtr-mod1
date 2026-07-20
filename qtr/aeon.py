"""Aeonic transitions, gate crossing, and ontological conversion (sec 20, 22, 23).

Accessible aeons form a prime-length cycle (axiom 8, guidelines section 20):

    U = {U_0, U_1, ..., U_{P-1}},  T(U_k) = U_{(k+1) mod P},  T^P(U_0) = U_0.

A civilization with topological-engineering mastery (Phi_4) may attempt a gate
crossing whose success is (guidelines section 20)

    P_gate = sigma[a1*Phi + a2*E' + a3*A' - a4*I-script - a5*S-script].

Crossing *into a universe with incompatible laws* additionally requires an
ontological conversion (Phi_5, guidelines section 22): an operator that
translates physical representation while preserving identity information
(I_before ~ I_after).  What survives is decided by the contested curvature-limit
Kappa5 verdict (Absolute / Tragic / Madman).
"""

from __future__ import annotations

from . import mathx
from .constants import DEFAULT_AEON_CYCLE_PRIME
from .lore import KAPPA_VERDICTS
from .state import CivState


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


class AeonCycle:
    """The finite prime cycle of accessible aeons (axiom 8, guidelines sec 20)."""

    def __init__(self, prime: int = DEFAULT_AEON_CYCLE_PRIME) -> None:
        if not is_prime(prime):
            raise ValueError(f"aeon cycle length must be prime, got {prime}")
        self.P = prime

    def successor(self, k: int) -> int:
        """T(U_k) = U_{(k+1) mod P} (guidelines section 20)."""
        return (k + 1) % self.P

    def apply(self, k: int, times: int = 1) -> int:
        """T^times(U_k)."""
        return (k + times) % self.P

    def returns_to_origin(self, k: int) -> bool:
        """Whether T^P(U_k) == U_k -- always true for a prime cycle."""
        return self.apply(k, self.P) == k


# --------------------------------------------------------------------------
# Gate success (guidelines section 20)
# --------------------------------------------------------------------------
def _scaled_energy(civ: CivState) -> float:
    """Energy on a 0..~5 scale (its Kardashev index, floored at 0)."""
    return max(civ.kardashev(), 0.0)


def _scaled_knowledge(civ: CivState) -> float:
    import math
    return math.log10(max(civ.A, 1.0))


def internal_instability(civ: CivState) -> float:
    """S-script: internal instability penalizing a crossing (guidelines sec 20)."""
    return (1.0 - civ.G) + civ.U + 0.5 * civ.D


def gate_success(civ: CivState, p, incompatibility: float | None = None) -> float:
    """Probability P_gate that a crossing attempt succeeds (guidelines sec 20)."""
    ap = p.aeon
    inc = ap.incompatibility if incompatibility is None else incompatibility
    z = (ap.gate_bias
         + ap.a1_phi * civ.Phi
         + ap.a2_energy * _scaled_energy(civ)
         + ap.a3_knowledge * _scaled_knowledge(civ)
         - ap.a4_incompat * inc
         - ap.a5_instab * internal_instability(civ))
    return mathx.logistic(z)


# --------------------------------------------------------------------------
# Ontological conversion (guidelines section 22)
# --------------------------------------------------------------------------
def resolve_kappa_verdict(civ: CivState, rng):
    """Sample the curvature-limit verdict for a conversion (guidelines sec 22).

    Higher field mastery biases toward the Tragic Truth (pattern re-encoded) and,
    rarely, the Madman's Theorem (intact passage); low mastery meets the Absolute
    Verdict (annihilation-into-genesis).  Returns a :class:`~qtr.lore.KappaVerdict`.
    """
    edge = max(civ.Phi - 4.0, 0.0)  # how far past aeonic-gate mastery
    w_absolute = max(0.1, 3.0 - edge)
    w_tragic = 1.0 + edge
    w_madman = 0.02 * edge  # vanishingly rare
    weights = [w_absolute, w_tragic, w_madman]
    return rng.choices(list(KAPPA_VERDICTS), weights=weights, k=1)[0]


# --------------------------------------------------------------------------
# Crossing attempt (guidelines sections 20, 22)
# --------------------------------------------------------------------------
def attempt_crossing(civ: CivState, ctx, p, rng, dt) -> list:
    """A civilization may attempt an aeonic gate crossing (guidelines sec 20, 22).

    Requires Phi_4 (aeonic gates).  If the crossing enters an incompatible
    universe it also invokes an ontological conversion (Phi_5) whose Kappa5
    verdict decides how much of the civilization's identity survives.
    """
    ap = p.aeon
    if civ.phi_level() < ap.min_phi_for_gate:
        return []
    if not rng.poisson_event(ap.attempt_rate, dt):
        return []

    cycle = ctx.aeon_cycle
    p_gate = gate_success(civ, p)
    events: list = []

    if not rng.bernoulli(p_gate):
        # Failed condensation: the crossing misfires and damages the ship-state.
        civ.D = min(5.0, civ.D + 0.5)
        events.append({
            "type": "gate_failure",
            "civ": civ.cid,
            "p_gate": p_gate,
            "from_aeon": civ.aeon,
            "t": ctx.t,
        })
        return events

    from_aeon = civ.aeon
    conversion = None
    chain_jump = False
    if civ.phi_level() >= ap.min_phi_for_conversion and ap.incompatibility > 0.0:
        verdict = resolve_kappa_verdict(civ, rng)
        conversion = verdict.name
        # Apply the verdict's identity retention to the surviving state.
        retain = verdict.identity_retained
        if not verdict.survives or retain <= 0.0:
            civ.alive = False
        else:
            civ.A *= retain
            civ.E *= retain
            civ.N *= retain
            # The Tragic Truth re-encodes the pattern into a *far* lawset: the
            # survivor emerges in a different parallel aeon chain rather than the
            # linked successor (diagram 2, linked vs parallel chains).
            if not verdict.identity_retained >= 1.0:
                chain_jump = True

    if civ.alive:
        # Cross into the next aeon: the ring index advances, but the count is
        # unbounded ("infinitely many successive aeons", diagram 2).
        civ.aeon_count += 1
        if chain_jump:
            civ.chain += 1
        civ.aeon = civ.aeon_count % cycle.P
        civ.gate_crossings += 1

    events.append({
        "type": "gate_crossing",
        "civ": civ.cid,
        "p_gate": p_gate,
        "from_aeon": from_aeon,
        "to_aeon": civ.aeon,
        "aeon_count": civ.aeon_count,
        "chain": civ.chain,
        "chain_jump": chain_jump,
        "conversion": conversion,
        "survived": civ.alive,
        "t": ctx.t,
    })
    return events
