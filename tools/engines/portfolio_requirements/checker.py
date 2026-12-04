#!/usr/bin/env python3
"""Independently check a finite modal-scope certificate.

This checker never imports the requirement generator.  It computes the
greatest observation-preserving bisimulation by eliminating unsupported
ordered state pairs.  The certificate's partition-refinement trace is not
used to compute that relation.

Usage: python checker.py source.json certificate.json
"""
from __future__ import annotations

import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path


class CertificateError(ValueError):
    """The source or certificate fails a checked obligation."""


def require(condition, message):
    if not condition:
        raise CertificateError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def strict_json(path):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result

    def invalid(value):
        raise CertificateError("nonfinite JSON number: " + value)

    return json.loads(Path(path).read_text(), object_pairs_hook=pairs,
                      parse_constant=invalid)


def admit(source, converse):
    require(isinstance(source, dict), "source must be a JSON object")
    states = source.get("states")
    require(isinstance(states, list) and bool(states), "nonempty states list required")
    require(all(isinstance(s, str) for s in states), "state names must be strings")
    require(len(states) == len(set(states)), "state names must be distinct")
    domain = frozenset(states)
    observations = source.get("observations")
    require(isinstance(observations, dict) and set(observations) == domain,
            "exactly one native observation per state required")
    portfolio = source.get("portfolio", observations)
    require(isinstance(portfolio, dict) and set(portfolio) == domain,
            "exactly one portfolio reading per state required")
    observations = {s: canonical(observations[s]) for s in states}
    readings = {s: canonical(portfolio[s]) for s in states}
    native = source.get("actions", {})
    require(isinstance(native, dict), "actions must be a mapping")
    relations = {}
    for name, table in native.items():
        require(isinstance(name, str) and not name.startswith("converse:"),
                "native relation name uses a reserved prefix")
        require(isinstance(table, dict) and set(table) <= domain,
                "relation has unknown source state")
        relation = {}
        for state in states:
            targets = table.get(state, [])
            require(isinstance(targets, list) and
                    all(isinstance(t, str) and t in domain for t in targets),
                    "relation has invalid targets")
            relation[state] = frozenset(targets)
        relations[name] = relation
    if converse:
        for name, relation in list(relations.items()):
            relations["converse:" + name] = {
                target: frozenset(s for s in states if target in relation[s])
                for target in states
            }
    predicates = source.get("named_predicates", {})
    require(isinstance(predicates, dict), "named predicates must be a mapping")
    normalized_predicates = {}
    for name, extent in predicates.items():
        require(isinstance(name, str) and isinstance(extent, list) and
                all(isinstance(s, str) and s in domain for s in extent),
                "predicate has invalid extent")
        normalized_predicates[name] = frozenset(extent)
    return states, observations, readings, relations, normalized_predicates


def greatest_bisimulation(states, observations, relations, predicates):
    """Eliminate unsupported pairs, simultaneously in each pass."""
    relation = {(s, t) for s in states for t in states
                if observations[s] == observations[t]
                and all((s in extent) == (t in extent)
                        for extent in predicates.values())}

    def block_count(pairs):
        return len({frozenset(t for t in states if (s, t) in pairs)
                    for s in states})

    counts = [block_count(relation)]
    while True:
        unsupported = set()
        for s, t in relation:
            for successors in relations.values():
                left, right = successors[s], successors[t]
                forth = all(any((u, v) in relation for v in right) for u in left)
                back = all(any((u, v) in relation for u in left) for v in right)
                if not forth or not back:
                    unsupported.add((s, t))
                    break
        if not unsupported:
            break
        relation.difference_update(unsupported)
        counts.append(block_count(relation))
    neighborhoods = {s: frozenset(t for t in states if (s, t) in relation)
                     for s in states}
    for s in states:
        require(s in neighborhoods[s], "computed relation lost reflexivity")
        for t in neighborhoods[s]:
            require(neighborhoods[t] == neighborhoods[s],
                    "computed relation is not an equivalence")
    return relation, counts


def evaluate_dag(nodes, states, observations, relations, predicates):
    require(isinstance(nodes, list) and bool(nodes), "nonempty formula DAG required")
    universe = frozenset(states)
    extents = []
    for index, node in enumerate(nodes):
        require(isinstance(node, list) and bool(node), "invalid formula node")
        op = node[0]

        def child(j):
            require(type(j) is int and 0 <= j < index,
                    "formula edge must point to an earlier node")
            return extents[j]

        if op == "true":
            require(len(node) == 1, "invalid true node")
            extent = universe
        elif op == "obs":
            require(len(node) == 2, "invalid observation node")
            value = canonical(node[1])
            extent = frozenset(s for s in states if observations[s] == value)
        elif op == "pred":
            require(len(node) == 2 and isinstance(node[1], str)
                    and node[1] in predicates, "invalid predicate node")
            extent = predicates[node[1]]
        elif op == "not":
            require(len(node) == 2, "invalid negation node")
            extent = universe - child(node[1])
        elif op == "and":
            require(len(node) == 2 and isinstance(node[1], list),
                    "invalid conjunction node")
            extent = universe
            for j in node[1]:
                extent = extent & child(j)
        elif op == "may":
            require(len(node) == 3 and isinstance(node[1], str)
                    and node[1] in relations, "invalid modal relation")
            target = child(node[2])
            extent = frozenset(s for s in states if relations[node[1]][s] & target)
        else:
            raise CertificateError("unknown formula operator: " + str(op))
        extents.append(extent)
    return extents


def question_text(nodes, index):
    """Check the schema's display string; truncate while constructing it."""
    @lru_cache(maxsize=None)
    def pretty(i, budget):
        if budget <= 0:
            return "formula#" + str(i)
        node = nodes[i]
        op = node[0]
        if op == "true":
            result = "true"
        elif op == "obs":
            result = "read=" + canonical(node[1])
        elif op == "pred":
            result = node[1]
        elif op == "not":
            result = "not (" + pretty(node[1], budget - 1) + ")"
        elif op == "may":
            result = "may " + node[1] + " (" + pretty(node[2], budget - 1) + ")"
        else:
            parts = []
            used = 1
            for j in node[1]:
                part = pretty(j, budget // max(1, len(node[1])))
                parts.append(part)
                used += len(part) + (5 if len(parts) > 1 else 0)
                if used > 300:
                    break
            result = "(" + " and ".join(parts) + ")"
        return result[:301]
    result = pretty(index, 40)
    return result if len(result) <= 300 else result[:300] + " [see formula DAG]"


def check_certificate(source, certificate, converse=True):
    require(isinstance(certificate, dict), "certificate must be a JSON object")
    require(certificate.get("schema") == "portfolio-requirements/1", "wrong schema")
    purpose = certificate.get("purpose")
    require(isinstance(purpose, dict) and type(purpose.get("converse")) is bool,
            "explicit Boolean converse-purpose flag required")
    require(purpose["converse"] == converse, "certificate and requested relation directions differ")
    states, obs, readings, relations, predicates = admit(source, converse)
    require(certificate.get("states") == states, "state order mismatch")
    admitted_names = certificate.get("actions")
    require(isinstance(admitted_names, list) and
            len(admitted_names) == len(set(admitted_names)) and
            set(admitted_names) == set(relations), "admitted relation names mismatch")
    pairs, counts = greatest_bisimulation(states, obs, relations, predicates)
    partition = certificate.get("partition")
    require(isinstance(partition, list) and bool(partition), "partition required")
    require(all(isinstance(block, list) and bool(block) and
                all(isinstance(s, str) for s in block) for block in partition),
            "partition blocks must be nonempty lists of state names")
    flat = [s for block in partition for s in block]
    require(len(flat) == len(states) and set(flat) == set(states),
            "partition must cover every state exactly once")
    color = {s: i for i, block in enumerate(partition) for s in block}
    for s in states:
        for t in states:
            require((color[s] == color[t]) == ((s, t) in pairs),
                    "partition is not the coarsest observation-preserving bisimulation")
    require(certificate.get("refinement_block_counts") == counts,
            "reported refinement counts disagree with independent pair elimination")

    quotient = certificate.get("quotient_transitions")
    require(isinstance(quotient, dict) and set(quotient) == set(relations),
            "quotient relation names mismatch")
    checked_transition_rows = 0
    for name, relation in relations.items():
        rows = quotient[name]
        require(isinstance(rows, list) and len(rows) == len(partition),
                "quotient relation has wrong row count")
        for i, block in enumerate(partition):
            require(isinstance(rows[i], list) and
                    all(type(j) is int for j in rows[i]), "invalid quotient targets")
            for s in block:
                expected = sorted({color[t] for t in relation[s]})
                require(rows[i] == expected,
                        "quotient omits or invents target-block reachability")
                checked_transition_rows += 1

    nodes = certificate.get("formula_dag")
    extents = evaluate_dag(nodes, states, obs, relations, predicates)
    characteristics = certificate.get("characteristics")
    require(isinstance(characteristics, list) and len(characteristics) == len(partition),
            "one characteristic formula per partition block required")
    for block, index in zip(partition, characteristics):
        require(type(index) is int and 0 <= index < len(nodes),
                "invalid characteristic-formula index")
        require(extents[index] == frozenset(block), "characteristic has wrong extent")
    for extent in extents:
        for block in partition:
            require(not (extent & set(block)) or set(block) <= extent,
                    "formula is not constant on a bisimulation class")

    residuals = certificate.get("generated_residuals")
    require(isinstance(residuals, list), "residual list required")
    residual_indices = []
    for residual in residuals:
        require(isinstance(residual, dict), "invalid residual record")
        pair = residual.get("source_pair")
        require(isinstance(pair, list) and len(pair) == 2 and
                all(isinstance(s, str) and s in color for s in pair),
                "residual has invalid source pair")
        s, t = pair
        require(readings[s] == readings[t] == canonical(residual.get("portfolio_reading")),
                "residual states do not have the claimed identical portfolio reading")
        index = residual.get("formula")
        require(type(index) is int and 0 <= index < len(nodes), "invalid residual formula")
        expected = [s in extents[index], t in extents[index]]
        answers = residual.get("answers")
        require(isinstance(answers, list) and len(answers) == 2 and
                all(type(a) is bool for a in answers) and answers == expected and
                answers[0] != answers[1], "residual gives false or nonseparating answers")
        require(residual.get("question") == question_text(nodes, index),
                "residual question text does not render its formula")
        require(residual.get("status") == "separated_in_source_not_in_passive_portfolio",
                "residual overstates its certified status")
        residual_indices.append(index)
    covered = True
    for s in states:
        for t in states:
            if readings[s] == readings[t] and color[s] != color[t]:
                covered = False
                require(any((s in extents[j]) != (t in extents[j])
                            for j in residual_indices),
                        "returned residual formulas fail to separate a conflicting portfolio fiber")
    require(type(certificate.get("semantic_coverage")) is bool and
            certificate["semantic_coverage"] == covered,
            "coverage does not equal portfolio-fiber refinement")
    require(certificate.get("direct_reader_coverage") ==
            "requires_separate_priced_protocol_certificate",
            "modal certificate cannot certify direct-reader costs")
    require(certificate.get("scope") ==
            "all finite Boolean modal formulas over native readings, predicates, and admitted relations",
            "certificate claims a different scope")
    exclusions = certificate.get("excluded_claims")
    required_exclusions = {"raw named-witness production", "unknown human cognitive cost",
                           "unbounded source class inferred from a finite model"}
    require(isinstance(exclusions, list) and required_exclusions <= set(exclusions),
            "certificate omits required scope exclusions")
    expected_size = {
        "states": len(states), "native_relations": len(source.get("actions", {})),
        "admitted_relations": len(relations),
        "admitted_edges": sum(len(targets) for rel in relations.values()
                              for targets in rel.values()),
        "formula_dag_nodes": len(nodes)
    }
    require(certificate.get("size") == expected_size, "source/certificate size mismatch")
    return {"valid": True, "method": "independent greatest-bisimulation pair elimination",
            "states": len(states),
            "bisimilar_ordered_pairs": len(pairs), "quotient_blocks": len(partition),
            "elimination_block_counts": counts, "formula_extents_checked": len(nodes),
            "source_transition_rows_checked": checked_transition_rows,
            "residuals_checked": len(residuals), "semantic_coverage": covered}


check = check_certificate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("--forward-only", action="store_true", help="check the forward-only purpose")
    args = parser.parse_args()
    try:
        result = check_certificate(strict_json(args.source), strict_json(args.certificate), not args.forward_only)
    except (CertificateError, json.JSONDecodeError, OSError, TypeError, KeyError) as error:
        print(json.dumps({"valid": False, "error": str(error)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
