"""Registered line reader, with gains in hundredths of the central signal."""
from __future__ import annotations

from dataclasses import dataclass
from math import comb
from typing import Sequence


Bits = tuple[int, ...]
Positions = tuple[int, ...]


@dataclass(frozen=True)
class Device:
    a: int
    b: int

    def __post_init__(self) -> None:
        if not 0 <= self.b <= self.a < 50:
            raise ValueError("Require 0 <= b <= a < 50 signal units")

    def scan(self, bits: Sequence[int], positions: Sequence[int]) -> Bits:
        _validate(bits, positions)
        at = dict(zip(positions, bits))
        return tuple(
            int(
                100 * bit
                + self.a * (at.get(p - 1, 0) + at.get(p + 1, 0))
                + self.b * (at.get(p - 2, 0) + at.get(p + 2, 0))
                >= 50
            )
            for p, bit in zip(positions, bits)
        )


def _validate(bits: Sequence[int], positions: Sequence[int]) -> None:
    if len(bits) != len(positions) or not bits:
        raise ValueError("A nonempty bit vector and one position per bit are required")
    if any(b not in (0, 1) for b in bits):
        raise ValueError("Bits must be 0 or 1")
    if any(not isinstance(p, int) for p in positions):
        raise ValueError("Positions must be integers")
    if any(p >= q for p, q in zip(positions, positions[1:])):
        raise ValueError("Positions must be strictly increasing")


def compact(n: int) -> Positions:
    if n < 1:
        raise ValueError("n must be positive")
    return tuple(range(n))


def repaired(n: int) -> Positions:
    if n < 1:
        raise ValueError("n must be positive")
    return tuple(i + i // 4 for i in range(n))


def tie_count(n: int) -> int:
    r = (n + 3) // 4
    deficit = 4 * r - n
    return comb(r + deficit - 1, deficit)
