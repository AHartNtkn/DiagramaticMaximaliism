"""Native terms, collision laws and equality by named positions."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import json
from typing import Any, Callable, Hashable, Mapping

Label = Hashable
LabelMap = Callable[[Label], Label]
BlockRecord = frozenset[tuple[frozenset[int], Label]]


@dataclass(frozen=True)
class One:
    label: Label


@dataclass(frozen=True)
class Pair:
    first: Label
    second: Label

    def __post_init__(self) -> None:
        if self.first == self.second:
            raise ValueError("An ordered pair must have distinct entries")


@dataclass(frozen=True)
class Triple:
    color: str
    labels: frozenset[Label]

    def __post_init__(self) -> None:
        if self.color not in {"red", "blue"} or len(self.labels) != 3:
            raise ValueError("A triple needs one of the two colors and 3 labels")


TItem = One | Pair | Triple


def t_map(item: TItem, f: LabelMap, mode: str = "majority") -> TItem:
    """Native map law, including all identifications.

    majority: both colors emit (repeated,single).
    mixed: red emits that order, blue emits its reverse.
    reverse: both colors emit the reverse order.
    """
    if mode not in {"majority", "mixed", "reverse"}:
        raise ValueError(f"Unknown law {mode!r}")
    if isinstance(item, One):
        return One(f(item.label))
    if isinstance(item, Pair):
        a, b = f(item.first), f(item.second)
        return One(a) if a == b else Pair(a, b)
    weights: dict[Label, int] = defaultdict(int)
    for label in item.labels:
        weights[f(label)] += 1
    if len(weights) == 3:
        return Triple(item.color, frozenset(weights))
    if len(weights) == 1:
        return One(next(iter(weights)))
    repeated = next(x for x, w in weights.items() if w == 2)
    single = next(x for x, w in weights.items() if w == 1)
    reverse = mode == "reverse" or (mode == "mixed" and item.color == "blue")
    return Pair(single, repeated) if reverse else Pair(repeated, single)


def kernel_blocks(record: tuple[Label, ...]) -> BlockRecord:
    fibres: dict[Label, set[int]] = defaultdict(set)
    for position, label in enumerate(record):
        fibres[label].add(position)
    return frozenset((frozenset(positions), label)
                     for label, positions in fibres.items())


def recover_record(blocks: BlockRecord, k: int) -> tuple[Label, ...]:
    slots: dict[int, Label] = {}
    labels: set[Label] = set()
    for positions, label in blocks:
        if not positions or label in labels:
            raise ValueError("Blocks must be nonempty and have distinct labels")
        labels.add(label)
        for position in positions:
            if position not in range(k) or position in slots:
                raise ValueError("Positions must form a disjoint partition of [k]")
            slots[position] = label
    if len(slots) != k:
        raise ValueError("Every named position must have a label")
    return tuple(slots[i] for i in range(k))


@dataclass(frozen=True)
class Bag:
    color: str
    weights: frozenset[tuple[Label, int]]

    def __post_init__(self) -> None:
        labels = [x for x, _ in self.weights]
        if len(labels) != len(set(labels)) or any(w < 1 for _, w in self.weights):
            raise ValueError("A bag has one positive multiplicity per label")


@dataclass(frozen=True)
class Word:
    entries: tuple[Label, ...]

    def __post_init__(self) -> None:
        if len(set(self.entries)) != len(self.entries):
            raise ValueError("A word has distinct entries")


@dataclass(frozen=True)
class Support:
    labels: frozenset[Label]

    def __post_init__(self) -> None:
        if not self.labels:
            raise ValueError("These positive-degree terms have nonempty support")


MItem = Bag | Word | Support
Perm = tuple[int, ...]


def permute(values: tuple[Any, ...], p: Perm) -> tuple[Any, ...]:
    if set(p) != set(range(len(values))):
        raise ValueError("Expected a permutation of the positions")
    return tuple(values[p[i]] for i in range(len(values)))


def multiset_map(item: MItem, f: LabelMap, k: int,
                 color_permutations: Mapping[str, Perm] | None = None) -> MItem:
    """Native action on a colored multiset, emitted word or unordered support."""
    if k < 3:
        raise ValueError("A colored multiset requires k >= 3")
    if isinstance(item, Support):
        if len(item.labels) > k:
            raise ValueError("A support state has at most k labels")
        return Support(frozenset(f(x) for x in item.labels))
    if isinstance(item, Word):
        if len(item.entries) != k:
            raise ValueError("An emitted word has exactly k entries")
        entries = tuple(f(x) for x in item.entries)
        return Word(entries) if len(set(entries)) == k else Support(frozenset(entries))
    d = k * (k + 1) // 2
    if len(item.weights) <= k or sum(w for _, w in item.weights) != d:
        raise ValueError("A bag has total d and more than k occupied labels")
    weights: dict[Label, int] = defaultdict(int)
    for x, w in item.weights:
        weights[f(x)] += w
    if len(weights) > k:
        return Bag(item.color, frozenset(weights.items()))
    if len(weights) == k and sorted(weights.values()) == list(range(1, k + 1)):
        # Here the weights, rather than the labels, provide the native order.
        entries = tuple(x for x, _ in sorted(weights.items(), key=lambda pair: pair[1]))
        p = tuple(range(k)) if color_permutations is None else color_permutations[item.color]
        return Word(permute(entries, p))
    return Support(frozenset(weights))


def json_value(value: Any) -> Any:
    """Native syntax -> deterministic JSON, used only to print/check files."""
    if isinstance(value, One):
        return {"kind": "singleton", "label": json_value(value.label)}
    if isinstance(value, Pair):
        return {"kind": "ordered_pair", "first": json_value(value.first),
                "second": json_value(value.second)}
    if isinstance(value, Triple):
        return {"kind": "unordered_triple", "color": value.color,
                "labels": json_value(value.labels)}
    if isinstance(value, Bag):
        return {"kind": "colored_multiset", "color": value.color,
                "weights": json_value(value.weights)}
    if isinstance(value, Word):
        return {"kind": "tuple", "entries": json_value(value.entries)}
    if isinstance(value, Support):
        return {"kind": "support", "labels": json_value(value.labels)}
    if isinstance(value, frozenset):
        result = [json_value(x) for x in value]
        return sorted(result, key=lambda x: json.dumps(x, sort_keys=True))
    if isinstance(value, (tuple, list)):
        return [json_value(x) for x in value]
    if isinstance(value, dict):
        return {str(k): json_value(v) for k, v in value.items()}
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError(f"Unsupported native syntax for JSON: {type(value).__name__}")
