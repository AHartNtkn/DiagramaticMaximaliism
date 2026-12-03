"""Controls for derived one-round graph closure, quotient transport and symmetry."""

import json
import unittest
from collections import Counter
from copy import deepcopy
from itertools import combinations, permutations
from pathlib import Path

from check import check
from compile import build
from lattice import close, compile_lattice, compile_map, transport


def connectivity(vertices, edges):
    """Pairs related by any path in an undirected graph."""
    component = list(range(vertices))
    for x, y in edges:
        old = component[y]
        new = component[x]
        component = [new if v == old else v for v in component]
    return frozenset((x, y) for x, y in combinations(range(vertices), 2)
                     if component[x] == component[y])


def diamond(atoms):
    top = atoms + 1
    return {"leq": [[x == 0 or y == top or x == y for y in range(top + 1)]
                    for x in range(top + 1)]}


class Languages(unittest.TestCase):
    def test_direct_rules_generate_pair_connectivity(self):
        # Build the partition lattice of five terminals from connectivity alone.
        edges = list(combinations(range(5), 2))
        partitions = {connectivity(5, (e for i, e in enumerate(edges) if mask >> i & 1))
                      for mask in range(1 << len(edges))}
        parts = sorted(partitions, key=lambda p: (len(p), sorted(p)))
        source = {"leq": [[s <= t for t in parts] for s in parts]}
        self.assertEqual(len(parts), 52)
        result = build(source)
        model = result["domain"]
        self.assertEqual(check(source, result)["domain"]["subsets"], 1024)
        pairs = [next(iter(parts[j])) for j in model["basis"]]
        self.assertEqual(set(pairs), set(edges))
        # Enumerate simple connecting paths independently of the lattice compiler.
        edge_bit = {pair: 1 << i for i, pair in enumerate(pairs)}
        paths = set()
        for head, (u, v) in enumerate(pairs):
            interior = sorted(set(range(5)) - {u, v})
            for length in range(1, len(interior) + 1):
                for order in permutations(interior, length):
                    path = (u, *order, v)
                    mask = sum(edge_bit[tuple(sorted(edge))] for edge in zip(path, path[1:]))
                    paths.add((mask, head))
        self.assertEqual({(r["premise"], r["conclusion"]) for r in model["rules"]}, paths)
        by_size = Counter(rule["premise"].bit_count() for rule in model["rules"])
        self.assertEqual(by_size, {2: 30, 3: 60, 4: 60})
        for mask in range(1 << len(edges)):
            pairs_in = [e for i, e in enumerate(pairs) if mask >> i & 1]
            expected = connectivity(5, pairs_in)
            actual = {pair for i, pair in enumerate(pairs) if close(model, mask) >> i & 1}
            self.assertEqual(actual, expected)

    def test_quotient_hides_failure_of_distributivity(self):
        source = json.loads(Path(__file__).with_name("examples").joinpath("quotient.json").read_text())
        report = build(source)
        check(source, report)
        self.assertEqual(report["reading"], {"domain": {"element": 2, "mask": 3},
                                             "codomain": {"element": 1, "mask": 1}})
        self.assertEqual(len(report["domain"]["rules"]), 2)
        self.assertEqual(report["arrow"]["function"][1], report["arrow"]["function"][2])
        # Same source valuation for b meet (a join c) and (b meet a) join (b meet c).
        other = deepcopy(source)
        other["read"]["term"] = ["join", ["meet", ["var", "upper"], ["var", "lower"]],
                                         ["meet", ["var", "upper"], ["var", "side"]]]
        rr = build(other)
        self.assertEqual(rr["reading"]["domain"]["element"], 1)
        self.assertEqual(rr["reading"]["codomain"], report["reading"]["codomain"])
        with self.assertRaises(ValueError):
            check(other, report)
        source["function"][2] = 2
        with self.assertRaises(ValueError):
            build(source)

    def test_three_shortest_readings_and_context_composition(self):
        a, b, c = map(compile_lattice, (diamond(2), diamond(3), diamond(4)))
        ab = compile_map(a, b, [0, 1, 2, 4])
        bc = compile_map(b, c, [0, 1, 2, 3, 5])
        ac = compile_map(a, c, [0, 1, 2, 5])
        self.assertEqual(bc["tests"][-1]["minimum"], [3, 5, 6])
        for code in a["codes"]:
            left = transport(a, c, ac, code)
            self.assertEqual(left, transport(b, c, bc, transport(a, b, ab, code)))
        self.assertEqual(transport(a, c, ac, 3), 15)

    def test_wide_distributive_source(self):
        chain = {"leq": [[x <= y for y in range(40)] for x in range(40)]}
        # Collapse the lower half and upper half to the two endpoint values.
        spec = {"domain": chain, "codomain": {"leq": [[True, True], [False, True]]},
                "function": [int(x >= 20) for x in range(40)]}
        result = build(spec)
        summary = check(spec, result)
        self.assertEqual(summary["arrow"]["test_masks_examined"], 0)
        self.assertEqual(result["arrow"]["tests"][0]["minimum"], [1 << 19])
        self.assertEqual(summary["domain"]["rules"], 39 * 38 // 2)

    def test_singleton_and_non_lattice(self):
        data = {"leq": [[True]]}
        spec = {"domain": data, "codomain": data, "function": [0],
                "read": {"term": ["one"], "valuation": {}}}
        result = build(spec)
        self.assertEqual(result["reading"]["codomain"], {"element": 0, "mask": 0})
        check(spec, result)
        with self.assertRaises(ValueError):
            build({"leq": [[True, False], [False, True]]})
