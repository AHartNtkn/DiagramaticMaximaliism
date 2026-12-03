from fractions import Fraction
import json
from pathlib import Path
import unittest

from analyze import analyze
from check import verify
from model import area_cases
from subject import parse

HERE = Path(__file__).resolve().parent


def example(name):
    return json.loads((HERE / "examples" / (name + ".json")).read_text())


class EvidenceTests(unittest.TestCase):
    def test_two_switch_windows_and_optional_registration_pigment(self):
        spec = example("registration")
        for case in spec["cases"]:
            a, b = map(int, case["source"])
            self.assertEqual(case["answer"], int(a == b))
            for mode, pitch in spec["pitches"].items():
                pitch = Fraction(pitch)
                for row in case["renders"][mode]:
                    samples = []
                    for i in range(len(row)):
                        x = (i + Fraction(1, 2)) * pitch
                        if x < Fraction(3, 5):
                            v = 1 + a
                        elif x < 1:
                            v = 0
                        elif x < Fraction(8, 5):
                            v = 3 * int(case["layout"])
                        else:
                            v = 1 + b
                        samples.append(str(v))
                    self.assertEqual(row, "".join(samples))
        report = analyze(spec)
        verify(spec, report)
        coarse, fine = (report["modes"][m] for m in ("coarse", "fine"))
        self.assertEqual(coarse["reader"]["cost"], "infinity")
        self.assertEqual(fine["reader"]["cost"], 2)
        self.assertEqual(fine["after_baseline"]["total_cost"], 3)
        registration = next(f for f in fine["features"] if f["kind"] == "intersection")
        self.assertEqual(registration["relation_answers"], [0, 1])
        self.assertIsNotNone(registration["same_source_optional_alternative"])

    def test_single_column_gap(self):
        spec = {"family": "explicit", "pitches": {"column": 1}, "cases": [
            {"source": str(i), "layout": "fixed", "answer": i,
             "renders": {"column": ["1", str(i), "2"]}} for i in (0, 1)]}
        report = analyze(spec)
        verify(spec, report)
        f = next(f for f in report["modes"]["column"]["features"] if f["kind"] == "separation")
        self.assertEqual(f["relation_answers"], [0])
        self.assertEqual(f["minimum_answer_certificate_in_support"], [1])

    def test_identical_raster_different_question(self):
        spec = example("matching")
        matching = analyze(spec)
        verify(spec, matching)
        spec["question"] = "history"
        history = analyze(spec)
        verify(spec, history)
        left, right = [r["modes"]["cells"] for r in (matching, history)]
        self.assertEqual(left["raster"], right["raster"])
        self.assertEqual([left["reader"]["cost"], right["reader"]["cost"]], [1, 2])
        crossings = [[f for f in m["features"] if f["kind"] == "intersection"] for m in (left, right)]
        self.assertEqual([len(fs) for fs in crossings], [2, 2])
        self.assertTrue(all(not f["entailed_coordinates"] for f in crossings[0]))
        self.assertEqual([f["entailed_coordinates"] for f in crossings[1]],
                         [[{"coordinate": 0, "value": 1}], [{"coordinate": 1, "value": 1}]])

    def test_when_every_row_order_is_known(self):
        for n in (1, 2, 3):
            spec = {"family": "tiles", "n": n, "orders": "AB", "baseline": "coarse"}
            out = analyze(spec)
            verify(spec, out)
            coarse, fine = [out["modes"][m] for m in ("coarse", "fine")]
            self.assertEqual(coarse["reader"]["cost"], "infinity")
            self.assertEqual(fine["reader"]["cost"], n)
            self.assertEqual(fine["after_baseline"]["total_cost"], 9 * n)
        # Every coarse row is aliased. A quarter-pitch probe in the gap reads width.
        for c in area_cases(1, Fraction(1, 4)):
            if c.layout == (0,):
                self.assertEqual(c.raster.pixel(12, 0) != 0, c.answer)

    def test_answer_is_well_defined_on_sources(self):
        spec = example("registration")
        spec["cases"][1]["answer"] = 1 - spec["cases"][0]["answer"]
        with self.assertRaises(ValueError):
            parse(spec)


if __name__ == "__main__":
    unittest.main()
