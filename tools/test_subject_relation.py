"""Exercise relation purpose choice, named dependencies and actual SVG readback."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest

if __package__:
    from . import subject_relation as route
else:
    import subject_relation as route


class RelationWorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.graph = {"signature": route.SIGNATURE, "states": ["A", "B", "C"],
                      "matrix": [[0, 1, 1], [1, 0, 1], [1, 1, 0]]}

    def run_graph(self, name, graph, prev=None, **options):
        path = self.root / (name + ".json")
        path.write_text(json.dumps(graph))
        out = self.root / name
        out.mkdir()
        result = route.build(path, out, prev, **options)
        return out, {c["id"]: c for c in result["claims"]}

    def read(self, out, path):
        return json.loads((out / path).read_text())

    def test_uncommitted_relation_and_two_implementations(self):
        out, claims = self.run_graph("proposals", self.graph)
        self.assertEqual(claims["reading-choice"]["status"], "choice")
        self.assertEqual(claims["layout-readings"]["status"], "covered")
        self.assertEqual([d["status"] for d in self.read(out, "choices.json")["purposes"]], ["proposed"] * 2)
        comparison = self.read(out, "comparison/comparison.json")
        self.assertEqual(comparison["positive_pairs"], 3)
        direct = comparison["designs"]["direct/Incidence matrix"]
        self.assertTrue(direct["decision_complete"])
        self.assertFalse(direct["shared_witness_complete"])
        for claim in claims.values():
            self.assertTrue((out / claim["evidence"]).is_file())

    def test_changed_named_pair_and_resolution_consider_different_claims(self):
        out, _ = self.run_graph("original", self.graph)
        revised = deepcopy(self.graph)
        # Reorder the source presentation; the selected pair isn't identified by row positions.
        revised["states"].reverse()
        revised["task"] = {"kind": route.DECISION, "pair": ["A", "B"]}
        coarse, claims = self.run_graph("coarse", revised, out, resolution=3)
        self.assertEqual(claims["reading-choice"]["status"], "covered")
        self.assertEqual(claims["layout-readings"]["status"], "partial")
        review = self.read(coarse, "relation-review.json")
        self.assertEqual(review["changed"], [])
        self.assertEqual(len(review["unchanged"]), 3)
        self.assertTrue(review["structure"].startswith("reused"))
        self.assertEqual(self.read(coarse, "choices.json")["chosen"], route.DECISION)
        old = self.read(out, "witness/design/certificate.json")
        new = self.read(coarse, "witness/design/certificate.json")
        self.assertEqual(new, old)
        for layout in self.read(coarse, "witness/readings.json")["families"][0]["designs"].values():
            # Coarsening the reader can remove evidence from an unchanged incidence.
            if all(r["related"] is None for r in layout["source_pairs"]):
                break
        else:
            self.fail("Expected a formerly readable layout to lose its readings.")
        revised["matrix"][0][1] = revised["matrix"][1][0] = 0
        current, claims = self.run_graph("removed-edge", revised, coarse, resolution=3)
        review = self.read(current, "relation-review.json")
        self.assertEqual(review["changed"], [{"states": ["B", "C"], "previous": True, "current": False}])
        self.assertEqual(len(review["unchanged"]), 2)
        self.assertEqual(review["previous_marks"][0]["first_failed_pair"], ["B", "C"])
        self.assertFalse(review["structure"].startswith("reused"))
        self.assertEqual(self.read(current, "witness/design/certificate.json")["minimum_records"]["value"], 2)
        self.assertIn("true", claims["selected-pair"]["detail"])

    def test_public_workspace_build_reads_selected_native_witness(self):
        brief = {"schema": "dm.design/1", "subject": {k: v for k, v in self.graph.items() if k != "signature"},
                 "task": {"kind": route.WITNESS, "pair": ["A", "B"]}}
        brief["subject"]["kind"] = route.SIGNATURE
        source = self.root / "selected.json"
        source.write_text(json.dumps(brief))
        command = [sys.executable, route.ROOT / "tools/dm.py", "subject", "open", source,
                   self.root / "work", "--json"]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        record = json.loads(result.stdout)
        folder = Path(record["directory"])
        self.assertTrue(any(s.endswith("gallery/index.html") for s in record["artifacts"]))
        row = next(c for c in record["claims"] if c["id"] == "selected-pair")
        evidence = self.read(folder, row["evidence"])
        self.assertEqual(evidence["states"], ["A", "B"])
        self.assertTrue(any(["A", "B", "C"] in val["common_supports"] for val in evidence["designs"].values()))

    def test_empty_relation_and_changed_witness_requirement(self):
        native = {**self.graph, "matrix": [[0] * 3 for _ in range(3)]}
        first, claims = self.run_graph("empty", native)
        self.assertEqual(claims["layout-readings"]["status"], "missing")
        self.assertTrue(self.read(first, "comparison/comparison.json")["designs"]["direct/Incidence matrix"]["decision_complete"])
        spec = {**native, "kind": native["signature"]}
        del spec["signature"]
        brief = {"schema": "dm.design/1", "subject": spec,
                 "task": {"kind": route.WITNESS, "unique_evidence": True}}
        second, claims = self.run_graph("unique", brief, first)
        self.assertFalse(self.read(second, "relation-review.json")["structure"].startswith("reused"))
        self.assertEqual(claims["reading-choice"]["status"], "covered")
        self.assertTrue(self.read(second, "choices.json")["unique_witness_required"])


if __name__ == "__main__":
    unittest.main()
