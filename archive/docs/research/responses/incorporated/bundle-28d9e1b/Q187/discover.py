#!/usr/bin/env python3
"""Discover predictive units and independent coordinates from finite native tables.

Input has exactly states, actions and observations. States are distinct strings.
Each actions[name] is a list of destination state IDs, in states order. Each
observations[name] is a list of exact JSON scalar labels in states order; labels
may be strings, integers, Booleans or null (their types remain distinct).

The persistent task is to answer every supplied observation after every finite
word of supplied actions. Neither a quotient nor a coordinate or visual hint is
an input. The algorithm constructs distinguishing experiments, the least exact
predictive state space, all action-compatible equivalences on it, and all
nontrivial pairs of such equivalences that give a Cartesian product bijection.
Observation values are decoded jointly from the product coordinates.

Python 3.10+, standard library only. Run INPUT.json OUTPUT.json or --self-test.
The independent verifier checks native equations and completeness of the
congruence enumeration by a Boolean-relation closure algorithm, distinct from
the union-find algorithm used by construction. No search cap is imposed:
the declared finite search can be expensive, up to Bell-number output size.
"""
from __future__ import annotations

import argparse
from collections import deque
from copy import deepcopy
from itertools import combinations
import json
from pathlib import Path
import random
import sys
from typing import Any


SCHEMA = "q187-02.discovery.v1"


class InputError(ValueError):
    pass


class CertificateError(ValueError):
    pass


def need(condition: bool, message: str) -> None:
    if not condition:
        raise CertificateError(message)


def scalar_key(value: Any) -> tuple[str, Any]:
    if value is None:
        return ("null", "")
    if isinstance(value, bool):
        return ("bool", value)
    if isinstance(value, int):
        return ("int", value)
    if isinstance(value, str):
        return ("str", value)
    raise InputError("Observation labels must be exact JSON scalars; floats are not accepted")


def exact_equal(left: Any, right: Any) -> bool:
    """JSON labels retain their types, including Boolean versus integer."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(exact_equal(left[k],right[k]) for k in left)
    if isinstance(left, (list,tuple)):
        return len(left) == len(right) and all(exact_equal(a,b) for a,b in zip(left,right))
    return left == right


def no_duplicates(items):
    result = {}
    for key, value in items:
        if key in result:
            raise InputError("Duplicate JSON field: " + key)
        result[key] = value
    return result


def no_constant(value):
    raise InputError("Nonfinite JSON constant: " + value)


def load_native(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=no_duplicates, parse_constant=no_constant)


def parse(data: Any):
    if not isinstance(data, dict) or set(data) != {"states", "actions", "observations"}:
        raise InputError("Input must have exactly states, actions and observations")
    states = data["states"]
    if not isinstance(states, list) or not states or any(not isinstance(s, str) for s in states):
        raise InputError("states must be a nonempty list of string IDs")
    if len(set(states)) != len(states):
        raise InputError("State IDs must be distinct")
    index = {s: i for i, s in enumerate(states)}
    n = len(states)
    actions, observations = {}, {}
    for field, destination in (("actions", actions), ("observations", observations)):
        raw = data[field]
        if not isinstance(raw, dict) or any(not isinstance(name, str) for name in raw):
            raise InputError(field + " must map string names to columns")
        for name in sorted(raw):
            values = raw[name]
            if not isinstance(values, list) or len(values) != n:
                raise InputError(field + " column has wrong length: " + name)
            if field == "actions":
                if any(not isinstance(v, str) or v not in index for v in values):
                    raise InputError("Action targets must be supplied state IDs")
                destination[name] = [index[v] for v in values]
            else:
                for value in values:
                    scalar_key(value)
                destination[name] = values[:]
    return states[:], actions, observations


def canonical(values) -> tuple[int, ...]:
    ids, answer = {}, []
    for value in values:
        if value not in ids:
            ids[value] = len(ids)
        answer.append(ids[value])
    return tuple(answer)


def classes(partition: tuple[int, ...] | list[int]) -> list[list[int]]:
    result = [[] for _ in range(max(partition, default=-1)+1)]
    for i, block in enumerate(partition):
        result[block].append(i)
    return result


def pair_key(i: int, j: int) -> tuple[int, int]:
    return (min(i, j), max(i, j))


def evaluate(start: int, word: list[str] | tuple[str, ...], actions) -> int:
    for action in word:
        start = actions[action][start]
    return start


def refine(states, actions, observations, counters):
    n = len(states)
    names = list(observations)
    part = canonical(tuple(scalar_key(observations[name][i]) for name in names)
                     for i in range(n))
    counters["initial_observation_scalar_reads"] = n*len(names)
    representatives = [block[0] for block in classes(part)]
    witnesses = {}
    for i, j in combinations(range(len(representatives)), 2):
        x, y = representatives[i], representatives[j]
        reading = next(name for name in names
                       if scalar_key(observations[name][x]) != scalar_key(observations[name][y]))
        witnesses[(i, j)] = ((), reading)
    initial_count = len(representatives)
    rounds = []
    while True:
        counters["refinement_passes"] += 1
        counters["refinement_transition_lookups"] += n*len(actions)
        new = canonical((part[i],) + tuple(part[column[i]] for column in actions.values())
                        for i in range(n))
        if new == part:
            break
        new_classes = classes(new)
        new_reps = [block[0] for block in new_classes]
        new_witnesses, split_evidence = {}, []
        for i, j in combinations(range(len(new_reps)), 2):
            x, y = new_reps[i], new_reps[j]
            if part[x] != part[y]:
                witness = witnesses[pair_key(part[x], part[y])]
            else:
                action = next(a for a, column in actions.items()
                              if part[column[x]] != part[column[y]])
                x1, y1 = actions[action][x], actions[action][y]
                tail, reading = witnesses[pair_key(part[x1], part[y1])]
                witness = ((action,) + tail, reading)
                counters["distinguishing_word_extensions"] += 1
                split_evidence.append({"states": [states[x], states[y]],
                    "old_class": part[x], "new_classes": [i, j],
                    "word": list(witness[0]), "reading": reading,
                    "first_action":action,"prior_word":list(tail),
                    "successor_states":[states[x1],states[y1]],
                    "prior_classes":[part[x1],part[y1]]})
            new_witnesses[(i, j)] = witness
        rounds.append({"round": len(rounds)+1, "before_blocks": len(representatives),
                       "after_blocks": len(new_reps), "new_distinctions": split_evidence})
        part, representatives, witnesses = new, new_reps, new_witnesses
    counters["strict_refinement_rounds"] = len(rounds)
    return part, witnesses, {"initial_experiment": [], "initial_blocks": initial_count,
                              "rounds": rounds, "stable_blocks": len(representatives)}


def union_find_closure(base, x, y, actions, counters):
    """Least action-compatible equivalence extending base and x=y."""
    counters["congruence_closure_calls"] += 1
    k = len(base)
    parent = list(range(k))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        i, j = find(i), find(j)
        if i == j:
            return False
        if i > j:
            i, j = j, i
        parent[j] = i
        return True

    for block in classes(base):
        for i in block[1:]:
            union(block[0], i)
    union(x, y)
    changed = True
    while changed:
        changed = False
        grouped = {}
        for i in range(k):
            grouped.setdefault(find(i), []).append(i)
        for block in grouped.values():
            for i in block[1:]:
                for column in actions.values():
                    counters["congruence_action_table_reads"] += 2
                    if union(column[block[0]], column[i]):
                        counters["congruence_forced_image_merges"] += 1
                        changed = True
    return canonical(find(i) for i in range(k))


def all_congruences(k, actions, counters):
    identity = tuple(range(k))
    found = {identity: None}
    queue = deque([identity])
    while queue:
        part = queue.popleft()
        reps = [block[0] for block in classes(part)]
        for x, y in combinations(reps, 2):
            result = union_find_closure(part, x, y, actions, counters)
            if result not in found:
                found[result] = (part, x, y)
                queue.append(result)
    ordered = sorted(found, key=lambda p: (-len(set(p)), p))
    indices = {part: i for i, part in enumerate(ordered)}
    records = []
    for i, part in enumerate(ordered):
        origin = found[part]
        records.append({"id": i, "block_of": list(part), "classes": classes(part),
                        "generated_from": None if origin is None else {
                            "congruence": indices[origin[0]], "merge_units": list(origin[1:])}})
    counters["congruences_found"] = len(records)
    return records


def make_factor(alpha_record, beta_record, qactions, qobservations, states, source_map, counters):
    alpha, beta = alpha_record["block_of"], beta_record["block_of"]
    rows, cols = classes(alpha), classes(beta)
    if len(rows)*len(cols) != len(alpha):
        return None
    counters["factor_size_compatible_pairs"] += 1
    cells = [[None]*len(cols) for _ in rows]
    for i, (r, c) in enumerate(zip(alpha, beta)):
        counters["factor_intersection_insertions"] += 1
        if cells[r][c] is not None:
            return None
        cells[r][c] = i
    if any(x is None for row in cells for x in row):
        return None
    row_actions, col_actions = {}, {}
    for name, column in qactions.items():
        row_actions[name] = [alpha[column[block[0]]] for block in rows]
        col_actions[name] = [beta[column[block[0]]] for block in cols]
        counters["factor_axis_transition_reads"] += len(rows)+len(cols)
    return {"congruences": [alpha_record["id"], beta_record["id"]],
            "row_classes": rows, "column_classes": cols,
            "unit_coordinates": [[r, c] for r, c in zip(alpha, beta)],
            "source_coordinates": {s: [alpha[source_map[s]], beta[source_map[s]]] for s in states},
            "cells": cells, "row_actions": row_actions, "column_actions": col_actions,
            "joint_observation_decoder": {
                name: [[column[i] for i in row] for row in cells]
                for name, column in qobservations.items()}}


def derive(data: Any, check_output: bool = True) -> dict[str, Any]:
    states, actions, observations = parse(data)
    counters = {"native_states": len(states), "native_actions": len(actions),
        "native_readings": len(observations), "refinement_passes": 0,
        "refinement_transition_lookups": 0, "distinguishing_word_extensions": 0,
        "congruence_closure_calls": 0, "congruence_action_table_reads": 0,
        "congruence_forced_image_merges": 0, "factor_pairs_considered": 0,
        "factor_size_compatible_pairs": 0, "factor_intersection_insertions": 0,
        "factor_axis_transition_reads": 0}
    part, witnesses, refinement = refine(states, actions, observations, counters)
    blocks = classes(part)
    reps = [block[0] for block in blocks]
    k = len(blocks)
    source_map = {s: part[i] for i, s in enumerate(states)}
    qactions = {name: [part[column[i]] for i in reps] for name, column in actions.items()}
    qobservations = {name: [column[i] for i in reps] for name, column in observations.items()}
    distinctions = []
    for (i, j), (word, reading) in sorted(witnesses.items()):
        x = evaluate(reps[i], word, actions)
        y = evaluate(reps[j], word, actions)
        distinctions.append({"units": [i, j], "word": list(word), "reading": reading,
                             "values": [observations[reading][x], observations[reading][y]]})
    predicates = []
    for i in range(k):
        clauses = []
        for j in range(k):
            if i == j:
                continue
            word, reading = witnesses[pair_key(i,j)]
            value = observations[reading][evaluate(reps[i],word,actions)]
            clauses.append({"word":list(word),"reading":reading,"expected":value,"excludes_unit":j})
        predicates.append({"unit":i,"all_of":clauses})
    congruences = all_congruences(k, qactions, counters)
    proper = [record for record in congruences if 1 < len(record["classes"]) < k]
    factors = []
    for alpha, beta in combinations(proper, 2):
        counters["factor_pairs_considered"] += 1
        factor = make_factor(alpha, beta, qactions, qobservations, states, source_map, counters)
        if factor is not None:
            factors.append(factor)
    result = {
        "schema": SCHEMA,
        "native": {"states": states,
                   "actions": {a: [states[j] for j in col] for a, col in actions.items()},
                   "observations": observations},
        "task": "Answer every supplied reading after every finite word of supplied actions.",
        "refinement": refinement,
        "quotient": {"classes": [[states[i] for i in block] for block in blocks],
                     "representatives": [states[i] for i in reps],
                     "source_to_unit": source_map, "actions": qactions,
                     "observations": qobservations, "distinguishers": distinctions,
                     "unit_predicates":predicates},
        "congruences": congruences, "product_factors": factors,
        "geometry": {
            "chosen_kind": "product_grid" if factors else "quotient_transition_graph",
            "chosen_factor": 0 if factors else None,
            "all_valid_factor_alternatives": list(range(len(factors))),
            "policy": "Use a certified nontrivial two-coordinate product when one exists; otherwise use the predictive-unit transition graph. Preserve all factor ties; the first is only a deterministic source-order choice.",
            "optimality_claim": None,
            "meaning": {
                "unit_mark": "one equivalence class of native states with identical readings after every action word",
                "action_edge": "the induced native action on a predictive unit",
                "row_or_column": "one class of an action-compatible equivalence computed on predictive units",
                "grid_cell": "the unique predictive unit in that row-class and column-class intersection",
                "axis_action": "the induced quotient action; both axis updates together equal the native action",
                "cell_reading": "the supplied native observation, decoded jointly from the coordinate pair",
                "missing_factor": "no exact product of two proper action-compatible quotient maps exists; this does not rule out other drawings"}},
        "counters": counters,
        "bounds": {"strict_refinement_rounds_at_most": len(states)-refinement["initial_blocks"],
                   "predictive_units": k, "pair_distinguishers": k*(k-1)//2,
                   "congruences_at_most": "Bell(predictive_units)",
                   "quotient_graph_vertices": k, "quotient_graph_directed_edges": k*len(actions),
                   "counter_scope": "Instrumented construction table accesses and iterations only; parsing, serialization, independent verification, physical drawing and human reading are separate costs."}}
    if check_output:
        verify(data, result)
    return result


def relation_closure(base, x, y, actions):
    """Independent closure using a Boolean relation and transitive saturation."""
    k = len(base)
    rows = [sum(1 << j for j in range(k) if base[i] == base[j]) for i in range(k)]
    rows[x] |= 1 << y
    rows[y] |= 1 << x
    while True:
        old = tuple(rows)
        for i in range(k):
            for j in range(k):
                if rows[i] & (1 << j):
                    for column in actions.values():
                        rows[column[i]] |= 1 << column[j]
                        rows[column[j]] |= 1 << column[i]
        for middle in range(k):
            for i in range(k):
                if rows[i] & (1 << middle):
                    rows[i] |= rows[middle]
        if tuple(rows) == old:
            return canonical(rows)


def verify(data: Any, result: Any) -> None:
    """Check exact semantics and exhaustive factor claims; do not trust counters."""
    states, actions, observations = parse(data)
    n, index = len(states), {s: i for i, s in enumerate(states)}
    normalized = {"states": states,
                  "actions": {a: [states[i] for i in col] for a, col in actions.items()},
                  "observations": observations}
    need(isinstance(result, dict) and result.get("schema") == SCHEMA, "Wrong discovery schema")
    need(exact_equal(result.get("native"),normalized), "Certificate concerns another native model")
    q = result.get("quotient", {})
    source = q.get("source_to_unit", {})
    need(isinstance(source, dict) and set(source) == set(states), "Missing source-to-unit map")
    part = tuple(source[s] for s in states)
    need(all(isinstance(i, int) and not isinstance(i, bool) and i >= 0 for i in part), "Invalid unit IDs")
    need(part == canonical(part), "Unit IDs are not canonical")
    blocks = classes(part)
    k, reps = len(blocks), [block[0] for block in blocks]
    need(q.get("classes") == [[states[i] for i in b] for b in blocks], "Incorrect native class membership")
    need(q.get("representatives") == [states[i] for i in reps], "Incorrect representatives")
    expected_actions = {a: [part[col[i]] for i in reps] for a, col in actions.items()}
    expected_observations = {o: [col[i] for i in reps] for o, col in observations.items()}
    need(exact_equal(q.get("actions"),expected_actions), "Incorrect induced action")
    need(exact_equal(q.get("observations"),expected_observations), "Incorrect induced observation")
    for block in blocks:
        r = block[0]
        for i in block:
            need(all(part[col[i]] == part[col[r]] for col in actions.values()), "Predictive equivalence is not action stable")
            need(all(scalar_key(col[i]) == scalar_key(col[r]) for col in observations.values()), "Predictive equivalence loses an observation")
    seen = set()
    for witness in q.get("distinguishers", []):
        pair = tuple(witness["units"])
        need(len(pair) == 2 and 0 <= pair[0] < pair[1] < k and pair not in seen, "Bad distinguisher pair")
        seen.add(pair)
        word, reading = witness["word"], witness["reading"]
        need(isinstance(word, list) and all(a in actions for a in word) and reading in observations, "Bad experiment")
        x, y = [evaluate(reps[i], word, actions) for i in pair]
        values = [observations[reading][x], observations[reading][y]]
        need(exact_equal(witness["values"],values) and scalar_key(values[0]) != scalar_key(values[1]), "Experiment does not distinguish its units")
    need(seen == set(combinations(range(k), 2)), "Minimality is missing a distinguishing experiment")
    predicates = q.get("unit_predicates",[])
    need(len(predicates) == k, "Missing generated concept definitions")
    for i,predicate in enumerate(predicates):
        need(predicate["unit"] == i, "Wrong generated predicate index")
        clauses = predicate["all_of"]
        need([c["excludes_unit"] for c in clauses] == [j for j in range(k) if j != i], "Concept definition does not exclude every other unit")
        for clause in clauses:
            j,word,reading = clause["excludes_unit"],clause["word"],clause["reading"]
            x,y = evaluate(reps[i],word,actions),evaluate(reps[j],word,actions)
            need(exact_equal(clause["expected"],observations[reading][x]), "Concept clause is false on its representative")
            need(scalar_key(observations[reading][x]) != scalar_key(observations[reading][y]), "Concept clause does not exclude its rival")
    for stage in result.get("refinement", {}).get("rounds", []):
        for witness in stage["new_distinctions"]:
            need(all(s in index for s in witness["states"]), "Split names unknown state")
            action,tail = witness["first_action"],witness["prior_word"]
            need(action in actions and witness["word"] == [action]+tail,"Split word is not its recorded composition")
            need(witness["successor_states"] == [states[actions[action][index[s]]] for s in witness["states"]],
                 "Split dependency has the wrong successor states")
            x, y = [evaluate(index[s], witness["word"], actions) for s in witness["states"]]
            col = observations[witness["reading"]]
            need(scalar_key(col[x]) != scalar_key(col[y]), "Split experiment does not expose a difference")
    records = result.get("congruences", [])
    need(isinstance(records, list) and records, "Missing compatible-equivalence enumeration")
    parts = []
    for i, record in enumerate(records):
        p = tuple(record["block_of"])
        need(all(isinstance(j,int) and not isinstance(j,bool) and j >= 0 for j in p), "Bad congruence block labels")
        need(record["id"] == i and len(p) == k and p == canonical(p), "Bad congruence IDs")
        need(record["classes"] == classes(p), "Bad congruence classes")
        for block in classes(p):
            need(all(p[col[x]] == p[col[block[0]]] for x in block for col in expected_actions.values()), "Coordinate equivalence is not action compatible")
        parts.append(p)
    need(len(set(parts)) == len(parts) and tuple(range(k)) in parts, "Repeated congruence or missing identity")
    part_set = set(parts)
    for i,(record,p) in enumerate(zip(records,parts)):
        origin = record["generated_from"]
        if p == tuple(range(k)):
            need(origin is None,"Identity equivalence has a spurious generation step")
        else:
            need(isinstance(origin,dict) and isinstance(origin.get("congruence"),int)
                 and 0 <= origin["congruence"] < i,"Bad congruence derivation predecessor")
            pair = origin["merge_units"]
            need(isinstance(pair,list) and len(pair) == 2
                 and all(isinstance(x,int) and not isinstance(x,bool) and 0 <= x < k for x in pair),"Bad generating merge")
            need(relation_closure(parts[origin["congruence"]],pair[0],pair[1],expected_actions) == p,
                 "Generation record is not its least compatible closure")
    # Any congruence is generated from equality by successive element merges.
    # Closure under every one-merge extension therefore certifies completeness.
    for p in parts:
        representatives = [block[0] for block in classes(p)]
        for x, y in combinations(representatives, 2):
            need(relation_closure(p, x, y, expected_actions) in part_set,
                 "Compatible-equivalence enumeration is incomplete")
    expected_pairs = []
    for i, j in combinations(range(len(parts)), 2):
        alpha, beta = parts[i], parts[j]
        r, c = len(set(alpha)), len(set(beta))
        if 1 < r < k and 1 < c < k and r*c == k and len(set(zip(alpha,beta))) == k:
            expected_pairs.append((i,j))
    factors = result.get("product_factors", [])
    need([tuple(f["congruences"]) for f in factors] == expected_pairs, "Missing, repeated or incorrect product factorization")
    for factor, (i,j) in zip(factors, expected_pairs):
        alpha, beta = parts[i], parts[j]
        rows, cols = classes(alpha), classes(beta)
        cells = [[next(x for x in row if x in col) for col in cols] for row in rows]
        need(factor["row_classes"] == rows and factor["column_classes"] == cols, "Incorrect axis classes")
        need(exact_equal(factor["cells"],cells), "Cell is not its unique class intersection")
        coords = [[r,c] for r,c in zip(alpha,beta)]
        need(exact_equal(factor["unit_coordinates"],coords), "Incorrect unit coordinates")
        need(exact_equal(factor["source_coordinates"],{s: coords[source[s]] for s in states}), "Incorrect source coordinates")
        ra = {a: [alpha[col[b[0]]] for b in rows] for a,col in expected_actions.items()}
        ca = {a: [beta[col[b[0]]] for b in cols] for a,col in expected_actions.items()}
        need(exact_equal(factor["row_actions"],ra) and exact_equal(factor["column_actions"],ca), "Incorrect axis update")
        for a,col in expected_actions.items():
            for x,(r,c) in enumerate(coords):
                need([ra[a][r],ca[a][c]] == coords[col[x]], "Coordinate update is not the native action")
        decoder = {o: [[col[x] for x in row] for row in cells] for o,col in expected_observations.items()}
        need(exact_equal(factor["joint_observation_decoder"],decoder), "Incorrect joint reading decoder")
    geometry = result.get("geometry", {})
    need(geometry.get("chosen_kind") == ("product_grid" if factors else "quotient_transition_graph"), "Geometry violates the declared construction policy")
    need(exact_equal(geometry.get("chosen_factor"),(0 if factors else None)), "Invalid chosen factor")
    need(geometry.get("all_valid_factor_alternatives") == list(range(len(factors))), "Factor ties were omitted")


def set_partitions(n):
    """Independent exhaustive comparator used only by small self-tests."""
    def visit(prefix, largest):
        if len(prefix) == n:
            yield tuple(prefix)
        else:
            for value in range(largest+2):
                yield from visit(prefix+[value], max(largest,value))
    if n == 0:
        yield ()
    else:
        yield from visit([0],0)


def brute_equivalent(x,y,actions,observations):
    pending, seen = [(x,y)], set()
    while pending:
        pair = pending.pop()
        if pair in seen:
            continue
        seen.add(pair)
        a,b = pair
        if any(scalar_key(col[a]) != scalar_key(col[b]) for col in observations.values()):
            return False
        pending.extend((col[a],col[b]) for col in actions.values())
    return True


def self_test():
    rng = random.Random(18702)
    counts = {"native_models":0,"native_pair_comparisons":0,"congruence_set_comparisons":0,
              "product_controls":0,"mutation_rejections":0,"input_rejections":0}
    for _ in range(40):
        n = rng.randint(1,6)
        states = ["s"+str(i) for i in range(n)]
        data = {"states":states,
                "actions":{"a"+str(a):[rng.choice(states) for _ in states] for a in range(rng.randint(0,3))},
                "observations":{"o":[rng.randrange(3) for _ in states]}}
        result = derive(data)
        _,actions,observations = parse(data)
        part = result["quotient"]["source_to_unit"]
        for x,y in combinations(range(n),2):
            need((part[states[x]] == part[states[y]]) == brute_equivalent(x,y,actions,observations), "Pair-reachability comparator disagrees")
            counts["native_pair_comparisons"] += 1
        qa = result["quotient"]["actions"]
        k = len(result["quotient"]["classes"])
        expected = {p for p in set_partitions(k) if all(
            p[col[x]] == p[col[y]] for x in range(k) for y in range(k)
            if p[x] == p[y] for col in qa.values())}
        actual = {tuple(r["block_of"]) for r in result["congruences"]}
        need(actual == expected, "Exhaustive partition comparator disagrees")
        counts["native_models"] += 1
        counts["congruence_set_comparisons"] += 1
    product_sample = None
    for rows,cols in ((2,2),(2,3),(2,4),(3,3)):
        states = [f"s{i}" for i in range(rows*cols)]
        data = {"states":states,
                "actions":{"a":[states[((r+1)%rows)*cols+c] for r in range(rows) for c in range(cols)],
                           "b":[states[r*cols+(c+1)%cols] for r in range(rows) for c in range(cols)]},
                "observations":{"o":[i == 0 for i in range(rows*cols)]}}
        result = derive(data)
        need(len(result["quotient"]["classes"]) == rows*cols, "Product units unexpectedly merged")
        need(any({len(f["row_classes"]),len(f["column_classes"])} == {rows,cols}
                 for f in result["product_factors"]), "Known product was not discovered")
        counts["product_controls"] += 1
        if (rows,cols) == (2,3):
            product_sample = (data,result)
    data,result = product_sample
    mutations = []
    altered = deepcopy(result)
    altered["quotient"]["source_to_unit"]["s1"] = 0
    mutations.append(altered)
    altered = deepcopy(result)
    altered["quotient"]["actions"]["a"][0] = 0
    mutations.append(altered)
    altered = deepcopy(result)
    witness = next(w for w in altered["quotient"]["distinguishers"] if w["word"])
    witness["word"] = []
    mutations.append(altered)
    altered = deepcopy(result)
    altered["congruences"].pop()
    mutations.append(altered)
    altered = deepcopy(result)
    altered["product_factors"][0]["cells"][0][0] = -1
    mutations.append(altered)
    for altered in mutations:
        try:
            verify(data,altered)
        except (CertificateError,KeyError,IndexError):
            counts["mutation_rejections"] += 1
        else:
            raise CertificateError("Mutated certificate was accepted")
    invalid = [None,{}, {"states":[],"actions":{},"observations":{}},
               {"states":["s","s"],"actions":{},"observations":{}},
               {"states":["s"],"actions":{"a":["unknown"]},"observations":{}},
               {"states":["s"],"actions":{},"observations":{"o":[0.5]}},
               {"states":["s"],"actions":{},"observations":{},"hint":"product"}]
    for bad in invalid:
        try:
            derive(bad)
        except InputError:
            counts["input_rejections"] += 1
        else:
            raise CertificateError("Invalid or hint-bearing input was accepted")
    typed = {"states":["s0","s1"],"actions":{},"observations":{"o":[False,0]}}
    need(len(derive(typed)["quotient"]["classes"]) == 2, "Boolean and integer labels were conflated")
    blank = {"states":["s0","s1"],"actions":{"a":["s1","s0"]},"observations":{}}
    need(len(derive(blank)["quotient"]["classes"]) == 1, "Unobservable states were artificially distinguished")
    return {"status":"passed","seed":18702,"checks":counts,
            "additional_checks":{"typed_labels_distinct":True,"empty_observation_family":True},
            "comparators":["native paired-state reachability", "all set partitions for small quotients",
                           "independently defined product action tables", "mutated certificates"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("output", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        if args.input or args.output:
            parser.error("--self-test takes no paths")
        print(json.dumps(self_test(),indent=2,sort_keys=True))
        return 0
    if args.input is None or args.output is None:
        parser.error("provide INPUT.json OUTPUT.json or --self-test")
    try:
        result = derive(load_native(args.input))
        args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    except (InputError,CertificateError,OSError,json.JSONDecodeError) as error:
        print("error: "+str(error),file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
