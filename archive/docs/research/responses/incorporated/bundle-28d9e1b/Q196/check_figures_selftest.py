#!/usr/bin/env python3
"""Reject geometric/textual changes that preserve the figure's metadata."""
import json
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import check_figures


ROOT = Path(__file__).resolve().parent
DATA = re.compile(r'(<script id="data" type="application/json">)(.*?)(</script>)', re.S)


class FigureTests(unittest.TestCase):
    def mutate(self, change):
        html = (ROOT / "figures" / "comparisons.html").read_text()
        match = DATA.search(html)
        data = json.loads(match.group(2))
        change(data)
        encoded = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
        changed = html[:match.start(2)] + encoded + html[match.end(2):]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "changed.html"
            path.write_text(changed)
            with self.assertRaises(AssertionError):
                check_figures.check(path, ROOT / "results")

    def change_svg(self, change):
        def mutate_data(data):
            frame = data[0]["bridges"][0]["frames"][0]
            svg = ET.fromstring(frame["svg"])
            change(svg)
            frame["svg"] = ET.tostring(svg, encoding="unicode")
        self.mutate(mutate_data)

    def test_current_reader(self):
        result = check_figures.check(ROOT / "figures" / "comparisons.html", ROOT / "results")
        self.assertEqual(result["frames_decoded"], 94)

    def test_move_prefix_without_changing_effect_metadata(self):
        def change(svg):
            ring = next(n for n in svg.iter() if n.attrib.get("data-prefix") == "left")
            ring.set("cx", str(float(ring.attrib["cx"]) + 1))
        self.change_svg(change)

    def test_wrong_quotient_edge_endpoint(self):
        def change(svg):
            edge = next(n for n in svg.iter() if check_figures.SEGMENT.fullmatch(n.attrib.get("d", "")))
            edge.set("d", edge.attrib["d"].replace("L600,", "L601,"))
        self.change_svg(change)

    def test_wrong_visible_native_label(self):
        def change(svg):
            label = next(n for n in svg.iter() if n.tag.endswith("}text") and n.text == "A0")
            label.text = "A7"
        self.change_svg(change)

    def test_wrong_visible_answer_caption(self):
        def change(svg):
            label = next(n for n in svg.iter() if n.tag.endswith("}text") and n.text == "A: unequal for every lift")
            label.text = "A: equal for every lift"
        self.change_svg(change)

    def test_omitted_native_lift_frame(self):
        self.mutate(lambda data: data[0]["bridges"][0]["frames"].pop())


if __name__ == "__main__":
    unittest.main(verbosity=2)
