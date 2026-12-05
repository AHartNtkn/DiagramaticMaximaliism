#!/usr/bin/env python3
"""Concrete pre-freeze integration checks, with no heldout native subject.

The temporary fixture is only a three-column, two-row Boolean table written
in the generic native expression grammar.  It is not a proposed mathematical
application or a target chosen for the demonstration.  Temporary native data,
scenes, SVGs, and PNGs are removed when the check finishes.
"""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from rasterize import rasterize
from verify import verify
from visual import parse_svg, read_bool, render_svg


def run():
    checks = []

    def check(name, condition, evidence=None):
        if not condition:
            raise AssertionError({"check": name, "evidence": evidence})
        record = {"name": name}
        if evidence is not None:
            record["evidence"] = evidence
        checks.append(record)

    # Deliberately unthemed fixture; rows are arbitrary truth vectors 110, 011.
    packet = {
        "title": "Integration fixture: an abstract two-row Boolean table",
        "variables": {"z": [0, 1, 2]},
        "items": [
            {"id": "P0", "formula": ["in", ["var", "z"], [0, 1]]},
            {"id": "P1", "formula": ["in", ["var", "z"], [1, 2]]},
        ],
        "goal": ["P0", "P1"],
    }
    scene = {
        "marks": [
            {"id": "m0", "owner": "P0", "pieces": [{"kind": "segment", "from": [0, 0], "to": [1, 0]}]},
            {"id": "m1", "owner": "P1", "pieces": [{"kind": "segment", "from": [1, 0], "to": [2, 0]}]},
        ],
        "reader": ["ge", ["dimension", ["common", "selected"]], 0],
    }

    with TemporaryDirectory(prefix="q185_method_selfcheck_") as temporary:
        directory = Path(temporary)
        native_path = directory / "abstract_native.json"
        native_path.write_text(json.dumps(packet))

        def write_scene(name, value):
            path = directory / (name + ".json")
            path.write_text(json.dumps(value))
            return path

        candidate_path = write_scene("accepted", scene)
        accepted = verify(native_path, candidate_path, source_mode="closed", allow_unfrozen=True)
        check("native_source_and_svg_acceptance", accepted.get("accepted") is True,
              {"failure": accepted.get("failure"), "details": accepted.get("details"),
               "native_ordered_queries": len(accepted.get("query_checks", [])),
               "native_subsets": accepted.get("native_subsets_checked"),
               "svg_ordered_queries": accepted.get("svg_ordered_queries_checked"),
               "donor_queries": accepted.get("donor_check", {}).get("tested")})
        check("all_native_subsets_and_ordered_visible_svg_queries_checked",
              len(accepted["query_checks"]) == accepted["svg_ordered_queries_checked"] == 4
              and accepted["native_subsets_checked"] == 3
              and all(row["native_answer"] == row["visible_answer"] for row in accepted["query_checks"]))
        parsed = parse_svg(candidate_path.with_suffix(".svg"))
        check("exported_visible_owner_and_reader_binding",
              {mark["owner"] for mark in parsed["marks"]} == {"P0", "P1"}
              and parsed["reader"] == scene["reader"]
              and read_bool(parsed, ["P0", "P1"]))

        ablation = accepted.get("geometry_ablation")
        check("geometry_ablation_finds_a_changed_inference",
              ablation is not None
              and ablation["native_answer"] != ablation["rearranged_reading"]
              and ablation["labels_and_ownership_preserved"], ablation)
        rearranged = json.loads(candidate_path.with_name("accepted-rearranged.json").read_text())
        check("ablation_export_keeps_labels_reader_and_ownership",
              [(m["id"], m["owner"]) for m in rearranged["marks"]] ==
              [(m["id"], m["owner"]) for m in scene["marks"]]
              and rearranged["reader"] == scene["reader"]
              and rearranged["marks"] != scene["marks"])

        wrong_geometry = deepcopy(scene)
        wrong_geometry["marks"][1]["pieces"][0] = {"kind": "segment", "from": [3, 0], "to": [4, 0]}
        wrong_native = verify(native_path, write_scene("wrong_native", wrong_geometry), source_mode="closed", allow_unfrozen=True)
        check("native_mismatch_is_rejected_before_export",
              wrong_native.get("accepted") is False
              and wrong_native.get("failure") == "native_visible_disagreement"
              and wrong_native["counterexample"]["query"] == ["P0", "P1"],
              {"failure": wrong_native.get("failure"), "counterexample": wrong_native.get("counterexample")})

        wrong_reader = deepcopy(scene)
        wrong_reader["reader"] = True
        wrong_donor = verify(native_path, write_scene("wrong_donor", wrong_reader), source_mode="closed", allow_unfrozen=True)
        check("native_correct_but_donor_incompatible_reader_is_rejected",
              wrong_donor.get("accepted") is False
              and wrong_donor.get("failure") == "donor_reader_disagreement",
              {"failure": wrong_donor.get("failure"), "counterexample": wrong_donor.get("counterexample")})

        annotated = deepcopy(scene)
        annotated["witness_points"] = [{"id": "annotation", "label": "z=1", "at": [1, 0]}]
        witness_rejection = verify(native_path, write_scene("forbidden_annotation", annotated), source_mode="closed", allow_unfrozen=True)
        check("primary_budget_rejects_native_witness_decorations",
              witness_rejection.get("accepted") is False
              and witness_rejection.get("failure") == "ValueError"
              and "Witness glyph budget" in witness_rejection.get("details", ""),
              {"failure": witness_rejection.get("failure"), "details": witness_rejection.get("details")})

        def png_dimensions(path):
            data = path.read_bytes()
            if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
                raise AssertionError("Rasterizer did not write a PNG")
            return struct.unpack(">II", data[16:24])

        png_path = directory / "accepted.png"
        raster_info = rasterize(candidate_path.with_suffix(".svg"), png_path,
                                title="Generic integration raster", caption="Temporary validation fixture")
        dimensions = png_dimensions(png_path)
        check("target_svg_rasterizes_to_nonempty_png",
              min(dimensions) > 100 and raster_info["owners"] == ["P0", "P1"],
              {"pixel_width": dimensions[0], "pixel_height": dimensions[1]})

        raw_source = directory / "raw_source.svg"
        render_svg(scene, raw_source, title="Generic source export without a supplied reading", show_reader=False)
        source_png = directory / "raw_source.png"
        source_info = rasterize(raw_source, source_png, title="Generic raw source raster", source_only=True)
        source_dimensions = png_dimensions(source_png)
        check("raw_source_svg_rasterizes_without_a_supplied_reader",
              min(source_dimensions) > 100 and source_info["owners"] == ["P0", "P1"],
              {"pixel_width": source_dimensions[0], "pixel_height": source_dimensions[1]})

    return {"passed": len(checks), "heldout_subject_used": False,
            "temporary_files_removed": True, "checks": checks}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, default=str))
