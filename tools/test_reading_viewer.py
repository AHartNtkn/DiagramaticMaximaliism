"""The viewer must use the checked carrier, observation map and actual source window."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from carrier_readings import compare_readings
from reading_viewer import write_reading_viewer


def generate(spec):
    with tempfile.TemporaryDirectory() as location:
        directory = Path(location)
        summary = compare_readings(spec, directory)
        return write_reading_viewer(spec, directory, summary).read_text(), summary


def calibration():
    return json.loads((TOOLS / "examples" / "calibration_readings.json").read_text())


def samples(page):
    return json.loads(re.search(r'<script type="application/json" class="samples">(.+?)</script>', page)[1])


class ReadingViewerTests(unittest.TestCase):
    def test_fold_uses_two_original_settings_and_one_observation(self):
        page, _ = generate(calibration())
        self.assertIn("t0 ∈ [-4, 0]", page)
        self.assertIn("Observed value at both states: <strong>33/16</strong>", page)
        states = samples(page)
        selected = [states[int(i)] for i in re.findall(r'button type="button" data-index="(\d+)"', page)]
        self.assertEqual({s["parameter"] for s in selected}, {"t0 = -5/2", "t0 = -3/2"})
        self.assertEqual({s["source"] for s in selected}, {"setting = 5/4 · loss = 33/16", "setting = 3/4 · loss = 33/16"})
        self.assertNotEqual(selected[0]["xy"][0], selected[1]["xy"][0])
        self.assertEqual(selected[0]["xy"][1], selected[1]["xy"][1])

    def test_smaller_window_preserves_inconclusive_outcome(self):
        spec = calibration()
        spec["window"]["setting"] = [0, "1/2"]
        page, _ = generate(spec)
        self.assertIn("t0 ∈ [-1, 0]", page)
        self.assertIn("<td>source:loss</td><td>INCONCLUSIVE</td>", page)
        self.assertNotIn('class="pair"', page)
        self.assertNotIn('FIBRE_COLLISION', page)

    def test_sensor_reading_can_differ_from_coordinate_value(self):
        spec = calibration()
        spec["profiles"][0]["sensor"] = [[2]]
        page, _ = generate(spec)
        self.assertIn("Observed value at both states: <strong>33/8</strong>", page)
        self.assertIn("loss = 33/16", page)

    def test_equal_quantized_bin_keeps_both_analog_readings(self):
        spec = calibration()
        spec["profiles"][0]["h"] = 4
        spec["tasks"][0]["tolerance"] = 0
        page, _ = generate(spec)
        self.assertIn("Quantized bin at both states", page)
        self.assertIn("<th>Observed value</th>", page)
        self.assertIn("<td>IMPOSSIBLE</td>", page)

    def test_higher_dimensional_chart_is_not_drawn_as_a_parametric_curve(self):
        spec = {
            "subject": {"schema": "q110.spec.v1", "variables": ["x", "y"],
                        "policy": {"families": ["affine"]}},
            "window": {"x": [0, 2], "y": [1, 3]}, "profiles": [{"id": "exact", "h": 0}],
            "tasks": [{"id": "height", "observables": [[[1, [0, 1]]]], "tolerance": 0}],
        }
        page, summary = generate(spec)
        self.assertTrue(summary["comparisons"])
        self.assertNotIn("<polyline", page)
        self.assertIn("axis endpoint", page)
        self.assertTrue(all(row["xy"] is None for row in samples(page)))

    def test_no_supported_handoff_keeps_report_visible(self):
        with tempfile.TemporaryDirectory() as location:
            directory = Path(location)
            (directory/"carrier-result.json").write_text('{"carriers":[]}')
            page = write_reading_viewer({}, directory, {"comparisons": [], "carrier_status":"INCONCLUSIVE"}).read_text()
            self.assertIn("No supported chart", page)
            self.assertNotIn('class="carrier"', page)
            self.assertIn("INCONCLUSIVE", page)


if __name__ == "__main__":
    unittest.main()
