"""Regression checks for source restrictions, exact inputs and lifted paths."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

import hybrid
import pl
import produce
import render


EXAMPLES = Path(__file__).parent / "examples"


def example(name):
    return json.loads((EXAMPLES / name).read_text())


class MotionTests(unittest.TestCase):
    def test_source_restrictions_and_total_readings(self):
        arm = example("arm_unit_direct.json")
        for field in ("nonnegative", "constraints"):
            restricted = {**arm, field: ["b"]}
            self.assertEqual(produce.compile_source(restricted)["status"], "unsupported")
        arm["readings"][0] += "*(b+d)/(b+d)"
        self.assertEqual(produce.compile_source(arm)["status"], "unsupported")

    def test_elapsed_motion_matches_the_certificate(self):
        src = example("arm_unit_direct.json")
        design = produce.compile_source(src)
        cert = produce.query(design, "P+", "C", "1/2", "0")
        self.assertTrue(produce.check_certificate(src, cert)["checked"])
        for field, value in (("mode", "inner_contact"), ("concatenation", "skip the final piece")):
            changed = deepcopy(cert)
            changed["certificate"][field] = value
            self.assertFalse(produce.check_certificate(src, changed)["checked"])

    def test_semantically_equivalent_source(self):
        src = example("joined.source.json")
        cert = produce.query(produce.compile_source(src), "L", "R", "1/2", "1/2")
        self.assertTrue(produce.check_certificate({**src, "description": "renamed"}, cert)["checked"])

    def test_exact_root_syntax(self):
        for coefficients, interval in [([-0.5, 1], [0, 1]), ([0, -1, 1], [0, 2])]:
            with self.assertRaises(ValueError):
                pl.num({"polynomial": coefficients, "isolating_interval": interval})
        self.assertEqual(pl.num({"polynomial": [-1, 2], "isolating_interval": [0, 1]}), pl.num("1/2"))

    def test_isolated_cubic_limit_round_trips(self):
        source = example("joined.source.json")
        root = {"polynomial": [-2, 0, 0, 1], "isolating_interval": [1, 2]}
        cert = produce.query(produce.compile_source(source), "L", "R", root, 0)
        self.assertEqual(cert["status"], "path")
        self.assertTrue(produce.check_certificate(source, cert)["checked"])
        missing = deepcopy(source)
        missing["selected_settings"]["other"] = [101, 203]
        self.assertFalse(produce.check_certificate(missing, cert)["checked"])

    def test_sources_share_a_single_reading_at_each_handoff(self):
        src = example("hybrid_opposite.source.json")
        design = produce.compile_source(src)
        cert = produce.query(design, "L", "L", "0", "0")
        bad = deepcopy(src)
        bad["clauses"][2]["readings"][1] = "1"
        self.assertFalse(produce.check_certificate(bad, cert)["checked"])
        patches, _ = hybrid.parse_source(src)
        marked = pl.point(src["marks"]["P+"])
        arm = next(p for p in patches if p["kind"] == "arm")
        self.assertTrue(hybrid.arm_member(arm, marked))
        self.assertFalse(hybrid.arm_member(arm, (*marked, marked[-1])))

    def test_fresh_short_first_link(self):
        src = example("short-first-link.json")
        design = produce.compile_source(src)
        self.assertEqual(design["design"]["lengths"], ["3/4", "5/4"])
        cases = [("above", "below", "1/2", "9/2", "separation"),
                 ("above", "below", "1/2", "3*sqrt(39)/4", "path"),
                 ("above", "below", "99/100", 0, "separation"),
                 ("above", "below", 1, 0, "path"),
                 ("above", "further", "49/100", 0, "endpoint-violation")]
        for a, b, s, t, expected in cases:
            with self.subTest(a=a, b=b, s=s, t=t):
                cert = produce.query(design, a, b, s, t)
                self.assertEqual(cert["status"], expected)
                self.assertTrue(produce.check_certificate(src, cert)["checked"])
        figure = render.render(design)
        self.assertIn("elbow above", figure)
        self.assertIn("s ≥ 1", figure)


if __name__ == "__main__":
    unittest.main()
