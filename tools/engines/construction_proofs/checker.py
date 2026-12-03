#!/usr/bin/env python3
"""Check multiset construction proofs without importing or running their producer.

This module uses integer arithmetic and fractions from the Python standard
library. It checks every raw rule, finite normal-form completeness, routing
trees, and both halves of each semigroup threshold proof. It does not search
for a graph partition, normal form, shortest path, invariant, or separator.

Public API:
  check_certificate(cert) -> None, or raise ValueError
  member(checked_summary, k) -> bool
  verify_history(source, start, rule_indices, target) -> None, or ValueError
  compose(source, i, j) -> the exact minimally enabled two-rule composite

Membership is justified only after the containing certificate has passed
check_certificate. The source embedded in a certificate must itself be
compared with the rules that the reviewer intends to check.

CLI: python3 checker.py original.source.json certificate.json
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from functools import reduce
from itertools import product
import json
from math import gcd, lcm, prod
from pathlib import Path
import sys


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _mapping(value, path):
    _require(isinstance(value, dict), f"{path}: expected a mapping")
    return value


def _array(value, path):
    _require(isinstance(value, list), f"{path}: expected a list")
    return value


def _integer(value, path, lower=0, upper=None):
    _require(type(value) is int, f"{path}: expected an integer")
    _require(value >= lower, f"{path}: integer must be at least {lower}")
    if upper is not None:
        _require(value < upper, f"{path}: integer must be below {upper}")
    return value


def _vector(value, size, path):
    value = _array(value, path)
    _require(len(value) == size, f"{path}: wrong vector length")
    for index, entry in enumerate(value):
        _integer(entry, f"{path}[{index}]")
    return value


def _indices(value, upper, path):
    value = _array(value, path)
    for index, entry in enumerate(value):
        _integer(entry, f"{path}[{index}]", upper=upper)
    _require(len(set(value)) == len(value), f"{path}: duplicate index")
    return value


def _source(source):
    source = _mapping(source, "source")
    species = _array(source.get("species"), "source.species")
    _require(all(type(name) is str for name in species),
             "source.species: every name must be a string")
    _require(len(set(species)) == len(species), "source.species: duplicate name")
    rules = _array(source.get("rules"), "source.rules")
    for index, rule in enumerate(rules):
        path = f"source.rules[{index}]"
        _mapping(rule, path)
        _vector(rule.get("u"), len(species), path + ".u")
        _vector(rule.get("v"), len(species), path + ".v")
    return len(species), rules


def _det(first, second):
    return first[0] * second[1] - first[1] * second[0]


def _production2(chart, size, rules, path):
    _require(size == 2, f"{path}: production2 requires exactly two species")
    _require(all(rule["u"] == [0, 0] for rule in rules),
             f"{path}: every production must have the empty input")
    periods = _indices(chart.get("period_rules"), len(rules), path + ".period_rules")
    _require(len(periods) == 2, f"{path}: exactly two period rules are required")
    first, second = (rules[index]["v"] for index in periods)
    determinant = _det(first, second)
    _require(determinant != 0, f"{path}: periods are linearly dependent")
    others = [index for index in range(len(rules)) if index not in periods]
    orders = _array(chart.get("orders"), path + ".orders")
    _require(len(orders) == len(others), f"{path}: missing or extra generator order")
    heights = []
    for offset, (order, rule_index) in enumerate(zip(orders, others)):
        opath = f"{path}.orders[{offset}]"
        _mapping(order, opath)
        index = _integer(order.get("rule"), opath + ".rule", upper=len(rules))
        _require(index == rule_index, f"{opath}: orders must follow raw source order")
        height = _integer(order.get("h"), opath + ".h", lower=1)
        coeff = _vector(order.get("coeff"), 2, opath + ".coeff")
        generator = rules[rule_index]["v"]
        left = Fraction(_det(generator, second), determinant)
        right = Fraction(_det(first, generator), determinant)
        _require(left >= 0 and right >= 0,
                 f"{opath}: generator is outside the nonnegative period cone")
        minimal = lcm(left.denominator, right.denominator)
        _require(height == minimal, f"{opath}: h is not the least clearing multiplier")
        _require(coeff == [int(height * left), int(height * right)],
                 f"{opath}: displayed period relation is false")
        heights.append(height)
    bases = _array(chart.get("bases"), path + ".bases")
    _require(len(bases) == prod(heights), f"{path}: incomplete Cartesian base list")
    for offset, (base, digits) in enumerate(zip(bases, product(*(range(h) for h in heights)))):
        bpath = f"{path}.bases[{offset}]"
        _mapping(base, bpath)
        displayed = _vector(base.get("digits"), len(others), bpath + ".digits")
        _require(displayed == list(digits), f"{bpath}: wrong Cartesian digits or order")
        value = _vector(base.get("value"), 2, bpath + ".value")
        expected = [sum(digit * rules[index]["v"][coordinate]
                        for digit, index in zip(digits, others))
                    for coordinate in range(2)]
        _require(value == expected, f"{bpath}: false base value")


def _summary_shape(summary, path):
    summary = _mapping(summary, path)
    empty = summary.get("empty")
    _require(type(empty) is bool, f"{path}.empty: expected a boolean")
    if empty:
        return None
    divisor = _integer(summary.get("g"), path + ".g", lower=1)
    modulus = _integer(summary.get("b"), path + ".b", lower=1)
    weights = _vector(summary.get("w"), modulus, path + ".w")
    _require(weights[0] == 0, f"{path}: threshold at residue zero must be zero")
    for residue, weight in enumerate(weights):
        _require(weight % modulus == residue, f"{path}: threshold has the wrong residue")
    predecessors = _array(summary.get("pred"), path + ".pred")
    _require(len(predecessors) == modulus, f"{path}: wrong predecessor count")
    _require(predecessors[0] is None, f"{path}: zero residue must have no predecessor")
    return divisor, modulus, weights, predecessors


def _summary(summary, yields, path):
    parsed = _summary_shape(summary, path)
    _require((parsed is None) == (len(yields) == 0),
             f"{path}: empty flag disagrees with the raw yields")
    if parsed is None:
        return
    divisor, modulus, weights, predecessors = parsed
    expected_divisor = reduce(gcd, yields)
    _require(divisor == expected_divisor, f"{path}: wrong greatest common divisor")
    normalized = [value // divisor for value in yields]
    _require(modulus == min(normalized), f"{path}: wrong least normalized yield")
    # Strictly decreasing predecessor weights prove attainment of every w[r].
    for residue in range(1, modulus):
        ppath = f"{path}.pred[{residue}]"
        predecessor = _mapping(predecessors[residue], ppath)
        previous = _integer(predecessor.get("residue"), ppath + ".residue", upper=modulus)
        choice = _integer(predecessor.get("yield"), ppath + ".yield", upper=len(normalized))
        step = normalized[choice]
        _require((previous + step) % modulus == residue,
                 f"{ppath}: predecessor has the wrong successor residue")
        _require(weights[previous] < weights[residue],
                 f"{ppath}: predecessor does not decrease the weight")
        _require(weights[residue] == weights[previous] + step,
                 f"{ppath}: predecessor does not attain the displayed weight")
    # These inequalities prove that every attainable sum is at least w[r].
    for residue, weight in enumerate(weights):
        for step in normalized:
            _require(weights[(residue + step) % modulus] <= weight + step,
                     f"{path}: threshold violates a raw yield inequality")


def _tree(tree, vertices, root, zero_edges, rule_count, outward, path):
    tree = _array(tree, path)
    _require(len(tree) == len(vertices) - 1, f"{path}: incomplete routing tree")
    parents = {}
    for offset, edge in enumerate(tree):
        epath = f"{path}[{offset}]"
        _mapping(edge, epath)
        vertex = _integer(edge.get("vertex"), epath + ".vertex")
        parent = _integer(edge.get("parent"), epath + ".parent")
        rule = _integer(edge.get("rule"), epath + ".rule", upper=rule_count)
        _require(vertex in vertices and vertex != root and vertex not in parents,
                 f"{epath}: vertex is absent, repeated, or the root")
        _require(parent in vertices, f"{epath}: parent is outside the component")
        expected = (parent, vertex) if outward else (vertex, parent)
        _require(zero_edges.get(rule) == expected,
                 f"{epath}: raw rule is not the stated zero-yield exchange")
        parents[vertex] = parent
    _require(set(parents) == vertices - {root}, f"{path}: some vertex lacks a parent")
    reached = {root}
    for start in vertices:
        seen = set()
        vertex = start
        while vertex not in reached:
            _require(vertex not in seen, f"{path}: cyclic parent relation")
            seen.add(vertex)
            vertex = parents[vertex]
        reached.update(seen)


def _counter(chart, size, rules, path):
    counter = _integer(chart.get("counter"), path + ".counter", upper=size)
    markers = set(range(size)) - {counter}
    components = _array(chart.get("components"), path + ".components")
    owner, vertex_sets, roots = {}, [], []
    for index, component in enumerate(components):
        cpath = f"{path}.components[{index}]"
        _mapping(component, cpath)
        vertices = set(_indices(component.get("vertices"), size, cpath + ".vertices"))
        _require(vertices and counter not in vertices, f"{cpath}: invalid marker vertices")
        root = _integer(component.get("root"), cpath + ".root", upper=size)
        _require(root in vertices, f"{cpath}: root is not a component vertex")
        for vertex in vertices:
            _require(vertex not in owner, f"{cpath}: vertex occurs in two components")
            owner[vertex] = index
        vertex_sets.append(vertices)
        roots.append(root)
    _require(set(owner) == markers, f"{path}: marker partition is incomplete")
    expected_globals, expected_dormant = set(), set()
    expected_local = [set() for _ in components]
    zero_edges = {}
    for index, rule in enumerate(rules):
        source, target = rule["u"], rule["v"]
        before = sum(source[vertex] for vertex in markers)
        after = sum(target[vertex] for vertex in markers)
        _require(before == after, f"{path}: rule {index} changes the total marker count")
        if before >= 2:
            expected_dormant.add(index)
            continue
        _require(source[counter] == 0,
                 f"{path}: active rule {index} has a counter enabling requirement")
        if before == 0:
            if target[counter] > 0:
                expected_globals.add(index)
            continue
        origin = next(vertex for vertex in markers if source[vertex] == 1)
        destination = next(vertex for vertex in markers if target[vertex] == 1)
        _require(owner[origin] == owner[destination],
                 f"{path}: rule {index} crosses the claimed components")
        if target[counter] == 0:
            zero_edges[index] = (origin, destination)
        else:
            expected_local[owner[origin]].add(index)
    globals_ = _indices(chart.get("global_rules"), len(rules), path + ".global_rules")
    dormant = _indices(chart.get("dormant_rules"), len(rules), path + ".dormant_rules")
    _require(set(globals_) == expected_globals, f"{path}: missing or false global rule")
    _require(set(dormant) == expected_dormant, f"{path}: missing or false dormant rule")
    global_yields = {rules[index]["v"][counter] for index in globals_}
    _summary(chart.get("zero_summary"), sorted(global_yields), path + ".zero_summary")
    for index, component in enumerate(components):
        cpath = f"{path}.components[{index}]"
        local = _indices(component.get("yield_rules"), len(rules), cpath + ".yield_rules")
        _require(set(local) == expected_local[index], f"{cpath}: missing or false local yield rule")
        _tree(component.get("out_tree"), vertex_sets[index], roots[index], zero_edges,
              len(rules), True, cpath + ".out_tree")
        _tree(component.get("in_tree"), vertex_sets[index], roots[index], zero_edges,
              len(rules), False, cpath + ".in_tree")
        yields = sorted(global_yields | {rules[rule]["v"][counter] for rule in local})
        _summary(component.get("summary"), yields, cpath + ".summary")


def check_certificate(cert):
    """Validate every supplied chart; [] certifies no reachability fragment."""
    cert = _mapping(cert, "certificate")
    _require(type(cert.get("version")) is int and cert["version"] == 1,
             "certificate.version: expected integer 1")
    size, rules = _source(cert.get("source"))
    charts = _array(cert.get("charts"), "certificate.charts")
    for index, chart in enumerate(charts):
        path = f"charts[{index}]"
        _mapping(chart, path)
        kind = chart.get("kind")
        if kind == "production2":
            _production2(chart, size, rules, path)
        elif kind == "counter":
            _counter(chart, size, rules, path)
        else:
            raise ValueError(f"{path}: unknown chart kind")


def member(summary, k):
    """Read a previously checked sum summary, allowing negative k as false."""
    _require(type(k) is int, "count: expected an integer")
    parsed = _summary_shape(summary, "summary")
    if k < 0:
        return False
    if parsed is None:
        return k == 0
    divisor, modulus, weights, _ = parsed
    if k % divisor:
        return False
    normalized = k // divisor
    return normalized >= weights[normalized % modulus]


def verify_history(source, start, rule_indices, target):
    """Execute raw guarded multiset rules and compare the resulting state."""
    size, rules = _source(source)
    state = list(_vector(start, size, "start"))
    expected = _vector(target, size, "target")
    _require(isinstance(rule_indices, (list, tuple)), "history: expected rule indices")
    for step, rule_index in enumerate(rule_indices):
        _integer(rule_index, f"history[{step}]", upper=len(rules))
        rule = rules[rule_index]
        _require(all(amount >= needed for amount, needed in zip(state, rule["u"])),
                 f"history[{step}]: rule {rule_index} is disabled")
        state = [amount - consumed + produced
                 for amount, consumed, produced in zip(state, rule["u"], rule["v"])]
    _require(state == expected, "history: final state differs from the claimed target")


def verify_blocks(source, start, blocks, target):
    """Check a repeated path at its least enabled inventory in each coordinate."""
    size, rules = _source(source)
    state = list(_vector(start, size, "start"))
    expected = _vector(target, size, "target")
    for block in _array(blocks, "blocks"):
        _mapping(block, "block")
        repeat = _integer(block.get("repeat"), "repeat", lower=1)
        delta, guard = [0] * size, [0] * size
        for index in _array(block.get("path"), "path"):
            rule = rules[_integer(index, "rule", upper=len(rules))]
            for i in range(size):
                guard[i] = max(guard[i], rule["u"][i] - delta[i])
                delta[i] += rule["v"][i] - rule["u"][i]
        for i, step in enumerate(delta):
            least = state[i] + min(0, (repeat - 1) * step)
            _require(least >= guard[i], "repeated path contains a disabled rule")
            state[i] += repeat * step
    _require(state == expected, "repeated path ends at a different target")


def compose(source, i, j):
    """Return the exact guard/output for rule i followed by rule j.

    Input is u_i + max(u_j-v_i, 0), output is
    v_j + max(v_i-u_j, 0), coordinate by coordinate.
    """
    _, rules = _source(source)
    _integer(i, "first rule", upper=len(rules))
    _integer(j, "second rule", upper=len(rules))
    first, second = rules[i], rules[j]
    return {
        "u": [consumed + max(required - produced, 0)
              for consumed, produced, required in zip(first["u"], first["v"], second["u"])],
        "v": [produced + max(available - consumed, 0)
              for available, consumed, produced in zip(first["v"], second["u"], second["v"])],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("certificate", type=Path)
    arguments = parser.parse_args(argv)
    try:
        certificate = json.loads(arguments.certificate.read_text(encoding="utf-8"))
        original_source = json.loads(arguments.source.read_text(encoding="utf-8"))
        _source(original_source)
        check_certificate(certificate)
        _require(certificate["source"] == original_source, "certificate describes different source rules")
    except (OSError, UnicodeError, ValueError) as error:
        print(f"INVALID: {error}", file=sys.stderr)
        return 1
    print(f"VALID: {len(certificate['charts'])} chart(s), "
          f"{len(certificate['source']['rules'])} raw rule(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
