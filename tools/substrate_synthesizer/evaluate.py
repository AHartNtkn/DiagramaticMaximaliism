"""Geometry-backed task observations and exact, unweighted quality comparison.

The canonicalizer and expression semantics in core.py are copied byte-for-byte
from revision 1.  This module supplies the revision-2 scene reader.  Input tables
are read only in raw evaluation and the declared graph-distance scope check;
scene primitive answers use emitted geometry.  Public query identifiers are
given, so their equality costs zero even when a view omits that sort.  Such a
view still loses all display-encoded distinctions of that omitted sort.

Pre-indexing immutable geometry does not discount observations: every primitive
read pays its declared charge, including repeated reads and exhaustive branches.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from math import prod

from core import _RawReader, _Reader, _evaluate, _supported, _tasks
from geometry import _proper_cross, measure as measure_geometry


SEQUENTIAL_COST_AXES = ["collapsed_pairs", "omitted_entries", "unsupported_cases",
                        "total_probes", "worst_probes"]
JOINT_COST_AXES = SEQUENTIAL_COST_AXES + ["marks", "proper_crossings", "node_edge_hits",
                                        "coincidences", "forced_crossings"]
BENEFIT_AXES = ["enclosure_pairs", "reflection_matches", "translation_matches",
                "grid_alignment_pairs", "convex_regions", "compactness_sum",
                "crossing_free_reach_pairs"]

OBSERVATIONS = {
    "model": "finite-probes-v2",
    "arithmetic": "free",
    "cache": False,
    "short_circuit": False,
    "quantifiers": "all assignments, including after a decisive witness",
    "query_identifiers": "given; equality requires zero probes even for an omitted sort",
    "unit": "one cell, site, or edge-slot observation",
    "costs": {
        "table_cell": 1,
        "matrix_cell": 1,
        "distance_cell": 1,
        "translation_matching_operation": 2,
        "product_operation": "arity+3",
        "fibre_operation": "arity+3",
        "graph_adjacency": 1,
        "graph_distance": "n*(n-1)/2",
        "cut_adjacency_or_distance": "2*d",
        "order_hasse_incidence": "1+k+k*(k-1)/2",
        "order_regions_incidence": "1+k+2*k*site_count",
    },
    "unsupported": {
        "answers": None, "costs": None, "total": None, "worst": None,
        "comparison": "probe axes use zero lower bounds; unsupported_cases equals cases",
    },
    "forced_crossings": {
        "simple_graph": "exact minimum over all convex vertex orders",
        "order_hasse": "exact minimum over class permutations within each existing equal-height level's geometric slots",
        "other": "zero universal lower bound, not a template crossing minimum",
    },
    "sequential_cost_axes": SEQUENTIAL_COST_AXES,
    "joint_cost_axes": JOINT_COST_AXES,
    "joint_benefit_axes": BENEFIT_AXES,
    "comparison": "minimize each cost; maximize each benefit; no scalar weights",
}

OPERATION_KINDS = frozenset({"raw_table", "symmetric_table", "fiber_bundle",
                             "product_grid", "latin_table", "translation_matching"})
RELATION_KINDS = frozenset({"raw_matrix", "order_hasse", "order_regions",
                            "simple_graph", "cut_panel", "symmetric_distance"})


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _point_in_region(point, region):
    return any(x0 <= point["x"] <= x1 and y0 <= point["y"] <= y1
               for x0, y0, x1, y1 in region["tiles"])


class SceneReader(_Reader):
    """Read a checked scene without consulting carrier parameter values."""

    def __init__(self, structure, scene):
        super().__init__(structure)
        self.kind = scene["substrate"]
        _require(self.kind in OPERATION_KINDS | RELATION_KINDS | {"sign_rail"},
                 "unknown scene substrate")
        self.focus = scene["focus"]
        g = scene["geometry"]
        self.nodes = {tuple(node["key"]): node for node in g["nodes"]}
        self.cells = {tuple(cell["key"]): cell["value"] for cell in g["cells"]}
        self.regions = {tuple(region["key"]): region for region in g["regions"]}
        _require(len(self.nodes) == len(g["nodes"]), "duplicate scene node key")
        _require(len(self.cells) == len(g["cells"]), "duplicate scene cell key")
        _require(len(self.regions) == len(g["regions"]), "duplicate scene region key")
        self.edges = {(tuple(edge["a"]), tuple(edge["b"])) for edge in g["edges"]}
        self.outgoing = defaultdict(set)
        for edge in g["edges"]:
            a, b = tuple(edge["a"]), tuple(edge["b"])
            self.outgoing[a].add(b)
            if not edge["directed"]:
                self.outgoing[b].add(a)
        self.dimensions = sorted({key[2] for key in self.cells if len(key) == 3 and key[0] == "bit"})
        self.classes = sorted(key[1] for key in self.nodes if len(key) == 2 and key[0] == "class")
        if self.kind == "order_regions":
            self.classes = sorted(key[1] for key in self.regions if len(key) == 2 and key[0] == "downset")
        self.sites = sorted(key for key in self.nodes if len(key) == 2 and key[0] == "site")

    def has_operation(self, symbol):
        return self.kind in OPERATION_KINDS and symbol in self.focus["operations"]

    def has_relation(self, symbol):
        return self.kind in RELATION_KINDS and symbol in self.focus["relations"]

    def _cell(self, key):
        _require(key in self.cells, "missing scene cell: " + repr(key))
        return self.cells[key]

    def _adjacent(self, a, b):
        return (a, b) in self.edges or (b, a) in self.edges

    def _coordinates(self, sort, element):
        key = ("element", sort, element)
        _require(key in self.nodes, "missing displayed element")
        point = self.nodes[key]
        x, y = point["x"] - 100, point["y"] - 100
        _require(x % 60 == 0 and y % 60 == 0, "invalid product lattice coordinates")
        return x // 60, y // 60

    def _fibre_members(self, sort, class_index):
        region = self.regions[("fibre", class_index)]
        return sorted(key[2] for key, point in self.nodes.items()
                      if len(key) == 3 and key[:2] == ("element", sort)
                      and _point_in_region(point, region))

    def operation(self, symbol, arguments):
        if self.kind in {"raw_table", "symmetric_table", "latin_table"}:
            return self._cell(("op", symbol, *arguments)), 1
        if self.kind == "translation_matching":
            first, second = arguments
            source = ("L", first, 0, second)
            _require(source in self.nodes, "missing matching source site")
            targets = [key[3] for key in self.outgoing[source]
                       if len(key) == 4 and key[:3] == ("L", first, 1)]
            _require(len(targets) == 1, "matching source must have exactly one target")
            return targets[0], 2
        sort = self.structure["operations"][symbol]["output"]
        if self.kind == "product_grid":
            coordinates = [self._coordinates(sort, element) for element in arguments]
            result_coordinates = tuple(self._cell(("factor", dimension, symbol,
                                                   *(coordinate[dimension] for coordinate in coordinates)))
                                       for dimension in range(2))
            values = [key[2] for key in self.nodes if len(key) == 3 and key[:2] == ("element", sort)
                      and self._coordinates(sort, key[2]) == result_coordinates]
            _require(len(values) == 1, "product result must identify exactly one displayed element")
            return values[0], len(arguments) + 3
        if self.kind == "fiber_bundle":
            argument_classes = []
            for element in arguments:
                key = ("element", sort, element)
                _require(key in self.nodes, "missing fibre element site")
                classes = [region_key[1] for region_key, region in self.regions.items()
                           if len(region_key) == 2 and region_key[0] == "fibre"
                           and _point_in_region(self.nodes[key], region)]
                _require(len(classes) == 1, "element must lie in exactly one fibre region")
                argument_classes.append(classes[0])
            output_class = self._cell(("q", symbol, *argument_classes))
            output_index = self._cell(("res", symbol, *arguments))
            members = self._fibre_members(sort, output_class)
            _require(type(output_index) is int and 0 <= output_index < len(members),
                     "residual index lies outside its displayed output fibre")
            return members[output_index], len(arguments) + 3
        raise ValueError("scene has no operation reading")

    def _bits_distance(self, first, second):
        return sum(self._cell(("bit", first, dimension)) != self._cell(("bit", second, dimension))
                   for dimension in self.dimensions), 2 * len(self.dimensions)

    def _native_order(self, first, second):
        if self.kind == "order_hasse":
            reached, pending = {first}, [first]
            while pending:
                source = ("class", pending.pop())
                for target in self.outgoing[source]:
                    if len(target) == 2 and target[0] == "class" and target[1] not in reached:
                        reached.add(target[1])
                        pending.append(target[1])
            return second in reached
        left, right = self.regions[("downset", first)], self.regions[("downset", second)]
        return all(not _point_in_region(self.nodes[key], left) or _point_in_region(self.nodes[key], right)
                   for key in self.sites)

    def relation(self, symbol, arguments):
        _require(len(arguments) == 2, "scene relation readings require a binary symbol")
        first, second = arguments
        if self.kind == "raw_matrix":
            return self._cell(("relation", symbol, first, second)), 1
        if self.kind == "simple_graph":
            return self._adjacent(("vertex", first), ("vertex", second)), 1
        if self.kind == "symmetric_distance":
            return self._cell(("distance", first, second)) == 1, 1
        if self.kind == "cut_panel":
            distance, cost = self._bits_distance(first, second)
            return distance == 1, cost
        if self.kind in {"order_hasse", "order_regions"}:
            point_class = self._cell(("class_of", first))
            evaluations = [(self._cell(("generator", second, class_index)),
                            self._native_order(class_index, point_class))
                           for class_index in self.classes]
            k = len(self.classes)
            cost = 1 + k + (k * (k - 1) // 2 if self.kind == "order_hasse" else 2 * k * len(self.sites))
            return any(generator and related for generator, related in evaluations), cost
        raise ValueError("scene has no relation reading")

    def distance(self, symbol, first, second):
        if self.kind == "cut_panel":
            return self._bits_distance(first, second)
        if self.kind == "symmetric_distance":
            return self._cell(("distance", first, second)), 1
        return super().distance(symbol, first, second)


def evaluate_tasks(structure, tasks, scene=None):
    """Evaluate every assignment, with explicit total/worst observation costs."""
    tasks = _tasks(tasks, structure)
    reader = _RawReader(structure) if scene is None else SceneReader(structure, scene)
    result = []
    for task_index, task in enumerate(tasks):
        ranges = []
        for declaration in task["variables"]:
            if "sort" in declaration:
                ranges.append(range(structure["sizes"][declaration["sort"]]))
            else:
                n = structure["sizes"][declaration["subsets"]]
                ranges.append([[element for element in range(n) if mask & (1 << element)]
                               for mask in range(1 << n)])
        cases = prod(len(values) for values in ranges)
        if not _supported(task["expression"], reader):
            result.append({"task": task_index, "answers": None, "costs": None,
                           "cases": cases, "total": None, "worst": None, "unsupported": True})
            continue
        answers, costs = [], []
        for values in product(*ranges):
            environment = {declaration["id"]: value for declaration, value in zip(task["variables"], values)}
            answer, cost = _evaluate(task["expression"], environment, reader)
            answers.append(answer)
            costs.append(cost)
        result.append({"task": task_index, "answers": answers, "costs": costs,
                       "cases": cases, "total": sum(costs), "worst": max(costs, default=0),
                       "unsupported": False})
    return result


@lru_cache(maxsize=None)
def convex_layout(n, edges):
    """Minimum proper crossings and first witnessing convex cyclic order.

    Fixing vertex zero first removes cyclic rotations, which preserve whether
    endpoints alternate.  Every cyclic order still has a representative.
    This is a minimum only within the stated convex-placement family.
    """
    if n == 0:
        return 0, ()
    disjoint = [(a, b, c, d) for (a, b), (c, d) in combinations(edges, 2)
                if len({a, b, c, d}) == 4]
    best = None
    for rest in permutations(range(1, n)):
        order = (0, *rest)
        rank = {vertex: index for index, vertex in enumerate(order)}
        crossings = 0
        for a, b, c, d in disjoint:
            low, high = sorted((rank[a], rank[b]))
            crossings += (low < rank[c] < high) != (low < rank[d] < high)
        candidate = crossings, order
        if best is None or candidate < best:
            best = candidate
    return best


def fixed_level_minimum(g):
    """Minimum crossings after permuting node identities within each y-level.

    Existing coordinate slots and the multiset of nodes at every height are
    fixed.  The count uses strict interior intersections of nonincident edges;
    edge orientation has no effect on this geometric constraint.
    """
    levels = defaultdict(list)
    for node in g["nodes"]:
        levels[node["y"]].append((tuple(node["key"]), (node["x"], node["y"])))
    ordered_levels = [sorted(levels[y]) for y in sorted(levels)]
    level_keys = [[key for key, _ in level] for level in ordered_levels]
    ends = [(tuple(edge["a"]), tuple(edge["b"])) for edge in g["edges"]]
    disjoint = [(a, b, c, d) for (a, b), (c, d) in combinations(ends, 2)
                if len({a, b, c, d}) == 4]
    if not disjoint:
        return 0
    best = None
    for choices in product(*(permutations(point for _, point in level) for level in ordered_levels)):
        positions = {key: point for keys, points in zip(level_keys, choices) for key, point in zip(keys, points)}
        count = sum(_proper_cross(positions[a], positions[b], positions[c], positions[d])
                    for a, b, c, d in disjoint)
        best = count if best is None else min(best, count)
        if best == 0:
            return 0
    return best


def measure(structure, tasks, scenes):
    """Combine exact display loss, primitive observations and spatial metrics."""
    quality = []
    for scene in scenes:
        focus = scene["focus"]
        collapsed = sum(size * (size - 1) // 2 for sort, size in enumerate(structure["sizes"])
                        if sort not in focus["sorts"])
        omitted = sum(prod(structure["sizes"][sort] for sort in relation["sorts"])
                      for index, relation in enumerate(structure["relations"]) if index not in focus["relations"])
        omitted += sum(prod(structure["sizes"][sort] for sort in operation["inputs"])
                       for index, operation in enumerate(structure["operations"]) if index not in focus["operations"])
        g = scene["geometry"]
        forced = 0
        if scene["substrate"] == "simple_graph":
            node_keys = sorted(tuple(node["key"]) for node in g["nodes"])
            indices = {key: index for index, key in enumerate(node_keys)}
            edges = tuple(sorted(tuple(sorted((indices[tuple(edge["a"])], indices[tuple(edge["b"])])))
                                 for edge in g["edges"]))
            forced = convex_layout(len(node_keys), edges)[0]
        elif scene["substrate"] == "order_hasse":
            forced = fixed_level_minimum(g)
        quality.append({"scene": scene["id"], "qualifies": scene["ledger"]["qualifies"],
                        "loss": {"collapsed_pairs": collapsed, "omitted_entries": omitted},
                        **measure_geometry(g), "forced_crossings": forced,
                        "tasks": evaluate_tasks(structure, tasks, scene)})
    return quality


def _pareto(vectors, cost_axes, benefit_axes):
    def benefits(vector):
        return [Fraction(*value) if axis == "compactness_sum" else value
                for axis, value in zip(benefit_axes, vector["benefits"])]

    dominance, all_strict = [], []
    for left in vectors:
        for right in vectors:
            if left["scene"] == right["scene"]:
                continue
            costs = list(zip(left["costs"], right["costs"]))
            gains = list(zip(benefits(left), benefits(right)))
            no_worse = all(a <= b for a, b in costs) and all(a >= b for a, b in gains)
            any_strict = any(a < b for a, b in costs) or any(a > b for a, b in gains)
            if no_worse and any_strict:
                dominance.append([left["scene"], right["scene"]])
            if all(a < b for a, b in costs) and all(a > b for a, b in gains):
                all_strict.append([left["scene"], right["scene"]])
    dominated = {right for _, right in dominance}
    return {"cost_axes": list(cost_axes), "benefit_axes": list(benefit_axes),
            "frontier": [vector["scene"] for vector in vectors if vector["scene"] not in dominated],
            "dominance": dominance, "all_strict": all_strict, "vectors": vectors}


def compare(quality, task_count):
    """Return separate sequential and joint Pareto relations for every task."""
    comparisons = []
    for task_index in range(task_count):
        sequential, joint = [], []
        for item in quality:
            task = item["tasks"][task_index]
            costs = [item["loss"]["collapsed_pairs"], item["loss"]["omitted_entries"],
                     task["cases"] if task["unsupported"] else 0,
                     0 if task["unsupported"] else task["total"],
                     0 if task["unsupported"] else task["worst"]]
            sequential.append({"scene": item["scene"], "costs": costs, "benefits": []})
            joint.append({"scene": item["scene"],
                          "costs": costs + [item[axis] for axis in JOINT_COST_AXES[len(costs):]],
                          "benefits": [item[axis] for axis in BENEFIT_AXES]})
        feasible = {item["scene"] for item in quality if not item["tasks"][task_index]["unsupported"]}
        structural = {item["scene"] for item in quality if item["scene"] in feasible and item["qualifies"]}
        modes = {}
        for mode, vectors, costs, benefits in (("sequential", sequential, SEQUENTIAL_COST_AXES, []),
                                               ("joint", joint, JOINT_COST_AXES, BENEFIT_AXES)):
            result = _pareto(vectors, costs, benefits)
            result["feasible_frontier"] = _pareto([v for v in vectors if v["scene"] in feasible], costs, benefits)["frontier"]
            result["structural_frontier"] = _pareto([v for v in vectors if v["scene"] in structural], costs, benefits)["frontier"]
            modes[mode] = result
        comparisons.append({"task": task_index, **modes})
    return comparisons


compare_quality = compare
