#!/usr/bin/env python3
"""Q186: derive context addresses by witnessed refinement of native predicates.

Python 3.10+, standard library only.  Rebuild the audit with:

    python3 context_refinement.py --output context-refinement.json

For any initial answer partition pi, the generic construction is

    x ~ y  iff  pi(a*x) == pi(a*y) for every native a.

No action, subgroup, named medium, or group-specific predicate is supplied to
that construction.  Each selected repair partition is matched against ALL
binary seeds afterward; its smallest matching nonconstant predicate is emitted
with native multiplication witnesses.  If no single binary seed generates a
partition, the audit says so.  The complete theorem permits arbitrary initial
partitions, whose closed partitions are exactly the left-invariant partitions.
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
from typing import Iterable

Table = tuple[tuple[int, ...], ...]
Partition = tuple[int, ...]


def canonical(labels: Iterable) -> Partition:
    numbering = {}
    result = []
    for label in labels:
        if label not in numbering:
            numbering[label] = len(numbering)
        result.append(numbering[label])
    return tuple(result)


def partitions(n: int) -> Iterable[Partition]:
    if n == 0:
        yield ()
        return

    def grow(prefix: Partition, maximum: int):
        if len(prefix) == n:
            yield prefix
            return
        for value in range(maximum + 2):
            yield from grow(prefix + (value,), max(maximum, value))

    yield from grow((0,), 0)


def validate(table: Table) -> int:
    n = len(table)
    if n == 0 or any(len(row) != n for row in table):
        raise ValueError("A nonempty square native multiplication table is required")
    if any(type(x) is not int or not 0 <= x < n for row in table for x in row):
        raise ValueError("Products must be native element indices")
    identities = [e for e in range(n)
                  if all(table[e][a] == a == table[a][e] for a in range(n))]
    if len(identities) != 1:
        raise ValueError("The context closure requires a monoid identity")
    if any(table[table[a][b]][c] != table[a][table[b][c]]
           for a, b, c in itertools.product(range(n), repeat=3)):
        raise ValueError("Native multiplication is not associative")
    return identities[0]


def blocks(partition: Partition) -> list[list[int]]:
    return [[x for x, label in enumerate(partition) if label == i]
            for i in range(max(partition) + 1)]


def refines(finer: Partition, coarser: Partition) -> bool:
    return all(finer[x] != finer[y] or coarser[x] == coarser[y]
               for x, y in itertools.combinations(range(len(finer)), 2))


def left_stable(table: Table, partition: Partition) -> bool:
    return all(partition[x] != partition[y]
               or partition[table[a][x]] == partition[table[a][y]]
               for a in range(len(table))
               for x, y in itertools.combinations(range(len(table)), 2))


def response_closure(table: Table, initial: Partition) -> dict:
    """Compute the largest left-invariant equivalence refining initial."""
    answers = tuple(initial)
    initial = canonical(answers)
    signatures = [tuple(answers[table[a][x]] for a in range(len(table)))
                  for x in range(len(table))]
    closed = canonical(signatures)
    assert refines(closed, initial)
    assert left_stable(table, closed)
    return {"initial_answers": answers, "initial_partition": initial,
            "response_signatures": signatures,
            "closed_partition": closed}


def iterative_splits(table: Table, initial: Partition) -> dict:
    """Expose each split caused by adding one native left-context question."""
    initial_answers = tuple(initial)
    initial = canonical(initial_answers)
    current = initial
    steps = []
    for a in range(len(table)):
        answers = tuple(initial_answers[table[a][x]] for x in range(len(table)))
        refined = canonical((current[x], answers[x]) for x in range(len(table)))
        if refined != current:
            split_witnesses = []
            for old_class in blocks(current):
                new_labels = sorted({refined[x] for x in old_class})
                if len(new_labels) == 1:
                    continue
                x, y = next((x, y) for x, y in itertools.combinations(old_class, 2)
                            if answers[x] != answers[y])
                split_witnesses.append({
                    "previous_class": old_class,
                    "new_classes": [[x for x in old_class if refined[x] == label]
                                    for label in new_labels],
                    "indistinguishable_contexts_before_split": [x, y],
                    "native_left_factor": a,
                    "native_products": [table[a][x], table[a][y]],
                    "different_initial_answers": [answers[x], answers[y]],
                })
            steps.append({"native_left_factor": a,
                          "before": current, "after": refined,
                          "split_witnesses": split_witnesses})
        current = refined
    direct = response_closure(table, initial_answers)["closed_partition"]
    assert current == direct
    return {"initial_partition": initial, "split_steps": steps,
            "closed_partition": current,
            "all_native_left_contexts_examined": len(table)}


def scalar_law(table: Table, values: tuple[int, ...]) -> dict:
    """Determine whether one Boolean truth function can implement this bit."""
    fibers: dict[tuple[int, int], dict[int, tuple[int, int]]] = {}
    for a, b in itertools.product(range(len(table)), repeat=2):
        key, output = (values[a], values[b]), values[table[a][b]]
        fibers.setdefault(key, {}).setdefault(output, (a, b))
    for key in sorted(fibers):
        if len(fibers[key]) > 1:
            examples = []
            for output in (0, 1):
                a, b = fibers[key][output]
                examples.append({"left": a, "right": b,
                                 "native_product": table[a][b],
                                 "predicate_output": output})
            return {"exists": False,
                    "contradiction": {"identical_input_bits": key,
                                      "opposite_output_witnesses": examples}}
    admissible = []
    for truth in itertools.product((0, 1), repeat=4):
        if all(truth[2 * key[0] + key[1]] == next(iter(outputs))
               for key, outputs in fibers.items()):
            admissible.append(truth)
    assert admissible
    return {"exists": True, "admissible_truth_functions": admissible}


def profile_maps(table: Table, partition: Partition) -> tuple[tuple[int, ...], ...]:
    assert left_stable(table, partition)
    representatives = [partition.index(i) for i in range(max(partition) + 1)]
    maps = tuple(tuple(partition[table[a][x]] for x in representatives)
                 for a in range(len(table)))
    for a, b in itertools.product(range(len(table)), repeat=2):
        assert tuple(maps[a][maps[b][i]] for i in range(len(representatives))) == maps[table[a][b]]
    return maps


def predicate_record(table: Table, mask: int) -> dict:
    values = tuple((mask >> x) & 1 for x in range(len(table)))
    closure = response_closure(table, values)
    closed = closure["closed_partition"]
    trace = iterative_splits(table, values)
    maps = profile_maps(table, closed)
    # A closed class has one original predicate value.  Reading a profile at
    # [x], then that value at its destination, recovers p(a*x) for every a,x.
    class_values = tuple(values[closed.index(i)] for i in range(max(closed) + 1))
    for a, x in itertools.product(range(len(table)), repeat=2):
        assert class_values[maps[a][closed[x]]] == values[table[a][x]]
    return {
        "predicate_mask": mask,
        "predicate_values": values,
        "scalar_law": scalar_law(table, values),
        **closure,
        "closed_classes": blocks(closed),
        "context_positions": max(closed) + 1,
        "profile_maps": maps,
        "distinct_native_profiles": len(set(maps)),
        "iterative_refinement": trace,
        "all_contextual_answers_checked": len(table) ** 2,
        "all_profile_product_equations_checked": len(table) ** 2,
    }


def audit_native_table(table: Table) -> dict:
    """Audit every binary seed and every arbitrary answer partition."""
    identity = validate(table)
    every_partition = list(partitions(len(table)))
    stable = [p for p in every_partition if left_stable(table, p)]
    records = [predicate_record(table, mask) for mask in range(1 << len(table))]
    coarseness_comparisons = 0
    for initial in every_partition:
        closed = response_closure(table, initial)["closed_partition"]
        for sigma in stable:
            if refines(sigma, initial):
                coarseness_comparisons += 1
                assert refines(sigma, closed)
        # The fixed points are exactly the left-invariant partitions.
        assert (closed == initial) == left_stable(table, initial)
    return {
        "identity": identity,
        "binary_predicates_examined": len(records),
        "nonconstant_binary_predicates_examined": max(0, len(records) - 2),
        "arbitrary_initial_partitions_examined": len(every_partition),
        "left_invariant_partitions": len(stable),
        "coarsest_refinement_comparisons": coarseness_comparisons,
        "every_closure_refines_its_seed": True,
        "every_closure_is_left_invariant": True,
        "every_stable_refinement_refines_the_closure": True,
        "closure_fixed_points_equal_left_invariant_partitions": True,
        "all_binary_seed_records": records,
    }


def connect_certificate(table: Table, audit: dict, certificate: dict) -> dict:
    """Connect generic closure outputs to the solver's independently selected θ."""
    records = audit["all_binary_seed_records"]
    nonconstant = records[1:-1]
    chosen = []
    repairs = certificate["repair"]["selected_partitions"]
    assembled = [[] for _ in table]
    offset = 0
    for supplied in repairs:
        target = canonical(supplied)
        assert target == tuple(supplied)
        matches = [record for record in nonconstant
                   if record["closed_partition"] == target]
        chosen.append({
            "selected_repair_partition": target,
            "single_binary_seed_exists": bool(matches),
            "all_matching_seed_masks": [record["predicate_mask"] for record in matches],
            "chosen_seed_mask": matches[0]["predicate_mask"] if matches else None,
            "selection_rule": "smallest nonconstant mask with exactly this closure",
            "chosen_seed_record": matches[0] if matches else None,
            "arbitrary_seed_always_available": target,
        })
        maps = profile_maps(table, target)
        for a, function in enumerate(maps):
            assembled[a].extend(offset + x for x in function)
        offset += max(target) + 1
    assert assembled == certificate["repair"]["maps"]
    retained_masks = certificate["repair"]["retained_basis"]
    retained = []
    for mask in retained_masks:
        record = records[mask]
        assert record["scalar_law"]["exists"]
        assert record["closed_partition"] == record["initial_partition"]
        assert not record["iterative_refinement"]["split_steps"]
        retained.append(record)
    return {
        "repair_connections": chosen,
        "reconstructed_repair_maps_match_certificate": True,
        "retained_scalar_seed_masks": retained_masks,
        "retained_scalar_records": retained,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parent
    parser.add_argument("--input-dir", type=Path, default=root / "inputs")
    parser.add_argument("--certificate-dir", type=Path, default=root / "certificates")
    parser.add_argument("--output", type=Path, default=root / "context-refinement.json")
    args = parser.parse_args()
    results = {}
    summaries = {}
    for path in sorted(args.input_dir.glob("*.json")):
        source = json.loads(path.read_text())
        if set(source) - {"elements", "multiplication", "observations"}:
            raise ValueError("Only native elements, multiplication and observations are permitted")
        table = tuple(tuple(row) for row in source["multiplication"])
        audit = audit_native_table(table)
        certificate_path = args.certificate_dir / path.name
        if certificate_path.exists():
            certificate = json.loads(certificate_path.read_text())
            connection = connect_certificate(table, audit, certificate)
            audit["selected_construction_evidence"] = connection
        else:
            connection = {"repair_connections": [], "retained_scalar_seed_masks": []}
        results[path.stem] = audit
        summaries[path.stem] = {
            "all_binary_seeds": audit["binary_predicates_examined"],
            "all_initial_partitions": audit["arbitrary_initial_partitions_examined"],
            "selected_repair_seeds": [item["chosen_seed_mask"]
                                      for item in connection["repair_connections"]],
            "new_context_counts": [max(item["selected_repair_partition"]) + 1
                                   for item in connection["repair_connections"]],
            "retained_scalar_seeds": connection["retained_scalar_seed_masks"],
        }
    if not results:
        raise ValueError("No native input tables were found")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps({"output": str(args.output), "summary": summaries}, indent=2))


if __name__ == "__main__":
    main()
