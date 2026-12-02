#!/usr/bin/env python3
"""Blind final holdout author. Refuses to overwrite any committed generation.

No production helpers are imported. Production bytes are read only by SHA-256.
The only interpreted source documents were SCHEMA.md, FREEZE.json, and the
original Q102-request-01.md. Run this script only in a new holdout directory.
"""
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import secrets


DEST = Path(__file__).resolve().parent
PACKAGE = DEST.parent
REQUEST = PACKAGE.parent / "upload" / "Q102-request-01.md"


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(name, value):
    path = DEST / name
    if path.exists():
        raise RuntimeError("Refusing to overwrite " + str(path))
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return sha(path)


def q(value):
    return str(Fraction(value))


def poly(terms):
    return [[q(coefficient), *powers] for powers, coefficient in sorted(terms.items()) if coefficient]


def atom(op, terms):
    return {"op": op, "poly": poly(terms)}


def branch(values):
    return [{"when": True, "value": values}]


def bundle(candidates=None, claims=None, comparisons=None):
    return {"schema": "q102.bundle/1", "candidates": candidates or [],
            "claims": claims or [], "comparisons": comparisons or [], "algebra": []}


def main():
    names = ["input-candidates.json", "input-claims.json", "expected.json", "GENERATION.json"]
    if any((DEST / name).exists() for name in names):
        raise RuntimeError("Generation is immutable; at least one commitment already exists")
    chronology = [{"event": "author_started", "utc": now()}]
    manifest = json.loads((PACKAGE / "FREEZE.json").read_text(encoding="utf-8"))
    frozen_before = {name: sha(PACKAGE / name) for name in sorted(manifest["files"])}
    if len(frozen_before) != 26 or frozen_before != manifest["files"]:
        raise RuntimeError("The public freeze manifest does not match all 26 frozen files")
    manifest_hash = sha(PACKAGE / "FREEZE.json")
    chronology.append({"event": "all_26_frozen_hashes_verified_before_generation", "utc": now()})
    seed = secrets.token_hex(32)
    rng = random.Random(int(seed, 16))
    nonce = seed[:12]
    a = rng.choice([2, 3, 5, 7])
    b = rng.choice([2, 3, 4, 5, 6, 7])
    threshold = Fraction(rng.choice([1, 2, 3]), rng.choice([5, 7, 11]))
    travel = rng.choice([2, 3, 4])
    c = rng.choice([5, 7, 11, 13])
    d = rng.choice([2, 3, 5, 7])
    e = rng.choice([Fraction(2, 3), Fraction(3, 5), Fraction(4, 7), Fraction(5, 11)])
    cap_gap = rng.choice([2, 3, 4])
    chronology.append({"event": "secrets_seed_and_constants_selected", "utc": now()})

    curved_id = "curved_" + nonce
    raised_id = "raised_" + nonce
    contract = "same_task_zero_same_x_mark_same_y_clearance_" + nonce
    accidental_id = "mark_" + nonce
    invariant_id = "nonnegative_clearance_" + nonce
    view_id = "height_" + nonce
    margin_id = "vertical_clearance_" + nonce
    infimum_id = "actual_clearance_infimum_" + nonce
    family_id = "polynomial_command_" + nonce

    candidates = []
    expected_candidates = {}
    for candidate_id, curved in [(curved_id, True), (raised_id, False)]:
        residual = poly({(0, 1): 1, (2, 0): -a}) if curved else poly({(0, 0): -b, (0, 1): 1})
        y_repair = poly({(2, 0): a}) if curved else poly({(0, 0): b})
        y_path = poly({(2,): a * travel * travel}) if curved else poly({(0,): b})
        view_repair = ([{"when": atom("<=", {(1,): 1}), "value": [[]]},
                        {"when": atom(">=", {(1,): 1}), "value": [poly({(1,): 1})]}]
                       if curved else branch([poly({(0,): b})]))
        state0 = ["0", "0" if curved else q(b)]
        state1 = ["1", q(a) if curved else q(b)]
        end = [q(travel), q(a * travel * travel) if curved else q(b)]
        boundary = [q(threshold), q(a * threshold * threshold) if curved else q(b)]
        candidate = {
            "schema": "symbolic_candidate/1", "id": candidate_id, "contract": contract,
            "variables": ["horizontal_position", "vertical_clearance"],
            "ambient": True, "legal": {"op": "=", "poly": residual},
            "semantics": [residual],
            "repair": branch([poly({(1, 0): 1}), y_repair]),
            "gestures": ["segment", "repair_segment"], "search_height": max(a, b),
            "cues": [
                {"id": accidental_id, "predicate": atom("<=", {(0, 0): -threshold, (1, 0): 1}),
                 "meaning": {"op": "=", "poly": residual}},
                {"id": invariant_id, "predicate": atom(">=", {(0, 1): 1}),
                 "meaning": {"op": "=", "poly": residual}}
            ],
            "views": [{"id": view_id, "coordinates": [1], "domain": True, "repair": view_repair}],
            "margins": [{"id": margin_id, "poly": poly({(0, 1): 1}),
                         "lower_bound": "0" if curved else q(b),
                         "gradient_bound_squared": "1", "perturbation": "1/2"}],
            "slack_infima": [{"id": infimum_id, "poly": poly({(0, 1): 1}), "exact_infimum": True}],
            "gesture_families": [{
                "id": family_id, "parameters": [], "domain": True,
                "path": branch([poly({(1,): travel}), y_path]),
                "base": [poly({(1, 0): travel, (2, 0): -1})],
                "observation": [poly({(1, 0): 1})]
            }]
        }
        candidates.append(candidate)
        expected_candidates[candidate_id] = {
            "curved": curved, "table_free": True, "legal_nonempty": True, "repair_valid": True,
            "ambient_dimension": 2, "legal_dimension": 1,
            "task_values_on_all_legal_states": ["0"],
            "cues": {
                accidental_id: {"universal": False, "warrant": True,
                                "status": "REFUTED_BY_LEGAL_DRAG",
                                "drag_kind": "repair_segment" if curved else "segment",
                                "first_rational_drag_start": state0,
                                "first_rational_drag_end": state1,
                                "drag_event_time": q(threshold),
                                "complete_relative_boundary": [boundary], "boundary_dimension": 0},
                invariant_id: {"universal": True, "warrant": True, "status": "UNIVERSAL_CUE",
                               "complete_relative_boundary": [], "boundary_dimension": -1}
            },
            "view": {"id": view_id, "continuous": True, "commutes": not curved,
                     "projected_legal_retraction": True,
                     "first_rational_counterexample": ["0", "1"] if curved else None,
                     "counterexample_left": ["0"] if curved else None,
                     "counterexample_right": ["1"] if curved else None},
            "margin": {"id": margin_id, "nonnegative": True, "pointwise_positive": not curved,
                       "zero_attainment": curved, "lower_bound_valid": True, "gradient_bound_valid": True,
                       "lower_bound": "0" if curved else q(b), "gradient_bound_squared": "1",
                       "quantization_safe": not curved},
            "slack_infimum": {"id": infimum_id,
                              "status": "ZERO_INFIMUM_ATTAINED" if curved else "POSITIVE_INFIMUM",
                              "value": "0" if curved else q(b), "attained": True,
                              "uniform_positive_bound_exists": not curved},
            "family": {"id": family_id, "status": "VALID_GESTURE_FAMILY", "task_preservation": True,
                       "start": state0, "end": end,
                       "refutation_exists": {accidental_id: True, invariant_id: False},
                       "events": {
                           accidental_id: {"times": [q(threshold / travel)], "states": [boundary],
                                           "state_dimension": 0, "legal_dimension": 1,
                                           "complete": True, "method": "fixed_path_finite_image"},
                           invariant_id: {"times": [], "states": [], "state_dimension": -1,
                                          "legal_dimension": 1, "complete": True,
                                          "method": "empty_event_image"}},
                       "memory": {"status": "OBSERVABLE_BASE_RETURN", "task_preserving_return": True,
                                  "base_start": ["0"], "base_end": ["0"],
                                  "observation_start": ["0"], "observation_end": [q(travel)],
                                  "base_is_nonconstant": True}}
        }

    square = poly({(0, 0): c*c, (0, 1): 2*c, (0, 2): 1,
                   (2, 0): -2*c, (2, 1): -2, (4, 0): 1})
    curved_policy = {
        "coordinate_grammar": {"constants": ["0", "1", q(c)], "coefficients": ["0", "1"], "max_terms": 1},
        "observations": ["orient"], "wrappers": {"operations": ["square"], "max_depth": 1},
        "gram": [[poly({(0, 0): 1}), []], [[], poly({(0, 0): 1})]],
        "axioms": [], "active_axioms": []
    }
    true_id = "curved_square_theorem_" + nonce
    strict_id = "curved_strict_failure_" + nonce
    claims = [
        {"schema": "free_proof_synthesis/1", "id": claim_id,
         "parameters": ["v", "u"], "layout": [],
         "claim": {"domain": atom(">=", {(0, 1): 1}), "target": {"op": op, "poly": square}},
         "policy": curved_policy}
        for claim_id, op in [(true_id, ">="), (strict_id, ">")]
    ]
    floor_id = "measurement_floor_" + nonce
    cap_id = "measurement_cap_" + nonce
    missing_id = "missing_measurement_axiom_" + nonce
    weighted = poly({(0, 0): -d*e*e, (0, 1): e*e, (1, 0): -2*d*e,
                     (1, 1): 2*e, (2, 0): -d, (2, 1): 1})
    claims.append({
        "schema": "free_proof_synthesis/1", "id": missing_id,
        "parameters": ["w"], "layout": ["lambda"],
        "claim": {"domain": atom(">=", {(1, 0): 1}), "target": {"op": ">=", "poly": weighted}},
        "policy": {
            "coordinate_grammar": {"constants": ["0", "1", q(e)], "coefficients": ["0", "1"], "max_terms": 1},
            "observations": ["quadrance"], "wrappers": {"operations": [], "max_depth": 0},
            "gram": [[poly({(0, 0): -d, (0, 1): 1}), []], [[], poly({(0, 0): 1})]],
            "axioms": [
                {"id": floor_id, "formula": atom(">=", {(0, 0): -d, (0, 1): 1})},
                {"id": cap_id, "formula": atom(">=", {(0, 0): d+cap_gap, (0, 1): -1})}],
            "active_axioms": [cap_id]
        }
    })

    expected = {
        "schema": "q102.blind_expected/1", "generated_before_execution": True,
        "constants": {"a": q(a), "b": q(b), "threshold": q(threshold), "travel": q(travel),
                      "curve_offset": q(c), "gram_shift": q(d), "point_shift": q(e), "cap_gap": q(cap_gap)},
        "candidates": expected_candidates,
        "comparison": {"left": curved_id, "right": raised_id, "verdict": "right_dominates",
                       "strict_advantages": ["commuting_views", "uniform_margin_bounds"],
                       "all_other_declared_coordinates_equal": True},
        "claims": {
            true_id: {"status": "CERTIFIED_FREE_THEOREM", "construction_exists": True,
                      "native_derivation": "square(det((1,v),(v,u+c))) = (u+c-v^2)^2",
                      "minimal_supports": [[]], "all_active_target_values": True,
                      "active_domain_dimension": 2, "zero_stratum_dimensions_include": [0, 1],
                      "zero_locus": "u=v^2-c and u>=0; its endpoints are (+/-sqrt(c),0)"},
            strict_id: {"status": "COUNTEREXAMPLE", "construction_exists": True,
                        "native_derivation": "square(det((1,v),(v,u+c))) = (u+c-v^2)^2",
                        "minimal_supports": [], "boundary_only": True, "active_domain_dimension": 2,
                        "falsifying_dimensions_include": [0, 1], "maximum_falsifying_dimension": 1,
                        "falsifying_locus": "u=v^2-c and u>=0",
                        "independent_rational_counterexample": [q(c), q(c*c-c)], "target_value": "0",
                        "irrational_endpoint_equation": {"polynomial_in_v": poly({(0,): -c, (2,): 1}),
                                                          "u": "0", "both_signs": True}},
            missing_id: {"status": "REJECTED_INSUFFICIENT_SUBSTRATE", "construction_exists": True,
                         "native_derivation": "quadrance((w+e,0), diag(lambda-d,1)) = (lambda-d)(w+e)^2",
                         "minimal_supports": [[floor_id]], "full_catalogue_proves": True,
                         "active_axioms": [cap_id], "active_countermodel_exists": True,
                         "support_lattice": [
                             {"axioms": [], "status": "COUNTERMODEL"},
                             {"axioms": [cap_id], "status": "COUNTERMODEL"},
                             {"axioms": [floor_id], "status": "PROVES"},
                             {"axioms": sorted([cap_id, floor_id]), "status": "PROVES"}],
                         "independent_countermodel": {"state": ["0", q(d-1)], "target_value": q(-e*e),
                                                      "retained_cap_true": True, "dropped_floor_false": True},
                         "all_active_countermodels": "w>=0, lambda<d, lambda<=d+cap_gap; same native Gram polynomial"}
        },
        "independent_derivations": [
            "Both legal sets are continuous graphs over all real x. The residual task equals zero throughout each graph.",
            "The repairs replace y by a*x^2 or b and fix every legal state. Their coordinate y images are [0,infinity) and {b}; max(y,0) and constant b are genuine retractions onto those respective images.",
            "The curved view fails at (0,1): projection after repair is 0, while view repair after projection is 1. The raised view commutes identically.",
            "The accidental predicate is x<=r. Its complete relative boundary is the single legal graph state over r. A straight chord between distinct parabolic graph points is not legal, while the repaired segment from (0,0) to (1,a) is (t,a*t^2) and preserves the residual task.",
            "The horizontal graph admits the straight drag from (0,b) to (1,b). For both candidates, the declared fixed command is x=L*t, so its sole accidental-cue event occurs at t=r/L.",
            "The projected base L*x-x^2 equals L^2*t*(1-t), hence is nonconstant but returns to zero. Observation x changes from 0 to L, while task zero is preserved.",
            "The clearance y has gradient norm squared one. Its infimum is attained at zero for the parabola and at b>0 for the raised graph. With perturbation 1/2 the raised margin is safe because 1/4<b^2.",
            "The raised candidate has the same table-free, dimension, repair, universal-cue and gradient guarantees, and strictly improves both the commuting-view set and the verified clearance lower bound; it Pareto-dominates the curved candidate.",
            "A native orientation gives u+c-v^2; its square is nonnegative. On u>=0 the strict claim fails exactly on the two curved branches u=v^2-c, including the two irrational endpoint states (+/-sqrt(c),0). The strict failure has dimension one in a dimension-two active domain.",
            "The weighted target is a native quadrance of (w+e,0). For w>=0 and e>0, its sign is exactly the sign of lambda-d. Thus the floor axiom alone is the unique minimal support; the cap alone retains the exact countermodel w=0, lambda=d-1."
        ],
        "complete_cad_evidence_requirement": "Assess assertions against complete certificate evidence and coverage cell references; checker acceptance alone does not imply the positive theorem verdicts.",
        "provenance_limits": [
            "Separate-agent blindness with an explicit allowed-read restriction and recorded local chronology.",
            "No external notarization or cryptographic proof of historical noninspection is claimed.",
            "Both candidates describe the same single achieved task value zero; the command is nonconstant and its base is nonconstant. No diversity of task values is claimed."
        ]
    }

    candidate_hash = write_json("input-candidates.json", bundle(candidates=candidates, comparisons=[[curved_id, raised_id]]))
    claim_hash = write_json("input-claims.json", bundle(claims=claims))
    chronology.append({"event": "both_inputs_written", "utc": now()})
    expected_hash = write_json("expected.json", expected)
    chronology.append({"event": "independent_expectations_written", "utc": now()})
    file_hashes = {"input-candidates.json": candidate_hash, "input-claims.json": claim_hash, "expected.json": expected_hash}
    chronology.append({"event": "all_input_and_expectation_hashes_committed_before_any_execution", "utc": now()})
    generation = {
        "schema": "q102.blind_generation/1", "seed": seed, "randomness": "secrets.token_hex(32), then random.Random(int(seed,16))",
        "constants": expected["constants"], "chronology": chronology,
        "before_generation_frozen_hashes": frozen_before, "frozen_file_count": len(frozen_before),
        "freeze_manifest_sha256": manifest_hash, "freeze_manifest": "../FREEZE.json",
        "input_file_sha256": {"input-candidates.json": candidate_hash, "input-claims.json": claim_hash},
        "expected_file_sha256": expected_hash, "committed_file_sha256": file_hashes,
        "author_sha256": sha(Path(__file__)), "original_request_sha256": sha(REQUEST),
        "allowed_interpreted_sources": [str(PACKAGE / "SCHEMA.md"), str(PACKAGE / "FREEZE.json"), str(REQUEST)],
        "source_constraints": {
            "separate_agent": "/root/final_blind_holdout", "parent_history": "none",
            "implementation_or_previous_holdout_inspected": False,
            "implementation_helpers_imported": False, "engine_or_checker_executions_before_commit": 0,
            "frozen_source_access": "Opaque SHA-256 only, except public SCHEMA.md and FREEZE.json",
            "forbidden_content": ["engine.py", "checker.py", "PROOFS.md", "tests/", "probes/", "certificates/", "prior-freeze/", "other agents' work"]},
        "provenance_limits": expected["provenance_limits"]
    }
    generation_hash = write_json("GENERATION.json", generation)
    print(json.dumps({"committed": file_hashes, "GENERATION.json": generation_hash,
                      "freeze_manifest_sha256": manifest_hash, "frozen_file_count": len(frozen_before),
                      "constants": expected["constants"]}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
