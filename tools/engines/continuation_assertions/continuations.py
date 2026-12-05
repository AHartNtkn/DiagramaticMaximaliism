"""Derive and verify exact observational assertions for future native actions."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import combinations
from typing import Hashable, Iterable, Sequence


FAIL = "FAIL"


@dataclass(frozen=True)
class FiniteModel:
    states: tuple[Hashable, ...]
    alphabet: tuple[Hashable, ...]
    transition: tuple[tuple[int, ...], ...]
    observation: tuple[Hashable, ...]

    def validate(self) -> None:
        n, a = len(self.states), len(self.alphabet)
        if not n:
            raise ValueError("The native state set must be nonempty.")
        if len(set(self.states)) != n or len(set(self.alphabet)) != a:
            raise ValueError("Native state and action labels must be distinct.")
        if len(self.transition) != n or len(self.observation) != n:
            raise ValueError("There must be one transition row and observation per state.")
        for row in self.transition:
            if len(row) != a or any(not 0 <= t < n for t in row):
                raise ValueError("The transition table must be total on the stated alphabet.")
        for value in self.observation:
            hash(value)

    def run(self, state: int, word: Sequence[int]) -> int:
        for action in word:
            state = self.transition[state][action]
        return state


@dataclass(frozen=True)
class DerivedReading:
    class_of: tuple[int, ...]
    classes: tuple[tuple[int, ...], ...]
    quotient: tuple[tuple[int, ...], ...]
    observation: tuple[Hashable, ...]
    separators: dict[tuple[int, int], tuple[int, ...]]
    proper_refinements: int
    initial_class_count: int

    def run(self, block: int, word: Sequence[int]) -> int:
        for action in word:
            block = self.quotient[block][action]
        return block


def number_values(values: Iterable[Hashable]) -> tuple[int, ...]:
    """Deterministic first-appearance numbering; no ordering on native values."""
    numbers: dict[Hashable, int] = {}
    answer = []
    for value in values:
        if value not in numbers:
            numbers[value] = len(numbers)
        answer.append(numbers[value])
    return tuple(answer)


def unordered_pair(left: int, right: int) -> tuple[int, int]:
    if left == right:
        raise ValueError("A separating pair must name distinct classes.")
    return (left, right) if left < right else (right, left)


def derive(model: FiniteModel) -> DerivedReading:
    """Coarsest stable refinement of the supplied observation partition."""
    model.validate()
    base_blocks = number_values(model.observation)
    blocks = base_blocks
    initial_count = len(set(blocks))
    steps = 0
    while True:
        refined = number_values(
            (base_blocks[s], tuple(blocks[t] for t in model.transition[s]))
            for s in range(len(model.states))
        )
        if refined == blocks:
            break
        if len(set(refined)) <= len(set(blocks)):
            raise AssertionError("Observation refinement must strictly split classes.")
        blocks = refined
        steps += 1
    class_lists: list[list[int]] = [[] for _ in range(len(set(blocks)))]
    for state, block in enumerate(blocks):
        class_lists[block].append(state)
    classes = tuple(tuple(members) for members in class_lists)
    quotient = tuple(
        tuple(blocks[t] for t in model.transition[members[0]])
        for members in classes
    )
    observations = tuple(model.observation[members[0]] for members in classes)

    # A pair is distinguishable if its observations differ now, or some action
    # reaches a pair already known to be distinguishable.  Reverse breadth-first
    # search supplies shortest witnesses, measured in native actions.
    pairs = tuple(combinations(range(len(classes)), 2))
    reverse: dict[tuple[int, int], list[tuple[tuple[int, int], int]]] = {
        pair: [] for pair in pairs
    }
    separators: dict[tuple[int, int], tuple[int, ...]] = {}
    pending: deque[tuple[int, int]] = deque()
    for pair in pairs:
        left, right = pair
        if observations[left] != observations[right]:
            separators[pair] = ()
            pending.append(pair)
        for action in range(len(model.alphabet)):
            x, y = quotient[left][action], quotient[right][action]
            if x != y:
                reverse[unordered_pair(x, y)].append((pair, action))
    while pending:
        target = pending.popleft()
        for source, action in reverse[target]:
            if source not in separators:
                separators[source] = (action,) + separators[target]
                pending.append(source)
    if len(separators) != len(pairs):
        raise AssertionError("The derived quotient is not observationally minimal.")
    return DerivedReading(
        blocks, classes, quotient, observations, separators, steps, initial_count
    )


def verify(model: FiniteModel, reading: DerivedReading) -> dict[str, int]:
    """Independently check stability, provenance, and every minimality witness."""
    model.validate()
    n, a, m = len(model.states), len(model.alphabet), len(reading.classes)
    if len(reading.class_of) != n or len(reading.quotient) != m:
        raise AssertionError("Incorrect certificate dimensions.")
    members = [s for block in reading.classes for s in block]
    if sorted(members) != list(range(n)):
        raise AssertionError("Certificate classes must partition the native states.")
    for block, states in enumerate(reading.classes):
        if not states:
            raise AssertionError("A certificate class cannot be empty.")
        if len(reading.quotient[block]) != a:
            raise AssertionError("The quotient table must be total.")
        for s in states:
            if reading.class_of[s] != block:
                raise AssertionError("Incorrect native-state provenance.")
            if model.observation[s] != reading.observation[block]:
                raise AssertionError("A derived mark erased a given observation.")
            for action, target in enumerate(model.transition[s]):
                if reading.class_of[target] != reading.quotient[block][action]:
                    raise AssertionError("An arrow has inconsistent native meanings.")
    expected_pairs = set(combinations(range(m), 2))
    if set(reading.separators) != expected_pairs:
        raise AssertionError("Missing or extraneous separating certificates.")
    longest = 0
    for (left, right), word in reading.separators.items():
        if any(not 0 <= action < a for action in word):
            raise AssertionError("Unknown action in a separating continuation.")
        x = model.run(reading.classes[left][0], word)
        y = model.run(reading.classes[right][0], word)
        if model.observation[x] == model.observation[y]:
            raise AssertionError("A claimed separating continuation does not separate.")
        longest = max(longest, len(word))
    if reading.proper_refinements > n - reading.initial_class_count:
        raise AssertionError("The finite refinement bound failed.")
    if longest > n - reading.initial_class_count:
        raise AssertionError("The distinguishing-word length bound failed.")
    return {
        "native_states": n,
        "actions": a,
        "old_classes": reading.initial_class_count,
        "derived_classes": m,
        "proper_refinements": reading.proper_refinements,
        "transition_checks": n * a,
        "separating_certificates": len(reading.separators),
        "longest_separator": longest,
    }
