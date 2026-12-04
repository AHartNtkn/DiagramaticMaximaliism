"""Compile program success from partial native actions and solve the clarification game."""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
import math
from typing import Optional

@dataclass(frozen=True)
class Model:
    states: tuple[str, ...]
    selected: tuple[int, ...]
    actions: tuple[tuple[str, tuple[Optional[int], ...]], ...]

    def execute(self, x: int, word: tuple[str, ...]) -> Optional[int]:
        """Independent forward operational interpreter."""
        tables = dict(self.actions)
        result: Optional[int] = x
        for letter in word:
            if result is None:
                return None
            result = tables[letter][result]
        return result


@dataclass(frozen=True)
class Grammar:
    states: int
    initial: int
    accepting: frozenset[int]
    transitions: tuple[tuple[str, tuple[int, ...]], ...]

    def accepts(self, word: tuple[str, ...], start: Optional[int] = None) -> bool:
        q = self.initial if start is None else start
        transition = dict(self.transitions)
        for a in word:
            q = transition[a][q]
        return q in self.accepting


@dataclass(frozen=True)
class Reading:
    word: tuple[str, ...]
    mask: int


def preimage(table: tuple[Optional[int], ...], extent: int) -> int:
    return sum(1 << x for x, y in enumerate(table)
               if y is not None and (extent >> y) & 1)


def compile_native(model: Model, grammar: Grammar, nonconstant: bool = True
                   ) -> tuple[tuple[Reading, ...], dict[tuple[int, int], tuple[str, ...]]]:
    """Least inverse-image saturation, before restriction to selected states."""
    actions = dict(model.actions)
    incoming: dict[int, list[tuple[int, str]]] = defaultdict(list)
    for a, table in grammar.transitions:
        for q, destination in enumerate(table):
            incoming[destination].append((q, a))
    full = (1 << len(model.states)) - 1
    found: dict[tuple[int, int], tuple[str, ...]] = {}
    queue: deque[tuple[int, int]] = deque()
    for q in sorted(grammar.accepting):
        found[q, full] = ()
        queue.append((q, full))
    while queue:
        q, extent = queue.popleft()
        for origin, action in sorted(incoming[q]):
            key = origin, preimage(actions[action], extent)
            if key not in found:
                found[key] = (action,) + found[q, extent]
                queue.append(key)
    representatives: dict[int, tuple[str, ...]] = {}
    selected_full = (1 << len(model.selected)) - 1
    for (q, extent), word in found.items():
        if q != grammar.initial:
            continue
        mask = sum(1 << i for i, x in enumerate(model.selected) if (extent >> x) & 1)
        if nonconstant and mask in {0, selected_full}:
            continue
        old = representatives.get(mask)
        if old is None or (len(word), word) < (len(old), old):
            representatives[mask] = word
    readings = tuple(sorted((Reading(w, m) for m, w in representatives.items()),
                            key=lambda r: (len(r.word), r.word)))
    return readings, found


def joint_partition(n: int, masks: tuple[int, ...], surviving: tuple[int, ...]
                    ) -> tuple[tuple[int, ...], ...]:
    blocks: dict[tuple[int, ...], list[int]] = {}
    for x in range(n):
        signature = tuple((masks[h] >> x) & 1 for h in surviving)
        blocks.setdefault(signature, []).append(x)
    return tuple(tuple(block) for block in blocks.values())


def quotient_design(n: int, masks: tuple[int, ...], surviving: tuple[int, ...]) -> dict:
    blocks = joint_partition(n, masks, surviving)
    encoding = [0] * n
    for code, block in enumerate(blocks):
        for x in block:
            encoding[x] = code
    return {
        "symbols": len(blocks),
        "bits": 0 if len(blocks) <= 1 else (len(blocks) - 1).bit_length(),
        "blocks": [list(b) for b in blocks],
        "encoding": encoding,
        "decoders": {str(h): [(masks[h] >> block[0]) & 1 for block in blocks]
                     for h in surviving},
    }


class PolicySolver:
    """Exact bounded-alphabet synthesis; all probe answers are derived."""
    def __init__(self, n: int, masks: tuple[int, ...], bits: int,
                 pairs: Optional[tuple[tuple[int, int], ...]] = None):
        self.n, self.masks, self.capacity = n, masks, 1 << min(bits, n.bit_length())
        self.pairs = tuple(combinations(range(n), 2)) if pairs is None else pairs
        self.answers = tuple(tuple(((m >> x) ^ (m >> y)) & 1 for m in masks)
                             for x, y in self.pairs)
        self.choice: dict[tuple[int, ...], int] = {}

        @lru_cache(None)
        def depth(hypotheses: tuple[int, ...]) -> float:
            if len(joint_partition(n, masks, hypotheses)) <= self.capacity:
                return 0
            best = (math.inf, math.inf, math.inf)
            for q, answers in enumerate(self.answers):
                left = tuple(h for h in hypotheses if answers[h] == 0)
                right = tuple(h for h in hypotheses if answers[h] == 1)
                if not left or not right:
                    continue
                score = (1 + max(depth(left), depth(right)),
                         max(len(left), len(right)), q)
                if score < best:
                    best = score
            if not math.isinf(best[0]):
                self.choice[hypotheses] = int(best[2])
            return best[0]
        self.depth = depth

    def indistinguishable_classes(self, hypotheses: tuple[int, ...]) -> list[tuple[int, ...]]:
        classes: dict[tuple[int, ...], list[int]] = {}
        for h in hypotheses:
            signature = tuple(answers[h] for answers in self.answers)
            classes.setdefault(signature, []).append(h)
        return [tuple(c) for c in classes.values()]

    def tree(self, hypotheses: Optional[tuple[int, ...]] = None) -> dict:
        h = tuple(range(len(self.masks))) if hypotheses is None else hypotheses
        depth = self.depth(h)
        if depth == 0:
            return {"kind": "design", "surviving": list(h),
                    "design": quotient_design(self.n, self.masks, h)}
        if math.isinf(depth):
            bad = [c for c in self.indistinguishable_classes(h)
                   if len(joint_partition(self.n, self.masks, c)) > self.capacity]
            if not bad:
                raise RuntimeError("Missing an indistinguishable class for an infeasible game.")
            return {"kind": "obstruction", "indistinguishable": [list(c) for c in bad],
                    "class_counts": [len(joint_partition(self.n, self.masks, c)) for c in bad]}
        q = self.choice[h]
        answer = self.answers[q]
        no = tuple(t for t in h if answer[t] == 0)
        yes = tuple(t for t in h if answer[t] == 1)
        return {"kind": "question", "pair": list(self.pairs[q]), "depth": int(depth),
                "native_witnesses": [no[0], yes[0]],
                "no": self.tree(no), "yes": self.tree(yes)}
