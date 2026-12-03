#!/usr/bin/env python3
"""Compile raw multiset rules into source-only additive proof certificates."""
import argparse
import copy
import heapq
import itertools
import json
import math
from collections import deque
from fractions import Fraction
from pathlib import Path


def validate_source(source):
    if not isinstance(source, dict):
        raise ValueError("source must be a JSON record")
    species, rules = source.get("species"), source.get("rules")
    if not isinstance(species, list) or any(not isinstance(s, str) for s in species):
        raise ValueError("species must be a list of strings")
    if len(set(species)) != len(species) or not isinstance(rules, list):
        raise ValueError("species must be distinct and rules must be a list")
    for rule in rules:
        if not isinstance(rule, dict):
            raise ValueError("each rule must be a record")
        for key in ("u", "v"):
            xs = rule.get(key)
            if not isinstance(xs, list) or len(xs) != len(species):
                raise ValueError("rule vectors must match the species list")
            if any(type(x) is not int or x < 0 for x in xs):
                raise ValueError("rule multiplicities must be nonnegative integers")


def det(x, y):
    return x[0] * y[1] - x[1] * y[0]


def production_chart(source):
    if len(source["species"]) != 2 or any(any(r["u"]) for r in source["rules"]):
        return None
    rules = source["rules"]
    indices = [i for i, r in enumerate(rules) if any(r["v"])]
    if not indices:
        return None
    low = high = indices[0]
    for i in indices[1:]:
        v = rules[i]["v"]
        cross = det(rules[low]["v"], v)
        if cross < 0 or (cross == 0 and sum(v) < sum(rules[low]["v"])):
            low = i
        cross = det(rules[high]["v"], v)
        if cross > 0 or (cross == 0 and sum(v) < sum(rules[high]["v"])):
            high = i
    p, q = rules[low]["v"], rules[high]["v"]
    determinant = det(p, q)
    if determinant <= 0:
        return None
    orders = []
    for i, rule in enumerate(rules):
        if i in (low, high):
            continue
        alpha = Fraction(det(rule["v"], q), determinant)
        beta = Fraction(det(p, rule["v"]), determinant)
        if alpha < 0 or beta < 0:
            return None
        h = math.lcm(alpha.denominator, beta.denominator)
        orders.append({"rule": i, "h": h, "coeff": [int(alpha * h), int(beta * h)]})
    bases = []
    for digits in itertools.product(*(range(o["h"]) for o in orders)):
        value = [sum(r * rules[o["rule"]]["v"][j] for r, o in zip(digits, orders)) for j in range(2)]
        bases.append({"digits": list(digits), "value": value})
    return {"kind": "production2", "period_rules": [low, high], "orders": orders, "bases": bases}


def semigroup(yields):
    ds = sorted(set(yields))
    if any(type(d) is not int or d <= 0 for d in ds):
        raise ValueError("yields must be positive integers")
    if not ds:
        return {"empty": True}
    g = math.gcd(*ds)
    normalized = [d // g for d in ds]
    b = min(normalized)
    w, pred = [None] * b, [None] * b
    w[0] = 0
    queue = [(0, 0)]
    while queue:
        distance, r = heapq.heappop(queue)
        if w[r] != distance:
            continue
        for j, d in enumerate(normalized):
            s, candidate = (r + d) % b, distance + d
            if w[s] is None or candidate < w[s]:
                w[s] = candidate
                pred[s] = {"residue": r, "yield": j}
                heapq.heappush(queue, (candidate, s))
    if any(x is None for x in w):
        raise AssertionError("normalized gcd one must reach every residue")
    return {"empty": False, "g": g, "b": b, "w": w, "pred": pred}


def tree(root, vertices, adjacency):
    seen, queue, result = {root}, deque([root]), []
    while queue:
        parent = queue.popleft()
        for vertex, rid in adjacency[parent]:
            if vertex not in seen:
                seen.add(vertex)
                queue.append(vertex)
                result.append({"vertex": vertex, "parent": parent, "rule": rid})
    return result if seen == set(vertices) else None


def counter_chart(source, counter):
    n = len(source["species"])
    markers = [i for i in range(n) if i != counter]
    adjacency = {v: [] for v in markers}
    reverse = {v: [] for v in markers}
    undirected = {v: [] for v in markers}
    global_rules, dormant, positive_edges = [], [], []
    for i, rule in enumerate(source["rules"]):
        u, v = rule["u"], rule["v"]
        before = sum(u[j] for j in markers)
        after = sum(v[j] for j in markers)
        if before != after:
            return None
        if before >= 2:
            dormant.append(i)
            continue
        if u[counter] != 0:
            return None
        if before == 0:
            if v[counter] > 0:
                global_rules.append(i)
            continue
        s = next(j for j in markers if u[j])
        t = next(j for j in markers if v[j])
        if v[counter] == 0:
            adjacency[s].append((t, i))
            reverse[t].append((s, i))
            undirected[s].append(t)
            undirected[t].append(s)
        else:
            positive_edges.append((s, t, i))
    components, labels = [], {}
    for root in markers:
        if root in labels:
            continue
        vertices, queue = [], deque([root])
        labels[root] = len(components)
        while queue:
            v = queue.popleft()
            vertices.append(v)
            for t in undirected[v]:
                if t not in labels:
                    labels[t] = len(components)
                    queue.append(t)
        vertices.sort()
        out_tree = tree(root, vertices, adjacency)
        in_tree = tree(root, vertices, reverse)
        if out_tree is None or in_tree is None:
            return None
        components.append({"vertices": vertices, "root": root,
                           "out_tree": out_tree, "in_tree": in_tree, "yield_rules": []})
    for s, t, rid in positive_edges:
        if labels[s] != labels[t]:
            return None
        components[labels[s]]["yield_rules"].append(rid)
    globals_yields = [source["rules"][i]["v"][counter] for i in global_rules]
    for component in components:
        ds = globals_yields + [source["rules"][i]["v"][counter] for i in component["yield_rules"]]
        component["summary"] = semigroup(ds)
    return {"kind": "counter", "counter": counter, "components": components,
            "global_rules": global_rules, "zero_summary": semigroup(globals_yields),
            "dormant_rules": dormant}


def build(source):
    validate_source(source)
    charts = []
    planar = production_chart(source)
    if planar is not None:
        charts.append(planar)
    for counter in range(len(source["species"])):
        chart = counter_chart(source, counter)
        if chart is not None:
            charts.append(chart)
    return {"version": 1, "source": copy.deepcopy(source), "charts": charts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--svg", type=Path, help="draw the source-derived charts")
    args = parser.parse_args()
    paths = [p.resolve() for p in (args.source, args.output, args.svg) if p is not None]
    if len(set(paths)) != len(paths):
        parser.error("source and output files need distinct paths")
    try:
        source = json.loads(args.source.read_text(encoding="utf-8"))
        certificate = build(source)
        from checker import check_certificate
        check_certificate(certificate)
        if args.svg:
            from render import draw
            args.svg.write_text(draw(certificate), encoding="utf-8")
        args.output.write_text(json.dumps(certificate, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps({"charts": len(certificate["charts"]), "output": str(args.output)}))


if __name__ == "__main__":
    main()
