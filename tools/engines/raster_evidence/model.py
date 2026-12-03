"""Exact finite source classes and their physical raster observations.

The palette stores two ink-membership bits: 0 is white, 1 is the first
ink, 2 is the second ink, and 3 is their superposition.  A raster sample
is the color at the physical point ((x + 1/2) * pitch,
(y + 1/2) * pitch).  No semantic labels accompany these samples.

Wire drawings are piecewise-constant unit-cell color fields.  Diagonal
cell adjacency is the drawing convention for a diagonal wire segment.
Area drawings are unions of closed rectangles; the two allowed sampling
lattices do not place any sample on a rectangle boundary.
"""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product


def json_value(x):
    if isinstance(x, (str, int, float, bool)) or x is None:
        return x
    if isinstance(x, dict):
        return {str(k): json_value(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [json_value(v) for v in x]
    return str(x)


def _positive_integer(value: int, name: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{name} must be an integer")
    if value < 1:
        raise ValueError(f"{name} must be positive")
    return value


def _exact_fraction(value: Fraction, name: str) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if type(value) is int:
        return Fraction(value)
    raise TypeError(f"{name} must be an exact Fraction or integer")


def _binary(value: int, name: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{name} must be an integer bit")
    if value not in (0, 1):
        raise ValueError(f"{name} must be 0 or 1")
    return value


@dataclass(frozen=True, slots=True)
class Raster:
    width: int
    height: int
    pitch: Fraction
    cells: tuple[int, ...]

    def __post_init__(self) -> None:
        _positive_integer(self.width, "width")
        _positive_integer(self.height, "height")
        pitch = _exact_fraction(self.pitch, "pitch")
        if pitch <= 0:
            raise ValueError("pitch must be positive")
        object.__setattr__(self, "pitch", pitch)
        if not isinstance(self.cells, tuple):
            raise TypeError("cells must be a tuple")
        if len(self.cells) != self.width * self.height:
            raise ValueError("the number of cells must equal width * height")
        if any(type(color) is not int or color not in (0, 1, 2, 3) for color in self.cells):
            raise ValueError("cell colors must be integers in the palette 0, 1, 2, 3")

    def _index(self, x: int, y: int) -> int:
        if type(x) is not int or type(y) is not int:
            raise TypeError("pixel coordinates must be integers")
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError("pixel coordinate is outside the raster")
        return y * self.width + x

    def pixel(self, x: int, y: int) -> int:
        """Read one palette symbol by integer cell coordinate."""
        return self.cells[self._index(x, y)]

    def point(self, x: int, y: int) -> tuple[Fraction, Fraction]:
        """Return the exact physical center of one sample."""
        self._index(x, y)
        return (Fraction(2 * x + 1, 2) * self.pitch,
                Fraction(2 * y + 1, 2) * self.pitch)

    def to_dict(self) -> dict:
        """Return a JSON-ready value; rational pitch is serialized exactly."""
        return {"width": self.width, "height": self.height,
                "pitch": str(self.pitch), "cells": list(self.cells)}


@dataclass(frozen=True, slots=True)
class Case:
    source: tuple
    layout: tuple
    answer: object
    raster: Raster


def _red_row(x: int, first: int, second: int) -> int:
    """Unit-cell row of the red wire in one 29 by 20 panel."""
    if x <= 4:
        return 4
    if x <= 12:
        return 4 + first * (x - 4)
    if x <= 16:
        return 4 + 8 * first
    if x <= 24:
        return 4 + 8 * first + second * (1 - 2 * first) * (x - 16)
    return 4 + 8 * (first ^ second)


def render_wire(events: tuple[tuple[int, int], ...]) -> Raster:
    """Draw independent pairs with two possible exchanges per pair.

    The first exchange occupies columns 4 through 12 and the second
    columns 16 through 24.  Every red sample has local row r(x); every
    blue sample has local row 16-r(x).  Ink superposition is bitwise OR.
    """
    if not isinstance(events, tuple):
        raise TypeError("events must be a tuple of pairs")
    _positive_integer(len(events), "number of panels")
    for pair in events:
        if not isinstance(pair, tuple) or len(pair) != 2:
            raise ValueError("each event pair must be a tuple of two bits")
        _binary(pair[0], "first event")
        _binary(pair[1], "second event")

    width, height = 29, 20 * len(events)
    cells = [0] * (width * height)
    for panel, (first, second) in enumerate(events):
        offset = 20 * panel
        for x in range(width):
            red = _red_row(x, first, second)
            cells[(offset + red) * width + x] |= 1
            cells[(offset + 16 - red) * width + x] |= 2
    return Raster(width, height, Fraction(1), tuple(cells))


def wire_cases(n: int, reading: str = "matching") -> list[Case]:
    """Enumerate the finite slice without giving the reader hidden bits.

    For matching, a source bit is the endpoint permutation and a layout
    bit chooses the first exchange; the second exchange is determined
    by their XOR.  For history, both exchange bits belong to the source.
    """
    _positive_integer(n, "n")
    if reading not in ("matching", "history"):
        raise ValueError("reading must be 'matching' or 'history'")
    cases = []
    for events in product(((0, 0), (0, 1), (1, 0), (1, 1)), repeat=n):
        if reading == "matching":
            source = tuple(first ^ second for first, second in events)
            layout = tuple(first for first, _ in events)
        else:
            source = tuple(bit for pair in events for bit in pair)
            layout = ()
        cases.append(Case(source, layout, source, render_wire(events)))
    return cases


def _area_pitch(pitch: Fraction) -> Fraction:
    pitch = _exact_fraction(pitch, "pitch")
    if pitch not in (Fraction(1), Fraction(1, 4)):
        raise ValueError("area pitch must be 1 or 1/4")
    return pitch


def render_area(widths: tuple[Fraction, ...], orders: tuple[int, ...],
                pitch: Fraction) -> Raster:
    """Sample the actual closed-rectangle union in an 8 by n rectangle.

    Each row has A of width 3 and B of width w.  Order 0 places A at
    [0,3] and B at [8-w,8].  Order 1 places B at [0,w] and A at [5,8].
    Both rectangles extend from row y to y+1.  Only w=5 and w=19/4 are
    legal.  The latter leaves a real gap of width 1/4.
    """
    if not isinstance(widths, tuple) or not isinstance(orders, tuple):
        raise TypeError("widths and orders must be tuples")
    n = _positive_integer(len(widths), "number of rows")
    if len(orders) != n:
        raise ValueError("widths and orders must have equal lengths")
    widths = tuple(_exact_fraction(width, "rectangle width") for width in widths)
    if any(width not in (Fraction(5), Fraction(19, 4)) for width in widths):
        raise ValueError("rectangle widths must be 5 or 19/4")
    for order in orders:
        _binary(order, "rectangle order")
    pitch = _area_pitch(pitch)

    width = int(Fraction(8) / pitch)
    height = int(Fraction(n) / pitch)
    cells = []
    for y in range(height):
        physical_y = Fraction(2 * y + 1, 2) * pitch
        row = physical_y.numerator // physical_y.denominator
        if orders[row] == 0:
            a_left, a_right = Fraction(0), Fraction(3)
            b_left, b_right = Fraction(8) - widths[row], Fraction(8)
        else:
            a_left, a_right = Fraction(5), Fraction(8)
            b_left, b_right = Fraction(0), widths[row]
        for x in range(width):
            physical_x = Fraction(2 * x + 1, 2) * pitch
            first = int(a_left <= physical_x <= a_right)
            second = int(b_left <= physical_x <= b_right)
            cells.append(first | (second << 1))
    return Raster(width, height, pitch, tuple(cells))


def area_cases(n: int, pitch: Fraction) -> list[Case]:
    """Enumerate all legal widths and orders and compute the source answer."""
    _positive_integer(n, "n")
    pitch = _area_pitch(pitch)
    row_choices = ((Fraction(5), 0), (Fraction(5), 1),
                   (Fraction(19, 4), 0), (Fraction(19, 4), 1))
    cases = []
    for rows in product(row_choices, repeat=n):
        widths = tuple(width for width, _ in rows)
        orders = tuple(order for _, order in rows)
        answer = all(Fraction(3) + width == Fraction(8) for width in widths)
        cases.append(Case(widths, orders, answer, render_area(widths, orders, pitch)))
    return cases
