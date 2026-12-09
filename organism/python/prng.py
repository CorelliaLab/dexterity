"""Bit-exact Mulberry32 deterministic PRNG shared identically between Python and JS."""

from __future__ import annotations

import math

MASK32 = 0xFFFFFFFF


def _imul32(a: int, b: int) -> int:
    """Exact match for JavaScript Math.imul(a, b) returning unsigned 32-bit bits."""
    return ((a & MASK32) * (b & MASK32)) & MASK32


class Mulberry32:
    """Deterministic 32-bit PRNG matching organism/js/prng.js bit-for-bit."""

    def __init__(self, seed: int = 42) -> None:
        self._state: int = int(seed) & MASK32

    def next_float(self) -> float:
        """Return uniform float in [0.0, 1.0) matching JS Mulberry32 exactly."""
        self._state = (self._state + 0x6D2B79F5) & MASK32
        t = self._state
        t = _imul32(t ^ (t >> 15), t | 1)
        t = (t ^ ((t + _imul32(t ^ (t >> 7), t | 61)) & MASK32)) & MASK32
        out = (t ^ (t >> 14)) & MASK32
        return out / 4294967296.0

    def uniform(self, low: float = -1.0, high: float = 1.0) -> float:
        return low + (high - low) * self.next_float()

    def gaussian(self) -> float:
        """Box-Muller standard normal matching JS implementation exactly."""
        u1 = self.next_float()
        if u1 < 1e-12:
            u1 = 1e-12
        u2 = self.next_float()
        return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
