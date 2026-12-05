#!/usr/bin/env python3
"""Check exported SVG membership dots, geometric cells, and reversible native keys."""
from __future__ import annotations

import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from geometry import key_text, SVG

ROOT = Path(__file__).resolve().parent
NS = {"s": "http://www.w3.org/2000/svg"}


def main():
    figures = json.loads((ROOT / "figure-data.json").read_text())["figures"]
    counts = {"figures": 0, "binary_sites": 0, "key_roundtrips": 0, "xml_text_roundtrips": 0}
    for figure in figures:
        tree = ET.parse(ROOT / figure["svg"])
        by_id = {}
        for panel in figure["interpretation"].get("panels", []):
            fid = panel["function_id"]
            if fid in by_id:
                assert by_id[fid]["rows"] == panel["rows"] and by_id[fid]["columns"] == panel["columns"] and by_id[fid]["marks"] == panel["marks"]
            by_id[fid] = panel
        sites = tree.findall('.//s:g[@class="incidence-site"]', NS)
        assert len(sites) == figure["geometry"]["binary_sites"]
        for site in sites:
            panel = by_id[site.attrib["data-table-id"]]
            i, j = int(site.attrib["data-row"]), int(site.attrib["data-column"])
            dots = [c for c in site.findall("s:circle", NS) if c.attrib.get("fill") == "#172d3a"]
            expected = panel["marks"][i][j]
            assert len(dots) == expected and int(site.attrib["data-bit"]) == expected
            rect = site.find("s:rect", NS)
            assert rect is not None and float(rect.attrib["width"]) > 0 and float(rect.attrib["height"]) > 0
            if dots:
                dot = dots[0]
                assert float(dot.attrib["cx"]) == float(rect.attrib["x"]) + float(rect.attrib["width"]) / 2
                assert float(dot.attrib["cy"]) == float(rect.attrib["y"]) + float(rect.attrib["height"]) / 2
            counts["binary_sites"] += 1
        counts["figures"] += 1
    values = ["", " ", "\t", "\n", "A", "0", "2+", "null", "[]", "a:b", "a/b", '"', "&<>" , "é", "e\u0301", "😀", "\u202e", "a  b", "__proto__"]
    for value in values + [[v] for v in values] + [values, []]:
        text = key_text(value)
        decoded = text if re.fullmatch(r"[A-Za-z0-9_.:/+-]+", text) else json.loads(text)
        assert decoded == value
        assert all(ord(c) < 127 for c in text)
        counts["key_roundtrips"] += 1
        svg = SVG(200, 100, "Key check")
        svg.text(5, 30, text)
        parsed = ET.fromstring(svg.render())
        assert parsed.find("s:text", NS).text == text
        counts["xml_text_roundtrips"] += 1
    report = {"status": "passed", **counts,
              "scope": "Native string values and ordered argument tuples; exact XML text and actual membership circles. This is not an OCR or human reading-speed test."}
    (ROOT / "geometry-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
