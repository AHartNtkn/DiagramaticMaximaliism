#!/usr/bin/env python3
"""Exact Q196 discovery. Standard-library Python 3.10+; no supplied dictionary."""
from __future__ import annotations

import argparse
import hashlib
import itertools as it
import json
import time
from pathlib import Path


def canonical(values):
    seen = {}
    result = []
    for value in values:
        key = json.dumps(value, sort_keys=True, separators=(",", ":"))
        if key not in seen:
            seen[key] = len(seen)
        result.append(seen[key])
    return tuple(result)


def extract(source, limit=8):
    """Construct effects by semantics, then saturate composition."""
    kind = source["kind"]
    if kind == "actions":
        states = source["states"]
        if not states or len({json.dumps(x, sort_keys=True) for x in states}) != len(states):
            raise ValueError("States must be nonempty and distinct")
        size = len(states)
        raw = source["primitives"]
        if any(len(v) != size or any(type(x) is not int or not 0 <= x < size for x in v)
               for v in raw.values()):
            raise ValueError("Every action must be a total finite transformation")
        vectors = {k: tuple(v) for k, v in raw.items()}
        unit = tuple(range(size))

        def compose(a, b):
            return tuple(b[a[x]] for x in range(size))

    elif kind == "measurements":
        states = source["worlds"]
        if not states or len({json.dumps(x, sort_keys=True) for x in states}) != len(states):
            raise ValueError("Worlds must be nonempty and distinct")
        size = len(states)
        raw = source["readouts"]
        if any(len(v) != size for v in raw.values()):
            raise ValueError("Each exact readout must give one result per world")
        vectors = {k: canonical(v) for k, v in raw.items()}
        unit = (0,) * size

        def compose(a, b):
            return canonical(list(zip(a, b)))

    else:
        raise ValueError("Unknown native access kind")
    if not raw:
        raise ValueError("At least one primitive is required")
    effects = [unit]
    index = {unit: 0}
    recipes = [[]]
    compose_calls = 0
    cursor = 0
    while cursor < len(effects):
        for name, vector in vectors.items():
            effect = compose(effects[cursor], vector)
            compose_calls += 1
            if effect not in index:
                if len(effects) >= limit:
                    raise ValueError(f"Derived effect count exceeds resource limit {limit}; no negative verdict")
                index[effect] = len(effects)
                effects.append(effect)
                recipes.append(recipes[cursor] + [name])
        cursor += 1
    table = [[index[compose(a, b)] for b in effects] for a in effects]
    compose_calls += len(effects) ** 2
    primitive_effects = {name: index[value] for name, value in vectors.items()}
    n = len(effects)
    assert all(table[0][a] == a == table[a][0] for a in range(n))
    assert all(table[table[a][b]][c] == table[a][table[b][c]]
               for a, b, c in it.product(range(n), repeat=3))
    return {"kind": kind, "source": source, "size": n, "unit": 0,
            "effects": [list(x) for x in effects], "table": table,
            "recipes": recipes, "primitive_effects": primitive_effects,
            "primitive_basis": sorted(set(primitive_effects.values())),
            "extraction": {"native_table_entries": size * len(raw),
                           "compose_calls": compose_calls,
                           "scalar_composition_slots": compose_calls * size}}


def partitions(n):
    labels = [0] * n

    def walk(position, maximum):
        if position == n:
            yield tuple(labels)
            return
        for value in range(maximum + 2):
            labels[position] = value
            yield from walk(position + 1, max(maximum, value))

    yield from walk(1, 0)


def congruences(monoid):
    table = monoid["table"]
    n = len(table)
    result = []
    count = 0
    comparisons = 0
    for labels in partitions(n):
        count += 1
        k = max(labels) + 1
        representatives = [labels.index(a) for a in range(k)]
        valid = True
        for a in range(n):
            r = representatives[labels[a]]
            if r == a:
                continue
            for x in range(n):
                comparisons += 1
                if (labels[table[a][x]] != labels[table[r][x]] or
                        labels[table[x][a]] != labels[table[x][r]]):
                    valid = False
                    break
            if not valid:
                break
        if valid:
            quotient = [[labels[table[a][b]] for b in representatives]
                        for a in representatives]
            result.append({"map": list(labels), "table": quotient, "size": k})
    return result, {"partitions_tested": count, "congruences": len(result),
                    "paired_stability_checks": comparisons}


def signature(table, a):
    n = len(table)
    seen = {}
    x = 0
    step = 0
    while x not in seen:
        seen[x] = step
        x = table[x][a]
        step += 1
    return (seen[x], step - seen[x],
            sum(table[a][b] == b for b in range(n)),
            sum(table[b][a] == b for b in range(n)),
            len(set(table[a])), len({table[b][a] for b in range(n)}))


def isomorphisms(source, target, stats):
    n = len(source)
    source_sig = [signature(source, a) for a in range(n)]
    target_sig = [signature(target, a) for a in range(n)]
    for tail in it.permutations(range(1, n)):
        mapping = (0,) + tail
        stats["unit_preserving_bijections_tested"] += 1
        if any(source_sig[a] != target_sig[mapping[a]] for a in range(n)):
            continue
        stats["multiplication_tables_tested"] += 1
        if all(mapping[source[a][b]] == target[mapping[a]][mapping[b]]
               for a, b in it.product(range(n), repeat=2)):
            yield mapping


def grounding_ok(bridge, left, right, constraints):
    for clause in constraints:
        kind = clause["kind"]
        if kind == "align_primitives":
            a = left["primitive_effects"][clause["left"]]
            b = right["primitive_effects"][clause["right"]]
            if bridge["left_map"][a] != bridge["right_map"][b]:
                return False
        elif kind == "distinguish_primitives":
            side = clause["side"]
            if side not in ("left", "right"):
                raise ValueError("Grounding side must be left or right")
            monoid = left if side == "left" else right
            a, b = [monoid["primitive_effects"][x] for x in clause["names"]]
            if bridge[side + "_map"][a] == bridge[side + "_map"][b]:
                return False
        else:
            raise ValueError("Unknown grounding clause; no constraint may be silently ignored")
    return True


def discover_bridges(left, right, constraints):
    lc, ls = congruences(left)
    rc, rs = congruences(right)
    stats = {"left": ls, "right": rs,
             "unit_preserving_bijections_tested": 0,
             "multiplication_tables_tested": 0, "quotient_pairs_tested": 0}
    bridges = []
    common_sizes = sorted({x["size"] for x in lc} & {x["size"] for x in rc}, reverse=True)
    for size in common_sizes:
        for a, b in it.product((x for x in lc if x["size"] == size),
                               (x for x in rc if x["size"] == size)):
            stats["quotient_pairs_tested"] += 1
            for iso in isomorphisms(b["table"], a["table"], stats):
                bridge = {"size": size, "target_table": a["table"],
                          "left_map": a["map"], "right_map": [iso[x] for x in b["map"]]}
                if grounding_ok(bridge, left, right, constraints):
                    bridges.append(bridge)
        if bridges:
            break
    for i, bridge in enumerate(bridges):
        bridge["id"] = i
    stats["maximum_common_size"] = bridges[0]["size"] if bridges else None
    stats["retained_bridges"] = len(bridges)
    return bridges, stats


def product(table, word):
    value = 0
    for letter in word:
        value = table[value][letter]
    return value


def native_certificate(monoid, before, after):
    effects = monoid["effects"]
    p, q = effects[before], effects[after]
    if before == after:
        return {"kind": "exact_equality", "vector": p}
    source = monoid["source"]
    if monoid["kind"] == "actions":
        x = next(x for x in range(len(p)) if p[x] != q[x])
        return {"kind": "distinguishing_state", "input_index": x,
                "input": source["states"][x], "prefix_output": source["states"][p[x]],
                "full_output": source["states"][q[x]]}
    x, y = next((x, y) for x in range(len(p)) for y in range(x + 1, len(p))
                if (p[x] == p[y]) != (q[x] == q[y]))
    return {"kind": "distinguishing_worlds", "indices": [x, y],
            "worlds": [source["worlds"][x], source["worlds"][y]],
            "prefix_agrees": p[x] == p[y], "full_agrees": q[x] == q[y]}


def lift_answers(monoid, projection, word, cut):
    letters = sorted(set(word))
    choices = [[a for a in monoid["primitive_basis"] if projection[a] == c] for c in letters]
    records = []
    for lifts in it.product(*choices):
        assignment = dict(zip(letters, lifts))
        native_word = [assignment[c] for c in word]
        before = product(monoid["table"], native_word[:cut])
        after = product(monoid["table"], native_word)
        records.append({"lifts": {str(c): a for c, a in assignment.items()},
                        "native_word": native_word, "prefix_effect": before,
                        "full_effect": after, "equal": before == after,
                        "certificate": native_certificate(monoid, before, after)})
    return sorted({x["equal"] for x in records}), records


def probe_search(bridge, left, right, bound):
    la = {bridge["left_map"][a] for a in left["primitive_basis"]}
    ra = {bridge["right_map"][a] for a in right["primitive_basis"]}
    alphabet = sorted(la & ra)
    bridge["eligible_letters"] = alphabet
    bridge["checked_by_length"] = []
    bridge["probes"] = []
    bridge["shortest_length"] = None
    bridge["all_lengths_agree"] = bridge["size"] == left["size"] == right["size"]
    if bridge["all_lengths_agree"]:
        bridge["absence_reason"] = "Both quotient maps are isomorphisms; all eligible equal-effect probes agree."
        return
    for length in range(1, bound + 1):
        stats = {"length": length, "words": 0, "prefix_pairs": 0,
                 "eligible_prefix_pairs": 0, "lift_evaluations": 0, "different_answer_sets": 0}
        found = []
        for word in it.product(alphabet, repeat=length):
            stats["words"] += 1
            final = product(bridge["target_table"], word)
            for cut in range(length):
                stats["prefix_pairs"] += 1
                if product(bridge["target_table"], word[:cut]) != final:
                    continue
                stats["eligible_prefix_pairs"] += 1
                lvalues, lrecords = lift_answers(left, bridge["left_map"], word, cut)
                rvalues, rrecords = lift_answers(right, bridge["right_map"], word, cut)
                stats["lift_evaluations"] += len(lrecords) + len(rrecords)
                if lvalues != rvalues:
                    stats["different_answer_sets"] += 1
                    found.append({"word": list(word), "cut": cut, "common_effect": final,
                                  "left_answers": lvalues, "right_answers": rvalues,
                                  "left_lifts": lrecords, "right_lifts": rrecords})
        bridge["checked_by_length"].append(stats)
        if found:
            bridge["probes"] = found
            bridge["shortest_length"] = length
            return
    bridge["absence_reason"] = f"No differing answer set in this grammar through length {bound}."


def solve(data, bound=4, limit=8):
    if bound < 1:
        raise ValueError("Probe bound must be positive")
    start = time.perf_counter()
    left = extract(data["left"], limit)
    right = extract(data["right"], limit)
    extracted = time.perf_counter()
    constraints = data.get("grounding", [])
    bridges, stats = discover_bridges(left, right, constraints)
    bridged = time.perf_counter()
    for bridge in bridges:
        probe_search(bridge, left, right, bound)
    completed = time.perf_counter()
    protocol = Path(__file__).with_name("PROTOCOL.md")
    return {"format": "Q196-effects-v1", "title": data["title"], "goal": data["goal"],
            "protocol_sha256": hashlib.sha256(protocol.read_bytes()).hexdigest(),
            "input_sha256": hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest(),
            "probe_bound": bound, "effect_budget": limit, "grounding": constraints,
            "left": left, "right": right, "bridge_search": stats, "bridges": bridges,
            "comparison_status": ("no-admissible-alignment" if not bridges else
                                  "vacuous-common-composition" if bridges[0]["size"] == 1 else
                                  "nontrivial-common-composition"),
            "timings_seconds": {"extraction": extracted - start, "bridges": bridged - extracted,
                                "probes": completed - bridged, "total": completed - start}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--bound", type=int, default=4)
    parser.add_argument("--max-effects", type=int, default=8)
    args = parser.parse_args()
    data = json.loads(args.input.read_text())
    result = solve(data, args.bound, args.max_effects)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"title": result["title"], "effect_sizes": [result[x]["size"] for x in ("left", "right")],
                      "bridge_search": result["bridge_search"],
                      "shortest_lengths": sorted({b["shortest_length"] for b in result["bridges"]}, key=str),
                      "probe_counts": sorted({len(b["probes"]) for b in result["bridges"]}),
                      "timings_seconds": result["timings_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
