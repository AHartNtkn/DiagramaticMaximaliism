"""Compare the public construction with a branching instance and small order fibers."""
import itertools
import json
from pathlib import Path
import unittest

from coherent import synthesize
from history import analyze_history
from verify import check_design


EXAMPLES = Path(__file__).resolve().parent / "examples"


def three_books():
    """Three three-page books each share their spine with a fourth context."""
    source = {
        "contexts": [{"id": "spine", "vertices": ["x", "y"], "edges": [["x", "y"]]}],
        "links": [],
        "threshold": 2,
    }
    for leaf in ["left", "right", "top"]:
        # Names are local. In particular, equal page names in different books
        # do not identify the pages in the source.
        pages = ["1", "2", "3"]
        source["contexts"].append({
            "id": leaf,
            "vertices": ["x", "y", *pages],
            "edges": [["x", "y"], *[[v, p] for p in pages for v in ["x", "y"]]],
        })
        source["links"].append({
            "left": "spine", "right": leaf, "overlap": ["u", "v"],
            "left_map": {"u": "x", "v": "y"}, "right_map": {"u": "x", "v": "y"},
        })
    return source


class CoherentViewTests(unittest.TestCase):
    def test_three_books(self):
        # A transported mark can cover one page per book. Each skipped page
        # needs two local marks. Matching three pages in each of the last two
        # books with the first permits 3! * 3! distinct minimum displays.
        source = three_books()
        result = synthesize(source, all_optima=True)
        self.assertEqual((result["cost"], result["optimal_design_count"]), (12, 36))
        self.assertEqual(result["source"]["completion_count"], 2**27)
        self.assertEqual(check_design(source, result)["status"], "valid")
        storage = synthesize(source, weights={
            "local_records": 2, "incidences": 1, "transport_entries": 1,
        })
        self.assertEqual((storage["cost"], storage["metrics"]["local_records"]), (73, 16))
        self.assertEqual(check_design(source, storage)["status"], "valid")
        source["threshold"] = 1
        limited = synthesize(source, caps={"spine": 2})
        self.assertEqual(limited["status"], "infeasible")
        self.assertEqual(limited["source"]["completion_count"], 2**27)

    def test_history_joint_selection(self):
        case = json.loads((EXAMPLES / "projected-orders.json").read_text())
        allowed = [list(order) for order in itertools.permutations(case["events"])
                   if [x for x in order if x in "abc"] == list("abc")
                   and [x for x in order if x in "bd"] == list("db")]
        self.assertEqual(allowed, [list("adbc"), list("dabc")])
        result = analyze_history(case)
        self.assertEqual(result["count"], len(allowed))
        retained = analyze_history(dict(case, selected_history=allowed[-1]))
        self.assertEqual(retained["count"], result["count"])
        self.assertEqual(retained["retained"]["round_trip"]["restored_with_retained_history"],
                         allowed[-1])

    def test_source_conflict(self):
        source = three_books()
        source["contexts"][0]["edges"] = []
        result = synthesize(source)
        self.assertEqual(result["status"], "source_conflict")
        self.assertEqual(check_design(source, result)["status"], "valid")


if __name__ == "__main__":
    unittest.main()
