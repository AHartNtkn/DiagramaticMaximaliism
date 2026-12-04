#!/usr/bin/env python3
"""Emit actionable semantic requirement records from a checked certificate."""
import argparse
import json
from pathlib import Path
from checker import admit, check_certificate, evaluate_dag, question_text, strict_json


def generate_brief(source, certificate):
    nodes = certificate["formula_dag"]
    states, obs, readings, relations, predicates = admit(source, certificate["purpose"]["converse"])
    extents = evaluate_dag(nodes, states, obs, relations, predicates)
    required = set(certificate["characteristics"])
    required.update(r["formula"] for r in certificate["generated_residuals"])
    records = []
    for i in sorted(required):
        node = nodes[i]
        deps = ([node[1]] if node[0] == "not" else
                node[1] if node[0] == "and" else
                [node[2]] if node[0] == "may" else [])
        witnesses = []
        for offset, s in enumerate(states):
            for t in states[offset + 1:]:
                if readings[s] == readings[t] and ((s in extents[i]) != (t in extents[i])):
                    witnesses.append({"source_pair": [s, t], "answers": [s in extents[i], t in extents[i]],
                                      "question": question_text(nodes, i)})
                    break
            if witnesses:
                break
        records.append({
            "id": f"formula:{i}", "task": node,
            "source_parameters": "any selected state of this admitted native model",
            "dependencies": [f"formula:{j}" for j in deps],
            "dependency_definitions": "formula_dag in the referenced certificate",
            "answer_kind": "Boolean about the retained selected state",
            "use": "generated continuation/explanation in the declared Boolean modal grammar",
            "concrete_residuals": witnesses,
            "status": "information_residual" if witnesses else "determined_requires_costed_reader_check",
            "discharge": "a reader for this question plus certified primitive closure; Boolean labels alone do not certify geometric inspection",
            "access": "passive portfolio; source actuation, simulator and solver calls require explicit prices"
        })
    return {
        "source": source.get("name", "unnamed finite source"),
        "purpose": certificate["scope"],
        "native_states": len(source["states"]),
        "admitted_actions": certificate["actions"],
        "generated_family": {
            "grammar": ["native reading equality", "native predicate", "true", "not",
                        "same-assignment and", "possible transition followed by a generated question"],
            "parameters": "all finite well-typed formulas; no bound on formula depth",
            "recognition": "syntax/type check over the listed native primitives",
            "necessary_for": "the declared follow/explain/reuse truth purpose under passive access",
            "not_claimed": "all possible human purposes or raw named-witness production"
        },
        "semantic_basis": records,
        "dependencies_and_stopping": {
            "base": "characteristic predicates of the final source partition",
            "closure": "native readings constant on blocks and all successor-block sets equal",
            "combined_portfolio_test": "each passive-reading fiber is within one final block",
            "semantic_coverage": certificate["semantic_coverage"],
            "reader_obligation": "priced exact primitive implementations and witness lifts where promised",
            "open_search_region": "reader programs/geometry not supplied with an admitted finite search syntax or a correctness certificate"
        }
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--forward-only", action="store_true", help="check the forward-only purpose")
    args = parser.parse_args()
    source = strict_json(args.source)
    certificate = strict_json(args.certificate)
    check_certificate(source, certificate, not args.forward_only)
    result = generate_brief(source, certificate)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"output": str(args.output), "basis_records": len(result["semantic_basis"])}))


if __name__ == "__main__":
    main()
