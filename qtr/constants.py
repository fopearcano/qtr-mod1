"""Narrative and physical constants (guidelines sections 3, 7, 27).

Following design rule 12 and the calibration guidance (section 26), narrative
constants live here in the open rather than being buried inside equations.
"""

from __future__ import annotations

import math

# --- Ordinary spacetime (guidelines section 3.1) ----------------------------
# Speed of light, m/s.  Ordinary matter never locally exceeds this; effective
# superluminality is purely a field-topology effect (axiom 5).
SPEED_OF_LIGHT = 299_792_458.0

# --- Kardashev index calibration (guidelines section 7) ---------------------
# K = (log10(E) - KAPPA_0) / DELTA_KAPPA.  Anchored so that K = 1 corresponds
# to roughly planetary power (~1e16 W-scale controllable energy budget) and
# each unit is ~ a decade-and-a-half of energy, giving K = 2 stellar,
# K = 3 galactic, K = 4 cosmological, K = 5 aeonic.
KAPPA_0 = 16.0
DELTA_KAPPA = 6.0

# --- Aeonic cycle (guidelines axiom 8, section 20) --------------------------
# This universe's Penrose-CCC aeon succession forms a prime-length cycle
# U_0 -> ... -> U_{P-1} -> U_0 -- a recurrent continuation of ONE universe's own
# lifecycle, not travel between universes.  The default P is prime.
DEFAULT_AEON_CYCLE_PRIME = 13

# --- Deep time (guidelines section 27) --------------------------------------
# The narrative present sits ~312 million years out: many cycles of expansion,
# extinction, reinvention, and reconstruction -- not one uninterrupted ascent.
NARRATIVE_PRESENT_YEARS = 312_000_000

# The deep-time framework diagram ("Tempo profondo delle civilta") places its
# narrative present far deeper -- ~50 billion years, at the cusp of the Oceanic
# and Eonic ages, where human history is fossil mythology.  Both anchors are
# kept: 312 Myr is the guidelines' §27 present; 50 Gyr is the deep-time diagram.
DEEP_NARRATIVE_PRESENT_YEARS = 50_000_000_000

# Deep-future cognition milestones (QTR v2): universal self-reference emerges
# broadly around 1e13 yr; a possible trans-universal *awareness* (recognition,
# not travel) approaches only near the late-Stelliferous horizon, ~1e14 yr.
SELF_REFERENCE_YEARS = 1.0e13
TRANS_UNIVERSAL_YEARS = 1.0e14

# Log-time window of the civilizational era ladder (the x-axis of the deep-time
# diagram) measured as time *into the future from today*: ~today (a small floor
# for the log axis) through ~1e14 years (the late-Stelliferous horizon).
COSMIC_TIME_MIN_YEARS = 1.0e2
COSMIC_TIME_MAX_YEARS = 1.0e14

# The present age of the universe (~13.8 Gyr).  The era-ladder axis is future
# time; absolute cosmic age = PRESENT_UNIVERSE_AGE_YEARS + future time, and it is
# the *absolute* age that selects the cosmological era and its free-energy
# ceiling (qtr.deeptime.cosmos).  The whole civilizational window therefore sits
# inside the Stelliferous era, where the ceiling is ~1.
PRESENT_UNIVERSE_AGE_YEARS = 1.38e10

# --- Chronal domain (guidelines section 3.3) --------------------------------
# The universal causal parameter T_Phi must be non-decreasing along every
# trajectory (dT_Phi/dlambda > 0); this floor enforces chronal protection so
# ordinary field navigation never becomes travel into the past (axiom 6).
CHRONAL_MONOTONE_FLOOR = 0.0

# --- Field-mastery and energy ladders (see qtr.lore) ------------------------
PHI_MAX_LEVEL = 6   # Phi_0 .. Phi_6 (guidelines section 8)
K_MAX_LEVEL = 5     # K < 1 .. K ~ 5 (guidelines section 7)

# --- Log-time helper (guidelines section 27) --------------------------------
def years_to_logtime(years: float) -> float:
    """Map absolute years to the log10 time axis of guidelines section 27."""
    return math.log10(max(years, 1.0))
