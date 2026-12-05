#!/usr/bin/env python3
"""Q182 round 04: exact native matching, residual construction, and audits.

Only Python's standard library is used.  The executable is specialized to the
formal Hall/injective-assignment semantics of q182-04-independent-native-v1;
it is not a parser that infers mathematics from arbitrary prose.  The schema's
semantic text fields are exact contract strings and altered fields are rejected.
That JSON schema fixes request labels a,b,c,d and token labels 0,1,2,3.
The underlying solver API accepts every finite
rectangular Boolean table for which the explicit input can be stored.  Direct
Hall-predicate evaluation enumerates 2**len(requests) subsets.  The matching
construction itself uses at most len(requests) breadth-first explorations.

Run:
    python3 q182_matching.py --self-test
    python3 q182_matching.py --compile Q182-04-independent-inputs.json
"""
from __future__ import annotations

import argparse
from collections import defaultdict, deque
from itertools import combinations, permutations, product
import hashlib
import json
from pathlib import Path
from typing import Any, Iterable, Sequence


Node = tuple[str, int]
Matrix = tuple[tuple[int, ...], ...]

NATIVE_CONTRACT = {
    "native_input": "complete Boolean relation A on requests times tokens",
    "legal_input": "for every request subset I, the union of tokens permitted by at least one request in I has cardinality at least cardinality(I)",
    "target": "choose one permitted token for every request, with pairwise distinct chosen tokens",
    "dependency": "each output may depend on the entire input relation",
    "weakened_legal_input": "the same union inequality only for request subsets of cardinality at most two",
    "restricted_dependency": "row order a,b,c,d; each output may depend only on the current and earlier rows, and earlier outputs cannot be revised",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def label_key(label: Any) -> tuple[type, Any]:
    require(type(label) in (str, int), "Labels must be strings or integers, excluding Boolean values")
    return type(label), label


def validate_labels(labels: Sequence[Any], name: str) -> tuple[Any, ...]:
    require(isinstance(labels, (list, tuple)), name + " must be an exhaustive label list")
    result = tuple(labels)
    keys = [label_key(x) for x in result]
    require(len(keys) == len(set(keys)), name + " labels must be distinct")
    return result


def matrix_from_rows(rows: Sequence[Sequence[int]], m: int | None = None) -> Matrix:
    require(isinstance(rows, (list, tuple)), "The table must be a row list")
    if m is None:
        m = len(rows[0]) if rows else 0
    require(type(m) is int and m >= 0, "Token cardinality must be a nonnegative integer")
    answer = []
    for row in rows:
        require(isinstance(row, (list, tuple)) and len(row) == m, "The table must be rectangular and complete")
        require(all(type(x) in (int, bool) and x in (0, 1) for x in row), "Entries must be Boolean 0 or 1")
        answer.append(tuple(int(x) for x in row))
    return tuple(answer)


def row_masks(matrix: Matrix) -> tuple[int, ...]:
    return tuple(sum(value << t for t, value in enumerate(row)) for row in matrix)


def matrix_from_mask(bits: int, n: int, m: int) -> Matrix:
    return tuple(tuple((bits >> (r * m + t)) & 1 for t in range(m)) for r in range(n))


def neighborhood(matrix: Matrix, requests: Iterable[int]) -> set[int]:
    return {t for r in requests for t, value in enumerate(matrix[r]) if value}


def subset_unions(masks: Sequence[int]) -> list[int]:
    unions = [0] * (1 << len(masks))
    for subset in range(1, len(unions)):
        bit = subset & -subset
        unions[subset] = unions[subset ^ bit] | masks[bit.bit_length() - 1]
    return unions


def hall_check(matrix: Matrix, maximum_subset_size: int | None = None) -> dict[str, Any]:
    """Evaluate the native union inequalities directly, without matching code."""
    n = len(matrix)
    if maximum_subset_size is not None:
        require(type(maximum_subset_size) is int and maximum_subset_size >= 0, "Invalid subset bound")
    unions = subset_unions(row_masks(matrix))
    checked = 0
    violations = []
    for subset, union in enumerate(unions):
        size = subset.bit_count()
        if maximum_subset_size is not None and size > maximum_subset_size:
            continue
        checked += 1
        if union.bit_count() < size:
            violations.append({
                "requests": [r for r in range(n) if (subset >> r) & 1],
                "tokens": [t for t in range(union.bit_length()) if (union >> t) & 1],
                "request_count": size,
                "token_count": union.bit_count(),
                "deficiency": size - union.bit_count(),
            })
    violations.sort(key=lambda v: (v["request_count"], v["requests"]))
    return {"holds": not violations, "checked_subsets": checked, "violations": violations}


def validate_partial(matrix: Matrix, m: int, partial: dict[int, int]) -> None:
    require(isinstance(partial, dict), "Partial assignment must be a dictionary indexed by request indices")
    require(all(type(r) is int and 0 <= r < len(matrix) for r in partial), "Invalid request index")
    require(all(type(t) is int and 0 <= t < m for t in partial.values()), "Invalid token index")
    require(len(set(partial.values())) == len(partial), "The partial assignment repeats a token")
    require(all(matrix[r][t] == 1 for r, t in partial.items()), "The partial assignment uses a forbidden pair")


def parse_partial(matrix: Matrix, m: int, pairs: Sequence[Sequence[int]]) -> dict[int, int]:
    require(isinstance(pairs, (list, tuple)), "Partial assignment must be a pair list")
    partial: dict[int, int] = {}
    for pair in pairs:
        require(isinstance(pair, (list, tuple)) and len(pair) == 2, "A partial assignment record must be a pair")
        r, t = pair
        require(type(r) is int and r not in partial, "Repeated or invalid assigned request")
        partial[r] = t
    validate_partial(matrix, m, partial)
    return partial


def assignment_pairs(partial: dict[int, int]) -> list[list[int]]:
    return [[r, partial[r]] for r in sorted(partial)]


def residual_arcs(matrix: Matrix, m: int, partial: dict[int, int]) -> list[dict[str, Any]]:
    validate_partial(matrix, m, partial)
    arcs = []
    for r, row in enumerate(matrix):
        for t, value in enumerate(row):
            if value and partial.get(r) != t:
                arcs.append({"from": ["r", r], "to": ["t", t], "kind": "offer"})
    for r, t in sorted(partial.items()):
        arcs.append({"from": ["t", t], "to": ["r", r], "kind": "ownership"})
    return arcs


def decode_residual(n: int, m: int, arcs: Sequence[dict[str, Any]]) -> tuple[Matrix, dict[int, int]]:
    """Recover the exact table and partial map, retaining isolated labels via n,m."""
    require(type(n) is int and n >= 0 and type(m) is int and m >= 0, "Invalid residual sort cardinality")
    require(isinstance(arcs, (list, tuple)), "Residual arcs must be a list")
    rows = [[0] * m for _ in range(n)]
    partial: dict[int, int] = {}
    seen_pairs: set[tuple[int, int]] = set()
    for arc in arcs:
        require(isinstance(arc, dict) and set(arc) == {"from", "to", "kind"}, "Invalid residual arc record")
        source, target = arc["from"], arc["to"]
        require(isinstance(source, (list, tuple)) and len(source) == 2, "Invalid source node")
        require(isinstance(target, (list, tuple)) and len(target) == 2, "Invalid target node")
        if arc["kind"] == "offer":
            require(source[0] == "r" and target[0] == "t", "Offer must run from request to token")
            r, t = source[1], target[1]
        elif arc["kind"] == "ownership":
            require(source[0] == "t" and target[0] == "r", "Ownership must run from token to request")
            t, r = source[1], target[1]
        else:
            raise ValueError("Unknown residual arc kind")
        require(type(r) is int and 0 <= r < n and type(t) is int and 0 <= t < m, "Residual endpoint out of range")
        require((r, t) not in seen_pairs, "A permitted pair must have exactly one residual direction")
        seen_pairs.add((r, t))
        rows[r][t] = 1
        if arc["kind"] == "ownership":
            require(r not in partial, "A request has multiple ownership arcs")
            partial[r] = t
    matrix = matrix_from_rows(rows, m)
    validate_partial(matrix, m, partial)
    return matrix, partial


def explore(matrix: Matrix, m: int, partial: dict[int, int], root: int) -> dict[str, Any]:
    """Follow native offers and unique ownership; return a path or a closed cut."""
    validate_partial(matrix, m, partial)
    require(type(root) is int and 0 <= root < len(matrix), "Invalid root request")
    require(root not in partial, "The root must be unassigned")
    owner = {t: r for r, t in partial.items()}
    first: Node = ("r", root)
    parent: dict[Node, Node | None] = {first: None}
    queue = deque([first])
    expanded: list[Node] = []
    discovery: list[dict[str, Any]] = []
    free: Node | None = None
    while queue:
        node = queue.popleft()
        kind, index = node
        if kind == "t" and index not in owner:
            free = node
            break
        expanded.append(node)
        if kind == "r":
            next_nodes = [("t", t) for t, value in enumerate(matrix[index]) if value and partial.get(index) != t]
        else:
            next_nodes = [("r", owner[index])]
        for nxt in next_nodes:
            if nxt not in parent:
                parent[nxt] = node
                queue.append(nxt)
                discovery.append({"from": list(node), "to": list(nxt), "kind": "offer" if kind == "r" else "ownership"})
    reached_requests = sorted(index for kind, index in parent if kind == "r")
    reached_tokens = sorted(index for kind, index in parent if kind == "t")
    result: dict[str, Any] = {
        "root": root,
        "reached_requests": reached_requests,
        "reached_tokens": reached_tokens,
        "expanded": [list(x) for x in expanded],
        "discovery_arcs": discovery,
    }
    if free is not None:
        route = []
        cursor: Node | None = free
        while cursor is not None:
            route.append(cursor)
            cursor = parent[cursor]
        route.reverse()
        result.update({"status": "augmenting", "path": [list(x) for x in route]})
    else:
        I, J = set(reached_requests), set(reached_tokens)
        require(neighborhood(matrix, I) == J, "Internal error: exploration did not close the full neighborhood")
        require(set(owner[t] for t in J) == I - {root}, "Internal error: ownership does not cover every reached nonroot request")
        require(len(J) == len(I) - 1, "Internal error: closed cut has the wrong cardinality")
        result.update({
            "status": "blocked",
            "path": None,
            "cut": {"requests": reached_requests, "tokens": reached_tokens, "neighborhood_equals_tokens": True,
                    "owners": [[t, owner[t]] for t in reached_tokens], "deficiency": len(I) - len(J)},
        })
    return result


def flip_path(matrix: Matrix, m: int, partial: dict[int, int], path: Sequence[Sequence[Any]]) -> dict[int, int]:
    validate_partial(matrix, m, partial)
    require(isinstance(path, (list, tuple)) and len(path) >= 2 and len(path) % 2 == 0, "An augmenting route has positive odd edge length")
    nodes: list[Node] = []
    for pair in path:
        require(isinstance(pair, (list, tuple)) and len(pair) == 2, "Invalid route node")
        kind, index = pair
        require(kind in ("r", "t") and type(index) is int, "Invalid route node label")
        require(0 <= index < (len(matrix) if kind == "r" else m), "Route node out of range")
        nodes.append((kind, index))
    require(len(set(nodes)) == len(nodes), "The augmenting route must be simple")
    require(all(kind == ("r" if k % 2 == 0 else "t") for k, (kind, _) in enumerate(nodes)), "Route sorts must alternate")
    root = nodes[0][1]
    require(root not in partial, "Route starts at an already assigned request")
    require(nodes[-1][1] not in partial.values(), "Route ends at an already assigned token")
    for k in range(len(nodes) - 1):
        if k % 2 == 0:
            r, t = nodes[k][1], nodes[k + 1][1]
            require(matrix[r][t] == 1 and partial.get(r) != t, "Route offer is forbidden or already selected")
        else:
            t, r = nodes[k][1], nodes[k + 1][1]
            require(partial.get(r) == t, "Route ownership does not reference the selected pair")
    result = dict(partial)
    for k in range(0, len(nodes), 2):
        result[nodes[k][1]] = nodes[k + 1][1]
    validate_partial(matrix, m, result)
    require(set(result) == set(partial) | {root}, "Flip changed assigned request domain incorrectly")
    require(len(result) == len(partial) + 1, "Flip did not gain exactly one assignment")
    path_requests = {index for kind, index in nodes if kind == "r"}
    require(all(result[r] == t for r, t in partial.items() if r not in path_requests), "Flip changed an unrelated assignment")
    return result


def solve_matching(matrix: Matrix, m: int, initial: dict[int, int] | None = None) -> dict[str, Any]:
    partial = dict(initial or {})
    validate_partial(matrix, m, partial)
    steps = []
    for root in range(len(matrix)):
        if root in partial:
            continue
        step = {"before": assignment_pairs(partial), "search": explore(matrix, m, partial, root)}
        if step["search"]["status"] == "blocked":
            steps.append(step)
            return {"status": "blocked", "assignment": assignment_pairs(partial), "cut": step["search"]["cut"], "steps": steps}
        partial = flip_path(matrix, m, partial, step["search"]["path"])
        step["after"] = assignment_pairs(partial)
        steps.append(step)
    return {"status": "complete", "assignment": assignment_pairs(partial), "steps": steps}


def oracle_assignments(matrix: Matrix, m: int) -> list[tuple[int, ...]]:
    """Independent exhaustive injection oracle; no residual construction."""
    n = len(matrix)
    return [choice for choice in permutations(range(m), n) if all(matrix[r][t] for r, t in enumerate(choice))]


def pair_truths(matrix: Matrix) -> tuple[bool, ...]:
    """Empty, singleton, and pair assignment-existence checks, directly."""
    n = len(matrix)
    m = len(matrix[0]) if n else 0
    truths = [True]
    truths.extend(any(row) for row in matrix)
    for r, s in combinations(range(n), 2):
        truths.append(any(matrix[r][t] and matrix[s][u] for t in range(m) for u in range(m) if t != u))
    return tuple(truths)


def observation_one(matrix: Matrix, m: int) -> tuple[Any, ...]:
    return (tuple(sum(row) for row in matrix), tuple(sum(row[t] for row in matrix) for t in range(m)), pair_truths(matrix))


def observation_two(matrix: Matrix, m: int) -> tuple[Any, ...]:
    masks = row_masks(matrix)
    return (m, tuple(mask.bit_count() for mask in masks), tuple((masks[r] & masks[s]).bit_count() for r, s in combinations(range(len(matrix)), 2)))


def observations_json(matrix: Matrix, m: int) -> dict[str, Any]:
    first = observation_one(matrix, m)
    second = observation_two(matrix, m)
    return {
        "O1": {"row_sums": list(first[0]), "column_sums": list(first[1]), "small_subset_assignment_truths": list(first[2]),
               "subset_order": [[]] + [[r] for r in range(len(matrix))] + [list(x) for x in combinations(range(len(matrix)), 2)]},
        "O2": {"token_population": m, "row_sums": list(second[1]), "pair_intersections": list(second[2]),
               "pair_order": [list(x) for x in combinations(range(len(matrix)), 2)]},
    }


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_native(data: Any) -> tuple[dict[str, Any], tuple[Any, ...], tuple[Any, ...], dict[str, Matrix]]:
    require(isinstance(data, dict), "Native source must be a JSON record")
    require(data.get("schema") == "q182-04-independent-native-v1", "Unsupported native schema")
    for field, expected in NATIVE_CONTRACT.items():
        require(data.get(field) == expected, "Unsupported or altered native semantic field: " + field)
    requests = validate_labels(data.get("requests"), "Request")
    tokens = validate_labels(data.get("tokens"), "Token")
    require(requests == ("a", "b", "c", "d"), "This native schema fixes request labels and their order to a,b,c,d")
    require(tokens == (0, 1, 2, 3), "This native schema fixes token labels and their order to 0,1,2,3")
    require(isinstance(data.get("tables"), dict) and bool(data["tables"]), "Native input needs named complete tables")
    tables = {}
    for name, rows in data["tables"].items():
        require(isinstance(name, str) and bool(name), "Table names must be nonempty strings")
        matrix = matrix_from_rows(rows, len(tokens))
        require(len(matrix) == len(requests), "Each table must enumerate every request")
        tables[name] = matrix
    return data, requests, tokens, tables


def load_native(path: Path) -> tuple[dict[str, Any], tuple[Any, ...], tuple[Any, ...], dict[str, Matrix]]:
    return parse_native(json.loads(path.read_text()))


def compile_native(path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    source, requests, tokens, tables = load_native(path)
    m = len(tokens)
    native_table_ids = list(tables)
    derived_tables = {}
    if "A0" in tables and len(requests) == 4:
        require("F" not in tables, "Derived control name F collides with a native input")
        original = tables["A0"]
        tables["F"] = (original[0], original[1], original[3], original[2])
        derived_tables["F"] = {"from": "A0", "row_order": [0, 1, 3, 2],
                               "description": "Keep request labels fixed and exchange the last two complete rows"}
    compiled: dict[str, Any] = {
        "schema": "q182-04-compiled-v1", "native_sha256": sha256(path),
        "engine_sha256": sha256(Path(__file__)), "procedure_sha256": source["procedure_sha256"],
        "requests": list(requests), "tokens": list(tokens), "tables": {},
        "native_table_ids": native_table_ids, "derived_tables": derived_tables,
    }
    reader: dict[str, Any] = {
        "schema": "q182-04-reader-v1", "native_sha256": sha256(path),
        "requests": list(requests), "tokens": list(tokens), "tables": {}, "scenes": [],
        "native_table_ids": native_table_ids, "derived_tables": derived_tables,
        "native_contract": {
            "legal_input": source["legal_input"], "target": source["target"], "dependency": source["dependency"],
            "weakened_legal_input": source["weakened_legal_input"], "restricted_dependency": source["restricted_dependency"],
        },
    }
    for name, matrix in tables.items():
        witnesses = oracle_assignments(matrix, m)
        solution = solve_matching(matrix, m)
        h = hall_check(matrix)
        h2 = hall_check(matrix, 2)
        require(h["holds"] == bool(witnesses) == (solution["status"] == "complete"), "Native compilation disagreement")
        compiled["tables"][name] = {
            "matrix": matrix, "H": h, "H2": h2, "full_witnesses": witnesses,
            "construction": solution, "observations": observations_json(matrix, m),
        }
        reader["tables"][name] = {
            "matrix": matrix, "row_masks": list(row_masks(matrix)),
            "row_sums": [sum(row) for row in matrix],
            "column_sums": [sum(row[t] for row in matrix) for t in range(m)],
        }
    scene_specs = [("A0-start", "A0", {}, 0), ("A1-transfer", "A1", {0: 0, 1: 1, 2: 2}, 3),
                   ("B-closed", "B", {0: 0, 1: 1}, 2)]
    for scene_id, name, partial, root in scene_specs:
        if name not in tables:
            continue
        matrix = tables[name]
        validate_partial(matrix, m, partial)
        require(root not in partial and 0 <= root < len(requests), "Invalid illustrated partial input")
        reader["scenes"].append({
            "id": scene_id, "table_id": name, "partial_assignment": assignment_pairs(partial), "root": root,
            "allowed_pairs": [[r, t] for r, row in enumerate(matrix) for t, value in enumerate(row) if value],
            "selected_pairs": assignment_pairs(partial), "residual_arcs": residual_arcs(matrix, m, partial),
            "invariant": {"assigned_requests": len(partial), "distinct_selected_tokens": len(set(partial.values())),
                          "root_unassigned": True, "all_selected_pairs_permitted": True},
        })
        outcome = explore(matrix, m, partial, root)
        compiled.setdefault("illustrated_partial_states", {})[scene_id] = {"partial_assignment": assignment_pairs(partial), "exploration": outcome}
        if outcome["status"] == "augmenting":
            compiled["illustrated_partial_states"][scene_id]["after_flip"] = assignment_pairs(flip_path(matrix, m, partial, outcome["path"]))
    if all(name in tables for name in ("A0", "B", "C", "D", "E0", "E1")):
        e0 = compiled["tables"]["E0"]["full_witnesses"]
        e1 = compiled["tables"]["E1"]["full_witnesses"]
        compiled["controls"] = {
            "A0_B_same_O1": observation_one(tables["A0"], m) == observation_one(tables["B"], m),
            "C_D_same_O2": observation_two(tables["C"], m) == observation_two(tables["D"], m),
            "E0_E1_same_first_row": tables["E0"][0] == tables["E1"][0],
            "E0_first_choice_support": sorted({w[0] for w in e0}),
            "E1_first_choice_support": sorted({w[0] for w in e1}),
            "first_choice_support_intersection": sorted({w[0] for w in e0} & {w[0] for w in e1}),
        }
        if "F" in tables:
            first_support = set(tuple(w) for w in compiled["tables"]["A0"]["full_witnesses"])
            second_support = set(tuple(w) for w in compiled["tables"]["F"]["full_witnesses"])
            compiled["controls"].update({
                "A0_F_same_O1": observation_one(tables["A0"], m) == observation_one(tables["F"], m),
                "A0_F_same_O2": observation_two(tables["A0"], m) == observation_two(tables["F"], m),
                "A0_F_both_H": compiled["tables"]["A0"]["H"]["holds"] and compiled["tables"]["F"]["H"]["holds"],
                "A0_F_full_witness_support_intersection": sorted(first_support & second_support),
            })
    return compiled, reader


def valid_partial_assignments(matrix: Matrix, m: int) -> Iterable[dict[int, int]]:
    def visit(r: int, partial: dict[int, int], used: set[int]) -> Iterable[dict[int, int]]:
        if r == len(matrix):
            yield dict(partial)
            return
        yield from visit(r + 1, partial, used)
        for t, value in enumerate(matrix[r]):
            if value and t not in used:
                partial[r] = t
                used.add(t)
                yield from visit(r + 1, partial, used)
                used.remove(t)
                del partial[r]
    yield from visit(0, {}, set())


def expect_rejection(thunk: Any) -> None:
    try:
        thunk()
    except ValueError:
        return
    raise AssertionError("Invalid input was accepted")


def self_test(native_path: Path) -> dict[str, Any]:
    report: dict[str, Any] = {"schema": "q182-04-native-checks-v1", "status": "PASS", "engine_sha256": sha256(Path(__file__))}
    perms = list(permutations(range(4)))
    full_count = h2_count = h2_without_full = 0
    witness_count = 0
    group_candidates: dict[tuple[Any, ...], list[tuple[int, int]]] = defaultdict(list)
    indistinguishable_pair: tuple[int, int, tuple[Any, ...]] | None = None
    for bits in range(1 << 16):
        matrix = matrix_from_mask(bits, 4, 4)
        masks = row_masks(matrix)
        unions = subset_unions(masks)
        H = all(unions[s].bit_count() >= s.bit_count() for s in range(16))
        H2 = all(unions[s].bit_count() >= s.bit_count() for s in range(16) if s.bit_count() <= 2)
        support = 0
        for index, p in enumerate(perms):
            if all((masks[r] >> p[r]) & 1 for r in range(4)):
                support |= 1 << index
        assert H == bool(support)
        result = solve_matching(matrix, 4)
        assert H == (result["status"] == "complete")
        partial = dict(result["assignment"])
        recovered_table, recovered_partial = decode_residual(4, 4, residual_arcs(matrix, 4, partial))
        assert recovered_table == matrix and recovered_partial == partial
        if H:
            chosen = tuple(t for _, t in result["assignment"])
            assert support & (1 << perms.index(chosen))
            full_count += 1
            witness_count += support.bit_count()
            if indistinguishable_pair is None:
                observation = observation_one(matrix, 4)
                for other_bits, other_support in group_candidates[observation]:
                    if support & other_support == 0:
                        indistinguishable_pair = (other_bits, bits, observation)
                        break
                group_candidates[observation].append((bits, support))
        else:
            cut = result["cut"]
            assert neighborhood(matrix, cut["requests"]) == set(cut["tokens"])
            assert len(cut["tokens"]) < len(cut["requests"])
        if H2:
            h2_count += 1
            h2_without_full += not H
    assert indistinguishable_pair is not None
    first_bits, second_bits, _ = indistinguishable_pair
    first = matrix_from_mask(first_bits, 4, 4)
    second = matrix_from_mask(second_bits, 4, 4)
    first_witnesses = oracle_assignments(first, 4)
    second_witnesses = oracle_assignments(second, 4)
    assert set(first_witnesses).isdisjoint(second_witnesses)
    report["exhaustive_4_by_4"] = {
        "tables": 1 << 16, "native_H_vs_all_injections": "PASS", "residual_solver_vs_oracle": "PASS",
        "H_tables": full_count, "H2_tables": h2_count, "H2_without_H": h2_without_full,
        "total_full_witnesses_across_tables": witness_count,
        "lossless_residual_roundtrips": 1 << 16,
    }
    report["promised_H_observation_obstruction"] = {
        "observation": "O1: ordered row sums, ordered column sums, every labelled singleton/pair assignment truth",
        "first_matrix": first, "second_matrix": second,
        "first_witnesses": first_witnesses, "second_witnesses": second_witnesses,
        "same_observation": observations_json(first, 4)["O1"],
        "both_satisfy_H": True, "full_witness_sets_disjoint": True,
        "derived_by": "independent enumeration of H-legal tables; no audit file was loaded",
    }
    rectangular_tables = partial_states = root_searches = flips = closed_cuts = residual_roundtrips = 0
    for n in range(4):
        for m in range(4):
            for bits in range(1 << (n * m)):
                matrix = matrix_from_mask(bits, n, m)
                rectangular_tables += 1
                H = hall_check(matrix)["holds"]
                oracle = oracle_assignments(matrix, m)
                assert H == bool(oracle)
                for partial in valid_partial_assignments(matrix, m):
                    partial_states += 1
                    validate_partial(matrix, m, partial)
                    recovered_matrix, recovered_partial = decode_residual(n, m, residual_arcs(matrix, m, partial))
                    assert recovered_matrix == matrix and recovered_partial == partial
                    residual_roundtrips += 1
                    for root in range(n):
                        if root in partial:
                            continue
                        root_searches += 1
                        result = explore(matrix, m, partial, root)
                        if result["status"] == "augmenting":
                            after = flip_path(matrix, m, partial, result["path"])
                            assert len(after) == len(partial) + 1
                            assert set(after) == set(partial) | {root}
                            flips += 1
                        else:
                            I, J = set(result["cut"]["requests"]), set(result["cut"]["tokens"])
                            assert neighborhood(matrix, I) == J
                            assert {partial[r] for r in I - {root}} == J
                            assert len(I) == len(J) + 1
                            assert not H
                            closed_cuts += 1
                    completed = solve_matching(matrix, m, partial)
                    assert H == (completed["status"] == "complete")
    report["all_partial_states_up_to_3_by_3"] = {
        "rectangular_shapes": 16, "tables": rectangular_tables, "valid_partial_assignments": partial_states,
        "unassigned_root_searches": root_searches, "verified_flips": flips, "verified_closed_cuts": closed_cuts,
        "lossless_residual_roundtrips": residual_roundtrips,
        "invariants": ["permitted selected pairs", "injective token use", "simple alternating route", "assigned domain gains exactly root",
                       "unrelated assignments unchanged", "closed reached neighborhood is exact", "ownership bijects reached tokens with nonroot requests"],
    }
    matrix = matrix_from_rows([[1, 1], [1, 0]], 2)
    rejection_cases = [
        lambda: matrix_from_rows([[1], [1, 0]], 2),
        lambda: matrix_from_rows([[2]], 1),
        lambda: matrix_from_rows([[1.0]], 1),
        lambda: validate_labels(["a", "a"], "Request"),
        lambda: validate_labels([True], "Token"),
        lambda: parse_partial(matrix, 2, [[0, 0], [0, 1]]),
        lambda: validate_partial(matrix, 2, {0: 0, 1: 0}),
        lambda: validate_partial(matrix, 2, {1: 1}),
        lambda: validate_partial(matrix, 2, {-1: 0}),
        lambda: validate_partial(matrix, 2, {0: 2}),
        lambda: explore(matrix, 2, {0: 0}, 0),
        lambda: flip_path(matrix, 2, {0: 0}, [["r", 1], ["t", 0]]),
        lambda: flip_path(matrix, 2, {}, [["r", 1], ["t", 1]]),
        lambda: flip_path(matrix, 2, {}, [["r", 0], ["t", 0], ["r", 0], ["t", 1]]),
        lambda: decode_residual(2, 2, [{"from": ["r", 0], "to": ["t", 0], "kind": "offer"},
                                      {"from": ["t", 0], "to": ["r", 0], "kind": "ownership"}]),
        lambda: decode_residual(2, 2, [{"from": ["t", 0], "to": ["r", 0], "kind": "ownership"},
                                      {"from": ["t", 0], "to": ["r", 1], "kind": "ownership"}]),
        lambda: decode_residual(2, 2, [{"from": ["t", 0], "to": ["r", 0], "kind": "offer"}]),
        lambda: decode_residual(2, 2, [{"from": ["r", 2], "to": ["t", 0], "kind": "offer"}]),
    ]
    for case in rejection_cases:
        expect_rejection(case)
    report["invalid_input_rejections"] = len(rejection_cases)
    if native_path.exists():
        compiled, reader = compile_native(native_path)
        report["native_sha256"] = sha256(native_path)
        tables = {name: matrix_from_rows(data["matrix"], len(compiled["tokens"])) for name, data in compiled["tables"].items()}
        m = len(compiled["tokens"])
        main_partial = main_root_searches = main_roundtrips = 0
        for name, table in tables.items():
            H = compiled["tables"][name]["H"]["holds"]
            for partial in valid_partial_assignments(table, m):
                main_partial += 1
                recovered_table, recovered_partial = decode_residual(len(table), m, residual_arcs(table, m, partial))
                assert recovered_table == table and recovered_partial == partial
                main_roundtrips += 1
                for root in range(len(table)):
                    if root not in partial:
                        main_root_searches += 1
                        found = explore(table, m, partial, root)
                        if found["status"] == "augmenting":
                            after = flip_path(table, m, partial, found["path"])
                            assert len(after) == len(partial) + 1
                        else:
                            assert not H
        controls = compiled["controls"]
        assert controls["A0_B_same_O1"] and controls["C_D_same_O2"]
        assert compiled["tables"]["A0"]["H"]["holds"] and not compiled["tables"]["B"]["H"]["holds"]
        assert compiled["tables"]["C"]["H"]["holds"] and not compiled["tables"]["D"]["H"]["holds"]
        assert all(compiled["tables"][name]["H2"]["holds"] for name in ("A0", "B", "C", "D"))
        assert compiled["tables"]["E0"]["H"]["holds"] and compiled["tables"]["E1"]["H"]["holds"]
        assert controls["E0_E1_same_first_row"] and not controls["first_choice_support_intersection"]
        assert controls["E0_first_choice_support"] == [1] and controls["E1_first_choice_support"] == [0]
        assert controls["A0_F_same_O1"] and controls["A0_F_same_O2"] and controls["A0_F_both_H"]
        assert not controls["A0_F_full_witness_support_intersection"]
        assert compiled["illustrated_partial_states"]["A1-transfer"]["after_flip"] == [[0, 1], [1, 2], [2, 3], [3, 0]]
        assert compiled["illustrated_partial_states"]["B-closed"]["exploration"]["cut"]["requests"] == [0, 1, 2]
        assert compiled["illustrated_partial_states"]["B-closed"]["exploration"]["cut"]["tokens"] == [0, 1]
        # Independently decode every reader scene from native table and partial map.
        for scene in reader["scenes"]:
            table = tables[scene["table_id"]]
            partial = parse_partial(table, m, scene["partial_assignment"])
            assert scene["selected_pairs"] == assignment_pairs(partial)
            assert scene["residual_arcs"] == residual_arcs(table, m, partial)
        forbidden_reader_keys = {"full_witnesses", "construction", "H", "H2", "status", "path", "after_flip", "cut", "verdict", "solution"}
        def check_reader(value: Any) -> None:
            if isinstance(value, dict):
                assert not forbidden_reader_keys.intersection(value)
                for child in value.values():
                    check_reader(child)
            elif isinstance(value, (list, tuple)):
                for child in value:
                    check_reader(child)
        check_reader(reader)
        native_data = json.loads(native_path.read_text())
        semantic_rejections = 0
        for field in NATIVE_CONTRACT:
            changed = dict(native_data)
            changed[field] = "altered semantics"
            expect_rejection(lambda changed=changed: parse_native(changed))
            semantic_rejections += 1
        sort_rejections = 0
        for field, changed_labels in [("requests", ["a", "b", "d", "c"]), ("tokens", ["0", "1", "2", "3"])]:
            changed = dict(native_data)
            changed[field] = changed_labels
            expect_rejection(lambda changed=changed: parse_native(changed))
            sort_rejections += 1
        report["strict_native_contract"] = {
            "semantics": "specialized Hall/injective-assignment compiler, not a general prose parser",
            "checked_exact_fields": list(NATIVE_CONTRACT),
            "altered_semantic_field_rejections": semantic_rejections,
            "altered_sort_contract_rejections": sort_rejections,
        }
        report["independent_native_controls"] = {
            "tables": len(tables), "native_tables": len(compiled["native_table_ids"]), "derived_tables": len(compiled["derived_tables"]),
            "valid_partial_assignments": main_partial, "unassigned_root_searches": main_root_searches,
            "lossless_residual_roundtrips": main_roundtrips,
            "controls": controls,
            "per_table": {name: {"H": data["H"]["holds"], "H2": data["H2"]["holds"], "full_witness_count": len(data["full_witnesses"])}
                          for name, data in compiled["tables"].items()},
            "reader_data_has_no_global_answers": True,
        }
    return report


def write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--compile", type=Path)
    parser.add_argument("--output", type=Path, default=Path("compiled.json"))
    parser.add_argument("--reader-data", type=Path, default=Path("reader-data.json"))
    parser.add_argument("--checks", type=Path, default=Path("checks.json"))
    args = parser.parse_args()
    require(args.self_test or args.compile is not None, "Choose --self-test or --compile")
    if args.self_test:
        native_path = args.compile or Path(__file__).with_name("Q182-04-independent-inputs.json")
        report = self_test(native_path)
        write_json(args.checks, report)
        print(json.dumps({"status": report["status"], "checks": str(args.checks), "all_4_by_4_tables": report["exhaustive_4_by_4"],
                          "partial_state_checks": report["all_partial_states_up_to_3_by_3"]}, indent=2))
    if args.compile is not None:
        compiled, reader = compile_native(args.compile)
        write_json(args.output, compiled)
        write_json(args.reader_data, reader)
        print(json.dumps({"compiled": str(args.output), "reader_data": str(args.reader_data), "tables": len(compiled["tables"])}, indent=2))


if __name__ == "__main__":
    main()
