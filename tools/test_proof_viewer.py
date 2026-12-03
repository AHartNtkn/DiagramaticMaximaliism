import copy
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from audit import load_exact_json
import proof_viewer as viewer


class ProofViewerTests(unittest.TestCase):
    def setUp(self):
        self.brief = load_exact_json(Path(__file__).parent/"examples/briefs/moving-intersection.json")
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.output = Path(temp.name)

    def test_source_claim_and_construction_have_different_failure_sets(self):
        result = viewer.build(self.brief, self.output)
        self.assertEqual(result["status"], "REFUTED")
        certificate = load_exact_json(self.output/"proof-certificate.json")
        frames = {f["parameter"]:f for f in viewer.make_frames(self.brief, certificate)}
        self.assertTrue(frames["0"]["truth"])
        self.assertFalse(frames["0"]["defined"])
        self.assertTrue(frames["0"]["repair"])
        self.assertEqual(frames["1/2"]["geometry"]["x"], "1/2")
        self.assertTrue(frames["1"]["good"])
        self.assertFalse(frames["3/2"]["truth"])
        self.assertEqual(frames["3/2"]["geometry"]["x"], "-1/2")
        self.assertEqual(viewer.replay(self.brief, self.output), result)

    def test_altered_geometry_and_changed_original_are_rejected(self):
        viewer.build(self.brief, self.output)
        modified = copy.deepcopy(self.brief)
        modified["subject"]["intercept"] = [0, 1]
        with self.assertRaisesRegex(ValueError, "supplied source"):
            viewer.replay(modified, self.output)
        drawing = self.output/"diagram.html"
        drawing.write_text(drawing.read_text().replace('data-mark="line"', 'data-mark="segment"'))
        with self.assertRaisesRegex(ValueError, "displayed figure"):
            viewer.replay(self.brief, self.output)

    def test_inconclusive_result_displays_no_mathematical_claim(self):
        self.brief["task"]["max_cells"] = 1
        result = viewer.build(self.brief, self.output)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertFalse(result["claims_verified"])
        html = (self.output/"diagram.html").read_text()
        self.assertNotIn('id="cell"', html)
        self.assertIn("max_cells exhausted", html)
        self.assertEqual(viewer.replay(self.brief, self.output), result)

    def test_irrational_boundary_has_exact_scope_and_no_surrogate_drawing(self):
        self.brief["subject"].update(slope=[-2, 0, 1], intercept=[0], parameter_domain=[1, 2])
        self.assertEqual(viewer.build(self.brief, self.output)["status"], "CHECKED")
        certificate = load_exact_json(self.output/"proof-certificate.json")
        roots = [f for f in viewer.make_frames(self.brief, certificate) if f["geometry"] is None]
        self.assertEqual(len(roots), 1)
        self.assertTrue(roots[0]["repair"])
        self.assertIn("root", roots[0]["parameter"])
        self.assertNotIn("<svg", viewer.coordinate_figure(roots[0], (0, 1)))

    def test_parallel_disjoint_line_breaks_claim_and_division(self):
        self.brief["subject"].update(slope=[0], intercept=[1])
        r = viewer.build(self.brief, self.output)
        self.assertEqual(r["false_cells"], r["undefined_construction_cells"])
        self.assertEqual(r["parameter_cells"], len(r["false_cells"]))

    def test_close_intercept_exposes_exact_order_without_apparent_contact(self):
        for b, expected in [("1/1000000","REFUTED"), ("-1/1000000","CHECKED")]:
            with self.subTest(intercept=b):
                self.brief["subject"].update(slope=[1], intercept=[b], parameter_domain=[0,1])
                result = viewer.build(self.brief, self.output)
                self.assertEqual(result["status"], expected)
                html = (self.output/"diagram.html").read_text()
                self.assertIn("Unresolved at drawing scale",html)
                self.assertNotIn('viewBox="0 0 600 220"',html)
                relation = ("axis intercept (-1/1000000) &lt; left endpoint (0)" if b[0] != "-"
                            else "left endpoint (0) &lt; axis intercept (1/1000000)")
                self.assertIn(relation,html)

    def test_replay_checks_geometry_and_tolerates_editorial_revisions(self):
        result = viewer.build(self.brief,self.output)
        path = self.output/"diagram.html"
        html = path.read_text()
        path.write_text(html.replace("background:white", "background:ivory").replace("Proof steps","Inspect the proof"))
        self.assertEqual(viewer.replay(self.brief,self.output),result)
        path.write_text(html.replace('cy="135.000"', 'cy="85.000"', 1))
        with self.assertRaisesRegex(ValueError, "displayed figure"):
            viewer.replay(self.brief,self.output)

    def test_strict_inputs(self):
        for field, bad in [('slope',[True]), ('intercept',[0.3]), ('segment',[1,0]), ('parameter_domain',[])]:
            with self.subTest(field=field):
                b = copy.deepcopy(self.brief)
                b["subject"][field] = bad
                with self.assertRaises(ValueError):
                    viewer.native_spec(b)


if __name__ == "__main__":
    unittest.main()
