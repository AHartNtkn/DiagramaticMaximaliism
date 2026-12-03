import copy
from functools import reduce
from itertools import combinations
import json
from operator import xor
from pathlib import Path
import tempfile
import unittest

if __package__:
    from . import parity_check, parity_synth
else:
    import parity_check
    import parity_synth


EXAMPLE = Path(__file__).with_name("examples") / "parity.json"


class PrefixParityTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.source = Path(scratch.name) / "task.json"
        self.output = Path(scratch.name) / "result.json"
        self.spec = json.loads(EXAMPLE.read_text())

    def compile(self, first=False):
        self.source.write_text(json.dumps(self.spec))
        task = parity_synth.read_task(self.source)
        return parity_synth.synthesize(task, first)

    def check(self, result, direct=False):
        self.output.write_text(json.dumps(result))
        return parity_check.verify(self.source, self.output, direct)

    def test_independent_interval_graph_oracle(self):
        # Enumerate every *collection* of distinct intervals, including redundant graphs.
        # Obtain exact query costs by testing sufficient inspection subsets on all source words.
        n = 4
        edges = list(combinations(range(n + 1), 2))
        masks = [(1 << b) - (1 << a) for a, b in edges]
        # A candidate read set suffices iff no raw word agreeing with zero on
        # all inspected intervals changes the named prefix. Translation by XOR
        # gives the same sufficiency test for every possible starting word.
        words = range(1 << n)
        prefix_ones = [
            sum(1 << x for x in words if (x & ((1 << i) - 1)).bit_count() % 2) for i in range(1, n + 1)
        ]
        cell_zeros = [sum(1 << x for x in words if (x & m).bit_count() % 2 == 0) for m in masks]
        sufficient = {0: []}
        survivors = {0: (1 << len(words)) - 1}
        for subset in range(1, 1 << len(edges)):
            bit = subset & -subset
            survivors[subset] = survivors[subset ^ bit] & cell_zeros[bit.bit_length() - 1]
            sufficient[subset] = [i for i, ones in enumerate(prefix_ones) if not (survivors[subset] & ones)]
        possible = set()
        connected = 0
        for collection in range(1 << len(edges)):
            if len(sufficient[collection]) != n:
                continue
            connected += 1
            query_costs = [len(edges)] * n
            subset = collection
            while subset:
                for i in sufficient[subset]:
                    query_costs[i] = min(query_costs[i], subset.bit_count())
                subset = (subset - 1) & collection
            assigned = [m for j, m in enumerate(masks) if collection & (1 << j)]
            u = max(sum(bool(m & (1 << j)) for m in assigned) for j in range(n))
            possible.add((max(query_costs), u))
        self.assertEqual(connected, 728)
        frontier = sorted(
            [list(a) for a in possible if not any(b != a and b[0] <= a[0] and b[1] <= a[1] for b in possible)]
        )
        result = self.compile()
        self.assertEqual(frontier, result["query_edit_pareto_frontier"])
        self.assertEqual(frontier, [[1, 4], [2, 2], [4, 1]])
        self.assertEqual(result["tree_count"], 125)
        self.assertTrue(self.check(result, True)["verified"])

    def test_same_design_different_loading_and_source_maintenance(self):
        self.spec["presentation"] = "raw-bits"
        raw = self.compile()
        self.check(raw, True)
        self.spec["presentation"] = "cumulative-parities"
        cumulative = self.compile()
        self.check(cumulative, True)
        self.assertEqual(raw["witness"]["edges"], cumulative["witness"]["edges"])
        self.assertEqual(raw["witness"]["resources"], cumulative["witness"]["resources"])
        self.assertNotEqual(raw["witness"]["loading"], cumulative["witness"]["loading"])
        self.assertEqual(raw["witness"]["source_sustaining_bit_writes"], [1] * 4)
        self.assertEqual(cumulative["witness"]["source_sustaining_bit_writes"], [4, 3, 2, 1])

    def test_first_builds_a_large_hierarchy_without_an_optimum_claim(self):
        self.spec.update(
            n=64, budgets={"dynamic_bit_cells": 64, "query_bit_inspections": 7, "edit_bit_writes": 7}
        )
        result = self.compile(first=True)
        self.assertFalse(result["optimal"])
        self.assertEqual(self.check(result)["query_edit_static"][:2], [6, 7])
        cells = result["witness"]["row_masks"]
        for i, route in enumerate(result["witness"]["query_routes"], start=1):
            self.assertEqual(reduce(xor, (cells[e] for e in route)), (1 << i) - 1)

    def test_rejection_and_invalid_display_claims(self):
        good = self.compile()
        bad_route = copy.deepcopy(good)
        next(route for route in bad_route["witness"]["query_routes"] if len(route) > 1).reverse()
        bad_index = copy.deepcopy(good)
        next(route for route in bad_index["witness"]["edit_routes"] if 0 in route)[0] = False
        for claim in (bad_route, bad_index):
            with self.assertRaises(ValueError):
                self.check(claim)
        self.spec["budgets"]["query_bit_inspections"] = 1
        self.spec["budgets"]["edit_bit_writes"] = 1
        rejected = self.compile()
        self.assertEqual(self.check(rejected)["status"], "rejected")
        for claim in (
            {**rejected, "optimal": True},
            {**rejected, "tree_cost_records": rejected["tree_cost_records"][:-1]},
        ):
            with self.assertRaises(ValueError):
                self.check(claim)
        self.spec["budgets"]["dynamic_bit_cells"] = 3
        count = self.compile()
        self.assertEqual(self.check(count)["proof"], "information-counting")

    def test_task_agreement_is_on_values(self):
        result = self.compile()
        self.source.write_text(json.dumps(self.spec, sort_keys=True, indent=4))
        self.assertTrue(self.check(result)["verified"])
        self.spec["presentation"] = "cumulative-parities"
        self.source.write_text(json.dumps(self.spec))
        with self.assertRaisesRegex(ValueError, "different parity task"):
            self.check(result)

    def test_one_position_and_route_storage_budget(self):
        self.spec.update(
            n=1,
            budgets={
                "dynamic_bit_cells": 1,
                "edit_bit_writes": 1,
                "query_bit_inspections": 1,
                "static_route_entries": 2,
            },
        )
        result = self.compile()
        self.assertEqual(self.check(result, True)["query_edit_static"], [1, 1, 2])
        self.spec["budgets"]["static_route_entries"] = 1
        self.assertEqual(self.check(self.compile())["status"], "rejected")


if __name__ == "__main__":
    unittest.main()
