#!/usr/bin/env python3
"""Native-subject-independent checks of the frozen candidate scene tools."""
from copy import deepcopy
from fractions import Fraction as F
import json
import xml.etree.ElementTree as ET

from geometry import region, rectangle, region_dimension
from visual import (INFINITY, SceneError, evaluate_reader, evaluate_scene,
                    parse_svg, read_svg, region_contains, render_svg,
                    scene_regions, triangulate, union_area)


def run():
    checks = []

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        checks.append(name)

    base = {
        "marks": [
            {"id": "m1", "owner": "alpha", "pieces": [{"kind": "rect", "bounds": [0, 0, 2, 2]}]},
            {"id": "m2", "owner": "beta", "pieces": [{"kind": "rect", "bounds": [1, 1, 3, 3]}]},
            {"id": "m3", "owner": "gamma", "pieces": [{"kind": "segment", "from": ["1/3", -1], "to": ["1/3", 4]}]},
        ],
        "reader": ["ge", ["dimension", ["common", "selected"]], 0],
        "witness_points": [{"id": "decoration", "label": "decorative dot", "at": ["3/2", "3/2"]}],
    }
    svg = render_svg(base)
    parsed = parse_svg(svg)
    check("exact_visible_svg_geometry_roundtrip", scene_regions(parsed) == scene_regions(base))
    check("visible_reader_roundtrip", parsed["reader"] == base["reader"])
    check("nonempty_intersection_read", read_svg(svg, ["alpha", "beta"]) is True)
    check("empty_intersection_read", read_svg(svg, ["beta", "gamma"]) is False)
    check("empty_selected_common_is_plane", read_svg(svg, []) is True)
    check("decorations_not_recovered_as_owner_marks", len(parsed["marks"]) == 3)
    check("visible_witness_coordinate_and_label_roundtrip",
          [(w["at"], w["label"]) for w in parsed["witness_points"]] ==
          [(["3/2", "3/2"], "decorative dot")])
    witness_root = ET.fromstring(svg)
    for element in witness_root.iter():
        if element.get("class") == "witness-label":
            element.text = "changed visible text"
            element.set("data-label", "ignored annotation")
    witness_changed = ET.tostring(witness_root, encoding="unicode")
    check("witness_label_comes_from_visible_text",
          parse_svg(witness_changed)["witness_points"][0]["label"] == "changed visible text")
    check("changed_witness_label_does_not_change_boolean_reader",
          read_svg(witness_changed, ["alpha", "beta"]) == read_svg(svg, ["alpha", "beta"]))
    source_svg = render_svg(base, show_reader=False)
    check("raw_donor_export_has_no_supplied_reader", "reader-program" not in source_svg and "Reader AST:" not in source_svg)
    check("raw_donor_svg_accepts_external_candidate_reader",
          evaluate_scene(parse_svg(source_svg, reader=base["reader"]), ["alpha", "beta"]))
    long_title = "A deliberately long title checks that ordinary mathematical exposition wraps without moving any native geometric coordinates. " * 3
    wrapped_svg = render_svg(base, title=long_title)
    wrapped_root = ET.fromstring(wrapped_svg)
    title_element = next(e for e in wrapped_root.iter() if e.get("class") == "figure-title")
    check("long_title_wraps_into_visible_lines", len(list(title_element)) > 1)
    check("title_wrapping_preserves_mathematical_geometry", scene_regions(parse_svg(wrapped_svg)) == scene_regions(base))

    root = ET.fromstring(svg)
    for element in root.iter():
        if element.get("class") == "owner-label" and element.text == "alpha":
            element.text = "renamed"
    relabelled = ET.tostring(root, encoding="unicode")
    check("owner_is_recovered_from_visible_text", "renamed" in scene_regions(parse_svg(relabelled)) and "alpha" not in scene_regions(parse_svg(relabelled)))
    bad = svg.replace('class="owner-label"', 'class="hidden-owner"', 1)
    try:
        parse_svg(bad)
    except SceneError:
        check("missing_visible_owner_is_rejected", True)
    else:
        raise AssertionError("missing owner accepted")

    a, b = region(rectangle(0, 0, 2, 2)), region(rectangle(1, 1, 3, 3))
    check("exact_union_area_inclusion_exclusion", union_area(a+b) == 7)
    check("area_reader", evaluate_reader(["eq", ["area", ["union", "selected"]], 7], [a, b]))
    check("span_readers", evaluate_reader(["and", ["eq", ["span_x", ["union", "selected"]], 3], ["eq", ["span_y", ["union", "selected"]], 3]], [a, b]))
    check("full_plane_area_is_infinite", evaluate_reader(["area", ["common", "selected"]], []) is INFINITY)
    check("infinite_scalar_comparison", evaluate_reader(["gt", ["area", ["common", "selected"]], 1000000], []))
    check("all_pairs_environment", evaluate_reader(["all_pairs", ["intersects", ["first", "pair"], ["last", "pair"]]], [a, b]))
    check("any_pairs_vacuity", not evaluate_reader(["any_pairs", True], [a]))
    check("all_marks_environment", evaluate_reader(["all_marks", ["eq", ["dimension", ["first", "one"]], 2]], [a, b]))
    check("any_marks_and_explicit_list", evaluate_reader(["any_marks", "selected", ["gt", ["area", ["first", "one"]], 0]], [(), a]))
    check("len_reader", evaluate_reader(["eq", ["len", "selected"], 2], [a, b]))
    check("hull_reader", evaluate_reader(["gt", ["area", ["hull", ["union", "selected"]]], 7], [a, b]))
    check("contact_graph_connected", evaluate_reader(["connected", "selected"], [a, b]))
    check("empty_contact_graph_not_connected", not evaluate_reader(["connected", "selected"], []))
    check("axis_projection", evaluate_reader(["eq", ["dimension", ["project_x", ["union", "selected"]]], 1], [a, b]))
    check("projection_preserves_gap", not evaluate_reader(["intersects", ["project_x", ["first", "selected"]], ["project_x", ["last", "selected"]]], [region(rectangle(-3, 0, -2, 1)), region(rectangle(2, 0, 3, 1))]))
    check("dimension_drop_touch", evaluate_reader(["touches", ["first", "selected"], ["last", "selected"]], [a, region(rectangle(2, 0, 4, 2))]))
    check("positive_area_overlap_not_touch", not evaluate_reader(["touches", ["first", "selected"], ["last", "selected"]], [a, b]))

    disconnected = region(rectangle(0, 0, 1, 1), rectangle(2, 0, 3, 1))
    check("containment_does_not_only_test_vertices", not region_contains(disconnected, region(rectangle(0, 0, 3, 1))))
    check("segment_coverage_gap_rejected", not region_contains(disconnected, region([(0, F(1, 2)), (3, F(1, 2))])))
    check("joined_segments_cover_segment", region_contains(region([(0, 0), (1, 0)], [(1, 0), (2, 0)]), region([(0, 0), (2, 0)])))
    check("point_coverage", region_contains(a, region([(1, 1)])) and not region_contains(a, region([(4, 1)])))
    concave = [[0, 0], [2, 0], [2, 1], [1, 1], [1, 2], [0, 2]]
    cut = triangulate(concave)
    check("concave_polygon_area", union_area(cut) == 3)
    check("concave_polygon_gap_preserved", not region_contains(cut, region([(F(3, 2), F(3, 2))])))
    concave_scene = {"marks": [{"id": "p", "owner": "polygon", "pieces": [{"kind": "polygon", "vertices": concave}]}],
                     "reader": ["eq", ["area", ["union", "selected"]], 3]}
    check("concave_svg_roundtrip", read_svg(render_svg(concave_scene), ["polygon"]))
    try:
        triangulate([[0, 0], [2, 2], [0, 2], [2, 0]])
    except SceneError:
        check("self_crossing_polygon_rejected", True)
    else:
        raise AssertionError("self-crossing polygon accepted")

    repeated = deepcopy(base)
    repeated["marks"].append({"id": "extra", "owner": "alpha", "pieces": [{"kind": "point", "at": [10, 10]}]})
    check("multiple_marks_per_owner_aggregate", evaluate_scene(repeated, ["alpha"], ["eq", ["span_x", ["first", "selected"]], 10]))
    moved = deepcopy(base)
    moved["marks"][1]["pieces"][0]["bounds"] = [4, 4, 6, 6]
    check("geometry_change_with_fixed_names_changes_reading", evaluate_scene(base, ["alpha", "beta"]) and not read_svg(render_svg(moved), ["alpha", "beta"]))
    check("scalar_boolean_operations", evaluate_reader(["and", ["not", False], ["or", False, True], ["lt", 1, 2], ["le", 2, 2]], []))
    return {"passed": len(checks), "checks": checks}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
