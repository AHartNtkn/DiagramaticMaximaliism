import itertools
import json
import unittest
from pathlib import Path

from build import compile_source, parse_source, write_html
from check import check

EXAMPLES = Path(__file__).with_name("examples")


def build(raw, cap=3):
    source, partial = parse_source(raw)
    report = compile_source(source, partial, cap)
    return report, check(raw, report)


def parity_source(n):
    sorts = [{"name":str(i),"elements":[f"a{i}",f"b{i}"]} for i in range(n)]
    rows = [[s["elements"][b] for s,b in zip(sorts,bits)]
            for bits in itertools.product((0,1),repeat=n) if sum(bits)%2 == 0]
    return {"sorts":sorts,"relations":[{"name":"even","argument_sorts":[s["name"] for s in sorts],"tuples":rows}]}


class UsableDepictions(unittest.TestCase):
    def test_joint_selection(self):
        raw = json.loads((EXAMPLES/"linked-pairs.json").read_text())
        report, result = build(raw)
        self.assertEqual(result, {"legal_moves":4,"placement_completions":0,"incidence_points":28})
        alt = report["binary_alternatives"]
        self.assertEqual((alt["distance_enforced_rank"],alt["residual_rank"]),(1,1))
        del raw["partial"]["high"]
        self.assertEqual(build(raw)[1]["placement_completions"],1)

    def test_budget_changes_helpers(self):
        raw = parity_source(5)
        for dim, helpers in [(3,2),(4,1),(5,0)]:
            report, result = build(raw,dim)
            self.assertEqual(result["legal_moves"],16)
            counts=report["binary_alternatives"]["direct_bounded_parity_atlas"]["resource_counts"]
            self.assertEqual((counts["helper_pairs"],counts["axis_references"]),(helpers,5+2*helpers))

    def test_fallback_and_tiny_sorts(self):
        source=json.loads((EXAMPLES/"ordered-ports.json").read_text())
        self.assertFalse(build(source)[0]["placement_query"]["extendible"])
        source["sorts"].append({"name":"Empty","elements":[]})
        self.assertIsNone(build(source)[0]["binary_alternatives"])
        self.assertEqual(build({"sorts":[],"relations":[]})[1]["placement_completions"],1)
        fixed = parity_source(1)
        self.assertEqual(build(fixed)[0]["binary_alternatives"]["distance_and_residual_atlas"]
                         ["resource_counts"]["distance_panel_landmarks"],3)

    def test_source_names_and_figures(self):
        import tempfile
        raw={"sorts":[{"name":"pick","elements":["__proto__",""]}],"partial":{"__proto__":""},
             "relations":[{"name":"same:0","argument_sorts":["pick","pick"],
                           "tuples":[["",""],["__proto__","__proto__"]]}]}
        report, result=build(raw)
        self.assertEqual(result["legal_moves"],2)
        with tempfile.TemporaryDirectory() as directory:
            target=Path(directory)/"scene.html"
            write_html(target,report)
            self.assertIn('type="application/json"',target.read_text())


if __name__ == "__main__":
    unittest.main()
