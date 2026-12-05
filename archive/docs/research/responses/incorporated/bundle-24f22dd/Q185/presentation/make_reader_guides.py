#!/usr/bin/env python3
"""Post-trial presentation only; never modifies trial or frozen resources.

Read the already selected exact SVGs, verify their coordinates against their
submitted scene files, and isolate the strict-donor triangles in small panels.
The final panel overlays the same four primitives and highlights their exact
computed common point.  This is a reader guide added after the blind trial,
not a new candidate, a native-assignment annotation, or new designer evidence.

Run from any directory:
    python3 presentation/make_reader_guides.py
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

from geometry import encode_region, intersect_all, region_dimension
from visual import PALETTE, parse_svg, scene_regions


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def primitive_signature(piece):
    kind = piece["kind"]
    q = lambda value: str(Fraction(value))
    if kind == "point":
        return {"kind": kind, "at": [q(v) for v in piece["at"]]}
    if kind == "segment":
        return {"kind": kind, "from": [q(v) for v in piece["from"]], "to": [q(v) for v in piece["to"]]}
    if kind == "rect":
        return {"kind": kind, "bounds": [q(v) for v in piece["bounds"]]}
    return {"kind": kind, "vertices": [[q(v) for v in p] for p in piece["vertices"]]}


def scene_signature(scene):
    return [{"owner": mark["owner"],
             "pieces": [primitive_signature(piece) for piece in mark["pieces"]]}
            for mark in scene["marks"]]


def selected_files(mode):
    selection_path = BASE / "runs" / mode / "selection.json"
    selection = json.loads(selection_path.read_text())
    # Use only the recorded filename, so an extracted package is portable.
    candidate = selection_path.parent / "submissions" / Path(selection["selected_candidate"]).name
    receipt = selection_path.parent / "submissions" / Path(selection["selected_receipt"]).name
    return selection_path, candidate, candidate.with_suffix(".svg"), receipt


def exact_float(value):
    q = Fraction(value)
    result = float(q)
    if Fraction(result) != q:
        raise AssertionError("This presentation requires exactly representable source coordinates")
    return result


def plot_triangle(axis, vertices, color, *, alpha, linewidth, linestyle="solid"):
    # No coordinate transformation or target reinterpretation occurs here.
    xy = [(exact_float(x), exact_float(y)) for x, y in vertices]
    axis.add_patch(Polygon(xy, closed=True, facecolor=color, edgecolor="none", alpha=alpha, zorder=2))
    axis.add_patch(Polygon(xy, closed=True, facecolor="none", edgecolor=color,
                           linewidth=linewidth, linestyle=linestyle, zorder=3))
    return xy


def format_axis(axis, vertices):
    xs = [exact_float(p[0]) for p in vertices]
    ys = [exact_float(p[1]) for p in vertices]
    span = max(max(xs)-min(xs), max(ys)-min(ys), 1)
    axis.set_xlim(min(xs)-0.18*span, max(xs)+0.18*span)
    axis.set_ylim(min(ys)-0.18*span, max(ys)+0.18*span)
    axis.set_aspect("equal", adjustable="box")
    axis.set_xticks(sorted(set(xs + [0.0])))
    axis.set_yticks(sorted(set(ys + [0.0])))
    axis.tick_params(labelsize=9, colors="#475569")
    axis.grid(color="#e2e8f0", linewidth=.65, zorder=0)
    axis.axhline(0, color="#cbd5e1", linewidth=.75, zorder=0)
    axis.axvline(0, color="#cbd5e1", linewidth=.75, zorder=0)
    for spine in axis.spines.values():
        spine.set_color("#cbd5e1")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = BASE / "method_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    protected = [manifest_path] + [BASE / name for name in manifest["files"]]
    selected = {mode: selected_files(mode) for mode in ("donor", "changed_donor")}
    protected.extend(path for paths in selected.values() for path in paths)
    before = {str(path.relative_to(BASE)): digest(path) for path in protected}
    for name, expected in manifest["files"].items():
        assert before[name] == expected, ("Frozen resource changed", name)

    extracted, source_records = {}, {}
    for mode, (selection, candidate, svg, receipt_path) in selected.items():
        submitted = json.loads(candidate.read_text())
        from_svg = parse_svg(svg)
        assert scene_signature(from_svg) == scene_signature(submitted)
        assert from_svg["reader"] == submitted["reader"]
        assert not from_svg.get("witness_points")
        assert not submitted.get("witness_points")
        receipt = json.loads(receipt_path.read_text())
        assert receipt["accepted"] is True
        extracted[mode] = from_svg
        source_records[mode] = {
            "selection": str(selection.relative_to(BASE)),
            "submitted_scene": str(candidate.relative_to(BASE)),
            "authoritative_svg": str(svg.relative_to(BASE)),
            "receipt": str(receipt_path.relative_to(BASE)),
            "svg_sha256": digest(svg),
            "all_primitive_coordinates_equal_submitted_scene": True,
            "reader_equals_submitted_reader": True,
            "native_assignment_decorations": 0,
            "extracted_owned_primitives": scene_signature(from_svg),
        }

    strict = extracted["changed_donor"]
    marks = strict["marks"]
    assert len(marks) == 4
    assert all(len(mark["pieces"]) == 1 and mark["pieces"][0]["kind"] == "polygon"
               and len(mark["pieces"][0]["vertices"]) == 3 for mark in marks)
    owners = [mark["owner"] for mark in marks]
    triangles = [mark["pieces"][0]["vertices"] for mark in marks]
    all_vertices = [p for vertices in triangles for p in vertices]
    regions = scene_regions(strict)
    common = intersect_all(regions[owner] for owner in owners)
    assert region_dimension(common) == 0 and len(common) == 1 and len(common[0]) == 1
    common_point = common[0][0]

    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.hashsalt": "Q185-post-trial-reader-guide-v1"})
    figure = plt.figure(figsize=(13.6, 7.8), dpi=180, facecolor="white")
    grid = figure.add_gridspec(2, 3, width_ratios=(1, 1, 2.05),
                              left=.055, right=.965, bottom=.20, top=.79,
                              wspace=.32, hspace=.53)
    small_axes = [figure.add_subplot(grid[0, 0]), figure.add_subplot(grid[0, 1]),
                  figure.add_subplot(grid[1, 0]), figure.add_subplot(grid[1, 1])]
    plotted = []
    for index, (axis, owner, vertices) in enumerate(zip(small_axes, owners, triangles)):
        xy = plot_triangle(axis, vertices, PALETTE[index], alpha=.20, linewidth=2.5)
        assert [[str(Fraction(x)), str(Fraction(y))] for x, y in xy] == [
            [str(Fraction(x)), str(Fraction(y))] for x, y in vertices]
        plotted.append({"owner": owner, "vertices": [[str(Fraction(x)), str(Fraction(y))] for x, y in vertices]})
        format_axis(axis, all_vertices)
        axis.set_title(owner + " — filled triangle", fontsize=11, weight="bold", color=PALETTE[index], pad=9)

    overlay = figure.add_subplot(grid[:, 2])
    # Different stroke widths distinguish coincident centre lines; vertices
    # and polygon boundaries remain exactly those extracted from the SVG.
    for index, vertices in enumerate(triangles):
        plot_triangle(overlay, vertices, PALETTE[index], alpha=.075,
                      linewidth=4.1-.75*index, linestyle=("solid", "dashed", "solid", "dotted")[index])
    format_axis(overlay, all_vertices)
    overlay.set_title("All four, at their original coordinates", fontsize=12, weight="bold", color="#0f172a", pad=13)
    cx, cy = (exact_float(v) for v in common_point)
    overlay.plot(cx, cy, marker="o", markersize=8.5, markerfacecolor="#0f172a",
                 markeredgecolor="white", markeredgewidth=1.1, zorder=7)
    coordinate_text = "(" + ", ".join(str(v) for v in common_point) + ")"
    overlay.text(.5, -.13, "Common intersection: {" + coordinate_text + "}\nA point has dimension 0.",
                 transform=overlay.transAxes, ha="center", va="top", fontsize=11, color="#0f172a")

    figure.text(.055, .945, "Post-trial reader guide", fontsize=20, weight="bold", color="#0f172a")
    figure.text(.055, .895, "Four owned triangles, separated for inspection", fontsize=15, color="#334155")
    figure.text(.055, .846, "Small panels isolate existing marks. The large panel overlays the same four triangles.",
                fontsize=10.5, color="#475569")
    figure.text(.055, .092,
                "Added after the blind test solely to disambiguate coincident ink. No new evidence was supplied to the designers.",
                fontsize=9.3, color="#475569")
    figure.text(.055, .058,
                "The original exact checked SVG remains authoritative. The black point highlights its computed intersection; it is not a native assignment.",
                fontsize=9.3, color="#475569")

    png_path = OUT / "strict_triangle_reader_guide.png"
    svg_path = OUT / "strict_triangle_reader_guide.svg"
    figure.savefig(png_path, facecolor="white", dpi=180, metadata={"Software": "Q185 post-trial reader guide"})
    figure.savefig(svg_path, facecolor="white", metadata={"Date": None, "Creator": "Q185 post-trial reader guide"})
    plt.close(figure)

    after = {str(path.relative_to(BASE)): digest(path) for path in protected}
    assert before == after
    report = {
        "stage": "post-trial presentation only",
        "purpose": "Disambiguate coincident ink in the already selected strict-donor drawing",
        "new_target_proposal": False,
        "new_evidence_supplied_to_designers": False,
        "original_checked_svgs_remain_authoritative": True,
        "frozen_resources_unchanged": True,
        "selected_scenes_svgs_receipts_and_selections_unchanged": True,
        "source_records": source_records,
        "guide_panels": {
            "individual_panels": plotted,
            "overlay_uses_the_same_vertices": True,
            "all_plotted_source_coordinates_exactly_representable_as_binary_floats": True,
            "derived_common_intersection": encode_region(common),
            "derived_common_intersection_dimension": region_dimension(common),
            "point_highlight_is_geometric_only": True,
            "native_assignment_decorations": 0,
        },
        "outputs": {str(path.relative_to(BASE)): digest(path) for path in (png_path, svg_path, Path(__file__))},
        "protected_file_hashes_before_and_after": before,
    }
    (OUT / "presentation_checks.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"generated": [str(png_path), str(svg_path)],
                      "exact_extraction_verified_for": list(source_records),
                      "protected_files_unchanged": len(before),
                      "common_intersection_dimension": region_dimension(common)}, indent=2))


if __name__ == "__main__":
    main()
