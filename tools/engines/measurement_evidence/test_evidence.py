"""Independent small controls for rank meanings, reliability, and scope of feasibility."""
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import unittest

from build import build
from check import check
from fields import acquire, raw_sites, read_query, render, synthesize

HERE = Path(__file__).resolve().parent


def example():
    return json.loads((HERE / "examples/calibration.json").read_text())


class MeasurementEvidence(unittest.TestCase):
    def test_shifted_strict_boundary_and_reuse(self):
        spec = example()
        for final, above, minimal in [("24/32", False, False), ("25/32", True, False), ("8/32", False, True)]:
            spec["source"][-1] = final
            report = build(spec)
            stats = check(spec, report)
            self.assertTrue(stats["verified"])
            full, partial = report["runs"]
            self.assertIs(full["result"]["answer"], above)
            self.assertIs(report["reuses"][0]["result"]["answer"], minimal)
            self.assertEqual(report["reuses"][0]["new_inspections"], 0)
            self.assertEqual(full["costs"]["inspections"], 4)
            self.assertEqual(full["costs"]["view_acquisitions"], 2)
            self.assertEqual(partial["result"]["status"], "unknown")
            self.assertEqual(partial["stop_reason"], "inspection_budget")

    def test_shifted_comparison_truth_on_three_point_grid(self):
        # Negative and positive thresholds include duplicated shifted values.
        values = (0, "1/2", 1)
        shifts = ("-1/2", "0", "1/2")
        public = synthesize(3, shifts, {"width": 5, "error": 1, "pages": 9, "lanes": 4})
        self.assertEqual(public["digits"], 4)
        for xs in product(values, repeat=3):
            scene = render(public, xs)
            for i, j, t in product(range(3), range(3), shifts):
                query = {"kind": "gap_gt", "i": i, "j": j, "t": t}
                run = acquire(public, scene, query, noise=[1, -1, 0])
                self.assertEqual(run["result"]["status"], "definite")
                self.assertIs(run["result"]["answer"], Fraction(xs[j]) - Fraction(xs[i]) > Fraction(t))

    def test_smaller_code_preserves_all_weak_orders(self):
        spec = {"source": [0, "1/2", 1], "device": {"width": 9, "error": 1, "lanes": 2, "pages": 1}}
        report = build(spec)
        self.assertEqual(report["public"]["status"], "budget_exceeded")
        self.assertEqual(check(spec, report)["status"], "budget_exceeded")
        weak_orders = sorted({tuple(sum(b < a for b in set(xs)) for a in xs)
                              for xs in product(range(3), repeat=3)})
        self.assertEqual(len(weak_orders), 13)
        for k, expected in enumerate(weak_orders):
            sites = [3 * (k // 4), 3 * (k % 4)]
            for e, f in product(range(-1, 2), repeat=2):
                decoded = 4 * ((sites[0] + e + 1) // 3) + (sites[1] + f + 1) // 3
                self.assertEqual(weak_orders[decoded], expected)

    def test_rank_storage_vs_absolute_coordinates(self):
        # Close points reverse order but fall on the same nearest sites.
        delta = Fraction(1, 10 ** 20)
        low, high = str(Fraction(1, 2) - delta), str(Fraction(1, 2) + delta)
        self.assertEqual(raw_sites([low, high], 10), raw_sites([high, low], 10))
        public = synthesize(2, [], {"width": 10, "error": 1, "lanes": 2, "pages": 1})
        q = {"kind": "compare", "i": 0, "j": 1}
        for values, expected in [([low, high], -1), ([high, low], 1)]:
            run = acquire(public, render(public, values), q, noise=[-1, 1])
            self.assertEqual(run["result"]["answer"], expected)

    def test_source_free_reader_and_uninformative_device(self):
        case = build(example())
        run = case["runs"][0]
        payload = {"public": case["public"], "query": run["query"], "observations": run["observations"]}
        out = subprocess.run([sys.executable, "-I", str(HERE / "fields.py"), "read"],
                             input=json.dumps(payload), capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(out.stdout), run["result"])
        dev = {"width": 1, "error": 1, "lanes": 1, "pages": 1}
        spec = {"source": ["1/4"], "device": dev, "trials": [{"query": {"kind": "minimum", "i": 0}}]}
        one = build(spec)
        self.assertEqual(check(spec, one)["inspections"], 0)
        self.assertIs(one["runs"][0]["result"]["answer"], True)
        spec["source"].append("3/4")
        self.assertEqual(check(spec, build(spec))["status"], "no_uniform_code")

    def test_unknown_can_include_a_semantically_constant_query(self):
        public = synthesize(1, ["1/2"], {"width": 3, "error": 1, "lanes": 2, "pages": 1})
        every_source = read_query(public, {"kind": "gap_gt", "i": 0, "j": 0, "t": "1/2"}, [])
        self.assertEqual(every_source["status"], "unknown")
        # x_0 - x_0 > 1/2 is always false even before acquiring any mark.
        result = acquire(public, render(public, [0]), {"kind": "gap_gt", "i": 0, "j": 0, "t": "1/2"})
        self.assertIs(result["result"]["answer"], False)


if __name__ == "__main__":
    unittest.main()
