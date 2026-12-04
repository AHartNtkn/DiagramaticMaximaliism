"""Infer missing edge objects and recover native endpoint readings from a complete pair-meeting relation."""

from __future__ import annotations

import itertools
import json
from collections import defaultdict
from typing import Any, Iterable, Iterator


def _names(value: Any, description: str) -> tuple[str, ...]:
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{description} must be a list")
    if any(not isinstance(x, str) for x in value):
        raise ValueError(f"{description} must consist of strings")
    if len(set(value)) != len(value):
        raise ValueError(f"{description} must have distinct names")
    return tuple(value)


def _pairs(
    value: Any, names: tuple[str, ...], description: str
) -> frozenset[frozenset[str]]:
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{description} must be a list")
    allowed = set(names)
    answer: set[frozenset[str]] = set()
    for raw in value:
        if not isinstance(raw, (list, tuple)) or len(raw) != 2:
            raise ValueError(f"each {description} entry must have two names")
        a, b = raw
        if a not in allowed or b not in allowed or a == b:
            raise ValueError(f"invalid distinct pair in {description}: {raw!r}")
        answer.add(frozenset((a, b)))
    return frozenset(answer)


def _triples(
    value: Any, names: tuple[str, ...]
) -> dict[frozenset[str], bool]:
    if not isinstance(value, (list, tuple)):
        raise ValueError("triple_observations must be a list")
    allowed = set(names)
    answer: dict[frozenset[str], bool] = {}
    for raw in value:
        if not isinstance(raw, dict):
            raise ValueError("each triple observation must be a dictionary")
        triple = raw.get("points")
        bit = raw.get("value")
        if not isinstance(triple, (list, tuple)) or len(triple) != 3:
            raise ValueError("a triple observation needs exactly three points")
        if any(p not in allowed for p in triple) or len(set(triple)) != 3:
            raise ValueError("a triple observation needs three distinct source points")
        if not isinstance(bit, bool):
            raise ValueError("a triple observation's value must be Boolean")
        key = frozenset(triple)
        if key in answer and answer[key] != bit:
            raise ValueError("contradictory observations for the same source triple")
        answer[key] = bit
    return answer


def _ordered_set(values: Iterable[str], order: dict[str, int]) -> list[str]:
    return sorted(values, key=order.__getitem__)


def _intersection(edges: Iterable[frozenset[str]]) -> frozenset[str]:
    items = list(edges)
    return frozenset.intersection(*items) if items else frozenset()


def solve(problem: dict) -> dict:
    """Return every admissible translation and its correlated native readings."""
    if not isinstance(problem, dict):
        raise ValueError("problem must be a dictionary")
    source = problem.get("source", {})
    target = problem.get("target", {})
    points = _names(source.get("points"), "source.points")
    vertices = _names(target.get("vertices"), "target.vertices")
    meets = _pairs(source.get("pair_meets", []), points, "source.pair_meets")
    adjacency = _pairs(target.get("adjacency", []), vertices, "target.adjacency")
    observed = _triples(problem.get("triple_observations", []), points)
    vertex_order = {v: i for i, v in enumerate(vertices)}
    point_order = {p: i for i, p in enumerate(points)}

    # These are equivalence classes of ordered native adjacent-pair records.
    # A frozenset is the exact quotient by reversal; no native edge sort or
    # cross-source edge dictionary is used to obtain it.
    derived_edges = tuple(
        frozenset(pair)
        for pair in itertools.combinations(vertices, 2)
        if frozenset(pair) in adjacency
    )

    anchors: list[tuple[str, frozenset[str]]] = []
    for anchor in problem.get("anchors", []):
        if not isinstance(anchor, dict) or anchor.get("point") not in point_order:
            raise ValueError("each anchor must name a source point")
        endpoints = _pairs([anchor.get("endpoints")], vertices, "anchor.endpoints")
        anchors.append((anchor["point"], next(iter(endpoints))))

    queries: list[tuple[str, tuple[tuple[str, str], ...]]] = []
    query_ids: set[str] = set()
    for query in problem.get("queries", []):
        if not isinstance(query, dict) or not isinstance(query.get("id"), str):
            raise ValueError("each query needs a string id")
        identifier = query["id"]
        if identifier in query_ids:
            raise ValueError("query ids must be distinct")
        query_ids.add(identifier)
        raw_pairs = query.get("pairs")
        _pairs(raw_pairs, points, f"query {identifier!r} pairs")
        queries.append((identifier, tuple(tuple(p) for p in raw_pairs)))

    candidates: list[dict] = []
    examined = 0
    after_pairs = 0
    after_anchors = 0
    rejected_observations: list[dict] = []
    point_pairs = tuple(itertools.combinations(points, 2))
    for chosen in itertools.permutations(derived_edges, len(points)):
        examined += 1
        translation = dict(zip(points, chosen))
        if any(
            (frozenset((p, q)) in meets)
            != bool(translation[p] & translation[q])
            for p, q in point_pairs
        ):
            continue
        identifier = f"g{after_pairs:04d}"
        after_pairs += 1
        if any(translation[p] != expected for p, expected in anchors):
            continue
        after_anchors += 1
        failures = []
        for triple, bit in observed.items():
            predicted = bool(_intersection(translation[p] for p in triple))
            if predicted != bit:
                failures.append(
                    {
                        "points": _ordered_set(triple, point_order),
                        "observed": bit,
                        "predicted": predicted,
                    }
                )
        if failures:
            rejected_observations.append({"candidate_id": identifier, "failures": failures})
            continue

        readbacks: dict[str, dict] = {}
        for query_id, query_pairs in queries:
            witnesses: list[str | None] = []
            certificates: list[dict] = []
            for p, q in query_pairs:
                intersection = translation[p] & translation[q]
                witness = next(iter(intersection)) if len(intersection) == 1 else None
                witnesses.append(witness)
                certificates.append(
                    {
                        "source_pair": [p, q],
                        "translated_adjacent_pairs": [
                            _ordered_set(translation[p], vertex_order),
                            _ordered_set(translation[q], vertex_order),
                        ],
                        "intersection": _ordered_set(intersection, vertex_order),
                        "vertex": witness,
                        "native_incident_adjacent_pairs": [
                            _ordered_set(e, vertex_order)
                            for e in derived_edges
                            if witness is not None and witness in e
                        ],
                    }
                )
            readbacks[query_id] = {
                "defined": all(v is not None for v in witnesses),
                "vertices": witnesses,
                "evidence": certificates,
            }

        candidates.append(
            {
                "id": identifier,
                "translation": {
                    p: _ordered_set(translation[p], vertex_order) for p in points
                },
                "readbacks": readbacks,
            }
        )

    # Group complete tuples without forgetting which interpretations realize
    # them. A separate Cartesian product of marginal answers would be unsound.
    joint_rows: dict[str, dict] = {}
    for candidate in candidates:
        answers = {
            name: {"defined": result["defined"], "vertices": result["vertices"]}
            for name, result in candidate["readbacks"].items()
        }
        key = json.dumps(answers, sort_keys=True)
        if key not in joint_rows:
            joint_rows[key] = {"candidate_ids": [], "answers": answers}
        joint_rows[key]["candidate_ids"].append(candidate["id"])

    summaries: list[dict] = []
    for query_id, query_pairs in queries:
        possible = {
            tuple(candidate["readbacks"][query_id]["vertices"])
            for candidate in candidates
        }
        possible_sorted = sorted(possible, key=lambda xs: json.dumps(xs))
        all_defined = bool(candidates) and all(
            candidate["readbacks"][query_id]["defined"] for candidate in candidates
        )
        coordinate_values = [
            sorted({row[i] for row in possible}, key=lambda x: json.dumps(x))
            for i in range(len(query_pairs))
        ]
        equalities = []
        for i, j in itertools.combinations(range(len(query_pairs)), 2):
            if all_defined and all(row[i] == row[j] for row in possible):
                relation = "equal"
            elif all_defined and all(row[i] != row[j] for row in possible):
                relation = "distinct"
            elif candidates:
                relation = "undetermined"
            else:
                relation = "no_admissible_interpretation"
            equalities.append({"coordinates": [i, j], "relation": relation})
        summaries.append(
            {
                "id": query_id,
                "all_defined": all_defined,
                "possible_tuples": [list(row) for row in possible_sorted],
                "distinct_joint_answers": len(possible),
                "per_coordinate_possible": coordinate_values,
                "uniform_result": all_defined and len(possible) == 1,
                "uniform_tuple": (
                    list(possible_sorted[0]) if all_defined and len(possible) == 1 else None
                ),
                "coordinate_equalities": equalities,
            }
        )

    return {
        "kind": "graph",
        "status": "consistent" if candidates else "inconsistent",
        "complete": True,
        "derived_sort": {
            "recipe": "ordered adjacent vertex pairs modulo reversal",
            "ordered_record_count": 2 * len(derived_edges),
            "equivalence_class_count": len(derived_edges),
            "classes": [_ordered_set(e, vertex_order) for e in derived_edges],
        },
        "embeddings_examined": examined,
        "candidates_after_pairs": after_pairs,
        "candidates_after_anchors": after_anchors,
        "candidate_count": len(candidates),
        "candidates": candidates,
        "rejected_by_observations": rejected_observations,
        "joint_answers": [joint_rows[k] for k in sorted(joint_rows)],
        "query_summaries": summaries,
    }


def _root_from_blocks(
    points: tuple[str, ...],
    meets: frozenset[frozenset[str]],
    blocks: Iterable[Iterable[frozenset[str]]],
) -> dict:
    point_order = {p: i for i, p in enumerate(points)}
    normalized: list[tuple[frozenset[str], frozenset[frozenset[str]]]] = []
    used: set[frozenset[str]] = set()
    memberships = {p: 0 for p in points}
    for raw_block in blocks:
        block = frozenset(raw_block)
        if not block or not block <= meets or used.intersection(block):
            raise ValueError("endpoint blocks must partition adjacent source pairs")
        support = frozenset().union(*block)
        complete = frozenset(frozenset(p) for p in itertools.combinations(support, 2))
        if block != complete:
            raise ValueError("each endpoint block must be the complete pair set of its support")
        used.update(block)
        for p in support:
            memberships[p] += 1
            if memberships[p] > 2:
                raise ValueError("an edge point cannot have more than two endpoints")
        normalized.append((support, block))
    if used != set(meets):
        raise ValueError("endpoint blocks omit an adjacent source pair")
    normalized.sort(key=lambda item: tuple(sorted(point_order[p] for p in item[0])))

    endpoint_ids: dict[str, list[str]] = {p: [] for p in points}
    native_vertices: list[dict] = []
    for index, (support, block) in enumerate(normalized):
        identifier = f"v{index}"
        for p in support:
            endpoint_ids[p].append(identifier)
        native_vertices.append(
            {
                "id": identifier,
                "incident_points": _ordered_set(support, point_order),
                "origin": {
                    "kind": "adjacent_pair_equivalence_class",
                    "pairs": sorted(
                        (_ordered_set(pair, point_order) for pair in block),
                        key=lambda pair: tuple(point_order[p] for p in pair),
                    ),
                },
            }
        )
    for point_index, point in enumerate(points):
        deficit = 2 - len(endpoint_ids[point])
        for leaf_index in range(deficit):
            identifier = f"leaf{point_index}_{leaf_index}"
            endpoint_ids[point].append(identifier)
            native_vertices.append(
                {
                    "id": identifier,
                    "incident_points": [point],
                    "origin": {"kind": "degree_one_endpoint", "point": point},
                }
            )
    return {
        "vertices": native_vertices,
        "endpoints_by_point": endpoint_ids,
        "endpoint_support_signature": sorted(
            (sorted(v["incident_points"]) for v in native_vertices), key=lambda xs: tuple(xs)
        ),
    }


def enumerate_roots(
    points: Iterable[str], pair_meets: Iterable[Iterable[str]]
) -> Iterator[dict]:
    """Enumerate all roots modulo vertex renaming, with edge labels fixed.

    Completeness is relative to finite simple roots without isolated vertices.
    An isolated source edge gets two distinct degree-one endpoint records.
    """
    point_names = _names(list(points), "points")
    meet_pairs = _pairs(list(pair_meets), point_names, "pair_meets")
    index = {p: i for i, p in enumerate(point_names)}
    all_cliques: list[tuple[frozenset[str], frozenset[frozenset[str]]]] = []
    for size in range(2, len(point_names) + 1):
        for support_tuple in itertools.combinations(point_names, size):
            pairs = frozenset(frozenset(p) for p in itertools.combinations(support_tuple, 2))
            if pairs <= meet_pairs:
                all_cliques.append((frozenset(support_tuple), pairs))
    cliques_by_pair: dict[frozenset[str], list] = defaultdict(list)
    for clique in all_cliques:
        for pair in clique[1]:
            cliques_by_pair[pair].append(clique)

    def search(
        remaining: frozenset[frozenset[str]],
        memberships: dict[str, int],
        blocks: list[frozenset[frozenset[str]]],
    ) -> Iterator[dict]:
        if not remaining:
            yield _root_from_blocks(point_names, meet_pairs, blocks)
            return
        first = min(remaining, key=lambda p: tuple(sorted(index[x] for x in p)))
        # Each final partition has exactly one block containing 'first'.
        # Choosing that block and recursing enumerates it exactly once.
        for support, pairs in cliques_by_pair[first]:
            if not pairs <= remaining or any(memberships[p] >= 2 for p in support):
                continue
            next_memberships = dict(memberships)
            for p in support:
                next_memberships[p] += 1
            yield from search(remaining - pairs, next_memberships, blocks + [pairs])

    yield from search(meet_pairs, dict.fromkeys(point_names, 0), [])


def reconstruct_from_triples(
    points: Iterable[str],
    pair_meets: Iterable[Iterable[str]],
    observations: list[dict],
) -> dict:
    """Derive endpoint equality from a COMPLETE native triple table.

    Raises ValueError for an incomplete table or a pair/triple table having no
    finite simple graph realization. Isolated vertices are not reconstructed.
    """
    point_names = _names(list(points), "points")
    meet_pairs = _pairs(list(pair_meets), point_names, "pair_meets")
    triples = _triples(observations, point_names)
    expected = {frozenset(t) for t in itertools.combinations(point_names, 3)}
    if set(triples) != expected:
        raise ValueError("reconstruction requires one observation for every source triple")

    pair_list = list(meet_pairs)
    pair_index = {p: i for i, p in enumerate(pair_list)}
    parents = list(range(len(pair_list)))
    ranks = [0] * len(pair_list)

    def find(i: int) -> int:
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    def union(i: int, j: int) -> None:
        i, j = find(i), find(j)
        if i == j:
            return
        if ranks[i] < ranks[j]:
            i, j = j, i
        parents[j] = i
        if ranks[i] == ranks[j]:
            ranks[i] += 1

    for triple, bit in triples.items():
        if bit:
            pairs = [frozenset(p) for p in itertools.combinations(triple, 2)]
            if any(p not in pair_index for p in pairs):
                raise ValueError("true concurrence requires all three pair readings to be true")
            union(pair_index[pairs[0]], pair_index[pairs[1]])
            union(pair_index[pairs[0]], pair_index[pairs[2]])
    blocks: dict[int, list[frozenset[str]]] = defaultdict(list)
    for i, pair in enumerate(pair_list):
        blocks[find(i)].append(pair)
    root = _root_from_blocks(point_names, meet_pairs, blocks.values())
    endpoints = {p: frozenset(vs) for p, vs in root["endpoints_by_point"].items()}
    for triple, bit in triples.items():
        if bool(_intersection(endpoints[p] for p in triple)) != bit:
            raise ValueError("the observed triple table contradicts its derived endpoint equality")
    return root
