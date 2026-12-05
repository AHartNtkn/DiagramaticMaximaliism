#!/usr/bin/env python3
"""Derive an inspection order from a native pre-loadable conveyor law.

The source gives a matching-equality formula and public precedence edges.
Before any source bit is visible, the designer may load one permutation
respecting those edges. The permutation is then immutable; every source
bit is flashed and consumed, and payload choice is unlocked only at EOF.

This constructor derives the order, frontier record, updates, and final
action. It does not accept a ready observation order or sufficient game.
General precedence optimization is exact and exponential in variable count;
the unconstrained case and an already forced total order have direct methods.
Python 3.10+, standard library only.
"""

from __future__ import annotations

from copy import deepcopy
from functools import lru_cache
from typing import Any

import stream_method



def native_input(spec: dict[str, Any]) -> tuple[list[str], list[tuple[int, int]], list[int]]:
    variables = spec["variables"]
    if (not isinstance(variables, list) or any(not isinstance(v, str) or not v for v in variables)
            or len(set(variables)) != len(variables)):
        raise ValueError("variables must be distinct nonempty strings")
    positions = {v: i for i, v in enumerate(variables)}
    if spec.get("gate_access", "end_only") != "end_only":
        raise ValueError("order synthesis assumes end-only panel access")
    named_pairs = stream_method.recognize_matching_equalities(spec)
    if named_pairs is None:
        raise ValueError("order synthesis applies to conjunctions of disjoint variable equalities")
    pairs = [(positions[a], positions[b]) for a, b in named_pairs]
    endpoints = [v for pair in pairs for v in pair]
    if sorted(endpoints) != list(range(len(variables))):
        raise ValueError("the equality pairs must partition the native variables")
    access = spec["access"]
    if access.get("kind") != "permutation_before_observation":
        raise ValueError("the native law must permit loading an order before every observation")
    if "read_order" in spec:
        raise ValueError("supply native precedence laws, not a ready inspection order")
    predecessors = [0] * len(variables)
    for edge in access.get("before", []):
        if not isinstance(edge, list) or len(edge) != 2 or any(v not in positions for v in edge):
            raise ValueError("invalid native precedence edge")
        a, b = map(positions.__getitem__, edge)
        if a == b:
            raise ValueError("a precedence edge cannot be a self-loop")
        predecessors[b] |= 1 << a
    seen = 0
    for _ in variables:
        available = [v for v in range(len(variables))
                     if not (seen >> v & 1) and predecessors[v] & ~seen == 0]
        if not available:
            raise ValueError("native precedence rules contain a cycle")
        seen |= 1 << available[0]
    return variables, pairs, predecessors


def width(mask: int, pairs: list[tuple[int, int]]) -> int:
    unmatched = sum(((mask >> a & 1) + (mask >> b & 1)) == 1 for a, b in pairs)
    completed = any(mask >> a & 1 and mask >> b & 1 for a, b in pairs)
    return (1 << unmatched) + int(completed)


def available(mask: int, predecessors: list[int]) -> list[int]:
    return [v for v in range(len(predecessors))
            if not (mask >> v & 1) and predecessors[v] & ~mask == 0]


def _stream_input(spec: dict[str, Any], order: list[str]) -> dict[str, Any]:
    result = {"variables": deepcopy(spec["variables"]), "read_order": order}
    for key in ("formula", "gates", "output"):
        if key in spec:
            result[key] = deepcopy(spec[key])
    if "medium" in spec:
        result["medium"] = deepcopy(spec["medium"])
    return result


def synthesize(spec: dict[str, Any]) -> dict[str, Any]:
    variables, pairs, predecessors = native_input(spec)
    n = len(variables)
    full = (1 << n) - 1
    table: dict[str, dict[str, Any]] = {}
    if not any(predecessors):
        order = [v for pair in pairs for v in pair]
        method = "adjacent_native_equality_pairs"
        optimum = 1 if not pairs else 2 if len(pairs) == 1 else 3
        lower = {"first_two_reads": "same pair gives width 3 at next read; different pairs give width 4",
                 "exceptions": "zero pairs: one state; one pair: two states"}
    else:
        seen, order, forced = 0, [], True
        while seen != full:
            choices = available(seen, predecessors)
            if len(choices) != 1:
                forced = False
                break
            order.append(choices[0])
            seen |= 1 << choices[0]
        if forced:
            method = "unique_native_order"
            seen = 0
            optimum = width(0, pairs)
            for v in order:
                seen |= 1 << v
                optimum = max(optimum, width(seen, pairs))
            lower = {"reason": "the native precedence relation permits exactly one order"}
        else:
            method = "exact_ideal_dynamic_program"

            @lru_cache(None)
            def best(mask: int) -> int:
                here = width(mask, pairs)
                if mask == full:
                    table[str(mask)] = {"width": here, "best_suffix_peak": here, "next": None}
                    return here
                candidate_values = [(max(here, best(mask | 1 << v)), v)
                                    for v in available(mask, predecessors)]
                value, next_v = min(candidate_values)
                table[str(mask)] = {"width": here, "best_suffix_peak": value, "next": next_v}
                return value

            optimum = best(0)
            seen, order = 0, []
            while seen != full:
                v = table[str(seen)]["next"]
                order.append(v)
                seen |= 1 << v
            lower = {"recurrence": "best(S)=max(width(S), min_v best(S union {v}))",
                     "all_native_ideals": table}
    seen, widths = 0, [width(0, pairs)]
    for v in order:
        seen |= 1 << v
        widths.append(width(seen, pairs))
    named_order = [variables[v] for v in order]
    stream_source = _stream_input(spec, named_order)
    stream_plan = stream_method.compile_raw(stream_source)
    plan = {"native_source_laws": deepcopy(spec), "method": method,
            "derived_order": named_order, "width_by_cut": widths,
            "minimum_peak_states": optimum, "minimum_peak_data_bits": (optimum - 1).bit_length(),
            "lower_bound_certificate": lower, "stream_source": stream_source,
            "stream_plan": stream_plan,
            "optimization_scope": "minimum peak data states over orders legally loaded before observations",
            "compulsory_native_symbol_reads": n,
            "public_phase_states": n + 1,
            "source_dependent_order_channels": 0}
    check_plan(spec, plan)
    return plan


def check_plan(spec: dict[str, Any], plan: dict[str, Any]) -> None:
    variables, pairs, predecessors = native_input(spec)
    n = len(variables)
    full = (1 << n) - 1
    if plan["native_source_laws"] != deepcopy(spec):
        raise ValueError("certificate source mismatch")
    names = plan["derived_order"]
    if len(names) != n or set(names) != set(variables):
        raise ValueError("the derived order is not a permutation")
    seen, widths = 0, [width(0, pairs)]
    for name in names:
        v = variables.index(name)
        if v not in available(seen, predecessors):
            raise ValueError("inspection order violates a native precedence rule")
        seen |= 1 << v
        widths.append(width(seen, pairs))
    optimum = max(widths)
    if widths != plan["width_by_cut"] or optimum != plan["minimum_peak_states"]:
        raise ValueError("incorrect stage widths or peak")
    if plan["minimum_peak_data_bits"] != (optimum - 1).bit_length():
        raise ValueError("incorrect binary capacity")
    method = plan["method"]
    if method == "adjacent_native_equality_pairs":
        expected = 1 if not pairs else 2 if len(pairs) == 1 else 3
        if any(predecessors) or optimum != expected:
            raise ValueError("free-order lower bound does not apply")
    elif method == "unique_native_order":
        seen = 0
        for name in names:
            choices = available(seen, predecessors)
            if len(choices) != 1 or variables[choices[0]] != name:
                raise ValueError("the native order is not unique")
            seen |= 1 << choices[0]
    elif method == "exact_ideal_dynamic_program":
        table = plan["lower_bound_certificate"]["all_native_ideals"]
        pending, visited = [0], set()
        while pending:
            mask = pending.pop()
            if mask in visited:
                continue
            visited.add(mask)
            if str(mask) not in table:
                raise ValueError("missing legal native ideal")
            entry = table[str(mask)]
            if entry["width"] != width(mask, pairs):
                raise ValueError("incorrect ideal width")
            successors = [mask | 1 << v for v in available(mask, predecessors)]
            pending.extend(successors)
            expected = width(mask, pairs) if not successors else max(
                width(mask, pairs), min(table[str(child)]["best_suffix_peak"] for child in successors))
            if entry["best_suffix_peak"] != expected:
                raise ValueError("false native-order optimality recurrence")
            if successors:
                chosen = entry["next"]
                if (type(chosen) is not int or chosen not in available(mask, predecessors)
                        or max(width(mask, pairs), table[str(mask | 1 << chosen)]["best_suffix_peak"]) != expected):
                    raise ValueError("chosen next inspection does not attain the certified bound")
            elif entry["next"] is not None:
                raise ValueError("terminal native ideal has a spurious next inspection")
        if set(table) != {str(mask) for mask in visited} or table["0"]["best_suffix_peak"] != optimum:
            raise ValueError("ideal table does not certify this optimum")
    else:
        raise ValueError("unknown order construction")
    if plan["stream_source"] != _stream_input(spec, names):
        raise ValueError("stream source differs from the native order construction")
    stream_method.verify(plan["stream_source"], plan["stream_plan"])
    if (plan["compulsory_native_symbol_reads"] != n or plan["public_phase_states"] != n + 1
            or plan["source_dependent_order_channels"] != 0):
        raise ValueError("incorrect native acquisition/phase accounting")
