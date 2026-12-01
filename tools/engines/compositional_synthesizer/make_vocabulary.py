#!/usr/bin/env python3
"""Compile the disclosed vocabulary tables into a machine-readable inventory."""
import argparse
import json
from pathlib import Path
import re
from engine import COMBINATORS
from kernel import OP_LAWS, MAX_CLOSURE, MAX_DEPTH
from carriers import PROOF_RULES, LAW_NAMES
from evaluate import OBSERVATIONS

ROOT = Path(__file__).resolve().parent


def inventory():
    text = (ROOT / "VOCABULARY.md").read_text()
    rows = []
    for line in text.splitlines():
        if line.startswith("| "):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    constructors = {}
    for row in rows:
        match = re.fullmatch(r"`([a-z_]+)\(([^)]*)\)`", row[0])
        if match and match[1] in COMBINATORS:
            constructors[match[1]] = {"op": match[1], "fields": ["op"] + match[2].split(","),
                                       "wellformed_and_decode": row[1], "law_propagation": row[2]}
    if set(constructors) != set(COMBINATORS):
        raise ValueError("undisclosed constructors: " + repr(set(COMBINATORS) - set(constructors)))
    addresses = []
    address_fields = {"power": ["op", "n", "arity"], "rectangle": ["op", "sizes"], "pairs": ["op", "n", "strict"]}
    for row in rows:
        if row[0].strip("`") in address_fields:
            op = row[0].strip("`")
            addresses.append({"op": op, "fields": address_fields[op], "addresses": row[1]})
    quality = []
    metrics = {"marks", "proper_crossings", "node_edge_hits", "coincidences", "enclosure_pairs", "convex_regions",
               "compactness_sum", "grid_alignment_pairs", "reflection_matches", "translation_matches", "crossing_free_reach_pairs"}
    for row in rows:
        name = row[0].strip("`")
        if name in metrics:
            quality.append({"predicate": name, "definition": row[1], "direction": row[2]})
    if len(quality) != 11:
        raise ValueError("incomplete exact geometry vocabulary")
    rule_section = text.split("## 5. Proof-rule inventory", 1)[1].split("### 5.1", 1)[0]
    rules = []
    for line in rule_section.splitlines():
        if line.startswith("| ") and not line.startswith("| Rule ") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == 3:
                rules.append({"rule": cells[0], "premise": cells[1], "conclusion": cells[2]})
    return {
        "format": "Q59-vocabulary-1", "constructors": [constructors[k] for k in sorted(constructors)],
        "address_constructors": addresses, "scalar_types": [{"finite": "positive cardinality"}, "boolean", "natural", "positive"],
        "input_fields": ["sorts", "relations", "operations", "tasks"],
        "input_dispatch": "typed anonymous signatures and finite values only; no identifier or filename branching",
        "core_operation_laws": list(OP_LAWS),
        "core_category_laws": ["composable_domain", "endpoint_output", "identities", "associative"],
        "compatibility_laws": list(LAW_NAMES), "proof_rules": rules,
        "compatibility_proof_rules": [{"rule": k, "definition": v} for k, v in sorted(PROOF_RULES.items())],
        "local_rewrite_rules": [],
        "qualification": "at least one structural A law; raw cells, raw matrices and diagnostic rails do not qualify by generic typing",
        "search": {"operation": ["row matching family", "diagonal fixed matching family", "faithful conjugation saturation",
                                  "opposite of each basic construction", "all pairs with incomparable A sets"],
                   "category": ["all typed distinct-symbol endpoint/composition bindings", "loop-valued unit marks",
                                "dependent endpoint choices", "derived unit products", "faithful regular finite-function closure"],
                   "compatibility": "transparent expansion of every pinned structural candidate",
                   "coverage": "exhaustive for these productions, not arbitrary AST enumeration",
                   "selection": "source-scoped A-set inclusion together with all unweighted joint spatial and task axes"},
        "countercodes": {"core_constructor": "kernel.countercodes", "whole_overlay_required": True,
                         "compatibility_constructor": "expansion.complete_ledger", "bank": "counter_bank.json",
                         "bank_records": len(json.loads((ROOT / "counter_bank.json").read_text())),
                         "scope": "same parametric grammar and law signature; size may differ from input",
                         "largest_explicit_algebra_fixture": 15},
        "logic_solvers": [
            {"source": "horn.py", "scope": "all equality Horn clauses in one row-bijective operation, optionally idempotent",
             "result": "replayable proof or complete finite native countercode"},
            {"source": "conjugation_equations.py", "scope": "all equations for the unbounded finite conjugation constructor",
             "result": "free-word proof or finite permutation countercode; optional resource limit gives no verdict"}],
        "geometry_predicates": quality, "base_observations": OBSERVATIONS,
        "native_observations": {"family": "2", "conjugate": "2 * degree * (matching_count + 2)",
                                "category_source": "2", "category_target": "2", "category_identity": "1",
                                "category_composition": "nodes + cells + edges in the native scene",
                                "overlay": "minimum declared child reading cost; geometry measures both projections"},
        "resource_limits": {"input_sort_size": 8, "canonical_trials": 250000, "term_depth": MAX_DEPTH,
                            "closure_records": MAX_CLOSURE, "meaning": "computational rejection, not mathematical nonrealizability"},
        "rendering": {"native_layout": "engine.build_geometry", "compatibility_layout": "baseline.synth.build_geometry",
                      "label_semantics": "labels are annotations; checked geometry uses exact numeric port references",
                      "arbitrary_extra_marks": False},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data = inventory()
    payload = json.dumps(data, indent=2, sort_keys=True) + "\n"
    path = ROOT / "vocabulary.json"
    if args.verify:
        if path.read_text() != payload:
            raise SystemExit("vocabulary JSON differs from its disclosed specification")
    else:
        path.write_text(payload)
        (ROOT / "observations.json").write_text(json.dumps({k: data[k] for k in
            ("base_observations", "native_observations", "geometry_predicates")}, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"constructors": len(data["constructors"]), "addresses": len(data["address_constructors"]),
                      "geometry_predicates": len(data["geometry_predicates"]), "proof_rules": len(data["proof_rules"])}))


if __name__ == "__main__":
    main()
