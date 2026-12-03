#!/usr/bin/env python3
"""Compile existential rational difference constraints into optimal affine panels.

Input rows describe a(z,u) <= b, where z = y-x.  Only the auxiliary
coordinates u are projected out.  All arithmetic, strict feasibility
checks, and witness reconstruction use fractions.Fraction.

The program emits no table of pair answers.  Each record is mapped to
marks independently by the affine maps derived from the task.  A final
optional rendering may apply the same increasing map to every scalar
key on a panel; that rendering is not performed by this compiler.

Usage:
    python synthesize.py input.json output.json

This file deliberately does not import the independent checker.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
from functools import reduce
from math import gcd, lcm
from pathlib import Path
import json
import sys
from typing import Any, Iterable, Sequence


@dataclass(frozen=True)
class Row:
    a: tuple[Fraction, ...]
    b: Fraction
    strict: bool = False


@dataclass
class Statistics:
    feasibility_calls: int = 0
    elimination_steps: int = 0
    generated_pair_rows: int = 0


def rational(value: Any, location: str) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError(f"{location}: expected a rational string or integer")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"{location}: invalid rational {value!r}") from exc


def natural(value: Any, location: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{location}: expected a nonnegative integer")
    return value


def encode_row(row: Row) -> dict[str, Any]:
    result: dict[str, Any] = {"a": [str(v) for v in row.a], "b": str(row.b)}
    if row.strict:
        result["strict"] = True
    return result


def encode_rows(rows: Iterable[Row]) -> list[dict[str, Any]]:
    return [encode_row(row) for row in rows]


def dot(a: Sequence[Fraction], x: Sequence[Fraction]) -> Fraction:
    if len(a) != len(x):
        raise ValueError("dot product has unequal vector dimensions")
    return sum((p * q for p, q in zip(a, x)), Fraction(0))


def satisfies(row: Row, point: Sequence[Fraction]) -> bool:
    value = dot(row.a, point)
    return value < row.b if row.strict else value <= row.b


def normalize(row: Row) -> Row:
    """Scale a nonzero normal to primitive integers by a positive factor.

    The orientation of an inequality is retained.  Constants are handled
    separately by simplify(), so no negative scaling reverses an inequality.
    """
    if not any(row.a):
        return row
    denominator = reduce(lcm, (v.denominator for v in row.a), 1)
    integers = [v.numerator * (denominator // v.denominator) for v in row.a]
    divisor = reduce(gcd, (abs(v) for v in integers), 0)
    scale = Fraction(denominator, divisor)
    return Row(tuple(v * scale for v in row.a), row.b * scale, row.strict)


def simplify(rows: Iterable[Row], dimension: int) -> list[Row]:
    """Remove tautologies and retain the tightest row for each oriented normal.

    A contradiction is returned as a single constant false inequality.
    Strict rows are used only by the exact feasibility subroutine.
    """
    by_normal: dict[tuple[Fraction, ...], Row] = {}
    for raw in rows:
        if len(raw.a) != dimension:
            raise ValueError("row dimension does not match the current system")
        row = normalize(raw)
        if not any(row.a):
            valid = Fraction(0) < row.b if row.strict else Fraction(0) <= row.b
            if valid:
                continue
            return [Row((Fraction(0),) * dimension, Fraction(-1))]
        old = by_normal.get(row.a)
        if old is None or row.b < old.b:
            by_normal[row.a] = row
        elif row.b == old.b and row.strict and not old.strict:
            by_normal[row.a] = row
    return sorted(by_normal.values(), key=lambda row: (row.a, row.b, row.strict))


def eliminate_last(rows: Sequence[Row], dimension: int, stats: Statistics) -> list[Row]:
    """One exact Fourier--Motzkin step, including open-bound propagation."""
    if dimension <= 0:
        raise ValueError("cannot eliminate a coordinate from a zero-dimensional system")
    stats.elimination_steps += 1
    positive: list[Row] = []
    negative: list[Row] = []
    result: list[Row] = []
    for row in rows:
        if len(row.a) != dimension:
            raise ValueError("row dimension does not match elimination dimension")
        coefficient = row.a[-1]
        if coefficient > 0:
            positive.append(row)
        elif coefficient < 0:
            negative.append(row)
        else:
            result.append(Row(row.a[:-1], row.b, row.strict))
    for upper in positive:
        for lower in negative:
            upper_scale = -lower.a[-1]
            lower_scale = upper.a[-1]
            result.append(
                Row(
                    tuple(
                        upper_scale * p + lower_scale * q
                        for p, q in zip(upper.a[:-1], lower.a[:-1])
                    ),
                    upper_scale * upper.b + lower_scale * lower.b,
                    upper.strict or lower.strict,
                )
            )
            stats.generated_pair_rows += 1
    return simplify(result, dimension - 1)


def has_constant_contradiction(rows: Sequence[Row]) -> bool:
    return any(
        not any(row.a)
        and (row.b < 0 or (row.strict and row.b == 0))
        for row in rows
    )


def feasible_point(
    rows: Sequence[Row], dimension: int, stats: Statistics
) -> list[Fraction] | None:
    """Decide rational feasibility and lift an exact witness backwards.

    Fourier--Motzkin preserves strictness: a generated upper/lower comparison
    is strict if either originating bound is strict.  If two finite bounds
    differ, their midpoint is rational and satisfies either endpoint mode.
    """
    stats.feasibility_calls += 1
    systems = [simplify(rows, dimension)]
    if has_constant_contradiction(systems[0]):
        return None
    for current_dimension in range(dimension, 0, -1):
        systems.append(eliminate_last(systems[-1], current_dimension, stats))
        if has_constant_contradiction(systems[-1]):
            return None

    point: list[Fraction] = []
    for coordinate in range(dimension):
        system = systems[dimension - coordinate - 1]
        lower: Fraction | None = None
        upper: Fraction | None = None
        lower_open = False
        upper_open = False
        for row in system:
            coefficient = row.a[coordinate]
            remainder = row.b - dot(row.a[:coordinate], point)
            if coefficient == 0:
                valid = Fraction(0) < remainder if row.strict else Fraction(0) <= remainder
                if not valid:
                    raise ArithmeticError("Fourier--Motzkin lifting violated a zero-coefficient row")
                continue
            bound = remainder / coefficient
            if coefficient < 0:
                if lower is None or bound > lower:
                    lower, lower_open = bound, row.strict
                elif bound == lower:
                    lower_open = lower_open or row.strict
            else:
                if upper is None or bound < upper:
                    upper, upper_open = bound, row.strict
                elif bound == upper:
                    upper_open = upper_open or row.strict
        if lower is not None and upper is not None:
            if lower > upper or (lower == upper and (lower_open or upper_open)):
                raise ArithmeticError("Fourier--Motzkin lifting produced inconsistent bounds")
            value = (lower + upper) / 2
        elif lower is not None:
            value = lower + 1 if lower_open else lower
        elif upper is not None:
            value = upper - 1 if upper_open else upper
        else:
            value = Fraction(0)
        point.append(value)
    if not all(satisfies(row, point) for row in rows):
        raise ArithmeticError("constructed feasibility witness does not satisfy the original rows")
    return point


def parse_source(source: Any) -> tuple[int, int, list[Row], list[dict[str, Any]]]:
    if not isinstance(source, dict):
        raise ValueError("input: expected a JSON object")
    dimension = natural(source.get("dimension"), "dimension")
    if dimension == 0:
        raise ValueError("dimension must be positive")
    if "name" in source and not isinstance(source["name"], str):
        raise ValueError("name must be a string")
    if "panel_budget" in source:
        natural(source["panel_budget"], "panel_budget")
    auxiliary = natural(source.get("auxiliary_dimension"), "auxiliary_dimension")
    raw_rows = source.get("inequalities")
    if not isinstance(raw_rows, list):
        raise ValueError("inequalities: expected a list")
    rows: list[Row] = []
    for index, raw in enumerate(raw_rows):
        location = f"inequalities[{index}]"
        if not isinstance(raw, dict) or not isinstance(raw.get("a"), list):
            raise ValueError(f"{location}: expected an object with coefficient list a")
        if len(raw["a"]) != dimension + auxiliary:
            raise ValueError(f"{location}.a: incorrect coefficient count")
        if raw.get("strict", False) is not False:
            raise ValueError(f"{location}: source inequalities must be non-strict")
        rows.append(
            Row(
                tuple(rational(value, f"{location}.a[{j}]") for j, value in enumerate(raw["a"])),
                rational(raw.get("b"), f"{location}.b"),
            )
        )
    raw_records = source.get("records", [])
    if not isinstance(raw_records, list):
        raise ValueError("records: expected a list")
    seen_ids: set[str] = set()
    records: list[dict[str, Any]] = []
    for index, raw in enumerate(raw_records):
        location = f"records[{index}]"
        if not isinstance(raw, dict) or not isinstance(raw.get("id"), str):
            raise ValueError(f"{location}: expected an object with a string id")
        identifier = raw["id"]
        if identifier in seen_ids:
            raise ValueError(f"{location}: duplicate record id {identifier!r}")
        seen_ids.add(identifier)
        values = raw.get("values")
        if not isinstance(values, list) or len(values) != dimension:
            raise ValueError(f"{location}.values: expected {dimension} coordinates")
        records.append(
            {
                "id": identifier,
                "values": [
                    str(rational(value, f"{location}.values[{j}]"))
                    for j, value in enumerate(values)
                ],
            }
        )
    return dimension, auxiliary, rows, records


def make_panels(facets: Sequence[Row]) -> list[dict[str, Any]]:
    grouped: dict[tuple[int, ...], dict[str, Any]] = {}
    for row in facets:
        normalized = normalize(row)
        oriented = tuple(int(value) for value in normalized.a)
        first = next(value for value in oriented if value != 0)
        sign = 1 if first > 0 else -1
        normal = tuple(sign * value for value in oriented)
        panel = grouped.setdefault(
            normal,
            {"normal": [str(value) for value in normal], "lower": None, "upper": None},
        )
        if sign > 0:
            if panel["upper"] is not None:
                raise ArithmeticError("irredundant facets have duplicate oriented normals")
            panel["upper"] = str(normalized.b)
        else:
            if panel["lower"] is not None:
                raise ArithmeticError("irredundant facets have duplicate oriented normals")
            panel["lower"] = str(-normalized.b)
    panels: list[dict[str, Any]] = []
    for normal in sorted(grouped):
        panel = grouped[normal]
        lower = None if panel["lower"] is None else Fraction(panel["lower"])
        upper = None if panel["upper"] is None else Fraction(panel["upper"])
        if lower is not None and upper is not None:
            if not lower < upper:
                raise ArithmeticError("a full-dimensional strip must have positive width")
            panel["kind"] = "overlap" if lower == -upper and upper > 0 else "point_interval"
        else:
            panel["kind"] = "order"
        panels.append(panel)
    return panels


def make_scene(panels: Sequence[dict[str, Any]], records: Sequence[dict[str, Any]]) -> dict[str, Any]:
    per_panel: list[dict[str, Any]] = []
    for panel in panels:
        normal = tuple(Fraction(value) for value in panel["normal"])
        lower = None if panel["lower"] is None else Fraction(panel["lower"])
        upper = None if panel["upper"] is None else Fraction(panel["upper"])
        marks: dict[str, dict[str, str]] = {}
        for record in records:
            point = dot(normal, tuple(Fraction(value) for value in record["values"]))
            if panel["kind"] == "overlap":
                if upper is None:
                    raise ArithmeticError("overlap panel lacks its radius bound")
                marks[record["id"]] = {
                    "lo": str(point - upper / 2),
                    "hi": str(point + upper / 2),
                }
            elif panel["kind"] == "point_interval":
                if lower is None or upper is None:
                    raise ArithmeticError("bounded interval panel lacks an endpoint")
                marks[record["id"]] = {
                    "point": str(point),
                    "lo": str(point + lower),
                    "hi": str(point + upper),
                }
            else:
                bound = upper if upper is not None else lower
                if bound is None:
                    raise ArithmeticError("order panel lacks a threshold")
                marks[record["id"]] = {"point": str(point), "threshold": str(point + bound)}
        per_panel.append({**panel, "marks": marks})
    return {"records": [{"id": record["id"]} for record in records],
            "record_index": {record["id"]: i for i, record in enumerate(records)},
            "per_panel": per_panel}


def compile_source(source: Any) -> dict[str, Any]:
    dimension, auxiliary, original, records = parse_source(source)
    stats = Statistics()
    stages = [original]
    current = original
    for current_dimension in range(dimension + auxiliary, dimension, -1):
        current = eliminate_last(current, current_dimension, stats)
        stages.append(current)
    projected = simplify(current, dimension)
    result: dict[str, Any] = {
        "format": "affine-panels-v1",
        "source": source,
        "projection_stages": [encode_rows(stage) for stage in stages],
        "facets": [],
        "interior": None,
        "outside_witnesses": [],
        "panels": [],
        "scene": {"records": records, "per_panel": []},
    }
    feasible = feasible_point(projected, dimension, stats)
    if feasible is None:
        result["status"] = "empty"
    else:
        strict_rows = [Row(row.a, row.b, True) for row in projected if any(row.a)]
        interior = feasible_point(strict_rows, dimension, stats)
        if interior is None:
            result["status"] = "lower_dimensional"
            result["feasible_point"] = [str(value) for value in feasible]
        else:
            remaining = list(projected)
            witnesses: dict[Row, list[Fraction]] = {}
            removed: list[Row] = []
            index = 0
            while index < len(remaining):
                candidate = remaining[index]
                violation = Row(tuple(-value for value in candidate.a), -candidate.b, True)
                others = remaining[:index] + remaining[index + 1 :]
                witness = feasible_point(others + [violation], dimension, stats)
                if witness is None:
                    removed.append(candidate)
                    del remaining[index]
                else:
                    witnesses[candidate] = witness
                    index += 1
            panels = make_panels(remaining)
            result.update(
                {
                    "status": "full_dimensional" if remaining else "all_space",
                    "facets": encode_rows(remaining),
                    "interior": [str(value) for value in interior],
                    "outside_witnesses": [
                        {"facet": index, "point": [str(value) for value in witnesses[row]]}
                        for index, row in enumerate(remaining)
                    ],
                    "removed_rows": encode_rows(removed),
                    "panels": panels,
                    "minimum_panels": len(panels),
                    "scene": make_scene(panels, records),
                }
            )
    result["statistics"] = {
        "source_rows": len(original),
        "projection_stage_rows": [len(stage) for stage in stages],
        "feasibility_calls": stats.feasibility_calls,
        "elimination_steps": stats.elimination_steps,
        "generated_pair_rows": stats.generated_pair_rows,
        "retained_facets": len(result["facets"]),
        "panels": len(result["panels"]),
        "records": len(records),
        "scalar_mark_coordinates": sum(
            len(mark)
            for panel in result["scene"]["per_panel"]
            for mark in panel["marks"].values()
        ),
    }
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="source JSON task")
    parser.add_argument("output", type=Path, help="compiled JSON construction")
    parser.add_argument("--svg", type=Path, help="also render the order-preserving rank diagram")
    arguments = parser.parse_args(argv)
    try:
        source = json.loads(arguments.input.read_text(encoding="utf-8"))
        result = compile_source(source)
        if arguments.svg:
            from render import render
            if arguments.output.resolve() == arguments.svg.resolve():
                raise ValueError("certificate and SVG need distinct output paths")
            if result["status"] not in ("all_space", "full_dimensional"):
                raise ValueError(f"rank diagram unavailable for {result['status']} projection")
            arguments.svg.parent.mkdir(parents=True, exist_ok=True)
            render(result, arguments.svg, rank_mode=True)
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        arguments.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (OSError, ValueError, ArithmeticError, TypeError) as exc:
        print(f"synthesize: {exc}", file=sys.stderr)
        return 2
    print(
        json.dumps(
            {
                "output": str(arguments.output),
                "status": result["status"],
                "facets": len(result["facets"]),
                "panels": len(result["panels"]),
                "records": len(result["scene"]["records"]),
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
