from itertools import product, combinations
import json
from pathlib import Path
import unittest

from organizer import compile_source
from workbench import figure, read_operations

EXAMPLES = Path(__file__).parent / "examples"


class NativeMarks(unittest.TestCase):
    def test_uniform_matroid_closure_changes_required_contact(self):
        for rank in (2, 3):
            source = json.loads((EXAMPLES / f"rank-{rank}.json").read_text())
            report = compile_source(source)
            read_operations(source, report)
            self.assertEqual(report["mandatory_predicate_count"], 4)
            self.assertEqual(report["arity_analysis"]["minimum_closure_arity"], rank)
            self.assertEqual(report["selected_encoding"], "base" if rank == 2 else "helpers")
            self.assertIn("= 15", figure(report))

    def test_all_binary_meet_channels(self):
        s = json.loads((EXAMPLES / "rank-2.json").read_text())
        n = len(s["labels"])
        feasible = [bits for bits in product((0,1), repeat=n) if len(set(bits)) == 2 and
                    all(bits[s["meet"][i][j]] == (bits[i] & bits[j])
                        for i in range(n) for j in range(n))]
        def separates(channels):
            return len(set(zip(*channels))) == n
        minimum = next(k for k in range(1, len(feasible)+1)
                       if any(separates(ch) for ch in combinations(feasible,k)))
        self.assertEqual(minimum, 4)
        self.assertEqual(minimum, compile_source(s)["mandatory_predicate_count"])

    def test_an_extra_threshold_is_never_a_free_resource(self):
        s = json.loads((EXAMPLES / "rank-3.json").read_text())
        blocked = compile_source(s, find_helpers=False)
        self.assertIsNone(blocked["available_encoding"])
        self.assertEqual(blocked["operation_traces"][0]["status"],
                         "blocked_by_declared_arity_without_additional_state")
