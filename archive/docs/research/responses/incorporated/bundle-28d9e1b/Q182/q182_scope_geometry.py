#!/usr/bin/env python3
"""Q182 round 03: native quantified claims -> complete segment certificates.

Python 3.10+, standard library only.

  python3 q182_scope_geometry.py --self-test
  python3 q182_scope_geometry.py --compile Q182-03-independent-inputs.json \
      --output compiled.json --reader-data reader-data.json

The input has a finite cardinality, positive global return laws, a Boolean
point predicate, and optionally a complete native specimen. No affine action,
picture, cycle lengths, witness choice, or producer verdict is an input.

Every positive law p^k=id makes p a permutation. Its orbit lengths divide all
the global exponents. Evaluating the point predicate on each possible length
derives the witness-free lengths D. Such a model exists exactly when its
cardinality is a sum of lengths in D. The complete residual graph records
every possible subtraction. One state is one length unit; disjoint union is
exact concatenation. This is a class certificate, not a sample of specimens.

Only each entry's id, source and target fields reach the compiler. Expected
answer annotations are ignored. Reader output omits universal verdicts,
countermodel paths and producer search traces. The entire specimen witness
set may be marked; a single uniform witness is never selected.
"""
from __future__ import annotations

import argparse
from collections import deque
from copy import deepcopy
from functools import lru_cache
import hashlib
from itertools import permutations, product
import json
from math import factorial, gcd
from pathlib import Path
from typing import Any, Iterable


MAX_N = 1000
MAX_PROFILE_RECORDS = 10000
MAX_AST_DEPTH = 100


class Unsupported(ValueError):
    """Outside the declared native syntax or implementation resource bound."""


class InvalidInput(ValueError):
    """An exact source declaration or specimen is inconsistent."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def fields(record: Any, allowed: set[str], required: set[str], context: str) -> None:
    if not isinstance(record, dict):
        raise InvalidInput(f"{context} must be a JSON record.")
    missing, extra = required - set(record), set(record) - allowed
    if missing:
        raise InvalidInput(f"Missing {context} fields: {sorted(missing)}.")
    if extra:
        raise Unsupported(f"Unrecognized {context} fields: {sorted(extra)}; their semantics are not inferred.")


def natural(value: Any, context: str, positive: bool = False) -> int:
    if type(value) is not int or value < (1 if positive else 0):
        qualifier = "positive" if positive else "nonnegative"
        raise Unsupported(f"{context} must be a {qualifier} integer, excluding booleans.")
    return value


def stable_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value: Any) -> str:
    return hashlib.sha256(stable_json(value).encode("utf-8")).hexdigest()


def validate_labels(labels: Any, n: int) -> list[int | str]:
    if not isinstance(labels, list) or len(labels) != n:
        raise InvalidInput("The exhaustive label list must have exactly n entries.")
    if any(type(x) not in (int, str) for x in labels):
        raise Unsupported("Native labels must be integers or strings, excluding booleans.")
    if len(set(labels)) != n:
        raise InvalidInput("The native label list repeats a state.")
    if len({str(x) for x in labels}) != n:
        raise InvalidInput("Distinct native labels collide as JSON table keys.")
    return labels


def validate_predicate(predicate: Any, depth: int = 0) -> dict:
    if depth > MAX_AST_DEPTH:
        raise Unsupported(f"The Boolean predicate exceeds depth {MAX_AST_DEPTH}.")
    if not isinstance(predicate, dict) or "kind" not in predicate:
        raise InvalidInput("A witness predicate must be a Boolean syntax record.")
    kind = predicate["kind"]
    if kind == "returns":
        fields(predicate, {"kind", "exponent"}, {"kind", "exponent"}, "return atom")
        natural(predicate["exponent"], "A local return exponent")
    elif kind in ("and", "or"):
        fields(predicate, {"kind", "args"}, {"kind", "args"}, "Boolean connective")
        if not isinstance(predicate["args"], list) or not predicate["args"]:
            raise Unsupported("Conjunction and disjunction require a nonempty list of predicates.")
        for child in predicate["args"]:
            validate_predicate(child, depth + 1)
    elif kind == "not":
        fields(predicate, {"kind", "arg"}, {"kind", "arg"}, "negation")
        validate_predicate(predicate["arg"], depth + 1)
    else:
        raise Unsupported(f"Unsupported witness predicate {kind!r}.")
    return predicate


def target_obligations(target: Any) -> list[dict]:
    if not isinstance(target, dict):
        raise InvalidInput("The quantified target must be a JSON record.")
    kind = target.get("kind")
    if kind == "forall_exists":
        fields(target, {"kind", "witness"}, {"kind", "witness"}, "quantified target")
        return [validate_predicate(target["witness"])]
    if kind == "forall_exists_separately":
        fields(target, {"kind", "witnesses"}, {"kind", "witnesses"}, "separate witness target")
        if not isinstance(target["witnesses"], list) or not target["witnesses"]:
            raise Unsupported("Separate witness obligations require a nonempty list.")
        return [validate_predicate(p) for p in target["witnesses"]]
    raise Unsupported("Only forall_exists and forall_exists_separately are supported quantified targets.")


def evaluate_length(predicate: dict, length: int) -> bool:
    kind = predicate["kind"]
    if kind == "returns":
        return predicate["exponent"] % length == 0
    if kind == "and":
        return all(evaluate_length(p, length) for p in predicate["args"])
    if kind == "or":
        return any(evaluate_length(p, length) for p in predicate["args"])
    if kind == "not":
        return not evaluate_length(predicate["arg"], length)
    raise AssertionError("A validated predicate has an unknown connective.")


def evaluate_atoms(predicate: dict, at_state: dict[int, bool]) -> bool:
    """Independent native evaluation: the atoms were obtained by iteration."""
    kind = predicate["kind"]
    if kind == "returns":
        return at_state[predicate["exponent"]]
    if kind == "and":
        return all(evaluate_atoms(p, at_state) for p in predicate["args"])
    if kind == "or":
        return any(evaluate_atoms(p, at_state) for p in predicate["args"])
    return not evaluate_atoms(predicate["arg"], at_state)


def predicate_exponents(predicate: dict) -> set[int]:
    if predicate["kind"] == "returns":
        return {predicate["exponent"]}
    if predicate["kind"] == "not":
        return predicate_exponents(predicate["arg"])
    result: set[int] = set()
    for child in predicate["args"]:
        result.update(predicate_exponents(child))
    return result


def predicate_text(predicate: dict, map_name: str = "p", variable: str = "x") -> str:
    kind = predicate["kind"]
    if kind == "returns":
        return f"{map_name}^{predicate['exponent']}({variable}) = {variable}"
    if kind == "not":
        return "not (" + predicate_text(predicate["arg"], map_name, variable) + ")"
    connector = " and " if kind == "and" else " or "
    return "(" + connector.join(predicate_text(p, map_name, variable) for p in predicate["args"]) + ")"


def target_text(target: dict, map_name: str = "p") -> str:
    obligations = target_obligations(target)
    if len(obligations) == 1 and target["kind"] == "forall_exists":
        return f"For every lawful {map_name}, there exists x with {predicate_text(obligations[0], map_name)}."
    clauses = [f"there exists x{i + 1} with {predicate_text(p, map_name, 'x' + str(i + 1))}"
               for i, p in enumerate(obligations)]
    return f"For every lawful {map_name}, " + "; independently, ".join(clauses) + "."


def permutation_power(p: tuple[int, ...], exponent: int) -> tuple[int, ...]:
    """Binary composition of native tables, without using cycle lengths."""
    answer, factor = tuple(range(len(p))), p
    while exponent:
        if exponent & 1:
            answer = tuple(factor[i] for i in answer)
        factor = tuple(factor[i] for i in factor)
        exponent //= 2
    return answer


def cycle_decomposition(p: tuple[int, ...]) -> list[list[int]]:
    if sorted(p) != list(range(len(p))):
        raise InvalidInput("The native specimen is not a permutation.")
    visited: set[int] = set()
    cycles = []
    for start in range(len(p)):
        if start in visited:
            continue
        cycle, value = [], start
        while value not in visited:
            visited.add(value)
            cycle.append(value)
            value = p[value]
        require(value == start, "A permutation orbit did not close at its initial state.")
        cycles.append(cycle)
    return cycles


def native_witness_set(p: tuple[int, ...], predicate: dict) -> set[int]:
    powers = {r: permutation_power(p, r) for r in predicate_exponents(predicate)}
    return {x for x in range(len(p)) if evaluate_atoms(predicate, {r: power[x] == x for r, power in powers.items()})}


def source_data(source: Any) -> tuple[int, list[int | str], list[int], str, tuple[int, ...] | None]:
    fields(source, {"n", "power_laws", "labels", "enumeration_exhaustive", "specimen", "map_name"},
           {"n", "power_laws"}, "native source")
    n = natural(source["n"], "The finite cardinality")
    if n > MAX_N:
        raise Unsupported(f"The implementation's complete finite output bound is n <= {MAX_N}.")
    laws = source["power_laws"]
    if not isinstance(laws, list) or not laws:
        raise Unsupported("At least one positive global power law is required.")
    for k in laws:
        natural(k, "Every global return exponent", positive=True)
    if "labels" in source and source.get("enumeration_exhaustive") is not True:
        raise Unsupported("A supplied finite label list must be explicitly exhaustive.")
    if "enumeration_exhaustive" in source and source["enumeration_exhaustive"] is not True:
        raise Unsupported("A partial enumeration cannot license a finite census.")
    labels = validate_labels(source.get("labels", list(range(n))), n)
    name = source.get("map_name", "p")
    if not isinstance(name, str) or not name:
        raise InvalidInput("The native map name must be a nonempty string.")
    p = None
    if "specimen" in source:
        table = source["specimen"]
        if not isinstance(table, dict) or set(table) != {str(x) for x in labels}:
            raise InvalidInput("The native specimen must be a total table on exactly the declared labels.")
        index = {x: i for i, x in enumerate(labels)}
        if any(type(y) not in (int, str) or y not in index for y in table.values()):
            raise InvalidInput("The native specimen leaves the declared finite set.")
        p = tuple(index[table[str(x)]] for x in labels)
        cycle_decomposition(p)
        for k in laws:
            if permutation_power(p, k) != tuple(range(n)):
                raise InvalidInput(f"The supplied specimen violates the global law {name}^{k} = identity.")
    return n, labels, laws, name, p


def allowed_lengths(n: int, laws: Iterable[int]) -> tuple[int, list[int]]:
    period_bound = 0
    for k in laws:
        period_bound = gcd(period_bound, k)
    return period_bound, [d for d in range(1, n + 1) if period_bound % d == 0]


def residual_graph(n: int, lengths: list[int]) -> tuple[dict, list[int] | None]:
    """All reachable edges; BFS also chooses a shortest countermodel assembly."""
    lengths = sorted(lengths)
    pending = deque([n])
    seen = {n}
    parents: dict[int, tuple[int, int]] = {}
    edges = []
    while pending:
        remaining = pending.popleft()
        for length in lengths:
            if length > remaining:
                break
            after = remaining - length
            edges.append({"from": remaining, "to": after, "length": length,
                          "removed_interval": [0, length], "remaining_interval": [length, remaining]})
            if after not in seen:
                seen.add(after)
                parents[after] = (remaining, length)
                pending.append(after)
    edges.sort(key=lambda edge: (-edge["from"], edge["length"]))
    nodes = [{"remainder": r, "unit_cells": list(range(r)),
              "outgoing_lengths": [d for d in lengths if d <= r]} for r in sorted(seen, reverse=True)]
    graph = {"start": n, "nodes": nodes, "edges": edges, "complete": True,
             "merge_rule": "Equal residual counts have exactly the same future permitted segments."}
    path = None
    if 0 in seen:
        reverse_path, current = [], 0
        while current != n:
            previous, length = parents[current]
            reverse_path.append(length)
            current = previous
        path = list(reversed(reverse_path))
    return graph, path


def validate_graph(n: int, lengths: list[int], graph: dict) -> None:
    """Reconstruct reachability independently of the supplied edge list."""
    require(graph["start"] == n and graph["complete"] is True, "The residual certificate has the wrong finite starting total.")
    reachable = {n}
    for remaining in range(n, -1, -1):
        if remaining in reachable:
            reachable.update(remaining - d for d in lengths if d <= remaining)
    expected_edges = {(r, r - d, d) for r in reachable for d in lengths if d <= r}
    actual_edges = {(e["from"], e["to"], e["length"]) for e in graph["edges"]}
    require(actual_edges == expected_edges and len(actual_edges) == len(graph["edges"]),
            "A residual diagram omitted or duplicated a permitted transition.")
    require({node["remainder"] for node in graph["nodes"]} == reachable and len(graph["nodes"]) == len(reachable),
            "A residual diagram has the wrong reachable states.")
    for node in graph["nodes"]:
        r = node["remainder"]
        require(node["unit_cells"] == list(range(r)), "A residual segment has the wrong number of units.")
        require(node["outgoing_lengths"] == [d for d in lengths if d <= r], "A residual row omitted a choice.")
    for edge in graph["edges"]:
        r, t, d = edge["from"], edge["to"], edge["length"]
        require(edge["removed_interval"] == [0, d] and edge["remaining_interval"] == [d, r] and d + t == r,
                "A segment does not exactly concatenate to its source residual.")


def select_certificate(n: int, lengths: list[int]) -> dict:
    common_divisor = 0
    for d in lengths:
        common_divisor = gcd(common_divisor, d)
    if lengths and n % common_divisor:
        modulus = next(m for m in range(2, common_divisor + 1) if common_divisor % m == 0 and n % m)
        return {"kind": "modular", "modulus": modulus, "total_residue": n % modulus,
                "permitted_residues": {str(d): d % modulus for d in lengths},
                "selection_rule": "Least modulus dividing every permitted segment length but not the total."}
    return {"kind": "residual", "selection_rule": "Use every reachable residual and every permitted transition."}


@lru_cache(maxsize=None)
def cycle_type_count(n: int, lengths: tuple[int, ...]) -> int:
    counts = [0] * (n + 1)
    counts[0] = 1
    for d in lengths:
        for amount in range(d, n + 1):
            counts[amount] += counts[amount - d]
    return counts[n]


@lru_cache(maxsize=None)
def labelled_model_count(n: int, lengths: tuple[int, ...]) -> int:
    """Choose the orbit of a distinguished label, then the residual permutation."""
    facts = [factorial(i) for i in range(n + 1)]
    counts = [0] * (n + 1)
    counts[0] = 1
    for amount in range(1, n + 1):
        counts[amount] = sum((facts[amount - 1] // facts[amount - d]) * counts[amount - d]
                             for d in lengths if d <= amount)
    return counts[n]


def cycle_profiles(n: int, lengths: list[int]) -> Iterable[tuple[int, ...]]:
    def visit(position: int, remaining: int, parts: tuple[int, ...]) -> Iterable[tuple[int, ...]]:
        if position == len(lengths):
            if remaining == 0:
                yield parts
            return
        d = lengths[position]
        for count in range(remaining // d + 1):
            yield from visit(position + 1, remaining - count * d, parts + (d,) * count)
    return visit(0, n, ())


def profile_weight(n: int, profile: tuple[int, ...]) -> int:
    divisor = 1
    for d in set(profile):
        count = profile.count(d)
        divisor *= d ** count * factorial(count)
    return factorial(n) // divisor


def class_census(n: int, lengths: list[int]) -> dict:
    count = cycle_type_count(n, tuple(lengths))
    records = None
    if count <= MAX_PROFILE_RECORDS:
        records = [{"lengths": list(profile), "labelled_models": profile_weight(n, profile)}
                   for profile in cycle_profiles(n, lengths)]
        require(len(records) == count, "The cycle-type census is incomplete.")
        require(sum(record["labelled_models"] for record in records) == labelled_model_count(n, tuple(lengths)),
                "Cycle-type weights disagree with the independent labelled recurrence.")
    return {"cycle_type_count": count, "labelled_model_count": labelled_model_count(n, tuple(lengths)),
            "complete_description": {"lengths": lengths, "nonnegative_multiplicities": True,
                                     "sum_of_length_times_multiplicity": n},
            "records": records,
            "records_policy": "All records shown when count <= 10000; otherwise the complete multiplicity constraint and exact counts remain."}


def specimen_view(labels: list, p: tuple[int, ...], predicate: dict) -> dict:
    cycles = cycle_decomposition(p)
    witnesses = [labels[i] for cycle in cycles if evaluate_length(predicate, len(cycle)) for i in cycle]
    # Enumeration order is retained for the source table and complete witness
    # set. The first label in a drawn cyclic segment is an incidental cut.
    witness_set = set(witnesses)
    witnesses = [label for label in labels if label in witness_set]
    native_record = {"labels": labels, "successor": [labels[p[i]] for i in range(len(p))]}
    return {**deepcopy(native_record), "successor_indices": list(p),
            "source_table": {str(labels[i]): labels[p[i]] for i in range(len(p))},
            "sha256": digest(native_record),
            "cycles": [{"id": f"orbit_{j + 1}", "length": len(cycle),
                        "labels": [labels[i] for i in cycle], "unit_cells": [labels[i] for i in cycle],
                        "good": evaluate_length(predicate, len(cycle)), "cyclic_cut_is_arbitrary": True}
                       for j, cycle in enumerate(cycles)],
            "witnesses": witnesses, "witness_policy": "The full set; no individual state is selected as uniform across models."}


def countermodel_from_path(labels: list, path: list[int], laws: list[int], predicate: dict) -> dict:
    n, offset = len(labels), 0
    p = list(range(n))
    cycles = []
    for d in path:
        cycle = list(range(offset, offset + d))
        for i, value in enumerate(cycle):
            p[value] = cycle[(i + 1) % d]
        cycles.append([labels[i] for i in cycle])
        offset += d
    require(offset == n, "A countermodel path did not use exactly n states.")
    permutation = tuple(p)
    require(all(permutation_power(permutation, k) == tuple(range(n)) for k in laws),
            "A constructed countermodel violated a native global law.")
    require(not native_witness_set(permutation, predicate), "A constructed countermodel has a required witness.")
    return {"lengths": path, "cycles": cycles, "permutation": {str(labels[i]): labels[p[i]] for i in range(n)},
            "witnesses": [], "selection_rule": "Fewest segments, then breadth-first discovery with increasing segment lengths."}


def reader_geometry_key(reader: dict) -> dict:
    return {key: reader[key] for key in ("n", "palette", "witness_free_lengths", "residual", "selected_certificate", "geometry")}


def compile_validated(entry: dict) -> dict:
    source, target = entry["source"], entry["target"]
    n, labels, laws, map_name, p = source_data(source)
    predicates = target_obligations(target)
    period_bound, allowed = allowed_lengths(n, laws)
    census = class_census(n, allowed)
    obligations, readers = [], []
    for index, predicate in enumerate(predicates):
        good = [d for d in allowed if evaluate_length(predicate, d)]
        bad = [d for d in allowed if d not in good]
        graph, path = residual_graph(n, bad)
        validate_graph(n, bad, graph)
        selected = select_certificate(n, bad)
        valid = path is None
        bad_count = labelled_model_count(n, tuple(bad))
        require(valid == (bad_count == 0), "Native counting and residual completion disagree.")
        specimen = specimen_view(labels, p, predicate) if p is not None else None
        if specimen is not None:
            require(set(specimen["witnesses"]) == {labels[i] for i in native_witness_set(p, predicate)},
                    "The plotted specimen witness set disagrees with native iteration.")
        panel_id = entry["id"] if len(predicates) == 1 else f"{entry['id']}__witness_{index + 1}"
        reader = {"id": panel_id, "native_id": entry["id"], "obligation_index": index,
                  "obligation_count": len(predicates), "n": n, "map_name": map_name,
                  "scope": {"power_laws": laws, "target": deepcopy(target),
                            "target_label": target_text(target, map_name), "enumeration_exhaustive": True},
                  "predicate": deepcopy(predicate), "predicate_label": predicate_text(predicate, map_name),
                  "palette": [{"length": d, "good": d in good, "unit_cells": list(range(d))} for d in allowed],
                  "allowed_lengths": allowed, "witness_free_lengths": bad,
                  "specimen": specimen, "residual": graph, "selected_certificate": selected,
                  "geometry": {"unit_length": 1, "total_units": n, "measure": "one state per unit of length",
                               "assembly": "exact concatenation without gaps or overlap"},
                  "legend": {"palette": "Every orbit length admitted by the global laws and finite cardinality appears.",
                             "good": "Every state of this length satisfies the displayed point predicate.",
                             "segment": "Labels follow the native successor; the last returns to the first.",
                             "residual": "Each row includes every fitting witness-free segment length.",
                             "zero": "Zero remaining units means exact completion of the finite state set.",
                             "freedom": "State names, cyclic cuts, orbit order, and multiplicities may vary as the native laws permit.",
                             "quantifiers": "Separate panels for separate existentials do not supply one common state."}}
        geometry_hash = digest(reader_geometry_key(reader))
        countermodel = None if path is None else countermodel_from_path(labels, path, laws, predicate)
        reader["additional_model"] = None
        if countermodel is not None:
            label_indices = {label: i for i, label in enumerate(labels)}
            additional_p = tuple(label_indices[countermodel["permutation"][str(label)]] for label in labels)
            reader["additional_model"] = specimen_view(labels, additional_p, predicate)
            reader["additional_model"]["role"] = "An additional operation on the same finite labels satisfying the displayed global laws."
        obligations.append({"index": index, "predicate": deepcopy(predicate), "good_lengths": good,
                            "witness_free_lengths": bad, "status": "PROVED" if valid else "REFUTED",
                            "witness_free_cycle_types": cycle_type_count(n, tuple(bad)),
                            "witness_free_labelled_models": bad_count, "countermodel": countermodel,
                            "selected_certificate": selected, "geometry_sha256": geometry_hash,
                            "fixed_label_works_for_all_models": n > 0 and not bad,
                            "equivariant_single_witness_selector": valid and n == 1,
                            "selector_scope": "Labels are opaque and no external order or distinguished state is supplied."})
        readers.append(reader)
    valid = all(result["status"] == "PROVED" for result in obligations)
    return {"id": entry["id"], "status": "PROVED" if valid else "REFUTED", "n": n,
            "global_exponent_gcd": period_bound, "allowed_lengths": allowed,
            "native_scope": "Every total operation on the stated finite set satisfying all global power laws.",
            "native_source": deepcopy(source), "native_target": deepcopy(target), "census": census,
            "obligations": obligations, "specimen_sha256": readers[0]["specimen"]["sha256"] if p is not None else None,
            "reader_panels": readers}


def compile_entry(entry: dict) -> dict:
    identifier = entry.get("id", "invalid_input") if isinstance(entry, dict) else "invalid_input"
    try:
        if not isinstance(entry, dict) or not isinstance(identifier, str):
            raise InvalidInput("A native entry needs a string identifier.")
        # Extra top-level annotations, including expected answers, are not read.
        native = {key: deepcopy(entry[key]) for key in ("id", "source", "target")}
        return compile_validated(native)
    except Unsupported as error:
        return {"id": identifier, "status": "UNSUPPORTED", "reason": str(error), "native_target_refuted": False}
    except InvalidInput as error:
        return {"id": identifier, "status": "INVALID_INPUT", "reason": str(error), "native_target_refuted": False}
    except (KeyError, TypeError, IndexError) as error:
        return {"id": identifier, "status": "INVALID_INPUT", "reason": f"Invalid input schema: {error}",
                "native_target_refuted": False}


def expand_entries(payload: dict) -> list[dict]:
    entries = payload.get("inputs", [payload])
    result = []
    for entry in entries:
        result.append({key: deepcopy(entry[key]) for key in ("id", "source", "target")})
        for scope in entry.get("scopes", []):
            result.append({key: deepcopy(scope[key]) for key in ("id", "source", "target")})
    identifiers = [entry["id"] for entry in result]
    if len(set(identifiers)) != len(identifiers):
        raise InvalidInput("Expanded native entries must have distinct identifiers.")
    return result


def compile_payload(payload: dict) -> tuple[dict, dict]:
    results = [compile_entry(entry) for entry in expand_entries(payload)]
    comparisons = []
    for i, left in enumerate(results):
        if left.get("specimen_sha256") is None:
            continue
        for right in results[i + 1:]:
            if right.get("specimen_sha256") == left["specimen_sha256"]:
                comparisons.append({"ids": [left["id"], right["id"]], "same_native_specimen": True,
                                    "same_native_model_class": left["n"] == right["n"] and left["allowed_lengths"] == right["allowed_lengths"],
                                    "same_geometry": [o["geometry_sha256"] for o in left["obligations"]] ==
                                                     [o["geometry_sha256"] for o in right["obligations"]],
                                    "universal_statuses": [left["status"], right["status"]]})
    producer = {"schema": "q182-scope-geometry-producer-v1", "results": results, "scope_comparisons": comparisons}
    reader = {"schema": "q182-scope-geometry-reader-v1", "scenarios": [panel for result in results for panel in result.get("reader_panels", [])],
              "contract": "Native scope, complete palette and residual geometry only; no universal verdict, countermodel path, or selected uniform witness."}
    return producer, reader


def atom(exponent: int) -> dict:
    return {"kind": "returns", "exponent": exponent}


def entry_for(identifier: str, n: int, laws: list[int], predicate: dict, p: tuple[int, ...] | None = None) -> dict:
    source: dict[str, Any] = {"n": n, "power_laws": laws}
    if p is not None:
        source.update({"labels": list(range(n)), "enumeration_exhaustive": True,
                       "specimen": {str(i): p[i] for i in range(n)}})
    return {"id": identifier, "source": source, "target": {"kind": "forall_exists", "witness": predicate}}


def check_reader(reader: dict) -> None:
    n, laws = reader["n"], reader["scope"]["power_laws"]
    obligations = target_obligations(reader["scope"]["target"])
    require(reader["obligation_count"] == len(obligations) and reader["predicate"] == obligations[reader["obligation_index"]],
            "The reader changed the quantified target or merged separate witness variables.")
    require(reader["geometry"]["unit_length"] == 1 and reader["geometry"]["total_units"] == n,
            "The drawing's additive population scale is inconsistent.")
    _, allowed = allowed_lengths(n, laws)
    require(reader["allowed_lengths"] == allowed, "Reader palette does not cover the native class.")
    require([record["length"] for record in reader["palette"]] == allowed, "A palette length was omitted.")
    bad = []
    for record in reader["palette"]:
        d = record["length"]
        require(record["unit_cells"] == list(range(d)), "A palette segment has the wrong length.")
        require(record["good"] == evaluate_length(reader["predicate"], d), "A palette predicate mark is wrong.")
        if not record["good"]:
            bad.append(d)
    require(reader["witness_free_lengths"] == bad, "The witness-free grammar is wrong.")
    validate_graph(n, bad, reader["residual"])
    require(reader["selected_certificate"] == select_certificate(n, bad), "The selected shortcut is not native-derived.")
    forbidden = {"status", "verdict", "countermodel", "counterexample", "search_trace", "selected_witness", "uniform_witness"}
    def inspect(value: Any) -> None:
        if isinstance(value, dict):
            require(not forbidden.intersection(value), "A producer answer leaked into reader data.")
            for item in value.values():
                inspect(item)
        elif isinstance(value, list):
            for item in value:
                inspect(item)
    inspect(reader)
    for specimen in (reader["specimen"], reader.get("additional_model")):
        if specimen is None:
            continue
        labels, recovered = specimen["labels"], {}
        for cycle in specimen["cycles"]:
            values = cycle["labels"]
            require(len(values) == cycle["length"] and cycle["unit_cells"] == values, "A specimen segment lost a native label.")
            require(cycle["good"] == evaluate_length(reader["predicate"], cycle["length"]),
                    "A native segment has the wrong point-predicate mark.")
            for i, value in enumerate(values):
                require(str(value) not in recovered, "A state was duplicated in disjoint native segments.")
                recovered[str(value)] = values[(i + 1) % len(values)]
        require(len(recovered) == n and recovered == specimen["source_table"], "The reader cannot reconstruct the full native map.")
        p = tuple(specimen["successor_indices"])
        require(specimen["successor"] == [labels[p[i]] for i in range(n)] and
                specimen["source_table"] == {str(labels[i]): labels[p[i]] for i in range(n)},
                "The displayed successor records denote different native operations.")
        require(all(permutation_power(p, k) == tuple(range(n)) for k in laws),
                "A displayed native operation violates a source law.")
        require(specimen["witnesses"] == [labels[i] for i in range(n) if i in native_witness_set(p, reader["predicate"])],
                "The reader marks the wrong native witness set.")
        require(specimen["sha256"] == digest({"labels": labels, "successor": specimen["successor"]}),
                "The source-only specimen hash changed.")


def relabelling_control(reader: dict) -> dict | None:
    """An optional concrete transport example, not a uniform witness choice."""
    specimen = reader["specimen"]
    if specimen is None:
        return None
    labels, p = specimen["labels"], tuple(specimen["successor_indices"])
    witnesses = native_witness_set(p, reader["predicate"])
    others = [i for i in range(len(p)) if i not in witnesses]
    if not witnesses or len(witnesses) > len(others):
        return None
    sigma = list(range(len(p)))
    for left, right in zip(sorted(witnesses), others):
        sigma[left], sigma[right] = right, left
    inverse = {sigma[i]: i for i in range(len(p))}
    conjugate = tuple(sigma[p[inverse[i]]] for i in range(len(p)))
    changed_witnesses = native_witness_set(conjugate, reader["predicate"])
    require(changed_witnesses == {sigma[i] for i in witnesses} and not witnesses.intersection(changed_witnesses),
            "The native relabelling did not transport its entire witness set.")
    require(all(permutation_power(conjugate, k) == tuple(range(len(p))) for k in reader["scope"]["power_laws"]),
            "Conjugation changed a global power law.")
    return {"native_id": reader["native_id"], "predicate": reader["predicate"],
            "bijection_on_labels": {str(labels[i]): labels[sigma[i]] for i in range(len(p))},
            "original_witnesses": [labels[i] for i in sorted(witnesses)],
            "relabelled_witnesses": [labels[i] for i in sorted(changed_witnesses)],
            "relabelled_native_table": {str(labels[i]): labels[conjugate[i]] for i in range(len(p))},
            "preserved_global_laws": reader["scope"]["power_laws"],
            "selection_note": "The bijection is an explicit permissible change; no label is declared canonical."}


def self_test(directory: Path) -> dict:
    test_predicates = [atom(0), atom(1), atom(2), atom(3), atom(7),
                       {"kind": "and", "args": [atom(2), atom(3)]},
                       {"kind": "or", "args": [atom(2), atom(3)]},
                       {"kind": "not", "arg": atom(2)},
                       {"kind": "and", "args": [{"kind": "or", "args": [atom(2), atom(3)]}, {"kind": "not", "arg": atom(1)}]}]
    bounds = (1, 2, 3, 4, 6, 12, 28, 84)
    total_permutations = joint_checks = point_checks = relabelling_checks = 0
    class_checks = []
    separate_common_differences = 0
    for n in range(8):
        class_counts = {k: 0 for k in bounds}
        bad_counts = {(k, j): 0 for k in bounds for j in range(len(test_predicates))}
        for p in permutations(range(n)):
            total_permutations += 1
            cycles = cycle_decomposition(p)
            lengths = {x: len(cycle) for cycle in cycles for x in cycle}
            powers = {r: permutation_power(p, r) for r in range(8)}
            native_sets = {r: {x for x in range(n) if powers[r][x] == x} for r in powers}
            for r in range(8):
                derived = {x for x in range(n) if r % lengths[x] == 0}
                require(derived == native_sets[r], "Native iteration disagrees with derived period arithmetic.")
                point_checks += n
                for s in range(8):
                    common = native_sets[r] & native_sets[s]
                    derived_common = {x for x in range(n) if r % lengths[x] == 0 and s % lengths[x] == 0}
                    require(common == derived_common, "Common-witness semantics were replaced by separate witnesses.")
                    joint_checks += 1
                    separate_common_differences += bool(native_sets[r]) and bool(native_sets[s]) and not bool(common)
            sets = []
            for predicate in test_predicates:
                actual = {x for x in range(n) if evaluate_atoms(predicate, {r: x in native_sets[r] for r in range(8)})}
                expected = {x for x in range(n) if evaluate_length(predicate, lengths[x])}
                require(actual == expected, "Boolean witness evaluation disagrees with native iteration.")
                sets.append(actual)
            for k in bounds:
                lawful = permutation_power(p, k) == tuple(range(n))
                require(lawful == all(k % len(cycle) == 0 for cycle in cycles), "Native global-law classification failed.")
                if lawful:
                    class_counts[k] += 1
                    for j, witnesses in enumerate(sets):
                        bad_counts[k, j] += not bool(witnesses)
            # Every small native specimen is decoded from successor-order strips.
            specimen = specimen_view(list(range(n)), p, atom(2))
            recovered = {cycle["labels"][j]: cycle["labels"][(j + 1) % cycle["length"]]
                         for cycle in specimen["cycles"] for j in range(cycle["length"])}
            require(recovered == {i: p[i] for i in range(n)}, "An orbit segment failed to recover its native map.")
            if n <= 4:
                for sigma in permutations(range(n)):
                    inverse = {sigma[i]: i for i in range(n)}
                    conjugate = tuple(sigma[p[inverse[i]]] for i in range(n))
                    for predicate, witnesses in zip(test_predicates, sets):
                        require(native_witness_set(conjugate, predicate) == {sigma[x] for x in witnesses},
                                "Full witness sets failed equivariance under relabelling.")
                        relabelling_checks += 1
        for k in bounds:
            _, allowed = allowed_lengths(n, [k])
            census = class_census(n, allowed)
            require(census["labelled_model_count"] == class_counts[k], "The complete cycle-type census has a wrong labelled weight.")
            for j, predicate in enumerate(test_predicates):
                result = compile_entry(entry_for("audit", n, [k], predicate))
                expected = "PROVED" if bad_counts[k, j] == 0 else "REFUTED"
                require(result["status"] == expected, "The quantified native verdict disagrees with exhaustive permutations.")
                require(result["obligations"][0]["witness_free_labelled_models"] == bad_counts[k, j],
                        "The compiler counted the wrong witness-free models.")
                check_reader(result["reader_panels"][0])
            class_checks.append({"n": n, "global_power": k, "labelled_models": class_counts[k],
                                 "cycle_types": census["cycle_type_count"], "predicates_checked": len(test_predicates)})
    require(separate_common_differences > 0, "The joint-witness audit did not exercise incompatible witnesses.")
    # Native guards separate rejected inputs from false targets.
    guards = []
    def guard(name: str, entry: dict, wanted: str) -> None:
        result = compile_entry(entry)
        require(result["status"] == wanted and result["native_target_refuted"] is False,
                f"Invalid native guard outcome: {name}.")
        guards.append({"case": name, "status": wanted})
    for k in (0, -1, True, 2.5):
        guard(f"invalid global exponent {k!r}", entry_for("invalid", 2, [k], atom(1)), "UNSUPPORTED")
    guard("missing global law", entry_for("invalid", 2, [], atom(1)), "UNSUPPORTED")
    for r in (-1, True, 1.5):
        guard(f"invalid local exponent {r!r}", entry_for("invalid", 2, [2], atom(r)), "UNSUPPORTED")
    unknown = entry_for("invalid", 2, [2], atom(1))
    unknown["source"]["hidden_semantic_premise"] = True
    guard("unknown source premise", unknown, "UNSUPPORTED")
    nonexhaustive = entry_for("invalid", 2, [2], atom(1), (1, 0))
    nonexhaustive["source"]["enumeration_exhaustive"] = False
    guard("nonexhaustive native list", nonexhaustive, "UNSUPPORTED")
    collision = entry_for("invalid", 2, [2], atom(1), (1, 0))
    collision["source"]["labels"] = [1, "1"]
    guard("colliding native labels", collision, "INVALID_INPUT")
    guard("specimen violates law", entry_for("invalid", 3, [2], atom(1), (1, 2, 0)), "INVALID_INPUT")
    guard("specimen not bijective", entry_for("invalid", 2, [2], atom(1), (0, 0)), "INVALID_INPUT")
    guard("unsupported witness predicate", entry_for("invalid", 2, [2], {"kind": "chosen_label", "value": 0}), "UNSUPPORTED")
    # Certificate selection must admit a genuine modular and a genuine finite-gap case.
    modular = compile_entry(entry_for("modular_control", 7, [2], atom(1)))
    require(modular["reader_panels"][0]["selected_certificate"]["modulus"] == 2, "The modular certificate was not derived.")
    hole = compile_entry(entry_for("finite_gap_control", 5, [12], atom(2)))
    require(hole["status"] == "PROVED" and hole["reader_panels"][0]["selected_certificate"]["kind"] == "residual",
            "A finite monoid gap was incorrectly replaced by a gcd test.")
    empty = compile_entry(entry_for("empty_control", 0, [1], atom(0)))
    require(empty["status"] == "REFUTED" and empty["obligations"][0]["countermodel"]["lengths"] == [],
            "The empty native model was omitted.")
    all_good = compile_entry(entry_for("all_good_control", 4, [6], atom(0)))
    require(all_good["status"] == "PROVED" and all_good["obligations"][0]["witness_free_lengths"] == [],
            "The empty witness-free palette was mishandled.")
    independent = []
    large_profile_checks = 0
    relabelling_controls = []
    scope_transfer_checks = []
    hashes = {"engine_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    source_path = directory / "Q182-03-independent-inputs.json"
    if source_path.exists():
        payload = json.loads(source_path.read_text())
        producer, reader = compile_payload(payload)
        require(all(result["status"] in ("PROVED", "REFUTED") for result in producer["results"]),
                "An independent native input fell outside the frozen procedure.")
        for panel in reader["scenarios"]:
            check_reader(panel)
            control = relabelling_control(panel)
            if control is not None:
                relabelling_controls.append(control)
        # Each complete native cycle type is rebuilt as an actual permutation;
        # global equations and point predicates are then evaluated by table
        # composition, independently of the length predicate used in synthesis.
        for result in producer["results"]:
            n = result["n"]
            records = result["census"]["records"]
            require(records is not None, "Independent profile audit exceeded its explicit record budget.")
            actual_bad_types = [0] * len(result["obligations"])
            for record in records:
                p, offset = list(range(n)), 0
                for d in record["lengths"]:
                    for i in range(d):
                        p[offset + i] = offset + (i + 1) % d
                    offset += d
                require(offset == n, "An enumerated cycle type has the wrong finite cardinality.")
                permutation = tuple(p)
                require(all(permutation_power(permutation, k) == tuple(range(n)) for k in result["native_source"]["power_laws"]),
                        "An allowed cycle type produced an unlawful native operation.")
                for j, obligation in enumerate(result["obligations"]):
                    actual_bad_types[j] += not bool(native_witness_set(permutation, obligation["predicate"]))
                    large_profile_checks += 1
            for j, obligation in enumerate(result["obligations"]):
                require(actual_bad_types[j] == obligation["witness_free_cycle_types"],
                        "The larger native cycle-type audit disagrees with the quantified reduction.")
                model = obligation["countermodel"]
                if model is not None:
                    distances: list[int | None] = [0] + [None] * n
                    for total in range(1, n + 1):
                        options = [distances[total - d] + 1 for d in obligation["witness_free_lengths"]
                                   if d <= total and distances[total - d] is not None]
                        distances[total] = min(options) if options else None
                    require(len(model["lengths"]) == distances[n], "The chosen native countermodel is not a shortest assembly.")
            for obligation in result["obligations"]:
                model = obligation["countermodel"]
                if model is None:
                    continue
                labels = result["native_source"].get("labels", list(range(n)))
                index_by_label = {label: i for i, label in enumerate(labels)}
                native = tuple(index_by_label[model["permutation"][str(label)]] for label in labels)
                for other in producer["results"]:
                    if other["specimen_sha256"] != result["specimen_sha256"]:
                        continue
                    observations = []
                    for power in other["native_source"]["power_laws"]:
                        returned = permutation_power(native, power)
                        bad_label = next((i for i in range(n) if returned[i] != i), None)
                        observations.append({"global_power": power, "holds": bad_label is None,
                                             "failure": None if bad_label is None else
                                             {"input": labels[bad_label], "output": labels[returned[bad_label]]}})
                    scope_transfer_checks.append({"additional_model_from": result["id"],
                                                  "tested_scope": other["id"], "native_law_tests": observations})
        annotated = deepcopy(payload)
        for native in annotated["inputs"]:
            native["expected_answer"] = "This annotation must not reach the compiler."
            for scope in native.get("scopes", []):
                scope["audit_only_native_witness"] = {"intentionally_wrong": True}
        require(compile_payload(annotated) == (producer, reader), "Expected answers affected synthesis.")
        native_only = {"schema": "q182-03-native-only-v1", "inputs": expand_entries(payload)}
        write_json(directory / "independent-native-only.json", native_only)
        require(compile_payload(native_only) == (producer, reader), "Flattening independent scopes changed native semantics.")
        write_json(directory / "compiled.json", producer)
        write_json(directory / "reader-data.json", reader)
        hashes["independent_input_sha256"] = hashlib.sha256(source_path.read_bytes()).hexdigest()
        hashes["independent_native_only_sha256"] = hashlib.sha256((directory / "independent-native-only.json").read_bytes()).hexdigest()
        procedure = directory / "Q182-03-procedure.md"
        if procedure.exists():
            hashes["frozen_procedure_sha256"] = hashlib.sha256(procedure.read_bytes()).hexdigest()
        independent = [{"id": result["id"], "status": result["status"], "allowed_lengths": result["allowed_lengths"],
                        "cycle_types": result["census"]["cycle_type_count"], "labelled_models": result["census"]["labelled_model_count"],
                        "specimen_sha256": result["specimen_sha256"],
                        "obligations": [{"status": item["status"], "good_lengths": item["good_lengths"],
                                         "bad_lengths": item["witness_free_lengths"],
                                         "countermodel_lengths": None if item["countermodel"] is None else item["countermodel"]["lengths"]}
                                        for item in result["obligations"]]} for result in producer["results"]]
    return {"status": "PASS", "all_permutations_n_0_through_7": total_permutations,
            "native_return_point_checks": point_checks, "common_witness_pair_checks": joint_checks,
            "separate_exists_but_no_common_witness_cases": separate_common_differences,
            "exhaustive_relabelling_predicate_checks_n_0_through_4": relabelling_checks,
            "independent_profile_predicate_checks": large_profile_checks,
            "same_label_relabelling_controls": relabelling_controls,
            "countermodel_scope_transfer_checks": scope_transfer_checks,
            "class_checks": class_checks, "semantic_guards": guards, "independent_inputs": independent,
            "file_sha256": hashes,
            "certificates_checked": ["Complete native palette", "Every reachable residual and permitted outgoing edge",
                                     "Exact removed-plus-remaining segment lengths", "Native specimen recovery",
                                     "Whole witness sets, including joint Boolean predicates", "No reader verdict leakage",
                                     "Shortest countermodel assembly", "Exact labelled cycle-type weights",
                                     "Empty state set and empty bad palette", "Expected annotations ignored"],
            "limits": {"implementation_max_n": MAX_N, "explicit_cycle_type_records_max": MAX_PROFILE_RECORDS,
                       "predicate_depth_max": MAX_AST_DEPTH,
                       "meaning": "The unbounded native theorem is mathematical; these exhaustive runs audit finite code."}}


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--self-test", action="store_true", help="run exhaustive native and reader audits")
    mode.add_argument("--compile", type=Path, help="compile a native input or bundle")
    parser.add_argument("--output", type=Path, help="producer JSON or checks destination")
    parser.add_argument("--reader-data", type=Path, help="reader-only JSON destination")
    args = parser.parse_args()
    directory = Path(__file__).resolve().parent
    if args.compile:
        producer, reader = compile_payload(json.loads(args.compile.read_text()))
        output = args.output or directory / "compiled.json"
        write_json(output, producer)
        reader_path = args.reader_data or directory / "reader-data.json"
        write_json(reader_path, reader)
        print(json.dumps({"producer": str(output), "reader": str(reader_path),
                          "results": [{"id": result["id"], "status": result["status"]} for result in producer["results"]]}, indent=2))
    else:
        checks = self_test(directory)
        path = args.output or directory / "checks.json"
        write_json(path, checks)
        print(json.dumps({"status": checks["status"], "permutations": checks["all_permutations_n_0_through_7"],
                          "common_witness_checks": checks["common_witness_pair_checks"],
                          "independent": [{"id": result["id"], "status": result["status"]} for result in checks["independent_inputs"]],
                          "checks": str(path)}, indent=2))


if __name__ == "__main__":
    main()
