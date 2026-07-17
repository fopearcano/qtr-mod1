"""Imperial governability and institutional stability (guidelines sections 15-16).

Governability of a link (guidelines section 15):

    Q_ij = exp[-tau_com_ij/T_D - tau_transp_ij/T_M - dC_ij/C0]

In this universe controlled nonlocal signalling makes ``tau_com ~ 0`` (axiom 3),
while transport time ``tau_transp > 0``, so the empire is *centralized in
information and distributed in material force* (guidelines section 15).

Institutional stability (guidelines section 16):

    dG_i/dt = a_Q*Q-bar_i + a_R*(R_i/N_i) + a_Lambda*Lambda_i
              - a_C*C_i - a_I*I_i - a_U*U_i + sigma_G dW_t

The ``sigma_G dW_t`` term is applied by the integrator's diffusion pass; this
module returns the deterministic drift for ``G`` and the slow relaxation of the
legitimacy axis ``Lambda`` toward realized stability.
"""

from __future__ import annotations

import math

from .. import mathx
from ..state import CivState


def link_governability(tau_com: float, tau_transp: float, complexity_gap: float,
                       p) -> float:
    """A single link's governability ``Q_ij`` (guidelines section 15)."""
    gp = p.governance
    arg = -(tau_com / gp.T_D + tau_transp / gp.T_M + complexity_gap / gp.C0)
    return mathx.safe_exp(arg)


def mean_governability(civ: CivState, ctx, p) -> float:
    """Mean governability ``Q-bar_i`` over the civilization's held systems.

    Communication time is ~0 (axiom 3).  Transport time is the field travel time
    from the capital to each held node, and the complexity gap grows with
    administrative complexity ``C`` relative to node loyalty.
    """
    gp = p.governance
    if civ.home_node < 0 or not civ.nodes:
        # A single-system civilization governs itself almost perfectly.
        return link_governability(0.0, 0.0, civ.C * (1.0 - 0.0), p)

    net = ctx.network
    total, count = 0.0, 0
    for nid in civ.nodes:
        if nid == civ.home_node:
            continue
        d_phi = net.field_distance(civ.home_node, nid)
        if not math.isfinite(d_phi):
            q = 0.0
        else:
            # transport time ~ field distance scaled by a nominal governance
            # courier speed; communication is instantaneous (tau_com = 0).
            tau_transp = d_phi
            node = net.node(nid)
            complexity_gap = civ.C * (1.0 - node.loyalty)
            q = link_governability(0.0, tau_transp, complexity_gap, p)
        total += q
        count += 1
    return total / count if count else 1.0


def drift(civ: CivState, ctx, p) -> dict:
    """Deterministic dG/dt and the legitimacy relaxation (guidelines section 16).

    The section-16 rate

        dG/dt = a_Q*Q-bar + a_R*(R/N) + a_Lambda*Lambda
                - a_C*C - a_I*I - a_U*U  (+ sigma_G dW)

    is realized in a *bounded logistic* form so that ``G`` stays inside ``[0, 1]``
    with an interior equilibrium ``pos / (pos + neg)`` instead of pinning at a
    rail: supporting terms push ``G`` up in proportion to remaining headroom
    ``(1 - G)`` and corrosive terms pull it down in proportion to ``G``.  The
    ``sigma_G dW`` diffusion is applied by the integrator.
    """
    gp = p.governance
    q_bar = ctx.mean_governability(civ)
    per_capita_R = ctx.per_capita_resource(civ)
    pos = gp.a_Q * q_bar + gp.a_R * per_capita_R + gp.a_Lambda * civ.legitimacy
    neg = gp.a_C * civ.C + gp.a_I * civ.I + gp.a_U * civ.U
    dG = gp.g_relax * (pos * (1.0 - civ.G) - neg * civ.G)
    # Legitimacy tracks realized stability with a lag.
    dLambda = gp.legitimacy_relax * (civ.G - civ.legitimacy)
    return {"G": dG, "legitimacy": dLambda}
