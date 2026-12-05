"""Finite forest insertion and word-removal subjects with named observations."""
from itertools import combinations, product
from typing import Hashable, Sequence
from continuations import FAIL, FiniteModel


def is_forest(vertices: int, edge_records: Sequence[tuple[int, int]]) -> bool:
    """Direct cycle test on an undirected multigraph, retaining edge identity.

    Repeated endpoint pairs are distinct edge records and form a parallel
    two-cycle.  This is native cycle semantics, not a connectivity-domain
    assertion supplied to the generic derivation.
    """
    adjacent: list[list[tuple[int, int]]] = [[] for _ in range(vertices)]
    for edge_id, (left, right) in enumerate(edge_records):
        if not 0 <= left < vertices or not 0 <= right < vertices:
            raise ValueError("An edge endpoint lies outside the vertex set.")
        if left == right:
            return False
        adjacent[left].append((right, edge_id))
        adjacent[right].append((left, edge_id))
    visited: set[int] = set()
    for root in range(vertices):
        if root in visited:
            continue
        visited.add(root)
        stack = [(root, -1, iter(adjacent[root]))]
        while stack:
            vertex, parent_edge, neighbours = stack[-1]
            try:
                other, edge_id = next(neighbours)
            except StopIteration:
                stack.pop()
                continue
            if edge_id == parent_edge:
                continue
            if other in visited:
                return False
            visited.add(other)
            stack.append((other, edge_id, iter(adjacent[other])))
    return True


def graph_model(
    vertices: int, preserve_degrees: bool = True, idempotent: bool = False
) -> FiniteModel:
    if vertices < 1:
        raise ValueError("The vertex count must be positive.")
    alphabet = tuple(combinations(range(vertices), 2))
    forests: list[tuple[tuple[int, int], ...]] = []
    for size in range(min(vertices - 1, len(alphabet)) + 1):
        for edges in combinations(alphabet, size):
            if is_forest(vertices, edges):
                forests.append(edges)
    states: tuple[Hashable, ...] = tuple(forests) + (FAIL,)
    index = {state: i for i, state in enumerate(states)}
    fail_index = index[FAIL]
    transitions = []
    observations: list[Hashable] = []
    for state in states:
        if state == FAIL:
            transitions.append(tuple(fail_index for _ in alphabet))
            observations.append(("failed",))
            continue
        edges = state
        row = []
        for edge in alphabet:
            if idempotent and edge in edges:
                row.append(index[state])
                continue
            updated = edges + (edge,)  # a new edge record, even if endpoints repeat
            row.append(index[tuple(sorted(updated))] if is_forest(vertices, updated) else fail_index)
        transitions.append(tuple(row))
        if preserve_degrees:
            degrees = tuple(sum(vertex in edge for edge in edges) for vertex in range(vertices))
            observations.append(("safe", degrees))
        else:
            observations.append(("safe",))
    return FiniteModel(states, alphabet, tuple(transitions), tuple(observations))


def queue_model(alphabet_text: str, bound: int, unordered: bool = False) -> FiniteModel:
    alphabet = tuple(alphabet_text)
    if not alphabet or len(set(alphabet)) != len(alphabet):
        raise ValueError("The queue alphabet must be nonempty with distinct characters.")
    if bound < 0:
        raise ValueError("The queue length bound must be nonnegative.")
    words = tuple(word for size in range(bound + 1) for word in product(alphabet, repeat=size))
    states: tuple[Hashable, ...] = words + (FAIL,)
    index = {state: i for i, state in enumerate(states)}
    fail_index = index[FAIL]
    transitions = []
    observations: list[Hashable] = []
    for state in states:
        if state == FAIL:
            transitions.append(tuple(fail_index for _ in alphabet))
            observations.append(("failed",))
            continue
        word = state
        if unordered:
            row = []
            for letter in alphabet:
                if letter in word:
                    position = word.index(letter)
                    row.append(index[word[:position] + word[position + 1:]])
                else:
                    row.append(fail_index)
            transitions.append(tuple(row))
        else:
            transitions.append(tuple(
                index[word[1:]] if word and word[0] == letter else fail_index
                for letter in alphabet
            ))
        observations.append(("safe", tuple(word.count(letter) for letter in alphabet)))
    return FiniteModel(states, alphabet, tuple(transitions), tuple(observations))


def label_state(state: Hashable, kind: str) -> object:
    if state == FAIL:
        # Native queue words are tuples, so the string sentinel is distinct even
        # from tuple("FAIL").  Preserve that distinction in exported displays.
        return {"failure": True}
    if kind == "graph":
        return [[left + 1, right + 1] for left, right in state]
    return "".join(state)


def label_action(action: Hashable, kind: str) -> str:
    if kind == "graph":
        return f"{action[0] + 1}-{action[1] + 1}"
    return str(action)
