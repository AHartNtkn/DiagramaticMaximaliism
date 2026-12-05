#!/usr/bin/env python3
"""Post-trial constructor extracted from two already completed blind outputs.

This is NOT a frozen proposer resource and does not claim another blind success.
Its recognizable native domain is four predicates whose four triples are
satisfiable and whose full conjunction is unsatisfiable.  All figures reuse
the selected trial coordinates, with native owners renamed by input order.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path

from geometry import contains_region_point, encode_region, intersect_all, point, region_dimension
from native import Native, evaluate as native_evaluate
from verify import frozen_check, verify
from visual import read_bool, scene_regions

BASE = Path(__file__).resolve().parent
TAGS = {"post_trial_derived_family": True, "blind_invention_success": False}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class FamilyConditionError(ValueError):
    def __init__(self, certificate):
        self.certificate = certificate
        super().__init__(certificate["reason"])


def recognize(model):
    """Exactly four triple queries and one full query, each returning witnesses."""
    if len(model.items) != 4:
        raise FamilyConditionError({**TAGS, "eligible": False,
                                    "reason": "Exactly four native predicates are required",
                                    "item_count": len(model.items), "condition_queries": []})
    owners = model.items
    triples, chosen = [], []
    for omitted in range(4):
        query = tuple(owner for i, owner in enumerate(owners) if i != omitted)
        witnesses = model.witnesses(query)
        triples.append({"omitted_owner": owners[omitted], "query": list(query),
                        "satisfiable": bool(witnesses), "witness_count": len(witnesses),
                        "first_witness": witnesses[0] if witnesses else None})
        chosen.append(witnesses[0] if witnesses else None)
    full_witnesses = model.witnesses(owners)
    full = {"query": list(owners), "satisfiable": bool(full_witnesses),
            "witness_count": len(full_witnesses),
            "first_witness": full_witnesses[0] if full_witnesses else None}
    eligible = all(row["satisfiable"] for row in triples) and not full["satisfiable"]
    condition = {**TAGS, "eligible": eligible, "native_condition_query_count": 5,
                 "condition_queries": triples + [full],
                 "condition": "Every triple is satisfiable and the full four-predicate conjunction is unsatisfiable"}
    if not eligible:
        condition["reason"] = ("Full family is satisfiable" if full["satisfiable"] else
                               "At least one triple is unsatisfiable")
        raise FamilyConditionError(condition)
    for omitted, witness in enumerate(chosen):
        profile = tuple(bool(native_evaluate(model.formula[owner], witness)) for owner in owners)
        assert profile == tuple(i != omitted for i in range(4))
    assert len({tuple(w[name] for name in model.variables) for w in chosen}) == 4
    return condition, chosen


def construct(owners, law):
    """The post-trial templates, not a mechanism used by the blind designers."""
    if len(owners) != 4 or len(set(owners)) != 4:
        raise ValueError("Four distinct owners required")
    if law == "closed":
        reference = [(0, 0), (4, 0), (2, 4), (2, 1)]
        pieces = [
            [{"kind": "polygon", "vertices": [[4, 0], [2, 4], [2, 1]]}],
            [{"kind": "polygon", "vertices": [[0, 0], [2, 4], [2, 1]]}],
            [{"kind": "polygon", "vertices": [[0, 0], [4, 0], [2, 1]]}],
            [{"kind": "segment", "from": [0, 0], "to": [4, 0]},
             {"kind": "segment", "from": [4, 0], "to": [2, 4]},
             {"kind": "segment", "from": [2, 4], "to": [0, 0]}],
        ]
        reader = ["ge", ["dimension", ["common", "selected"]], 0]
    elif law == "strict":
        reference = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
        pieces = [[{"kind": "polygon", "vertices": [list(reference[j]) for j in range(4) if j != i]}]
                  for i in range(4)]
        reader = ["gt", ["dimension", ["common", "selected"]], 0]
    else:
        raise ValueError("Law must be closed or strict")
    scene = {**TAGS, "marks": [{"id": f"derived_owner_{i}", "owner": owner, "pieces": pieces[i]}
                               for i, owner in enumerate(owners)], "reader": reader}
    return scene, tuple(point(p) for p in reference)


def native_certificate(model, scene, reference, condition, witnesses, law):
    owners = model.items
    regions = scene_regions(scene)
    incidence = []
    for omitted, (location, witness) in enumerate(zip(reference, witnesses)):
        native_profile = {owner: bool(native_evaluate(model.formula[owner], witness)) for owner in owners}
        geometric_profile = {owner: contains_region_point(regions[owner], location) for owner in owners}
        expected = {owner: i != omitted for i, owner in enumerate(owners)}
        assert native_profile == geometric_profile == expected
        incidence.append({"omitted_owner": owners[omitted], "native_witness": witness,
                          "reference_point": [str(x) for x in location],
                          "native_satisfaction": native_profile,
                          "geometric_membership": geometric_profile})
    query_records = []
    # Include the empty query as a theorem convention; the frozen service's
    # admitted query set consists of the fifteen nonempty subsets.
    for query in ((),) + model.queries:
        common = intersect_all(regions[owner] for owner in query)
        native_witnesses = model.witnesses(query)
        native_answer = bool(native_witnesses)
        geometric_answer = read_bool(scene, query)
        omitted = [j for j, owner in enumerate(owners) if owner not in query]
        available = [j for j, p in enumerate(reference) if all(contains_region_point(regions[owner], p) for owner in query)]
        assert omitted == available
        assert native_answer == geometric_answer == (len(query) < 4)
        extracted = witnesses[available[0]] if available else None
        if extracted is not None:
            assert all(bool(native_evaluate(model.formula[owner], extracted)) for owner in query)
        query_records.append({"query": list(query), "native_answer": native_answer,
                              "all_native_witnesses": list(native_witnesses),
                              "exact_common_geometry": encode_region(common),
                              "geometric_dimension": region_dimension(common),
                              "geometric_reader_answer": geometric_answer,
                              "available_reference_indices": available,
                              "extracted_native_witness": extracted})
    full_geometry = intersect_all(regions[owner] for owner in owners)
    if law == "closed":
        assert full_geometry == ()
    else:
        assert full_geometry == ((point(0, 0),),)
    all_assignments = [{"assignment": assignment,
                        "satisfaction": {owner: bool(native_evaluate(model.formula[owner], assignment))
                                         for owner in owners}} for assignment in model.assignments]
    return {**TAGS, "law": law, "native_condition": condition,
            "owner_order": list(owners), "native_variables": model.packet["variables"],
            "native_predicates": model.packet["items"],
            "complete_native_truth_table": all_assignments,
            "reference_point_witness_incidence": incidence,
            "query_certificates": query_records,
            "native_subsets_certified_including_empty": len(query_records),
            "full_common_geometry": encode_region(full_geometry),
            "native_assignment_decorations_in_scene": 0,
            "interpretation_scope": "Existence of a simultaneous witness for each selected predicate family; arbitrary geometric points are not native assignments",
            "claim_limit": "The constructor is proved for its recognized native family; it was extracted after the trial and gives no completeness guarantee for the frozen learned proposer"}


def derive(native_path, law, output_directory):
    native_path = Path(native_path).resolve()
    output_directory = Path(output_directory).resolve()
    for protected in (BASE / "runs", BASE / "target", BASE / "donor"):
        if output_directory == protected or protected in output_directory.parents:
            raise ValueError("Derived output must not be written into trial, author, or frozen donor directories")
    packet = json.loads(native_path.read_text())
    model = Native(packet)
    condition, witnesses = recognize(model)
    state = frozen_check(BASE)
    if not state.get("frozen") or not state.get("unchanged"):
        raise ValueError("The committed frozen verifier must remain available and unchanged")
    scene, reference = construct(model.items, law)
    certificate = native_certificate(model, scene, reference, condition, witnesses, law)
    output_directory.mkdir(parents=True, exist_ok=True)
    scene_path = output_directory / "scene.json"
    scene_path.write_text(json.dumps(scene, indent=2) + "\n")
    verifier_native_path = native_path
    normalization = None
    if "title" not in packet:
        # The native evaluator does not require a title, but the frozen SVG
        # exporter does.  Add only a presentation title to a new local copy.
        verifier_native_path = output_directory / "native_for_export.json"
        verifier_native_path.write_text(json.dumps({**packet, "title": "Recognized four-predicate family"}, indent=2) + "\n")
        normalization = {"added_presentation_title": True, "native_formulas_and_domains_unchanged": True}
    receipt_path = output_directory / "verification.json"
    receipt = verify(verifier_native_path, scene_path, source_mode=law, output=receipt_path)
    if not receipt.get("accepted"):
        # The verifier can return early on failures; always retain the result.
        receipt_path.write_text(json.dumps(receipt, indent=2, default=str) + "\n")
        raise AssertionError({"derived_constructor_validation_failure": receipt})
    assert receipt["native_subsets_checked"] == 15 and receipt["svg_ordered_queries_checked"] == 64
    certificate.update({"source_native_file": str(native_path), "source_native_sha256": digest(native_path),
                        "scene_sha256": digest(scene_path), "svg_sha256": digest(scene_path.with_suffix(".svg")),
                        "frozen_verification_receipt": receipt_path.name,
                        "frozen_verification_receipt_sha256": digest(receipt_path),
                        "presentation_only_native_normalization": normalization,
                        "frozen_verifier_accepted": True,
                        "native_subsets_checked_by_frozen_verifier": receipt["native_subsets_checked"],
                        "ordered_queries_checked_by_frozen_verifier_and_svg_reader": receipt["svg_ordered_queries_checked"]})
    certificate_path = output_directory / "native_certificate.json"
    certificate_path.write_text(json.dumps(certificate, indent=2, default=str) + "\n")
    return {**TAGS, "law": law, "accepted": True, "scene": str(scene_path),
            "svg": str(scene_path.with_suffix(".svg")), "certificate": str(certificate_path),
            "native_condition_queries": 5, "native_subsets_verified": 15,
            "ordered_queries_verified": 64, "donor_observations_verified": receipt["donor_check"]["tested"]}


def _scene_shape_signature(scene):
    return {"marks": [{"owner": m["owner"], "pieces": m["pieces"]} for m in scene["marks"]],
            "reader": scene["reader"]}


def run_demos():
    manifest = json.loads((BASE / "method_manifest.json").read_text())
    protected = [BASE / "method_manifest.json", BASE / "target" / "commitment.json"]
    protected += [BASE / name for name in manifest["files"]]
    protected += list((BASE / "target" / "public").glob("*"))
    protected += [p for p in (BASE / "runs").rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    before = {str(path.relative_to(BASE)): digest(path) for path in protected if path.is_file()}
    primary = BASE / "target" / "public" / "primary.json"
    changed = BASE / "target" / "public" / "changed.json"
    output = BASE / "derived"
    results = [derive(primary, law, output / ("primary_" + law)) for law in ("closed", "strict")]
    # Establish provenance: the derived templates are exactly the chosen
    # drawings, up to irrelevant mark IDs and generic native-owner names.
    selected_matches = {}
    for law, mode in (("closed", "donor"), ("strict", "changed_donor")):
        selection = json.loads((BASE / "runs" / mode / "selection.json").read_text())
        selected_path = BASE / "runs" / mode / "submissions" / Path(selection["selected_candidate"]).name
        actual = json.loads(selected_path.read_text())
        produced = json.loads((output / ("primary_" + law) / "scene.json").read_text())
        assert _scene_shape_signature(actual) == _scene_shape_signature(produced)
        selected_matches[law] = {"same_selected_coordinates_primitive_kinds_and_reader": True,
                                 "selected_scene": str(selected_path.relative_to(BASE)),
                                 "selected_scene_sha256": digest(selected_path)}
    rejections = []
    for law in ("closed", "strict"):
        rejected_directory = output / ("changed_" + law)
        try:
            derive(changed, law, rejected_directory)
        except FamilyConditionError as error:
            assert error.certificate["reason"] == "Full family is satisfiable"
            assert error.certificate["condition_queries"][-1]["satisfiable"]
            assert not (rejected_directory / "scene.svg").exists()
            rejections.append({**TAGS, "law": law, "rejected_before_drawing": True,
                               "native_sha256": digest(changed), "condition_failure": error.certificate})
        else:
            raise AssertionError("Constructor admitted a satisfiable full family")
    (output / "changed_native_rejection.json").write_text(json.dumps(rejections, indent=2) + "\n")
    after = {name: digest(BASE / name) for name in before}
    assert before == after
    report = {**TAGS, "construction_origin": "Extracted from completed blind outputs after the trial",
              "claimed_reach": "Recognized four-predicate minimal unsatisfiable families",
              "frozen_learned_proposer_guaranteed_to_find_this": False,
              "primary_runs": results, "selected_output_provenance": selected_matches,
              "changed_native_rejected_under_both_laws": True,
              "protected_files_unchanged": len(before), "protected_sha256_before_and_after": before}
    (output / "demo_checks.json").write_text(json.dumps(report, indent=2) + "\n")
    return {key: value for key, value in report.items() if key != "protected_sha256_before_and_after"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("native", nargs="?", type=Path)
    parser.add_argument("--law", choices=("closed", "strict"), default="closed")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--demo", action="store_true")
    arguments = parser.parse_args()
    try:
        if arguments.demo:
            result = run_demos()
        else:
            if arguments.native is None:
                parser.error("A native packet is required unless --demo is used")
            destination = arguments.out or BASE / "derived" / (arguments.native.stem + "_" + arguments.law)
            result = derive(arguments.native, arguments.law, destination)
        print(json.dumps(result, indent=2, default=str))
    except FamilyConditionError as error:
        print(json.dumps(error.certificate, indent=2, default=str))
        raise SystemExit(2)
