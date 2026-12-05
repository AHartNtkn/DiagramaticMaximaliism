"""Compile, draw, and compose finite distributive systems by agreement on exposed tests."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from html import escape
from itertools import combinations, product
import math
from typing import Iterable, Mapping, Sequence


Edge = tuple[str, str]
State = frozenset[str]
Family = frozenset[State]


class InvalidBrief(ValueError):
    """The supplied finite specification violates a stated native condition."""


class CycleError(ValueError):
    def __init__(self, cycle: Sequence[str]):
        self.cycle = tuple(cycle)
        super().__init__("Identified events would cease to be separable: "
                         + " -> ".join(self.cycle))


def names(values: Iterable[str]) -> tuple[str, ...]:
    result = tuple(values)
    if any(not isinstance(value, str) or not value for value in result):
        raise ValueError("Every event ID must be a nonempty string")
    if len(set(result)) != len(result):
        raise ValueError("Event IDs must be distinct")
    return tuple(sorted(result))


def powerset(events: Sequence[str]) -> tuple[State, ...]:
    return tuple(frozenset(events[i] for i in range(len(events)) if mask >> i & 1)
                 for mask in range(1 << len(events)))


def adjacency(events: Sequence[str], edges: Iterable[Edge]) -> dict[str, set[str]]:
    result = {event: set() for event in events}
    for before, after in edges:
        result[before].add(after)
    return result


def path_in(edges: Iterable[Edge], events: Sequence[str], start: str,
            finish: str) -> tuple[str, ...] | None:
    successors = adjacency(events, edges)
    queue = deque([start])
    previous: dict[str, str | None] = {start: None}
    while queue:
        node = queue.popleft()
        if node == finish:
            path: list[str] = []
            cursor: str | None = finish
            while cursor is not None:
                path.append(cursor)
                cursor = previous[cursor]
            return tuple(reversed(path))
        for successor in sorted(successors[node]):
            if successor not in previous:
                previous[successor] = node
                queue.append(successor)
    return None


def find_cycle(events: Sequence[str], edges: Iterable[Edge]) -> tuple[str, ...] | None:
    """Iterative DFS, so large valid inputs do not hit Python's recursion limit."""
    successors = {event: sorted(targets)
                  for event, targets in adjacency(events, edges).items()}
    colour = {event: 0 for event in events}
    for root in events:
        if colour[root]:
            continue
        stack = [(root, iter(successors[root]))]
        active = [root]
        position = {root: 0}
        colour[root] = 1
        while stack:
            node, iterator = stack[-1]
            successor = next(iterator, None)
            if successor is None:
                colour[node] = 2
                stack.pop()
                active.pop()
                del position[node]
                continue
            if colour[successor] == 1:
                return tuple(active[position[successor]:] + [successor])
            if colour[successor] == 0:
                colour[successor] = 1
                position[successor] = len(active)
                active.append(successor)
                stack.append((successor, iter(successors[successor])))
    return None


def strict_closure(events: Sequence[str], edges: Iterable[Edge]) -> frozenset[Edge]:
    reachable = adjacency(events, edges)
    for middle in events:
        for source in events:
            if middle in reachable[source]:
                reachable[source].update(reachable[middle])
    return frozenset((source, target) for source in events
                     for target in reachable[source])


@dataclass(frozen=True)
class Drawing:
    events: tuple[str, ...]
    edges: frozenset[Edge]
    order: frozenset[Edge] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        event_ids = names(self.events)
        edges = frozenset(tuple(edge) for edge in self.edges)
        if any(len(edge) != 2 for edge in edges):
            raise ValueError("Every edge has exactly two event IDs")
        if any(a not in event_ids or b not in event_ids for a, b in edges):
            raise ValueError("Every endpoint must name a declared event")
        cycle = find_cycle(event_ids, edges)
        if cycle is not None:
            raise CycleError(cycle)
        object.__setattr__(self, "events", event_ids)
        object.__setattr__(self, "edges", edges)
        object.__setattr__(self, "order", strict_closure(event_ids, edges))

    @classmethod
    def _known_valid(cls, events: tuple[str, ...], edges: frozenset[Edge],
                     order: frozenset[Edge]) -> Drawing:
        value = object.__new__(cls)
        object.__setattr__(value, "events", events)
        object.__setattr__(value, "edges", edges)
        object.__setattr__(value, "order", order)
        return value

    def add_edge(self, before: str, after: str) -> Drawing:
        """Incrementally update transitive closure; return an explicit cycle on refusal."""
        if before not in self.events or after not in self.events:
            raise ValueError("The new edge must use declared event IDs")
        reverse_path = path_in(self.edges, self.events, after, before)
        if reverse_path is not None:
            raise CycleError((before,) + reverse_path)
        predecessors = {before} | {a for a, b in self.order if b == before}
        successors = {after} | {b for a, b in self.order if a == after}
        new_order = self.order | frozenset(product(predecessors, successors))
        return Drawing._known_valid(self.events, self.edges | {(before, after)},
                                    new_order)

    def covers(self) -> frozenset[Edge]:
        return frozenset((a, b) for a, b in self.order
                         if not any((a, middle) in self.order
                                    and (middle, b) in self.order
                                    for middle in self.events))

    def normal_form(self) -> Drawing:
        return Drawing._known_valid(self.events, self.covers(), self.order)

    def same_native_family(self, other: Drawing) -> bool:
        return self.events == other.events and self.order == other.order

    def ideals(self) -> Family:
        return frozenset(state for state in powerset(self.events)
                         if all(after not in state or before in state
                                for before, after in self.order))

    def trace(self, boundary: Iterable[str]) -> Drawing:
        boundary_ids = names(boundary)
        if not set(boundary_ids) <= set(self.events):
            raise ValueError("Boundary IDs must be declared event IDs")
        order = frozenset((a, b) for a, b in self.order
                          if a in boundary_ids and b in boundary_ids)
        return Drawing._known_valid(boundary_ids, order, order).normal_form()

    def rename(self, mapping: Mapping[str, str]) -> Drawing:
        if set(mapping) != set(self.events):
            raise ValueError("Renaming must specify every event exactly once")
        event_ids = names(mapping[event] for event in self.events)
        edges = frozenset((mapping[a], mapping[b]) for a, b in self.edges)
        order = frozenset((mapping[a], mapping[b]) for a, b in self.order)
        return Drawing._known_valid(event_ids, edges, order)


def glue(left: Drawing, right: Drawing, common: Iterable[str]) -> Drawing:
    """Identify exactly the explicitly supplied common IDs; reject other collisions."""
    common_ids = set(names(common))
    intersection = set(left.events) & set(right.events)
    if intersection != common_ids:
        extra = sorted(intersection - common_ids)
        missing = sorted(common_ids - intersection)
        raise ValueError(f"Undeclared identity collisions {extra}; absent common IDs {missing}")
    return Drawing(tuple(sorted(set(left.events) | set(right.events))),
                   left.edges | right.edges)


def interface_glue_check(left_boundary: Drawing, right_boundary: Drawing) -> Drawing:
    """Decide lawful joining from previously derived boundary summaries alone.

    Both arguments name exactly the events that the join identifies. Their
    orders must have been derived by trace() from valid complete fragments.
    This routine neither receives nor traverses private fragment events.
    A cycle here lists boundary implications; expand those implications using
    the original fragments when an author requests a detailed refusal witness.
    """
    if left_boundary.events != right_boundary.events:
        raise ValueError("Join signatures must name exactly the same exposed events")
    return Drawing(left_boundary.events, left_boundary.edges | right_boundary.edges).normal_form()


def native_family_ok(events: Sequence[str], states: Family) -> bool:
    universe = frozenset(events)
    if frozenset() not in states or universe not in states:
        return False
    if any(not state <= universe for state in states):
        return False
    if any(a | b not in states or a & b not in states for a in states for b in states):
        return False
    return all(any((a in state) != (b in state) for state in states)
               for a, b in combinations(events, 2))


def compile_family(events: Iterable[str], states: Iterable[Iterable[str]]) -> Drawing:
    """Derive the order from a native union/intersection-closed separating family."""
    event_ids = names(events)
    family = frozenset(frozenset(state) for state in states)
    universe = frozenset(event_ids)
    if any(not state <= universe for state in family):
        raise InvalidBrief("A feasible state names an undeclared event")
    if frozenset() not in family or universe not in family:
        raise InvalidBrief("Both the empty state and the full state must be feasible")
    for left in family:
        for right in family:
            if left | right not in family:
                raise InvalidBrief(f"Feasible states lack union {sorted(left | right)}")
            if left & right not in family:
                raise InvalidBrief(f"Feasible states lack intersection {sorted(left & right)}")
    for a, b in combinations(event_ids, 2):
        if all((a in state) == (b in state) for state in family):
            raise InvalidBrief(f"The two named events {a!r} and {b!r} are not separable")
    order = frozenset((a, b) for a in event_ids for b in event_ids if a != b
                      and all(b not in state or a in state for state in family))
    return Drawing(event_ids, order).normal_form()


def compile_lattice(elements: Iterable[str], join: Mapping[Edge, str],
                    meet: Mapping[Edge, str], bottom: str, top: str
                    ) -> tuple[Drawing, dict[str, State]]:
    """Validate complete finite bounded distributive-lattice tables and derive J(L)."""
    values = names(elements)
    pairs = set(product(values, repeat=2))
    if bottom not in values or top not in values:
        raise InvalidBrief("The declared bounds must be lattice elements")
    if set(join) != pairs or set(meet) != pairs:
        raise InvalidBrief("Join and meet must be complete tables on the declared elements")
    if any(value not in values for value in list(join.values()) + list(meet.values())):
        raise InvalidBrief("A table entry is not a declared lattice element")
    for a in values:
        if join[a, a] != a or meet[a, a] != a:
            raise InvalidBrief("Lattice idempotence fails")
        if join[a, bottom] != a or meet[a, top] != a:
            raise InvalidBrief("A declared bound fails its identity law")
        for b in values:
            if join[a, b] != join[b, a] or meet[a, b] != meet[b, a]:
                raise InvalidBrief("Lattice commutativity fails")
            if join[a, meet[a, b]] != a or meet[a, join[a, b]] != a:
                raise InvalidBrief("Lattice absorption fails")
            for c in values:
                if join[join[a, b], c] != join[a, join[b, c]]:
                    raise InvalidBrief("Join associativity fails")
                if meet[meet[a, b], c] != meet[a, meet[b, c]]:
                    raise InvalidBrief("Meet associativity fails")
                if meet[a, join[b, c]] != join[meet[a, b], meet[a, c]]:
                    raise InvalidBrief("Meet distributivity fails")
                if join[a, meet[b, c]] != meet[join[a, b], join[a, c]]:
                    raise InvalidBrief("Join distributivity fails")
    irreducibles = tuple(a for a in values if a != bottom
                        and all(join[b, c] != a or b == a or c == a
                                for b in values for c in values))
    order = frozenset((a, b) for a in irreducibles for b in irreducibles
                      if a != b and join[a, b] == b)
    drawing = Drawing(irreducibles, order).normal_form()
    readback = {a: frozenset(j for j in irreducibles if join[j, a] == a)
                for a in values}
    if len(set(readback.values())) != len(values) or set(readback.values()) != drawing.ideals():
        raise AssertionError("Finite lattice theorem failed for validated tables")
    return drawing, readback


def semantic_json(drawing: Drawing, boundary: Iterable[str]) -> dict:
    boundary_ids = names(boundary)
    summary = drawing.trace(boundary_ids)
    states = sorted((sorted(state) for state in drawing.ideals()), key=lambda x: (len(x), x))
    return {
        "mode": "distinct_named_tests",
        "events": list(drawing.events),
        "edges": [list(edge) for edge in sorted(drawing.edges)],
        "cover_edges": [list(edge) for edge in sorted(drawing.covers())],
        "strict_order": [list(edge) for edge in sorted(drawing.order)],
        "states": states,
        "boundary": list(boundary_ids),
        "boundary_strict_order": [list(edge) for edge in sorted(summary.order)],
        "boundary_states": sorted((sorted(state) for state in summary.ideals()),
                                  key=lambda x: (len(x), x)),
        "semantics": "a -> b means every feasible state with b also has a",
        "boundary_observations": "feasible subsets after projecting away private event IDs",
        "not_preserved_by_boundary_equality": ["private event identities", "number of full states"],
    }


def render_svg(drawing: Drawing, boundary: Iterable[str], title: str) -> str:
    boundary_ids = set(names(boundary))
    if not boundary_ids <= set(drawing.events):
        raise ValueError("Boundary IDs must be declared event IDs")
    predecessors = {event: {a for a, b in drawing.edges if b == event}
                    for event in drawing.events}
    remaining = set(drawing.events)
    levels: dict[str, int] = {}
    while remaining:
        available = sorted(event for event in remaining if predecessors[event] <= levels.keys())
        if not available:
            raise AssertionError("A validated DAG lost its topological order")
        for event in available:
            levels[event] = max((levels[p] + 1 for p in predecessors[event]), default=0)
        remaining.difference_update(available)
    layer_count = max(levels.values(), default=0) + 1
    layers = {rank: sorted(event for event in drawing.events if levels[event] == rank)
              for rank in range(layer_count)}
    radii = {event: max(30, 8.5 * len(event) + 14) for event in drawing.events}
    spacing = max(185, 2 * max(radii.values(), default=50) + 70)
    width = max(660, spacing * max((len(layer) for layer in layers.values()), default=1) + 100)
    height = max(330, layer_count * 140 + 160)
    positions: dict[str, tuple[float, float]] = {}
    for rank, layer in layers.items():
        for index, event in enumerate(layer):
            x = width * (index + 1) / (len(layer) + 1)
            y = height - 115 - rank * 140
            positions[event] = (x, y)

    def segment_distance(point: tuple[float, float], start: tuple[float, float],
                         finish: tuple[float, float]) -> float:
        dx, dy = finish[0] - start[0], finish[1] - start[1]
        scale = max(0.0, min(1.0, ((point[0] - start[0]) * dx
                                 + (point[1] - start[1]) * dy) / (dx * dx + dy * dy)))
        return math.hypot(point[0] - start[0] - scale * dx,
                          point[1] - start[1] - scale * dy)

    covers = drawing.covers()
    # Incidental intersections between strokes are harmless; a stroke must never
    # pass through an unrelated labelled event. If the compact layered placement
    # fails that condition, a scaled strictly convex placement guarantees it.
    unsafe = any(segment_distance(positions[event], positions[a], positions[b])
                 <= radii[event] + 10
                 for a, b in covers for event in drawing.events if event not in (a, b))
    if unsafe:
        ordered = sorted(drawing.events, key=lambda event: (levels[event], event))
        count = len(ordered)
        raw = {event: (float(index * index), float(count - 1 - index))
               for index, event in enumerate(ordered)}
        clearance = min(segment_distance(raw[event], raw[a], raw[b])
                        for a, b in covers for event in ordered if event not in (a, b))
        if clearance <= 0:
            raise AssertionError("Strictly convex placement produced a collinearity")
        factor = max(140.0, (max(radii.values()) + 14) / clearance)
        margin = max(radii.values()) + 40
        width = math.ceil(max(660, (count - 1) ** 2 * factor + 2 * margin))
        height = math.ceil(max(330, (count - 1) * factor + 210))
        positions = {event: (margin + x * factor, 95 + y * factor)
                     for event, (x, y) in raw.items()}
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<defs><marker id="arrow" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 Z" fill="#334155"/></marker></defs>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:22px;font-weight:600}.label{font-size:16px}.legend{font-size:14px}</style>',
        f'<text x="24" y="34" class="title">{escape(title)}</text>',
        '<text x="24" y="60" class="legend">Arrows rise from prerequisite to dependent. Crossings do not identify events.</text>',
    ]
    for a, b in sorted(covers):
        x1, y1 = positions[a]
        x2, y2 = positions[b]
        dx, dy = x2 - x1, y2 - y1
        start_ratio = 1 / math.sqrt((dx / (radii[a] + 5)) ** 2 + (dy / 25) ** 2)
        end_ratio = 1 / math.sqrt((dx / (radii[b] + 5)) ** 2 + (dy / 25) ** 2)
        lines.append(f'<line data-before="{escape(a)}" data-after="{escape(b)}" x1="{x1 + dx * start_ratio:.2f}" y1="{y1 + dy * start_ratio:.2f}" x2="{x2 - dx * end_ratio:.2f}" y2="{y2 - dy * end_ratio:.2f}" stroke="#334155" stroke-width="2" marker-end="url(#arrow)"/>')
    for event in drawing.events:
        x, y = positions[event]
        colour = "#dbeafe" if event in boundary_ids else "#e2e8f0"
        lines.append(f'<ellipse data-event="{escape(event)}" cx="{x:.2f}" cy="{y:.2f}" rx="{radii[event]:.2f}" ry="20" fill="{colour}" stroke="#1e293b" stroke-width="2"/>')
        if event in boundary_ids:
            lines.append(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{radii[event] + 4:.2f}" ry="24" fill="none" stroke="#2563eb" stroke-width="2"/>')
        lines.append(f'<text x="{x:.2f}" y="{y + 5:.2f}" class="label" text-anchor="middle">{escape(event)}</text>')
    if not drawing.events:
        lines.append('<text x="24" y="140" class="label">No events; the only feasible state is the empty set.</text>')
    lines.append(f'<text x="24" y="{height - 42}" class="legend">Double ring = exposed event. Distances and horizontal order have no native meaning.</text>')
    lines.append(f'<text x="24" y="{height - 20}" class="legend">Read a feasible state by selecting events closed under all incoming prerequisite paths.</text>')
    lines.append('</svg>')
    return "\n".join(lines) + "\n"
