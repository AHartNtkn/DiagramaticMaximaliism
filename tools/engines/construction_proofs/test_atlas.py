"""Read the published diagrams and check each dot against raw local rules."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

import checker
import producer
import reader
import render
from test_rules import bounded_raw_reach, marker_source


HERE = Path(__file__).parent
NS = {"s": "http://www.w3.org/2000/svg"}


class AtlasTests(unittest.TestCase):
    def test_published_workshop_uses_checked_entry_points(self):
        source_path = HERE / "examples/workshop.json"
        source = json.loads(source_path.read_text())
        with tempfile.TemporaryDirectory() as temp:
            cert = Path(temp) / "atlas.json"
            svg = Path(temp) / "atlas.svg"
            subprocess.run([sys.executable, str(HERE / "producer.py"), str(source_path),
                            "-o", str(cert), "--svg", str(svg)], check=True, capture_output=True)
            subprocess.run([sys.executable, str(HERE / "checker.py"), str(source_path), str(cert)],
                           check=True, capture_output=True)
            for target, expected in (([0, 11, 1, 0], "unreachable"), ([0, 15, 1, 0], "reachable")):
                result = subprocess.run([sys.executable, str(HERE / "reader.py"), str(cert),
                                         "[1,2,0,0]", json.dumps(target), "--expand"],
                                        check=True, capture_output=True)
                answer = json.loads(result.stdout)
                self.assertEqual(answer["status"], expected)
                if expected == "reachable":
                    checker.verify_history(source, [1, 2, 0, 0], answer["history"], target)
            self.check_workshop_marks(svg, source)
        self.check_workshop_marks(HERE / "examples/workshop.svg", source)

    def check_workshop_marks(self, path, source):
        tree = ET.parse(path)
        groups = []
        for elm in tree.getroot():
            if elm.tag.endswith("text") and (elm.text.startswith("One marker") or elm.text == "Zero markers"):
                groups.append((elm.text, []))
            if elm.tag.endswith("circle"):
                groups[-1][1].append((int(elm.get("data-increment")), elm.get("fill") == render.TEAL))
        self.assertEqual([g[0] for g in groups], ["Zero markers", "One marker   s0  ·  s2", "One marker   s3"])
        for (_, dots), start in zip(groups, ([0, 0, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1])):
            self.assertTrue(dots)
            seen = bounded_raw_reach(source, start, [1, max(k for k, _ in dots), 1, 1])
            for increment, attained in dots:
                target = start.copy()
                target[1] = increment
                self.assertEqual(attained, tuple(target) in seen)

    def test_large_thresholds_have_exact_row_relative_boundaries(self):
        source = marker_source([[17, 18]], [])
        cert = producer.build(source)
        root = ET.fromstring(render.draw(cert))
        dots = root.findall("s:circle", NS)
        self.assertLessEqual(len(dots), 3 * 17)
        seen = bounded_raw_reach(source, [0, 1], [max(int(e.get("data-increment")) for e in dots), 1])
        for dot in dots:
            k = int(dot.get("data-increment"))
            self.assertEqual(dot.get("fill") == render.TEAL, (k, 1) in seen)

    def test_planar_render_carries_and_all_phase_origins(self):
        source = json.loads((HERE / "examples/panels.json").read_text())
        cert = producer.build(source)
        for root in (ET.fromstring(render.draw(cert)), ET.parse(HERE / "examples/panels.svg").getroot()):
            labels = [e.text for e in root.findall("s:text", NS)]
            self.assertEqual([s for s in labels if s.startswith("B = ")], [f"B = ({k}, {k})" for k in range(6)])
            self.assertIn("Carry 6 copies of R2 into 2 copies of R0 and 3 of R1.", labels)
            self.assertEqual(len(root.findall('s:circle[@data-n="0"][@data-m="0"]', NS)), 6)

    def test_compressed_histories_check_guards_at_last_repetition(self):
        source = {"species": ["fuel"], "rules": [{"u": [3], "v": [1]}, {"u": [0], "v": [1]}]}
        n = 10**40
        blocks = [{"path": [0, 1], "repeat": n}]
        checker.verify_blocks(source, [n + 2], blocks, [2])
        with self.assertRaisesRegex(ValueError, "disabled"):
            checker.verify_blocks(source, [n + 1], blocks, [1])

    def test_empty_states_require_vectors(self):
        cert = producer.build({"species": [], "rules": []})
        for invalid in ("", {}, False):
            with self.assertRaisesRegex(ValueError, "vectors"):
                reader.decide(cert, invalid, invalid)

    def test_source_labels_and_no_chart_output(self):
        source = {"species": ["x<&", "\u0001\n"], "rules": [{"u": [2, 0], "v": [1, 1]}]}
        root = ET.fromstring(render.draw(producer.build(source)))
        labels = [e.text for e in root.findall("s:text", NS)]
        self.assertTrue(any("x<&" in s for s in labels))
        self.assertTrue(any("No exact chart" in s for s in labels))
