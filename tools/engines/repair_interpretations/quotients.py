"""Derive the quotient meanings of a retained selection from its native uses."""

from collections import deque
from copy import deepcopy
from itertools import combinations
import json
from typing import Any

Permutation = tuple[int, ...]
Subgroup = frozenset[Permutation]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def exact_json(value: Any) -> str:
    """Typed JSON equality: in particular, Boolean true is not integer 1."""
    def check(x: Any) -> None:
        if x is None or type(x) in (bool, int, str):
            return
        if type(x) is list:
            for y in x:
                check(y)
            return
        if type(x) is dict and all(type(k) is str for k in x):
            for y in x.values():
                check(y)
            return
        raise ValueError("Native readbacks must be exact JSON; floats are excluded")
    check(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def permutation(raw: Any, degree: int) -> Permutation:
    require(type(raw) in (list, tuple), "A permutation must be an array")
    require(len(raw) == degree and all(type(x) is int for x in raw)
            and set(raw) == set(range(degree)), "Invalid permutation")
    return tuple(raw)


def compose(a: Permutation, b: Permutation) -> Permutation:
    """a*b means a after b: (a*b)[i] = a[b[i]]."""
    return tuple(a[b[i]] for i in range(len(a)))


def inverse(a: Permutation) -> Permutation:
    result = [0] * len(a)
    for i, j in enumerate(a):
        result[j] = i
    return tuple(result)


def closure(degree: int, seeds: Any) -> Subgroup:
    identity = tuple(range(degree))
    generators = tuple(sorted(set(seeds)))
    moves = tuple(sorted(set(generators) | {inverse(a) for a in generators}))
    seen = {identity}
    queue = deque([identity])
    while queue:
        a = queue.popleft()
        for b in moves:
            c = compose(b, a)
            if c not in seen:
                seen.add(c)
                queue.append(c)
    return frozenset(seen)


def left_cosets(group: Subgroup, h: Subgroup) -> list[Subgroup]:
    unseen = set(group)
    result = []
    while unseen:
        a = min(unseen)
        coset = frozenset(compose(a, b) for b in h)
        result.append(coset)
        unseen.difference_update(coset)
    return result


def powerset(items: Any) -> list[tuple[Any, ...]]:
    items = tuple(items)
    return [s for n in range(len(items) + 1) for s in combinations(items, n)]


def cycle_normal_form(values: tuple[int, ...]) -> tuple[int, ...]:
    return min(values[i:] + values[:i] for i in range(len(values)))


def evaluate_query(query: dict[str, Any], order: Permutation) -> Any:
    kind = query["kind"]
    if kind == "point_at":
        return {"point": order[query["position"]]}
    if kind == "directed_cycle":
        values = tuple(order[i] for i in query["positions"])
        return {"directed_cycle": list(cycle_normal_form(values))}
    if kind == "matching":
        pairs = [sorted([order[i], order[j]]) for i, j in query["position_pairs"]]
        return {"matching": sorted(pairs)}
    if kind == "table":
        for entry in query["entries"]:
            if tuple(entry["order"]) == order:
                return deepcopy(entry["value"])
        raise ValueError("Incomplete native readback table")
    raise ValueError("Unknown native query kind: " + str(kind))


def normalize_spec(raw: dict[str, Any]) -> tuple[dict[str, Any], Subgroup]:
    spec = deepcopy(raw)
    require(type(spec) is dict, "Input must be a JSON record")
    degree = spec.get("degree")
    require(type(degree) is int and degree >= 1, "degree must be positive")
    require(type(spec.get("generators")) is list, "generators must be an array")
    generators = [permutation(a, degree) for a in spec["generators"]]
    spec["generators"] = [list(a) for a in generators]
    names = spec.get("generator_names", ["motion_" + str(i) for i in range(len(generators))])
    require(type(names) is list and len(names) == len(generators)
            and all(type(x) is str and x for x in names) and len(set(names)) == len(names),
            "generator_names must be distinct nonempty strings")
    spec["generator_names"] = names
    group = closure(degree, generators)
    queries = spec.get("queries", [])
    require(type(queries) is list, "queries must be an array")
    query_names = [q.get("name") for q in queries]
    require(all(type(q) is str and q for q in query_names)
            and len(query_names) == len(set(query_names)), "Query names must be distinct")
    for q in queries:
        kind = q.get("kind")
        if kind == "point_at":
            require(type(q.get("position")) is int and 0 <= q["position"] < degree,
                    "Invalid point position")
        elif kind == "directed_cycle":
            positions = q.get("positions", list(range(degree)))
            require(type(positions) is list and bool(positions)
                    and all(type(i) is int and 0 <= i < degree for i in positions)
                    and len(set(positions)) == len(positions), "Invalid directed-cycle positions")
            q["positions"] = positions
        elif kind == "matching":
            pairs = q.get("position_pairs")
            require(type(pairs) is list and bool(pairs)
                    and all(type(p) is list and len(p) == 2 for p in pairs),
                    "Matching requires pairs of positions")
            positions = [i for p in pairs for i in p]
            require(all(type(i) is int and 0 <= i < degree for i in positions)
                    and len(set(positions)) == len(positions), "Matching positions must be disjoint")
        elif kind == "table":
            entries = q.get("entries")
            require(type(entries) is list, "A native table needs entries")
            orders = [permutation(e["order"], degree) for e in entries]
            require(len(orders) == len(group) and set(orders) == set(group),
                    "A native table must list each group order once")
            for e in entries:
                exact_json(e["value"])
        else:
            raise ValueError("Unsupported native query kind: " + str(kind))
    spec["queries"] = queries
    allowed = spec.get("authorized_generator_subsets", [list(range(len(generators)))])
    if allowed == "all":
        allowed = [list(s) for s in powerset(range(len(generators)))]
    require(type(allowed) is list and bool(allowed), "Authorize at least one loop alphabet")
    normalized = []
    for subset in allowed:
        require(type(subset) is list and all(type(i) is int and 0 <= i < len(generators)
                                          for i in subset)
                and len(subset) == len(set(subset)), "Invalid authorized generator subset")
        normalized.append(tuple(sorted(subset)))
    spec["authorized_generator_subsets"] = [list(x) for x in sorted(set(normalized))]
    budgets = spec.get("state_budgets", sorted(set([1, len(group)])))
    require(type(budgets) is list and all(type(b) is int and b >= 1 for b in budgets),
            "State budgets must be positive integers")
    spec["state_budgets"] = sorted(set(budgets))
    spec["seed_contract"] = "A reader supplies a complete native order once; subsequent retained state is charged."
    return spec, group


def query_witness(cosets: list[Subgroup], table: dict[Permutation, Any]) -> dict[str, Any] | None:
    for i, coset in enumerate(cosets):
        a = min(coset)
        for b in sorted(coset):
            if exact_json(table[a]) != exact_json(table[b]):
                return {"state": i, "left_order": list(a), "right_order": list(b),
                        "left_readback": table[a], "right_readback": table[b]}
    return None


def task_frontier(raw: dict[str, Any]) -> dict[str, Any]:
    """Derive the task frontier without enumerating the subgroup lattice.

    For a query f, K_f = {h: f(g*h)=f(g) for every g} is its right-period
    subgroup.  For an equivariant native query it is just f^-1(f(e)).
    The only possible nondominated subgroups are intersections of the K_f.
    This procedure uses at most 2^m intersections for m query guarantees.
    """
    spec, group = normalize_spec(raw)
    n, identity = spec["degree"], tuple(range(spec["degree"]))
    generators = [tuple(g) for g in spec["generators"]]
    tables = {q["name"]: {g: evaluate_query(q, g) for g in group} for q in spec["queries"]}
    periods = {name: frozenset(h for h in group if all(
        exact_json(table[compose(g, h)]) == exact_json(table[g]) for g in group))
        for name, table in tables.items()}
    requirements: dict[Subgroup, list[list[str]]] = {}
    for required in powerset(sorted(tables)):
        h = group
        for name in required:
            h = h & periods[name]
        requirements.setdefault(h, []).append(list(required))
    candidates = []
    for h in sorted(requirements, key=lambda x: (len(x), tuple(sorted(x)))):
        cs = left_cosets(group, h)
        index = {g: i for i, s in enumerate(cs) for g in s}
        support = sorted(name for name in tables if h <= periods[name])
        candidates.append({
            "subgroup": [list(g) for g in sorted(h)],
            "derived_from_query_sets": requirements[h],
            "state_count": len(cs), "minimum_fixed_bits": (len(cs) - 1).bit_length(),
            "supported_queries": support,
            "states": [[list(g) for g in sorted(s)] for s in cs],
            "primitive_actions": [[index[compose(a, min(s))] for s in cs] for a in generators],
            "native_readbacks": {name: [tables[name][min(s)] for s in cs] for name in support},
            "unsupported_query_witnesses": {name: query_witness(cs, table)
                                            for name, table in tables.items() if name not in support},
        })
    return {"schema": "repair-interpretations.quotients.v1", "source": spec,
            "group": [list(g) for g in sorted(group)],
            "query_stabilizers": [{
                "query": name, "subgroup": [list(h) for h in sorted(k)],
                "identity_readback": tables[name][identity],
                "identity_readback_fibre": [list(g) for g in sorted(group)
                                           if exact_json(tables[name][g]) == exact_json(tables[name][identity])],
                "equivariant_native_readback": len({exact_json(v) for v in tables[name].values()}) == len(group) // len(k),
            } for name, k in sorted(periods.items())],
            "query_set_count": 2 ** len(tables), "intersection_count": len(candidates),
            "frontier": candidates,
            "normalization_theorem": "For any subgroup H, let J be the queries it preserves. H is a subgroup of the intersection of K_q for q in J. That intersection preserves exactly J, requires no stronger marked seed, and has no more states. Every strict containment strictly reduces the state count.",
            "scope": "Same finite regular action and full-query guarantees as the catalogue; no subgroup-lattice enumeration is used."}


def verify_task_frontier(result: dict[str, Any]) -> dict[str, Any]:
    """Verify native periods and all task intersections, without a subgroup search."""
    require(result.get("schema") == "repair-interpretations.quotients.v1", "Wrong task-frontier schema")
    spec, group = normalize_spec(result["source"])
    n, identity = spec["degree"], tuple(range(spec["degree"]))
    require([list(g) for g in sorted(group)] == result["group"], "Wrong task-frontier group")
    tables = {q["name"]: {g: evaluate_query(q, g) for g in group} for q in spec["queries"]}
    periods = {}
    require(len(result["query_stabilizers"]) == len(tables), "Wrong number of query stabilizers")
    for row in result["query_stabilizers"]:
        name = row["query"]
        require(name in tables and name not in periods, "Wrong query stabilizer name")
        table = tables[name]
        h = frozenset(permutation(a, n) for a in row["subgroup"])
        expected = frozenset(a for a in group if all(
            exact_json(table[tuple(g[a[i]] for i in range(n))]) == exact_json(table[g]) for g in group))
        require(h == expected and identity in h and all(compose(a, b) in h for a in h for b in h),
                "Wrong native-query period subgroup")
        require(exact_json(row["identity_readback"]) == exact_json(table[identity]), "Wrong identity readback")
        fibre = frozenset(g for g in group if exact_json(table[g]) == exact_json(table[identity]))
        require(frozenset(permutation(g, n) for g in row["identity_readback_fibre"]) == fibre,
                "Wrong identity readback fibre")
        # Directly check that left translations respect equality of query values.
        equivariant = all(exact_json(table[compose(a, g)]) == exact_json(table[compose(a, k)])
                          for a in group for g in group for k in group
                          if exact_json(table[g]) == exact_json(table[k]))
        require(row["equivariant_native_readback"] == equivariant, "Wrong native equivariance flag")
        if equivariant:
            require(h == fibre, "Equivariant query does not have its claimed stabilizer fibre")
        periods[name] = h
    expected_intersections: dict[Subgroup, set[tuple[str, ...]]] = {}
    for names in powerset(sorted(tables)):
        h = frozenset(g for g in group if all(g in periods[name] for name in names))
        expected_intersections.setdefault(h, set()).add(names)
    require(result["query_set_count"] == 2 ** len(tables)
            and result["intersection_count"] == len(expected_intersections), "Wrong intersection counts")
    found = set()
    generators = [tuple(g) for g in spec["generators"]]
    for row in result["frontier"]:
        h = frozenset(permutation(g, n) for g in row["subgroup"])
        require(h in expected_intersections and h not in found, "Invalid or duplicate task intersection")
        found.add(h)
        require({tuple(x) for x in row["derived_from_query_sets"]} == expected_intersections[h],
                "Wrong intersection derivation")
        cs = [frozenset(permutation(g, n) for g in s) for s in row["states"]]
        expected_cosets = {frozenset(compose(g, k) for k in h) for g in group}
        require(len(cs) == len(set(cs)) and set(cs) == expected_cosets, "Wrong task-channel cosets")
        require(row["state_count"] == len(cs) and row["minimum_fixed_bits"] == (len(cs) - 1).bit_length(),
                "Wrong task-channel memory")
        support = {name for name, table in tables.items()
                   if all(len({exact_json(table[g]) for g in s}) == 1 for s in cs)}
        require(set(row["supported_queries"]) == support, "Wrong task-channel support")
        require(support == {name for name in periods if h <= periods[name]}, "Support/stabilizer disagreement")
        index = {g: i for i, s in enumerate(cs) for g in s}
        require(len(row["primitive_actions"]) == len(generators), "Wrong task action count")
        for a, action in zip(generators, row["primitive_actions"]):
            require(len(action) == len(cs) and all(action[i] == index[compose(a, g)]
                                                 for i, s in enumerate(cs) for g in s),
                    "Wrong task-channel action")
        require(set(row["native_readbacks"]) == support, "Wrong task native readback names")
        for name in support:
            values = row["native_readbacks"][name]
            require(len(values) == len(cs) and all(exact_json(values[i]) == exact_json(tables[name][g])
                                                  for i, s in enumerate(cs) for g in s),
                    "Wrong task native readback")
        require(set(row["unsupported_query_witnesses"]) == set(tables) - support, "Wrong task lost-use names")
        for name, witness in row["unsupported_query_witnesses"].items():
            require(type(witness) is dict, "Missing task lost-use witness")
            i = witness["state"]
            a, b = tuple(witness["left_order"]), tuple(witness["right_order"])
            require(type(i) is int and 0 <= i < len(cs) and a in cs[i] and b in cs[i],
                    "Invalid task lost-use start")
            require(exact_json(witness["left_readback"]) == exact_json(tables[name][a])
                    and exact_json(witness["right_readback"]) == exact_json(tables[name][b])
                    and exact_json(tables[name][a]) != exact_json(tables[name][b]), "Invalid task lost-use readback")
    require(found == set(expected_intersections), "Missing task intersection")
    return {"verified": True, "group_order": len(group), "query_set_count": 2 ** len(tables),
            "intersection_count": len(found), "subgroup_lattice_enumerated": False}
