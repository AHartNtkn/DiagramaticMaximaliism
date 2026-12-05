#!/usr/bin/env python3
"""Independent scope checks for Q186's context-partition construction.

Run with Python 3.10 or newer, using only the standard library:

    python3 scope_checks.py --output scope-checks.json

The search functions accept native multiplication tables and demanded pairs.
They receive no action, drawing, subgroup list, or medium name.  The explicit
three-state action below is a separately verified counterexample to extending
the group minimality theorem to arbitrary monoids.

This module deliberately does not import synthesize.py.  It independently
enumerates partitions and solves the finite covering problems used here.
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
from typing import Iterable

Table = tuple[tuple[int, ...], ...]
Map = tuple[int, ...]
Pair = tuple[int, int]


def validate_monoid(table: Table) -> int:
    n = len(table)
    if n == 0 or any(len(row) != n for row in table):
        raise ValueError("A nonempty square multiplication table is required")
    if any(type(x) is not int or not 0 <= x < n for row in table for x in row):
        raise ValueError("Products must be native element indices")
    identities = [e for e in range(n)
                  if all(table[e][a] == a == table[a][e] for a in range(n))]
    if len(identities) != 1:
        raise ValueError("Exactly one two-sided identity is required")
    if any(table[table[a][b]][c] != table[a][table[b][c]]
           for a, b, c in itertools.product(range(n), repeat=3)):
        raise ValueError("Native multiplication is not associative")
    return identities[0]


def all_pairs(n: int) -> list[Pair]:
    return list(itertools.combinations(range(n), 2))


def partitions(n: int) -> Iterable[tuple[int, ...]]:
    """Enumerate equivalence relations once, by restricted growth strings."""
    if n == 0:
        yield ()
        return

    def extend(prefix: tuple[int, ...], maximum: int):
        if len(prefix) == n:
            yield prefix
            return
        for value in range(maximum + 2):
            yield from extend(prefix + (value,), max(maximum, value))

    yield from extend((0,), 0)


def compose(f: Map, g: Map) -> Map:
    return tuple(f[g[x]] for x in range(len(g)))


def quotient_profile(table: Table, partition: tuple[int, ...]):
    """Return contextual profiles iff the partition is left invariant."""
    n, degree = len(table), max(partition) + 1
    maps = []
    for a in range(n):
        function: list[int | None] = [None] * degree
        for x in range(n):
            source, target = partition[x], partition[table[a][x]]
            if function[source] is not None and function[source] != target:
                return None
            function[source] = target
        assert all(value is not None for value in function)
        maps.append(tuple(int(value) for value in function))
    return tuple(maps)


def separation_mask(signatures, pairs: list[Pair]) -> int:
    return sum(1 << i for i, (a, b) in enumerate(pairs)
               if signatures[a] != signatures[b])


def minimum_cover(weights: list[int], masks: list[int], target: int):
    """Exact 0-1 weighted set cover, returning one canonical optimal family."""
    best: dict[int, tuple[int, tuple[int, ...]]] = {0: (0, ())}
    transitions = 0
    for i, (weight, mask) in enumerate(zip(weights, masks)):
        for covered, (cost, family) in tuple(best.items()):
            transitions += 1
            enlarged = covered | mask
            candidate = (cost + weight, family + (i,))
            if enlarged != covered and (
                enlarged not in best or candidate < best[enlarged]
            ):
                best[enlarged] = candidate
    if target not in best:
        raise ValueError("The supplied distinctions cannot cover the demand")
    cost, family = best[target]
    return cost, family, transitions


def disjoint_context_search(table: Table, pairs: list[Pair]) -> dict:
    """Search disjoint families of cyclic quotient actions from native data."""
    validate_monoid(table)
    candidates = []
    examined = 0
    for partition in partitions(len(table)):
        examined += 1
        maps = quotient_profile(table, partition)
        if maps is not None:
            candidates.append({
                "partition": partition,
                "degree": max(partition) + 1,
                "maps": maps,
                "cover": separation_mask(maps, pairs),
            })
    full = (1 << len(pairs)) - 1
    degree, selected, transitions = minimum_cover(
        [c["degree"] for c in candidates],
        [c["cover"] for c in candidates],
        full,
    )
    maps = [[] for _ in table]
    offset = 0
    for index in selected:
        candidate = candidates[index]
        for a, function in enumerate(candidate["maps"]):
            maps[a].extend(offset + value for value in function)
        offset += candidate["degree"]
    result_maps = tuple(tuple(function) for function in maps)
    assert all(result_maps[a] != result_maps[b] for a, b in pairs)
    return {
        "minimum_degree": degree,
        "partitions_examined": examined,
        "left_invariant_partitions": len(candidates),
        "cover_transitions": transitions,
        "selected_partitions": [candidates[i]["partition"] for i in selected],
        "maps": result_maps,
    }


def verify_action(table: Table, maps: tuple[Map, ...]) -> dict:
    identity = validate_monoid(table)
    degree = len(maps[0])
    assert len(maps) == len(table)
    assert all(len(f) == degree for f in maps)
    assert all(0 <= y < degree for f in maps for y in f)
    assert maps[identity] == tuple(range(degree))
    checked = 0
    for a, b in itertools.product(range(len(table)), repeat=2):
        assert compose(maps[a], maps[b]) == maps[table[a][b]]
        checked += 1
    return {
        "degree": degree,
        "faithful": len(set(maps)) == len(table),
        "native_product_equations_checked": checked,
    }


def search_faithful_action(table: Table, degree: int) -> dict:
    """Exhaustively search all injective unital maps into transformations.

    Used only at degree 1 and 2 in the scope counterexample.  This search is
    separate from the quotient construction and supplies its lower bound.
    """
    identity = validate_monoid(table)
    n = len(table)
    transformations = list(itertools.product(range(degree), repeat=degree))
    if len(transformations) < n:
        return {"degree": degree, "exists": False,
                "reason": "fewer transformations than native elements",
                "injective_assignments_checked": 0}
    identity_map = tuple(range(degree))
    choices = [f for f in transformations if f != identity_map]
    other_elements = [a for a in range(n) if a != identity]
    checked = 0
    for assignment in itertools.permutations(choices, n - 1):
        checked += 1
        maps = [identity_map] * n
        for a, function in zip(other_elements, assignment):
            maps[a] = function
        if all(compose(maps[a], maps[b]) == maps[table[a][b]]
               for a, b in itertools.product(range(n), repeat=2)):
            return {"degree": degree, "exists": True, "maps": maps,
                    "injective_assignments_checked": checked}
    return {"degree": degree, "exists": False,
            "reason": "all injective unital assignments violate multiplication",
            "injective_assignments_checked": checked}


def semilattice_scope_counterexample() -> dict:
    # Native indices 0,1,2,3 mean {}, {1}, {2}, {1,2}; multiplication is union.
    # The search receives only this table, not the following three-state maps.
    table: Table = (
        (0, 1, 2, 3),
        (1, 1, 3, 3),
        (2, 3, 2, 3),
        (3, 3, 3, 3),
    )
    disjoint = disjoint_context_search(table, all_pairs(4))
    assert disjoint["minimum_degree"] == 4

    # A separate witness: 0 is a fixed sink; native 1 resets point 1, native 2
    # resets point 2, and native 3 resets both.  The cyclic orbits {0,1} and
    # {0,2} have the same fixed state, so they are not disjoint.
    smaller_maps: tuple[Map, ...] = (
        (0, 1, 2),
        (0, 0, 2),
        (0, 1, 0),
        (0, 0, 0),
    )
    check = verify_action(table, smaller_maps)
    assert check["faithful"]
    exclusions = [search_faithful_action(table, degree) for degree in (1, 2)]
    assert all(not item["exists"] for item in exclusions)
    return {
        "native_multiplication": table,
        "disjoint_cyclic_search": disjoint,
        "three_state_maps": smaller_maps,
        "three_state_verification": check,
        "smaller_degrees_excluded": exclusions,
        "minimum_faithful_transformation_degree": 3,
        "conclusion": (
            "The disjoint cyclic grammar has minimum degree 4, but arbitrary "
            "finite actions have minimum degree 3. The group global-minimality "
            "theorem therefore does not extend unchanged to all monoids."
        ),
    }


def group_residual_check(table: Table) -> dict:
    """Independently check strongest binary evidence and residual repair."""
    identity = validate_monoid(table)
    n = len(table)
    if not all(any(table[a][b] == identity == table[b][a]
                   for b in range(n)) for a in range(n)):
        raise ValueError("The residual group check requires a group")
    pairs = all_pairs(n)
    # For groups every nonconstant two-valued homomorphism is a C2 character
    # after possibly complementing every bit.  Normalize its identity to zero.
    characters = []
    for mask in range(1, (1 << n) - 1):
        values = tuple((mask >> a) & 1 for a in range(n))
        if values[identity] == 0 and all(
            values[table[a][b]] == (values[a] ^ values[b])
            for a, b in itertools.product(range(n), repeat=2)
        ):
            characters.append(values)
    evidence_masks = [separation_mask(values, pairs) for values in characters]
    available = 0
    for mask in evidence_masks:
        available |= mask
    basis_size, basis_indices, _ = minimum_cover(
        [1] * len(characters), evidence_masks, available
    )
    basis = [characters[i] for i in basis_indices]
    residual_pairs = [pair for i, pair in enumerate(pairs)
                      if not (available >> i) & 1]
    repair = disjoint_context_search(table, residual_pairs)
    maps = repair["maps"]
    scalar_needed = [pair for pair in pairs if maps[pair[0]] == maps[pair[1]]]
    retained, retained_indices, _ = minimum_cover(
        [1] * len(basis),
        [separation_mask(values, scalar_needed) for values in basis],
        (1 << len(scalar_needed)) - 1,
    )
    code = [tuple(basis[j][a] for j in retained_indices) for a in range(n)]
    assert all((code[a], maps[a]) != (code[b], maps[b]) for a, b in pairs)
    for a, b in itertools.product(range(n), repeat=2):
        assert compose(maps[a], maps[b]) == maps[table[a][b]]
        assert tuple(x ^ y for x, y in zip(code[a], code[b])) == code[table[a][b]]

    original_kernel = [a for a in range(n)
                       if all(values[a] == 0 for values in basis)]
    profile_kernel = [a for a in range(n) if maps[a] == maps[identity]]
    assert set(original_kernel) & set(profile_kernel) == {identity}
    assert len(profile_kernel) == 1 << retained
    return {
        "strongest_binary_basis_size": basis_size,
        "binary_kernel": original_kernel,
        "residual_pair_count": len(residual_pairs),
        "minimum_added_context_positions": repair["minimum_degree"],
        "selected_partitions": repair["selected_partitions"],
        "profile_kernel": profile_kernel,
        "minimum_retained_binary_bits": retained,
        "kernel_intersection_is_identity": True,
        "retained_bits_equal_log2_profile_kernel_order": True,
        "combined_native_product_equations_checked": n * n,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--input-dir", type=Path,
                        default=Path(__file__).resolve().parent / "inputs")
    args = parser.parse_args()
    result = {"semilattice_scope_counterexample": semilattice_scope_counterexample()}
    group_checks = {}
    expectations = {"s3": (3, 0), "c6": (3, 1), "v4": (0, 2)}
    for name, expected in expectations.items():
        source = args.input_dir / (name + ".json")
        if source.exists():
            native = json.loads(source.read_text())
            if set(native) - {"elements", "multiplication", "observations"}:
                raise ValueError("Native input has unrecognized metadata")
            table = tuple(tuple(row) for row in native["multiplication"])
            check = group_residual_check(table)
            actual = (check["minimum_added_context_positions"],
                      check["minimum_retained_binary_bits"])
            assert actual == expected, (name, actual, expected)
            group_checks[name] = check
    if group_checks:
        result["group_residual_checks"] = group_checks
    encoded = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
