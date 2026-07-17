"""Reproducible stochastic primitives (pure standard library).

The complete system (guidelines section 24) is a hybrid stochastic dynamical
model::

    dx_i = F(x_i, x_{j != i}, G_Phi, t) dt + Sigma dW_t + dJ_t

so the engine needs Wiener increments (``dW_t``), Poisson jump processes
(``dJ_t``), and assorted draws.  Everything here is seeded through a single
:class:`random.Random` instance so that a whole Monte-Carlo history is a pure
function of its seed -- essential for the "ensemble of alternate histories"
requirement (guidelines section 25, design rule 5).

No third-party dependencies: this keeps the simulation runnable in any
Python 3 environment, mirroring the self-contained spirit of the source
material.
"""

from __future__ import annotations

import math
import random


class Rng:
    """A thin, seedable wrapper over :class:`random.Random`.

    Wrapping (rather than subclassing) keeps the surface small and makes the
    stochastic vocabulary of the model explicit.
    """

    __slots__ = ("_r", "seed")

    def __init__(self, seed: int = 0) -> None:
        self.seed = int(seed)
        self._r = random.Random(self.seed)

    # -- basic draws ---------------------------------------------------------
    def uniform(self, lo: float = 0.0, hi: float = 1.0) -> float:
        return self._r.uniform(lo, hi)

    def random(self) -> float:
        """Uniform on ``[0, 1)``."""
        return self._r.random()

    def gauss(self, mu: float = 0.0, sigma: float = 1.0) -> float:
        return self._r.gauss(mu, sigma)

    def normal(self, mu: float = 0.0, sigma: float = 1.0) -> float:  # alias
        return self._r.gauss(mu, sigma)

    def lognormal(self, mu: float = 0.0, sigma: float = 1.0) -> float:
        return math.exp(self._r.gauss(mu, sigma))

    def exponential(self, rate: float) -> float:
        """Draw a waiting time from an exponential with the given ``rate``.

        Returns ``inf`` for a non-positive rate (an event that never fires).
        """
        if rate <= 0.0:
            return math.inf
        return self._r.expovariate(rate)

    def bernoulli(self, p: float) -> bool:
        if p <= 0.0:
            return False
        if p >= 1.0:
            return True
        return self._r.random() < p

    def choice(self, seq):
        return self._r.choice(seq)

    def choices(self, population, weights=None, k: int = 1):
        return self._r.choices(population, weights=weights, k=k)

    def shuffle(self, seq) -> None:
        self._r.shuffle(seq)

    def sample(self, population, k):
        return self._r.sample(population, k)

    # -- stochastic-process increments --------------------------------------
    def wiener(self, dt: float) -> float:
        """A Wiener increment ``dW`` over step ``dt`` (variance ``dt``).

        This is the ``Sigma dW_t`` diffusion term of the complete system.
        """
        if dt <= 0.0:
            return 0.0
        return self._r.gauss(0.0, math.sqrt(dt))

    def poisson(self, lam: float) -> int:
        """Number of events in one step, mean ``lam`` (Knuth's algorithm).

        Used for the jump process ``dJ_t`` -- breakthroughs and catastrophes.
        Falls back to a Gaussian approximation for large ``lam`` to avoid the
        product underflowing.
        """
        if lam <= 0.0:
            return 0
        if lam < 30.0:
            target = math.exp(-lam)
            k = 0
            p = 1.0
            while True:
                k += 1
                p *= self._r.random()
                if p <= target:
                    return k - 1
        # Gaussian approximation, clamped at zero.
        return max(0, int(round(self._r.gauss(lam, math.sqrt(lam)))))

    def poisson_event(self, rate: float, dt: float) -> bool:
        """True if at least one Poisson event of ``rate`` fires within ``dt``.

        Probability ``1 - exp(-rate * dt)``.  This is the workhorse for rare
        discrete events (breakthroughs, collapse, gate openings, field storms).
        """
        if rate <= 0.0 or dt <= 0.0:
            return False
        p = 1.0 - math.exp(-rate * dt)
        return self._r.random() < p

    # -- housekeeping --------------------------------------------------------
    def spawn(self, tag: int) -> "Rng":
        """Return an independent child stream keyed off this one and ``tag``.

        Lets each civilization / node / subsystem own a decorrelated stream
        while the whole run stays a deterministic function of the root seed.
        """
        child = Rng.__new__(Rng)
        # Mix the parent seed with the tag; large prime keeps streams apart.
        child.seed = (self.seed * 2654435761 + int(tag) * 40503 + 1) & 0x7FFFFFFF
        child._r = random.Random(child.seed)
        return child

    def getstate(self):
        return self._r.getstate()

    def setstate(self, state) -> None:
        self._r.setstate(state)
