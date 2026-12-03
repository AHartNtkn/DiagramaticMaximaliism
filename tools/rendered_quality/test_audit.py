import unittest
from xml.etree import ElementTree as ET

from tools.rendered_quality.audit import audit_svg, compare_svgs, safe_svg
from tools.rendered_quality.presentation import bind, generate
from tools.rendered_quality.svg_geometry import Drawing, NS


def changed(svg, ident, **attrs):
    root = ET.fromstring(svg)
    root.find(f".//*[@id='{ident}']").attrib.update(attrs)
    return ET.tostring(root, encoding="unicode")


class FinalGeometry(unittest.TestCase):
    def setUp(self):
        self.rel = bind(
            {"kind": "relation", "left": ["A", "B"], "right": ["X", "Y"], "pairs": [["A", "Y"], ["B", "X"]]}
        )
        self.wire, self.clear, self.matrix = generate(self.rel).values()
        self.area = bind({"kind": "area_tiling", "width": 10, "height": 6})
        self.aligned, self.staggered, self.clipped = generate(self.area).values()

    def test_layout_comparison_with_incomparable_options(self):
        reports = compare_svgs(self.rel, {"cross": self.wire, "clear": self.clear, "matrix": self.matrix})
        cross = reports["designs"]["cross"]
        occurrences = [e for e in cross["events"] if e["role"] == "incidental"]
        self.assertTrue(cross["adequate"])
        self.assertEqual(len(occurrences), 1)
        self.assertEqual(occurrences[0]["point"], [180, 75])
        self.assertCountEqual(occurrences[0]["marks"], ["edge-0", "edge-1"])
        self.assertEqual(cross["metrics"]["inspection_sites"], 2)
        self.assertEqual(reports["designs"]["matrix"]["metrics"]["inspection_sites"], 4)
        self.assertIn(["clear", "cross"], reports["dominance"])
        self.assertNotIn(["matrix", "cross"], reports["dominance"])
        self.assertNotIn(["cross", "matrix"], reports["dominance"])

    def test_transform_applies_to_endpoint_and_event(self):
        root = ET.fromstring(self.wire)
        group = ET.Element(f"{{{NS}}}g", transform="translate(10, 5) scale(0.8)")
        for child in list(root):
            root.remove(child)
            group.append(child)
        root.append(group)
        report = audit_svg(ET.tostring(root, encoding="unicode"), {**self.rel, "resolution": 1})
        self.assertTrue(report["adequate"])
        self.assertEqual([e["point"] for e in report["events"] if e["role"] == "incidental"], [[154, 65]])

    def test_label_and_line_must_encode_the_actual_pair(self):
        self.assertFalse(audit_svg(self.wire.replace(">A<", ">Z<"), self.rel)["adequate"])
        misplaced = changed(self.wire, "edge-0", y2="38")
        self.assertFalse(audit_svg(misplaced, self.rel)["adequate"])
        self.assertFalse(audit_svg(changed(self.matrix, "dot-0", cx="70"), self.rel)["adequate"])
        self.assertFalse(audit_svg(changed(self.wire, "label-0", x="150"), self.rel)["adequate"])
        self.assertFalse(audit_svg(changed(self.wire, "edge-0", stroke="#ffffff"), self.rel)["adequate"])
        self.assertFalse(audit_svg(self.wire, {**self.rel, "resolution": 3})["adequate"])

    def test_clip_visibility_shader_and_transform_boundaries(self):
        for attr, value in [("visibility", "hidden"), ("display", "none"), ("fill-opacity", "0")]:
            with self.subTest(attr=attr):
                self.assertFalse(
                    audit_svg(changed(self.aligned, "tile-BR", **{attr: value}), self.area)["adequate"]
                )
        self.assertFalse(audit_svg(changed(self.aligned, "tile-TL", fill="#ffffff"), self.area)["adequate"])
        self.assertFalse(audit_svg(changed(self.aligned, "label-TL", fill="#e9bf9d"), self.area)["adequate"])
        self.assertFalse(
            audit_svg(changed(self.aligned, "whole", **{"stroke-width": "150"}), self.area)["adequate"]
        )
        self.assertFalse(
            audit_svg(changed(self.staggered, "tile-TL", transform="translate(1 0)"), self.area)["adequate"]
        )

    def test_clips_are_interpreted_in_user_space(self):
        before = self.aligned.replace("</svg>", "</svg>")
        root = ET.fromstring(before)
        defs = ET.SubElement(root, f"{{{NS}}}defs")
        cp = ET.SubElement(defs, f"{{{NS}}}clipPath", id="window")
        ET.SubElement(cp, f"{{{NS}}}rect", attrib={"width": "390", "height": "280"})
        root.find(".//*[@id='tile-BR']").set("clip-path", "url(#window)")
        self.assertTrue(audit_svg(ET.tostring(root, encoding="unicode"), self.area)["adequate"])
        cp.set("transform", "translate(400 0)")
        self.assertFalse(audit_svg(ET.tostring(root, encoding="unicode"), self.area)["adequate"])

    def test_proof_retains_area_under_legal_placement(self):
        reports = [audit_svg(svg, self.area) for svg in (self.aligned, self.staggered, self.clipped)]
        self.assertEqual([r["adequate"] for r in reports], [True, True, False])
        self.assertEqual([r["metrics"]["incidental_events"] for r in reports], [1, 0, 0])
        self.assertEqual(reports[1]["geometry"]["whole_area"], "60")
        lost = [r["id"] for r in reports[2]["readings"] if not r["ok"]]
        self.assertCountEqual(lost, ["piece BR", "area additivity"])
        self.assertEqual(reports[0]["geometry"]["upper_split"], reports[0]["geometry"]["lower_split"])
        self.assertNotEqual(reports[1]["geometry"]["upper_split"], reports[1]["geometry"]["lower_split"])

    def test_unsupported_paint_or_an_extra_visible_mark_cannot_certify(self):
        for svg in (
            self.wire.replace("</svg>", '<image href="x" /></svg>'),
            self.wire.replace("</svg>", '<rect id="cover" width="360" height="150"/></svg>'),
            changed(self.wire, "edge-0", style="opacity:0"),
            changed(self.wire, "node-0", cx="8", transform="translate(50,,0)"),
            self.wire.replace('viewBox="0 0', 'viewBox="0,,0'),
            self.wire.replace('id="edge-0"', 'id="edge-1"'),
        ):
            with self.subTest(svg=svg[:90]):
                self.assertEqual(audit_svg(svg, self.rel)["status"], "unsupported")
        with self.assertRaises(ValueError):
            safe_svg(self.wire.replace("</svg>", "<script>alert(1)</script></svg>"))

    def test_exact_subpixel_coordinates_and_native_viewport(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg" width="12.25" height="8.25"><g transform="translate(2 1) scale(2)"><circle id="p" cx="1" cy="2" r=".5"/></g></svg>'
        self.assertEqual(Drawing(svg).marks["p"].geo, (4, 5, 1))
        self.assertEqual(Drawing(safe_svg(svg)).marks["p"].geo, (4, 5, 1))

    def test_invalid_bindings_cannot_change_the_mathematical_subject(self):
        for wrong in (
            {**self.rel, "pairs": [["A", "X"]]},
            {**self.rel, "resolution": 0},
            {**self.rel, "verdict": "approved"},
        ):
            self.assertEqual(audit_svg(self.wire, wrong)["status"], "unsupported")


if __name__ == "__main__":
    unittest.main()
