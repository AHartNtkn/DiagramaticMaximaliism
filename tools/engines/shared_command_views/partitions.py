#!/usr/bin/env python3
"""Exact finite shared descriptions from two raw command tables.

Run python partitions.py [--cross-check] [INPUT.json|-].
The JSON input has "left" and "right" models:
    {"states": ["local-name", ...], "commands": {"symbol": [row_index, ...]}}
Row indices are zero-based and local to the table. In the same request, use
"target_type" (an ID from discovery output), "pairs" (attempts in order), and
"queries" (read-only tests against the final selection) to explore a type.
Each pair is [left_state_name, right_state_name]; either list can be omitted.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
import sys
from typing import Iterator, Sequence


Table = tuple[int, ...]
Partition = tuple[int, ...]
Pair = tuple[int, int]


@dataclass(frozen=True)
class Model:
    """Ordered local state labels and one total transition table per symbol."""

    states: tuple[str, ...]
    commands: tuple[str, ...]
    tables: tuple[Table, ...]

    def __post_init__(self) -> None:
        states = tuple(self.states)
        commands = tuple(self.commands)
        tables = tuple(tuple(table) for table in self.tables)
        if not states or any(not isinstance(state, str) for state in states):
            raise ValueError("states must be a nonempty list of local strings")
        if len(set(states)) != len(states):
            raise ValueError("state labels must be distinct on each side")
        if (len(commands) != len(tables)
                or any(not isinstance(command, str) for command in commands)
                or len(set(commands)) != len(commands)):
            raise ValueError("each command must have a distinct string and a table")
        for table in tables:
            if (len(table) != len(states)
                    or any(type(i) is not int or not 0 <= i < len(states) for i in table)):
                raise ValueError("each command must give one in-range row index for every state")
        order = sorted(range(len(commands)), key=commands.__getitem__)
        object.__setattr__(self, "states", states)
        object.__setattr__(self, "commands", tuple(commands[i] for i in order))
        object.__setattr__(self, "tables", tuple(tables[i] for i in order))

    @property
    def size(self) -> int:
        return len(self.states)

    @classmethod
    def from_json(cls, raw: object) -> Model:
        if not isinstance(raw, dict):
            raise ValueError("a model must be a JSON object")
        states, commands = raw.get("states"), raw.get("commands")
        if not isinstance(states, list) or not isinstance(commands, dict):
            raise ValueError("a model must give a states list and a commands object")
        if any(not isinstance(table, list) for table in commands.values()):
            raise ValueError("each command table must be a list of row indices")
        return cls(tuple(states), tuple(commands), tuple(map(tuple, commands.values())))

    def to_json(self) -> dict:
        return {"states": list(self.states),
                "commands": {name: list(table) for name, table in zip(self.commands, self.tables)}}

    def renamed(self, order: Sequence[int], labels: Sequence[str]) -> Model:
        """Relabel and reorder rows, with order[new_index] = old_index."""
        if len(order) != self.size or set(order) != set(range(self.size)):
            raise ValueError("row order must be a permutation of the local indices")
        if len(labels) != self.size:
            raise ValueError("give one new label per row")
        inverse = {old: new for new, old in enumerate(order)}
        return Model(tuple(labels), self.commands,
                     tuple(tuple(inverse[table[old]] for old in order)
                           for table in self.tables))


def _same_alphabet(source: Model, target: Model) -> None:
    if source.commands != target.commands:
        raise ValueError("the two command alphabets must be identical")


def normalize_partition(labels: Sequence[int]) -> Partition:
    """Number blocks by increasing first tagged row."""
    ids: dict[int, int] = {}
    return tuple(ids.setdefault(label, len(ids)) for label in labels)


def _left_partitions(size: int, max_blocks: int) -> Iterator[Partition]:
    """Iterate bounded restricted-growth strings in lexicographic order."""
    labels = [0] * size
    prefix_max = [0] * size
    while True:
        yield tuple(labels)
        position = size - 1
        while position > 0:
            largest = min(max_blocks - 1, prefix_max[position - 1] + 1)
            if labels[position] < largest:
                break
            position -= 1
        if position == 0:
            return
        labels[position] += 1
        prefix_max[position] = max(prefix_max[position - 1], labels[position])
        for later in range(position + 1, size):
            labels[later] = 0
            prefix_max[later] = prefix_max[position]


def _quotient_tables(model: Model, blocks: Partition, count: int) -> tuple[Table, ...] | None:
    tables = []
    for table in model.tables:
        descended = [-1] * count
        for state, successor in enumerate(table):
            source_block, target_block = blocks[state], blocks[successor]
            known = descended[source_block]
            if known != -1 and known != target_block:
                return None
            descended[source_block] = target_block
        tables.append(tuple(descended))
    return tuple(tables)


def _closing_edges(model: Model) -> list[list[tuple[int, int, int]]]:
    """Group each edge by the first prefix that has both endpoint images."""
    edges: list[list[tuple[int, int, int]]] = [[] for _ in model.states]
    for symbol, table in enumerate(model.tables):
        for row, successor in enumerate(table):
            edges[max(row, successor)].append((symbol, row, successor))
    return edges


def _right_assignments(
    edges: list[list[tuple[int, int, int]]], tables: tuple[Table, ...], count: int,
) -> Iterator[Partition]:
    """Assign the B rows in order and discard prefixes that cannot be extended."""
    stack: list[tuple[Partition, int]] = [((), (1 << count) - 1)]
    size = len(edges)
    while stack:
        prefix, missing = stack.pop()
        row = len(prefix)
        if row == size:
            yield prefix
            continue
        remaining = size - row - 1
        for label in reversed(range(count)):
            still_missing = missing & ~(1 << label)
            if still_missing.bit_count() > remaining:
                continue
            extended = prefix + (label,)
            if all(extended[end] == tables[symbol][extended[start]]
                   for symbol, start, end in edges[row]):
                stack.append((extended, still_missing))


def common_partitions(left: Model, right: Model) -> tuple[Partition, ...]:
    """Enumerate stable equivalences on A+B with both sides in every block.

    Every block meets A, so the labels first seen in A uniquely number all
    blocks. Only assignments onto those same labels in B need to be visited.
    No right-row image is inferred by command propagation in this enumerator.
    """
    _same_alphabet(left, right)
    edges = _closing_edges(right)
    all_partitions = []
    for first in _left_partitions(left.size, min(left.size, right.size)):
        count = max(first) + 1
        tables = _quotient_tables(left, first, count)
        if tables is not None:
            all_partitions.extend(first + second
                                  for second in _right_assignments(edges, tables, count))
    return tuple(all_partitions)


def target_for(left: Model, partition: Partition) -> Model:
    """Recover the exact target of a normalized partition of A+B."""
    first = partition[:left.size]
    if len(first) != left.size or first != normalize_partition(first):
        raise ValueError("the partition must number all blocks by first appearance on the left")
    count = max(first) + 1
    if any(label not in range(count) for label in partition[left.size:]):
        raise ValueError("each partition block must meet the left side")
    tables = _quotient_tables(left, first, count)
    if tables is None:
        raise ValueError("the partition is not stable on the left")
    return Model(tuple(map(str, range(count))), left.commands, tables)


def refines(finer: Partition, coarser: Partition) -> bool:
    """Whether every finer block is a subset of one coarser block."""
    if len(finer) != len(coarser):
        raise ValueError("refinement compares partitions of the same tagged rows")
    carry: dict[int, int] = {}
    return all(carry.setdefault(a, b) == b for a, b in zip(finer, coarser))


def forward_roots(model: Model) -> tuple[int, ...]:
    """Choose one row per source SCC, yielding a minimum generating set."""
    neighbours = tuple(tuple(table[i] for table in model.tables)
                       for i in range(model.size))
    visited: set[int] = set()
    finished = []
    for start in range(model.size):
        if start in visited:
            continue
        visited.add(start)
        stack = [(start, iter(neighbours[start]))]
        while stack:
            row, successors = stack[-1]
            successor = next(successors, None)
            if successor is None:
                finished.append(row)
                stack.pop()
            elif successor not in visited:
                visited.add(successor)
                stack.append((successor, iter(neighbours[successor])))

    # A source SCC precedes every SCC reachable from it in this order,
    # when each SCC is ordered by its latest finishing row.
    covered: set[int] = set()
    roots = []
    for start in reversed(finished):
        if start in covered:
            continue
        roots.append(start)
        covered.add(start)
        agenda = [start]
        while agenda:
            row = agenda.pop()
            for successor in neighbours[row]:
                if successor not in covered:
                    covered.add(successor)
                    agenda.append(successor)
    return tuple(roots)


def _propagate_guess(
    source: Model, target: Model, roots: tuple[int, ...], guess: tuple[int, ...],
) -> Table | None:
    images = [-1] * source.size
    pending = list(zip(roots, guess))
    while pending:
        row, image = pending.pop()
        previous = images[row]
        if previous != -1:
            if previous != image:
                return None
            continue
        images[row] = image
        pending.extend((stable[row], ttable[image])
                       for stable, ttable in zip(source.tables, target.tables))
    if len(set(images)) != target.size:
        return None
    return tuple(images)


def _surjections(source: Model, target: Model) -> Iterator[Table]:
    _same_alphabet(source, target)
    if target.size > source.size:
        return
    roots = forward_roots(source)
    for guess in product(range(target.size), repeat=len(roots)):
        mapping = _propagate_guess(source, target, roots, guess)
        if mapping is not None:
            yield mapping


def surjective_homs(source: Model, target: Model) -> tuple[Table, ...]:
    """Guess images of forward roots, propagate, and retain every surjection."""
    return tuple(_surjections(source, target))


def partitions_via_homs(left: Model, right: Model, target: Model) -> tuple[Partition, ...]:
    """Take the two exact hom lists modulo simultaneous target relabeling."""
    first = surjective_homs(left, target)
    second = surjective_homs(right, target)
    return tuple(sorted({normalize_partition(p + q) for p, q in product(first, second)}))


def is_single_permutation(model: Model) -> bool:
    return len(model.commands) == 1 and len(set(model.tables[0])) == model.size


def command_cycles(model: Model) -> tuple[tuple[int, ...], ...]:
    """List cycles in forward order, starting each at its smallest row."""
    if not is_single_permutation(model):
        raise ValueError("cycle assignment requires exactly one permutation command")
    table, = model.tables
    visited: set[int] = set()
    cycles = []
    for root in range(model.size):
        if root in visited:
            continue
        cycle = []
        row = root
        while row not in visited:
            visited.add(row)
            cycle.append(row)
            row = table[row]
        cycles.append(tuple(cycle))
    return tuple(cycles)


def cycle_surjections(source: Model, target: Model) -> tuple[Table, ...]:
    """Assign every source cycle to a dividing-length target cycle and phase."""
    _same_alphabet(source, target)
    source_cycles, target_cycles = command_cycles(source), command_cycles(target)
    choices = [
        tuple((i, phase) for i, destination in enumerate(target_cycles)
              if len(cycle) % len(destination) == 0 for phase in range(len(destination)))
        for cycle in source_cycles
    ]
    surjections = []
    for assignment in product(*choices):
        if len({cycle_id for cycle_id, _ in assignment}) != len(target_cycles):
            continue
        mapping = [-1] * source.size
        for cycle, (cycle_id, phase) in zip(source_cycles, assignment):
            destination = target_cycles[cycle_id]
            for step, row in enumerate(cycle):
                mapping[row] = destination[(step + phase) % len(destination)]
        surjections.append(tuple(mapping))
    return tuple(surjections)


def partitions_via_cycles(left: Model, right: Model) -> tuple[Partition, ...]:
    """Discover all shared permutation types and phase pairs by cycle assignment."""
    _same_alphabet(left, right)
    lcycles = command_cycles(left)
    rcycles = command_cycles(right)
    size_bound = min(left.size, right.size)
    cycle_bound = min(len(lcycles), len(rcycles))
    lengths = tuple(d for d in range(1, size_bound + 1)
                    if any(len(c) % d == 0 for c in lcycles)
                    and any(len(c) % d == 0 for c in rcycles))
    signatures = [((), 0, size_bound)]
    partitions = set()
    while signatures:
        signature, lower, remaining = signatures.pop()
        if signature:
            table = []
            for length in signature:
                offset = len(table)
                table.extend(offset + (i + 1) % length for i in range(length))
            target = Model(tuple(map(str, range(len(table)))), left.commands, (tuple(table),))
            first = cycle_surjections(left, target)
            second = cycle_surjections(right, target)
            partitions.update(normalize_partition(p + q) for p, q in product(first, second))
        if len(signature) < cycle_bound:
            for length_index in range(lower, len(lengths)):
                length = lengths[length_index]
                if length > remaining:
                    break
                signatures.append((signature + (length,), length_index, remaining - length))
    return tuple(sorted(partitions))


@dataclass(frozen=True)
class TargetType:
    """One command-isomorphism type and every witnessed partition of that type."""

    id: int
    model: Model
    partitions: tuple[Partition, ...]
    maximal: bool


@dataclass(frozen=True)
class Analysis:
    left: Model
    right: Model
    partitions: tuple[Partition, ...]
    finest: tuple[Partition, ...]
    types: tuple[TargetType, ...]

    @property
    def maximal_types(self) -> tuple[TargetType, ...]:
        return tuple(kind for kind in self.types if kind.maximal)


def analyze(left: Model, right: Model) -> Analysis:
    partitions = common_partitions(left, right)
    by_size: dict[int, list[Partition]] = defaultdict(list)
    groups: dict[int, list[tuple[Model, list[Partition]]]] = defaultdict(list)
    labeled_types: dict[tuple[int, tuple[Table, ...]], list[Partition]] = {}
    for partition in partitions:
        model = target_for(left, partition)
        size = model.size
        by_size[size].append(partition)
        key = size, model.tables
        if key not in labeled_types:
            for rep, members in groups[size]:
                if next(_surjections(model, rep), None) is not None:
                    break
            else:
                members = []
                groups[size].append((model, members))
            labeled_types[key] = members
        labeled_types[key].append(partition)

    finest = tuple(
        partition
        for size in sorted(by_size, reverse=True)
        for partition in by_size[size]
        if not any(refines(other, partition) for larger in by_size if larger > size
                   for other in by_size[larger])
    )
    types = []
    for size in sorted(groups, reverse=True):
        for model, members in groups[size]:
            maximal = all(next(_surjections(kind.model, model), None) is None
                          for kind in types if kind.maximal and kind.model.size > size)
            types.append(TargetType(len(types) + 1, model, tuple(members), maximal))
    return Analysis(left, right, partitions, finest, tuple(types))


@dataclass(frozen=True)
class Refusal:
    reason: str
    prior_pairs: tuple[Pair, ...]


@dataclass(frozen=True)
class Selection:
    """A selected target type with jointly feasible cross-pair constraints."""

    kind: TargetType
    left_size: int
    right_size: int
    pairs: tuple[Pair, ...]
    partitions: tuple[Partition, ...]

    @classmethod
    def start(cls, result: Analysis, type_id: int) -> Selection:
        for kind in result.types:
            if kind.id == type_id:
                return cls(kind, result.left.size, result.right.size, (), kind.partitions)
        raise ValueError(f"unknown target type ID {type_id}")

    def _check_a(self, a: int) -> None:
        if type(a) is not int or not 0 <= a < self.left_size:
            raise ValueError("left row index out of range")

    def _check_pair(self, a: int, b: int) -> None:
        self._check_a(a)
        if type(b) is not int or not 0 <= b < self.right_size:
            raise ValueError("right row index out of range")

    def _holds(self, partition: Partition, pair: Pair) -> bool:
        a, b = pair
        return partition[a] == partition[self.left_size + b]

    def retain(self, a: int, b: int) -> Selection | None:
        """Return a new selection on success. On refusal leave this one intact."""
        self._check_pair(a, b)
        pair = a, b
        if pair in self.pairs:
            return self
        remaining = tuple(p for p in self.partitions if self._holds(p, pair))
        if not remaining:
            return None
        return Selection(self.kind, self.left_size, self.right_size,
                         self.pairs + (pair,), remaining)

    def partners(self, a: int) -> tuple[int, ...]:
        self._check_a(a)
        return tuple(b for b in range(self.right_size)
                     if any(self._holds(p, (a, b)) for p in self.partitions))

    def forced(self, a: int, b: int) -> bool:
        self._check_pair(a, b)
        return all(self._holds(p, (a, b)) for p in self.partitions)

    def forced_pairs(self) -> tuple[Pair, ...]:
        return tuple((a, b) for a in range(self.left_size) for b in range(self.right_size)
                     if all(self._holds(p, (a, b)) for p in self.partitions))

    def refusal(self, a: int, b: int) -> Refusal | None:
        """Return an inclusion-minimal conflicting subset of retained pairs."""
        self._check_pair(a, b)
        query = a, b
        if any(self._holds(p, query) for p in self.partitions):
            return None
        supports_query = tuple(p for p in self.kind.partitions if self._holds(p, query))
        if not supports_query:
            return Refusal("unsupported_for_target", ())
        core = list(self.pairs)
        for previous in self.pairs:
            reduced = tuple(pair for pair in core if pair != previous)
            if not any(all(self._holds(p, pair) for pair in reduced) for p in supports_query):
                core.remove(previous)
        return Refusal("conflicts_with_selections", tuple(core))


def cross_check(result: Analysis) -> None:
    """Compare the exact partitions against independent hom and cycle enumerators."""
    left, right = result.left, result.right
    permutation_case = is_single_permutation(left) and is_single_permutation(right)
    for kind in result.types:
        expected = set(kind.partitions)
        if expected != set(partitions_via_homs(left, right, kind.model)):
            raise AssertionError(f"hom propagation mismatched type {kind.id}")
        if permutation_case:
            for source in (left, right):
                if set(cycle_surjections(source, kind.model)) != set(surjective_homs(source, kind.model)):
                    raise AssertionError(f"cycle assignment mismatched type {kind.id}")
    if permutation_case and result.partitions != partitions_via_cycles(left, right):
        raise AssertionError("cycle discovery and partition discovery disagree")


def _request_pairs(raw: object, result: Analysis) -> tuple[Pair, ...]:
    if not isinstance(raw, list):
        raise ValueError("pairs and queries must be lists of [left_name,right_name]")
    left_rows = {label: i for i, label in enumerate(result.left.states)}
    right_rows = {label: i for i, label in enumerate(result.right.states)}
    pairs = []
    for item in raw:
        if (not isinstance(item, list) or len(item) != 2
                or any(not isinstance(label, str) for label in item)):
            raise ValueError("each selection must give a left label and a right label")
        a, b = item
        if a not in left_rows or b not in right_rows:
            raise ValueError(f"unknown local row label in pair {item}")
        pairs.append((left_rows[a], right_rows[b]))
    return tuple(pairs)


def _request_partner_rows(raw: object, left: Model) -> tuple[int, ...]:
    if not isinstance(raw, list) or any(not isinstance(label, str) for label in raw):
        raise ValueError("list_partners must be a list of left state labels")
    lookup = {label: i for i, label in enumerate(left.states)}
    for label in raw:
        if label not in lookup:
            raise ValueError(f"unknown left row label in list_partners: {label}")
    return tuple(dict.fromkeys(lookup[label] for label in raw))


def _labeled_pair(result: Analysis, pair: Pair) -> list[str]:
    a, b = pair
    return [result.left.states[a], result.right.states[b]]


def _describe_refusal(result: Analysis, refusal: Refusal | None) -> dict | None:
    if refusal is None:
        return None
    return {"reason": refusal.reason,
            "prior_pairs": [_labeled_pair(result, pair) for pair in refusal.prior_pairs]}


def _describe_partition(result: Analysis, partition: Partition, finest: set[Partition]) -> dict:
    aligned = partition[:result.left.size], partition[result.left.size:]
    return {
        "left_map": dict(zip(result.left.states, aligned[0])),
        "right_map": dict(zip(result.right.states, aligned[1])),
        "target": target_for(result.left, partition).to_json(),
        "finest": partition in finest,
    }


def run_request(raw: object, check: bool = False, *, requested_partners_only: bool = False) -> dict:
    if not isinstance(raw, dict):
        raise ValueError("input must be one JSON object")
    result = analyze(Model.from_json(raw.get("left")), Model.from_json(raw.get("right")))
    if check:
        cross_check(result)
    finest = set(result.finest)
    response = {
        "partition_count": len(result.partitions),
        "finest_count": len(finest),
        "types": [
            {"id": kind.id, "target": kind.model.to_json(), "maximal": kind.maximal,
             "maps": [_describe_partition(result, p, finest) for p in kind.partitions]}
            for kind in result.types
        ],
    }
    pairs = _request_pairs(raw.get("pairs", []), result)
    queries = _request_pairs(raw.get("queries", []), result)
    if requested_partners_only:
        partner_rows = _request_partner_rows(raw.get("list_partners", []), result.left)
        list_forced = raw.get("list_forced_pairs", False)
        if not isinstance(list_forced, bool):
            raise ValueError("list_forced_pairs must be a boolean")
    else:
        partner_rows = range(result.left.size)
        list_forced = True
    type_id = raw.get("target_type")
    if type_id is None:
        if pairs or queries or (requested_partners_only and (partner_rows or list_forced)):
            raise ValueError("choose a target_type ID before trying a pair")
        return response
    if type(type_id) is not int:
        raise ValueError("target_type must be an integer ID from discovery")
    selection = Selection.start(result, type_id)
    attempts = []
    for pair in pairs:
        next_selection = selection.retain(*pair)
        attempt = {"pair": _labeled_pair(result, pair), "accepted": next_selection is not None}
        if next_selection is not None:
            selection = next_selection
        else:
            attempt["refusal"] = _describe_refusal(result, selection.refusal(*pair))
        attempt["retained_count"] = len(selection.partitions)
        attempts.append(attempt)
    tested = []
    for pair in queries:
        refusal = selection.refusal(*pair)
        tested.append({"pair": _labeled_pair(result, pair), "possible": refusal is None,
                       "forced": refusal is None and selection.forced(*pair),
                       "refusal": _describe_refusal(result, refusal)})
    selected = {
        "target_type": type_id,
        "attempts": attempts,
        "queries": tested,
        "retained_count": len(selection.partitions),
        "retained_pairs": [_labeled_pair(result, pair) for pair in selection.pairs],
        "retained_maps": [_describe_partition(result, p, finest) for p in selection.partitions],
        "possible_partners": {
            result.left.states[a]: [result.right.states[b] for b in selection.partners(a)]
            for a in partner_rows
        },
    }
    if list_forced:
        selected["forced_pairs"] = [_labeled_pair(result, pair) for pair in selection.forced_pairs()]
    if requested_partners_only:
        target = selection.kind.model
        automorphisms = sum(1 for _ in _surjections(target, target))
        selected["literal_count"] = automorphisms * len(selection.partitions)
    response["selection"] = selected
    return response


def main() -> None:
    parser = argparse.ArgumentParser(description="Enumerate exact finite shared command models.")
    parser.add_argument("input", nargs="?", default="-", help="JSON file or - for standard input")
    parser.add_argument("--cross-check", action="store_true",
                        help="verify the output against independent exact methods")
    args = parser.parse_args()
    try:
        text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        result = run_request(json.loads(text), args.cross_check)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
