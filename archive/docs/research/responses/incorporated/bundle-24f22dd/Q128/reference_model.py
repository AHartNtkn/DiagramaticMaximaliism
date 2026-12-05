#!/usr/bin/env python3
"""Independent finite semantics and exhaustive family search for Q128 round 03.

This module never imports family_synthesis.  It evaluates native constraints
directly, enumerates all set partitions, and exhaustively compares weighted
subsets of native-coordinate charts.  It is intentionally a separate checking
route, not an optimized copy of the producer.
"""
from __future__ import annotations

from collections import deque
from itertools import combinations, product
from math import prod


def require(value, message):
    if not value:
        raise ValueError(message)


def exact(record, fields, message):
    require(type(record) is dict and set(record) == set(fields), message)


def native_model(source):
    exact(source, ("name", "variables", "constraints", "focus", "variation", "device"), "Wrong native source fields")
    require(type(source["name"]) is str, "Native name must be a string")
    require(type(source["variables"]) is list, "Variables must be a list")
    names, domains = [], []
    for variable in source["variables"]:
        exact(variable, ("name", "values"), "Wrong variable fields")
        name, values = variable["name"], variable["values"]
        require(type(name) is str and name not in names, "Bad variable name")
        require(type(values) is list and bool(values) and all(type(v) is str for v in values)
                and len(set(values)) == len(values), "Bad native finite domain")
        names.append(name)
        domains.append(tuple(values))
    indices = {name: i for i, name in enumerate(names)}

    def assignment(record):
        exact(record, names, "A native assignment must name every field exactly once")
        row = tuple(record[name] for name in names)
        require(all(type(value) is str and value in domains[i] for i, value in enumerate(row)), "Assignment outside native domains")
        return row

    require(type(source["constraints"]) is list, "Constraints must be a list")
    constraints = []
    for constraint in source["constraints"]:
        exact(constraint, ("name", "scope", "allowed"), "Wrong constraint fields")
        cname, scope, allowed = constraint["name"], constraint["scope"], constraint["allowed"]
        require(type(cname) is str, "Bad constraint name")
        require(type(scope) is list and all(type(x) is str and x in indices for x in scope)
                and len(set(scope)) == len(scope), "Bad constraint scope")
        positions = tuple(indices[x] for x in scope)
        require(type(allowed) is list, "Allowed tuples must be a list")
        rows = set()
        for row in allowed:
            require(type(row) is list and len(row) == len(positions)
                    and all(type(v) is str and v in domains[positions[i]] for i, v in enumerate(row)), "Bad allowed native tuple")
            rows.add(tuple(row))
        constraints.append((positions, rows))
    universe = tuple(product(*domains))
    legal = frozenset(row for row in universe if all(tuple(row[i] for i in scope) in allowed for scope, allowed in constraints))
    focus = assignment(source["focus"])
    require(focus in legal, "Focus violates a native constraint")
    variation = source["variation"]
    require(type(variation) is dict and variation.get("kind") in ("valid_replacement", "native_steps"), "Unknown native variation semantics")
    expected = ("kind", "editable") if variation["kind"] == "valid_replacement" else ("kind", "editable", "steps")
    exact(variation, expected, "Wrong variation fields")
    editable = variation["editable"]
    require(type(editable) is list and all(type(x) is str and x in indices for x in editable)
            and len(set(editable)) == len(editable), "Bad editable coordinates")
    editable = frozenset(indices[x] for x in editable)
    locked = set(range(len(names))) - editable
    fixed = lambda row: all(row[i] == focus[i] for i in locked)
    edges = []
    if variation["kind"] == "valid_replacement":
        alternatives = frozenset(row for row in legal if fixed(row))
    else:
        require(type(variation["steps"]) is list, "Native steps must be a list")
        for edge in variation["steps"]:
            exact(edge, ("from", "to"), "Wrong native step fields")
            a, b = assignment(edge["from"]), assignment(edge["to"])
            require(a in legal and b in legal and all(a[i] == b[i] for i in locked), "Unlicensed native step")
            edges.append((a, b))
        reached, pending = {focus}, deque([focus])
        while pending:
            a = pending.popleft()
            for left, b in edges:
                if left == a and b not in reached:
                    reached.add(b)
                    pending.append(b)
        alternatives = frozenset(reached)
    exact(source["device"], ("max_scope", "allow_witness_ids"), "Wrong device fields")
    require(type(source["device"]["max_scope"]) is int and source["device"]["max_scope"] > 0, "Bad native chart width")
    require(type(source["device"]["allow_witness_ids"]) is bool, "Witness-ID resource must be Boolean")
    return {"names": names, "domains": domains, "constraints": constraints, "universe": universe,
            "legal": legal, "focus": focus, "alternatives": alternatives, "edges": tuple(edges),
            "editable": editable, "max_scope": source["device"]["max_scope"],
            "allow_witness_ids": source["device"]["allow_witness_ids"]}


def project(rows, scope):
    return frozenset(tuple(row[i] for i in scope) for row in rows)


def partitions(n):
    """Each set partition once, by restricted-growth block insertion."""
    if n == 0:
        yield ()
        return

    def add(i, blocks):
        if i == n:
            yield tuple(tuple(block) for block in blocks)
            return
        for at in range(len(blocks)):
            updated = [list(block) for block in blocks]
            updated[at].append(i)
            yield from add(i + 1, updated)
        yield from add(i + 1, [*blocks, [i]])

    yield from add(1, [[0]])


def independent_partitions(rows, n):
    good = []
    for partition in partitions(n):
        projections = [project(rows, block) for block in partition]
        # Projection into the product is injective because blocks partition all
        # coordinates.  Equality of finite cardinalities proves surjectivity.
        if prod(map(len, projections)) == len(rows):
            good.append(partition)
    finest_size = max(map(len, good))
    finest = [p for p in good if len(p) == finest_size]
    require(len(finest) == 1, "Independent factoring failed uniqueness")
    return finest[0], tuple(good)


def chart_reference(model):
    n = len(model["names"])
    alternatives = model["alternatives"]
    ghosts = tuple(row for row in model["universe"] if row not in alternatives)
    # A coordinate that varies on S must be observable to recover a selected
    # native assignment, even if no membership ghost requires observing it.
    visible = tuple(i for i in range(n) if len({row[i] for row in alternatives}) > 1)
    charts = []
    for size in range(1, min(n, model["max_scope"]) + 1):
        for scope in combinations(range(n), size):
            projection = project(alternatives, scope)
            excluded = tuple(i for i, row in enumerate(ghosts) if tuple(row[j] for j in scope) not in projection)
            covers = sum(1 << i for i in excluded)
            covers |= sum(1 << (len(ghosts) + j) for j, coordinate in enumerate(visible) if coordinate in scope)
            sites = prod(len(model["domains"][i]) for i in scope)
            charts.append({"scope": scope, "rows": projection, "sites": sites, "headers": size,
                           "price": sites + size, "cover": covers})
    full = (1 << (len(ghosts) + len(visible))) - 1
    union = 0
    for chart in charts:
        union |= chart["cover"]
    if union != full:
        survivors = tuple(row for i, row in enumerate(ghosts) if not (union >> i & 1))
        require(bool(survivors), "A native coordinate cannot be exposed by any allowed chart")
        return {"charts": charts, "ghosts": ghosts, "visible": visible, "minimum_price": None,
                "minimum_families": (), "surviving_ghosts": survivors, "subsets_considered": 0}
    best, winners, visited = None, [], 0

    def examine(at, covered, price, chosen):
        nonlocal best, winners, visited
        visited += 1
        if covered == full:
            if best is None or price < best:
                best, winners = price, [chosen]
            elif price == best:
                winners.append(chosen)
            return
        if at == len(charts) or (best is not None and price >= best):
            return
        examine(at + 1, covered, price, chosen)
        chart = charts[at]
        if covered | chart["cover"] != covered:
            examine(at + 1, covered | chart["cover"], price + chart["price"], chosen + (at,))

    examine(0, 0, 0, ())
    families = tuple(sorted(tuple(charts[i]["scope"] for i in indices) for indices in winners))
    return {"charts": charts, "ghosts": ghosts, "visible": visible, "minimum_price": best,
            "minimum_families": families, "surviving_ghosts": (), "subsets_considered": visited}


def reconstruct(model, scopes):
    projections = [project(model["alternatives"], scope) for scope in scopes]
    return frozenset(row for row in model["universe"]
                     if all(tuple(row[i] for i in scope) in allowed for scope, allowed in zip(scopes, projections)))


def pin_contexts(model):
    for choices in product(*[(None, *values) for values in model["domains"]]):
        yield {model["names"][i]: value for i, value in enumerate(choices) if value is not None}


def filter_rows(model, rows, pins):
    require(type(pins) is dict and all(name in model["names"] for name in pins), "Unknown pinned field")
    checks = []
    for name, value in pins.items():
        i = model["names"].index(name)
        require(value in model["domains"][i], "Pin outside native domain")
        checks.append((i, value))
    return frozenset(row for row in rows if all(row[i] == value for i, value in checks))


def atomic_relation(rows):
    return frozenset((a, b) for a in rows for b in rows if a != b
                     and not any(c != a and c != b and all(c[i] in (a[i], b[i]) for i in range(len(a))) for c in rows))


def atomic_path(rows, a, b):
    require(a in rows and b in rows, "Atomic argument needs two alternatives")
    if a == b:
        return (a,)
    middle = next((c for c in sorted(rows) if c != a and c != b and all(c[i] in (a[i], b[i]) for i in range(len(a)))), None)
    if middle is None:
        return (a, b)
    return atomic_path(rows, a, middle)[:-1] + atomic_path(rows, middle, b)


def reference(source):
    model = native_model(source)
    finest, all_partitions = independent_partitions(model["alternatives"], len(model["names"]))
    charts = chart_reference(model)
    return {"model": model, "finest_partition": finest, "independent_partitions": all_partitions,
            "chart_search": charts}
