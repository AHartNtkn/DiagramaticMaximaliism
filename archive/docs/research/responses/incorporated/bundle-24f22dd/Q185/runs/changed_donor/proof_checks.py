#!/usr/bin/env python3
"""Post-construction checks of the proposed meanings, without private material."""
import json
import sys
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))
from geometry import contains_region_point, encode_region, intersect_all, point, region_dimension
from source import native_interval_answer, observe, source_check
from visual import parse_svg, read_bool, scene_regions

CORNERS = ((1, 1), (-1, 1), (-1, -1), (1, -1))
CANONICAL = ((0, 1, 1, 1), (0, 0, 1, 1), (0, 0, 0, 1), (0, 0, 0, 0))
IDS = tuple(f"C{i}" for i in range(4))
ASSIGNMENTS = tuple(product((0, 1), repeat=4))
QUERIES = tuple(q for n in range(1, 5) for q in combinations(range(4), n))


def native_holds(bits, index):
    left, right = ((0, 1), (1, 2), (2, 3), (3, 0))[index]
    return bits[left] ^ bits[right] == (1 if index == 3 else 0)


def main():
    invocation = json.loads((OUT / "invocation.json").read_text())
    packet = json.loads(Path(invocation["native_path"]).read_text())
    expected_formulas = [
        ["eq", ["mod", ["add", ["var", f"x{i}"], ["var", f"x{(i + 1) % 4}"]], 2], int(i == 3)]
        for i in range(4)
    ]
    assert [item["formula"] for item in packet["items"]] == expected_formulas
    assert list(packet["variables"]) == ["x0", "x1", "x2", "x3"]
    assert all(v == [0, 1] for v in packet["variables"].values())
    for j, bits in enumerate(CANONICAL):
        assert [native_holds(bits, i) for i in range(4)] == [i != j for i in range(4)]
    assert all(sum(not native_holds(bits, i) for i in range(4)) % 2 == 1 for bits in ASSIGNMENTS)
    donor = json.loads(Path(invocation["donor_path"]).read_text())
    source_alternatives = donor["learned_feature_record"]["retained"]
    results = {}
    for candidate_id in (1, 2):
        stem = f"candidate{candidate_id}_v0"
        scene = parse_svg(OUT / "submissions" / (stem + ".svg"))
        regions = scene_regions(scene)
        receipt = json.loads((OUT / "submissions" / (stem + "-receipt.json")).read_text())
        assert receipt["accepted"] and receipt["donor_check"]["fits"]
        for i, owner in enumerate(IDS):
            assert contains_region_point(regions[owner], (0, 0))
            for j, corner in enumerate(CORNERS):
                assert contains_region_point(regions[owner], corner) == (i != j)
        rows = []
        for indices in QUERIES:
            query = [IDS[i] for i in indices]
            common = intersect_all(regions[owner] for owner in query)
            native_witnesses = [bits for bits in ASSIGNMENTS if all(native_holds(bits, i) for i in indices)]
            eligible = [j for j, corner in enumerate(CORNERS) if contains_region_point(common, corner)]
            assert eligible == [j for j in range(4) if j not in indices]
            dimension = region_dimension(common)
            assert read_bool(scene, query) == bool(native_witnesses) == (dimension > 0)
            assert bool(eligible) == bool(native_witnesses)
            extracted = None
            if eligible:
                extracted = CANONICAL[eligible[0]]
                assert all(native_holds(extracted, i) for i in indices)
                assert contains_region_point(common, tuple(Fraction(c, 2) for c in CORNERS[eligible[0]]))
            else:
                assert common == ((point(0, 0),),)
            rows.append({
                "query": query,
                "native_witness_count": len(native_witnesses),
                "common_dimension": dimension,
                "eligible_corner_indices": eligible,
                "extracted_native_assignment": extracted,
                "reader_answer": read_bool(scene, query),
                "exact_intersection": encode_region(common),
            })
        alternative_results = [{"reader": r, "full_target_answer": read_bool(scene, IDS, r)} for r in source_alternatives]
        assert [r["full_target_answer"] for r in alternative_results] == [False, False, False, True, True, True]
        moved = parse_svg(OUT / "submissions" / (stem + "-rearranged.svg"))
        ablation = receipt["geometry_ablation"]
        ablated_query = ablation["query"]
        assert read_bool(moved, ablated_query) == ablation["rearranged_reading"]
        assert read_bool(scene, ablated_query) == ablation["native_answer"]
        moved_regions = scene_regions(moved)
        results[stem] = {
            "checked_svg": stem + ".svg",
            "corner_native_incidence_checks": 16,
            "nonempty_subsets": len(rows),
            "query_checks": rows,
            "source_retained_alternatives_on_full_target": alternative_results,
            "ablation_exact_common_intersection": encode_region(intersect_all(moved_regions[o] for o in ablated_query)),
        }
    reader = parse_svg(OUT / "submissions" / "candidate1_v0.svg")["reader"]
    closed_check = source_check(reader, strict=False)
    assert not closed_check["fits"]
    boundary = ((0, 1), (1, 2))
    boundary_result = {
        "intervals": boundary,
        "strict_native": native_interval_answer(boundary, strict=True),
        "closed_native": native_interval_answer(boundary, strict=False),
        "this_reader": observe(reader, boundary),
    }
    assert boundary_result == {"intervals": boundary, "strict_native": False, "closed_native": True, "this_reader": False}
    report = {
        "role": "Post-construction verification of runtime-proposed meanings; no private checker was read",
        "native_assignments_checked": len(ASSIGNMENTS),
        "all_have_odd_nonzero_violation_count": True,
        "canonical_one_violation_assignments": CANONICAL,
        "candidates": results,
        "same_reader_against_closed_source": closed_check,
        "same_geometry_different_boundary_law": boundary_result,
        "all_assertions_passed": True,
    }
    destination = OUT / "proof_checks.json"
    destination.write_text(json.dumps(report, indent=2, default=str) + "\n")
    print(json.dumps({"all_assertions_passed": True, "report": str(destination), "candidates": len(results), "native_assignments": len(ASSIGNMENTS)}, indent=2))


if __name__ == "__main__":
    main()
