"""Integer conservation systems, residual moves and retractable bounds."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Iterable, Literal


Side = Literal["lower", "upper"]
Vector = tuple[int, ...]


def require(condition: bool, message: str) -> None:
    """Checks remain enabled when Python is invoked with -O."""
    if not condition:
        raise AssertionError(message)


# ---------------------------------------------------------------------------
# Algorithms: no completion enumeration occurs in this section.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Edge:
    name: str
    tail: int
    head: int
    lower: int
    upper: int


@dataclass(frozen=True)
class Network:
    vertices: tuple[str, ...]
    edges: tuple[Edge, ...]
    b: Vector

    def __post_init__(self) -> None:
        n = len(self.vertices)
        if len(set(self.vertices)) != n:
            raise ValueError("Vertex labels must be distinct.")
        if len(self.b) != n or any(type(z) is not int for z in self.b):
            raise ValueError("There must be one integer balance per vertex.")
        if len({e.name for e in self.edges}) != len(self.edges):
            raise ValueError("Every arc must have a distinct identity.")
        for e in self.edges:
            if not (0 <= e.tail < n and 0 <= e.head < n):
                raise ValueError("An arc endpoint is not a source vertex.")
            if type(e.lower) is not int or type(e.upper) is not int:
                raise ValueError("Bounds must be finite integers.")
            if e.lower > e.upper:
                raise ValueError("Source lower bound exceeds upper bound.")

    @property
    def lower(self) -> Vector:
        return tuple(e.lower for e in self.edges)

    @property
    def upper(self) -> Vector:
        return tuple(e.upper for e in self.edges)


def incidence(network: Network, x: Vector) -> Vector:
    if len(x) != len(network.edges):
        raise ValueError("Wrong number of arc coordinates.")
    result = [0] * len(network.vertices)
    for e, value in zip(network.edges, x):
        result[e.tail] -= value
        result[e.head] += value
    return tuple(result)


@dataclass(frozen=True)
class State:
    network: Network
    lower: Vector
    upper: Vector
    witness: Vector

    def __post_init__(self) -> None:
        m = len(self.network.edges)
        if any(len(v) != m for v in (self.lower, self.upper, self.witness)):
            raise ValueError("Wrong number of state coordinates.")
        for e, low, high, x in zip(
            self.network.edges, self.lower, self.upper, self.witness
        ):
            if any(type(z) is not int for z in (low, high, x)):
                raise ValueError("A state coordinate is not an integer.")
            if not e.lower <= low <= x <= high <= e.upper:
                raise ValueError("State or witness violates source or active bounds.")
        if incidence(self.network, self.witness) != self.network.b:
            raise ValueError("The private witness does not satisfy Bx=b.")


@dataclass(frozen=True)
class ResidualArc:
    tail: int
    head: int
    edge: int
    delta: int


def residual_graph(state: State) -> tuple[tuple[ResidualArc, ...], ...]:
    adjacency: list[list[ResidualArc]] = [
        [] for _ in state.network.vertices
    ]
    for i, (e, x, low, high) in enumerate(
        zip(state.network.edges, state.witness, state.lower, state.upper)
    ):
        if x < high:
            adjacency[e.tail].append(ResidualArc(e.tail, e.head, i, 1))
        if x > low:
            adjacency[e.head].append(ResidualArc(e.head, e.tail, i, -1))
    return tuple(tuple(row) for row in adjacency)


def strongly_connected_components(
    adjacency: tuple[tuple[ResidualArc, ...], ...],
) -> Vector:
    """Iterative Kosaraju; O(number of vertices + residual arcs)."""
    n = len(adjacency)
    reverse: list[list[int]] = [[] for _ in range(n)]
    for row in adjacency:
        for arc in row:
            reverse[arc.head].append(arc.tail)
    seen: set[int] = set()
    order: list[int] = []
    for start in range(n):
        if start in seen:
            continue
        seen.add(start)
        stack = [(start, 0)]
        while stack:
            vertex, position = stack[-1]
            if position == len(adjacency[vertex]):
                order.append(vertex)
                stack.pop()
                continue
            stack[-1] = (vertex, position + 1)
            other = adjacency[vertex][position].head
            if other not in seen:
                seen.add(other)
                stack.append((other, 0))
    labels = [-1] * n
    label = 0
    for start in reversed(order):
        if labels[start] != -1:
            continue
        labels[start] = label
        stack = [start]
        while stack:
            vertex = stack.pop()
            for other in reverse[vertex]:
                if labels[other] == -1:
                    labels[other] = label
                    stack.append(other)
        label += 1
    return tuple(labels)


@dataclass(frozen=True)
class Menu:
    lower: tuple[bool, ...]
    upper: tuple[bool, ...]


def exact_menu(state: State) -> Menu:
    """Compute all 2m exact unit-commitment answers with one SCC pass."""
    labels = strongly_connected_components(residual_graph(state))
    lower: list[bool] = []
    upper: list[bool] = []
    for e, low, high, x in zip(
        state.network.edges, state.lower, state.upper, state.witness
    ):
        same = labels[e.tail] == labels[e.head]
        lower.append(low < high and (x > low or same))
        upper.append(low < high and (x < high or same))
    return Menu(tuple(lower), tuple(upper))


def residual_path(
    adjacency: tuple[tuple[ResidualArc, ...], ...], start: int, goal: int
) -> tuple[tuple[ResidualArc, ...] | None, tuple[int, ...]]:
    """Return a simple directed path, or every vertex reachable from start."""
    predecessor: dict[int, ResidualArc | None] = {start: None}
    queue = deque([start])
    while queue:
        vertex = queue.popleft()
        if vertex == goal:
            path: list[ResidualArc] = []
            while vertex != start:
                arc = predecessor[vertex]
                if arc is None:
                    raise AssertionError("Broken path predecessor.")
                path.append(arc)
                vertex = arc.tail
            return tuple(reversed(path)), tuple(predecessor)
        for arc in adjacency[vertex]:
            if arc.head not in predecessor:
                predecessor[arc.head] = arc
                queue.append(arc.head)
    return None, tuple(predecessor)


@dataclass(frozen=True)
class Refusal:
    reason: Literal["interval", "cut", "total_balance"]
    lower: Vector
    upper: Vector
    vertices: tuple[int, ...] = ()
    balance: int = 0
    required_minimum: int = 0


def cut_refusal(
    network: Network, lower: Vector, upper: Vector, vertices: Iterable[int]
) -> Refusal:
    selected = frozenset(vertices)
    balance = sum(network.b[v] for v in selected)
    required = sum(
        lower[i]
        for i, e in enumerate(network.edges)
        if e.tail not in selected and e.head in selected
    ) - sum(
        upper[i]
        for i, e in enumerate(network.edges)
        if e.tail in selected and e.head not in selected
    )
    if not balance < required:
        raise AssertionError("The proposed refusal cut proves no contradiction.")
    return Refusal(
        "cut", lower, upper,
        tuple(v for v in range(len(network.vertices)) if v in selected),
        balance, required,
    )


@dataclass(frozen=True)
class Accepted:
    state: State
    cycle: tuple[ResidualArc, ...] = ()


def tighten(state: State, edge: int, side: Side) -> Accepted | Refusal:
    """Strengthen one bound by one and repair by one unit residual cycle."""
    if not 0 <= edge < len(state.network.edges):
        raise IndexError("No arc with that identity.")
    lower, upper = list(state.lower), list(state.upper)
    if side == "lower":
        lower[edge] += 1
        delta = 1
    elif side == "upper":
        upper[edge] -= 1
        delta = -1
    else:
        raise ValueError("Side must be 'lower' or 'upper'.")
    proposed_lower, proposed_upper = tuple(lower), tuple(upper)
    if lower[edge] > upper[edge]:
        return Refusal("interval", proposed_lower, proposed_upper)
    if lower[edge] <= state.witness[edge] <= upper[edge]:
        return Accepted(
            State(state.network, proposed_lower, proposed_upper, state.witness)
        )
    e = state.network.edges[edge]
    first = (
        ResidualArc(e.tail, e.head, edge, 1)
        if delta == 1
        else ResidualArc(e.head, e.tail, edge, -1)
    )
    adjacency = residual_graph(state)
    path, reachable = residual_path(adjacency, first.head, first.tail)
    if path is None:
        return cut_refusal(
            state.network, proposed_lower, proposed_upper, reachable
        )
    # At the boundary, the opposite residual direction of this same edge is
    # absent. Hence this path cannot merely cancel the requested adjustment.
    cycle = (first,) + path
    witness = list(state.witness)
    for arc in cycle:
        witness[arc.edge] += arc.delta
    return Accepted(
        State(state.network, proposed_lower, proposed_upper, tuple(witness)),
        cycle,
    )


@dataclass
class _FlowArc:
    head: int
    reverse: int
    capacity: int


def initialize(network: Network) -> State | Refusal:
    """Find a witness by lower-bound reduction and Edmonds-Karp max flow.

    Arithmetic operation bound: O((n+2)(m+n)^2). Capacities are integers,
    and augmentation uses bottlenecks, so the bound is not a unit-flow bound.
    Failure returns a violated source cut inequality.
    """
    if sum(network.b) != 0:
        return Refusal(
            "total_balance", network.lower, network.upper,
            tuple(range(len(network.vertices))), sum(network.b), 0,
        )
    n = len(network.vertices)
    source, sink = n, n + 1
    adjacency: list[list[_FlowArc]] = [[] for _ in range(n + 2)]

    def add(tail: int, head: int, capacity: int) -> _FlowArc:
        if tail == head:
            raise AssertionError("Loops need no feasibility-flow arc.")
        forward = _FlowArc(head, len(adjacency[head]), capacity)
        backward = _FlowArc(tail, len(adjacency[tail]), 0)
        adjacency[tail].append(forward)
        adjacency[head].append(backward)
        return forward

    original: list[_FlowArc | None] = []
    for e in network.edges:
        original.append(
            None if e.tail == e.head else add(e.tail, e.head, e.upper - e.lower)
        )
    lower_balance = incidence(network, network.lower)
    residual_balance = tuple(
        b - low for b, low in zip(network.b, lower_balance)
    )
    needed = 0
    for vertex, b in enumerate(residual_balance):
        if b < 0:
            add(source, vertex, -b)
            needed += -b
        elif b > 0:
            add(vertex, sink, b)
    delivered = 0
    while delivered < needed:
        parent: dict[int, tuple[int, int] | None] = {source: None}
        queue = deque([source])
        while queue and sink not in parent:
            vertex = queue.popleft()
            for i, arc in enumerate(adjacency[vertex]):
                if arc.capacity > 0 and arc.head not in parent:
                    parent[arc.head] = (vertex, i)
                    queue.append(arc.head)
        if sink not in parent:
            return cut_refusal(
                network,
                network.lower,
                network.upper,
                (v for v in parent if v < n),
            )
        amount = needed - delivered
        vertex = sink
        while vertex != source:
            link = parent[vertex]
            if link is None:
                raise AssertionError("Broken augmenting path.")
            tail, position = link
            amount = min(amount, adjacency[tail][position].capacity)
            vertex = tail
        vertex = sink
        while vertex != source:
            link = parent[vertex]
            if link is None:
                raise AssertionError("Broken augmenting path.")
            tail, position = link
            arc = adjacency[tail][position]
            arc.capacity -= amount
            adjacency[arc.head][arc.reverse].capacity += amount
            vertex = tail
        delivered += amount
    witness = tuple(
        e.lower if arc is None else e.upper - arc.capacity
        for e, arc in zip(network.edges, original)
    )
    return State(network, network.lower, network.upper, witness)


@dataclass(frozen=True)
class Assertion:
    id: int
    edge: int
    side: Side
    threshold: int

    def __post_init__(self) -> None:
        if type(self.id) is not int or self.id <= 0:
            raise ValueError("Assertion identifiers must be positive integers.")
        if type(self.edge) is not int or self.edge < 0:
            raise ValueError("Assertion edge indices must be natural numbers.")
        if self.side not in ("lower", "upper") or type(self.threshold) is not int:
            raise ValueError("An assertion needs an integer absolute lower or upper threshold.")


@dataclass
class _HeapEntry:
    record: Assertion
    position: int = -1


class _IndexedHeap:
    """Delete any live entry in O(log(H+1)); no lazy-deletion records."""

    def __init__(self, lower: bool) -> None:
        self.lower = lower
        self.entries: list[_HeapEntry] = []

    def key(self, entry: _HeapEntry) -> tuple[int, int]:
        value = entry.record.threshold
        return (-value if self.lower else value, entry.record.id)

    def _swap(self, first: int, second: int) -> None:
        self.entries[first], self.entries[second] = self.entries[second], self.entries[first]
        self.entries[first].position = first
        self.entries[second].position = second

    def _up(self, position: int) -> None:
        while position > 0:
            parent = (position - 1) // 2
            if self.key(self.entries[parent]) <= self.key(self.entries[position]):
                break
            self._swap(parent, position)
            position = parent

    def _down(self, position: int) -> None:
        while 2 * position + 1 < len(self.entries):
            child = 2 * position + 1
            if child + 1 < len(self.entries) and self.key(self.entries[child + 1]) < self.key(self.entries[child]):
                child += 1
            if self.key(self.entries[position]) <= self.key(self.entries[child]):
                break
            self._swap(position, child)
            position = child

    def insert(self, entry: _HeapEntry) -> None:
        entry.position = len(self.entries)
        self.entries.append(entry)
        self._up(entry.position)

    def remove(self, entry: _HeapEntry) -> None:
        position = entry.position
        if not (0 <= position < len(self.entries) and self.entries[position] is entry):
            raise AssertionError("Indexed heap has a stale entry position.")
        last = self.entries.pop()
        if position < len(self.entries):
            self.entries[position] = last
            last.position = position
            if position > 0 and self.key(last) < self.key(self.entries[(position - 1) // 2]):
                self._up(position)
            else:
                self._down(position)
        entry.position = -1

    def threshold(self) -> int | None:
        return self.entries[0].record.threshold if self.entries else None


@dataclass(frozen=True)
class AcceptedAssertion:
    assertion: Assertion
    state: State
    cycle: tuple[ResidualArc, ...]


class Workspace:
    """Public authoring state with independently retractable assertions.

    Live IDs are indexed in a Python dictionary (expected O(1) lookup).
    Each bound has an indexed binary heap, so insertion/deletion takes
    O(log(H+1)) heap operations. Exactly H heap entries and H live ID entries
    are retained, with no lazily retained assertion records. Python's ID dict
    can retain allocated table capacity from the peak active history size.
    State/menu rebuilding costs O(n+m).
    """

    def __init__(self, state: State, assertions: Iterable[Assertion] = ()) -> None:
        self._state = state
        self._active: dict[int, _HeapEntry] = {}
        self._lower_heaps = [_IndexedHeap(True) for _ in state.network.edges]
        self._upper_heaps = [_IndexedHeap(False) for _ in state.network.edges]
        self._next_id = 1
        for record in assertions:
            self._install(record)
            self._next_id = max(self._next_id, record.id + 1)
        lower, upper = self._effective_bounds()
        if lower != state.lower or upper != state.upper:
            raise ValueError("The given state bounds do not equal its live assertion predicates.")
        self._menu = exact_menu(state)

    @classmethod
    def open(cls, network: Network, assertions: Iterable[Assertion] = ()) -> Workspace | Refusal:
        """Import absolute predicates, then perform one feasibility solve."""
        records = tuple(assertions)
        identifiers: set[int] = set()
        lower, upper = list(network.lower), list(network.upper)
        for record in records:
            if not isinstance(record, Assertion) or record.edge >= len(network.edges):
                raise ValueError("An imported assertion does not name a source edge.")
            if record.id in identifiers:
                raise ValueError("Two live assertions have the same identifier.")
            identifiers.add(record.id)
            if record.side == "lower":
                lower[record.edge] = max(lower[record.edge], record.threshold)
            else:
                upper[record.edge] = min(upper[record.edge], record.threshold)
        low, high = tuple(lower), tuple(upper)
        if any(a > b for a, b in zip(low, high)):
            return Refusal("interval", low, high)
        bounded = Network(
            network.vertices,
            tuple(Edge(e.name, e.tail, e.head, low[i], high[i]) for i, e in enumerate(network.edges)),
            network.b,
        )
        initial = initialize(bounded)
        if isinstance(initial, Refusal):
            return initial
        return cls(State(network, low, high, initial.witness), records)

    @property
    def state(self) -> State:
        return self._state

    @property
    def menu(self) -> Menu:
        return self._menu

    @property
    def assertions(self) -> tuple[Assertion, ...]:
        return tuple(entry.record for entry in self._active.values())

    def _heap(self, record: Assertion) -> _IndexedHeap:
        return (self._lower_heaps if record.side == "lower" else self._upper_heaps)[record.edge]

    def _install(self, record: Assertion) -> None:
        if not isinstance(record, Assertion) or record.edge >= len(self._state.network.edges):
            raise ValueError("An assertion does not name a source edge.")
        if record.id in self._active:
            raise ValueError("Two live assertions have the same identifier.")
        entry = _HeapEntry(record)
        self._heap(record).insert(entry)
        self._active[record.id] = entry

    def _effective_bounds(self) -> tuple[Vector, Vector]:
        lower, upper = list(self._state.network.lower), list(self._state.network.upper)
        for edge in range(len(lower)):
            low = self._lower_heaps[edge].threshold()
            high = self._upper_heaps[edge].threshold()
            if low is not None:
                lower[edge] = max(lower[edge], low)
            if high is not None:
                upper[edge] = min(upper[edge], high)
        return tuple(lower), tuple(upper)

    def commit(self, edge: int, side: Side) -> AcceptedAssertion | Refusal:
        """Propose one unit action; record its absolute predicate on success."""
        result = tighten(self._state, edge, side)
        if isinstance(result, Refusal):
            return result
        threshold = (result.state.lower if side == "lower" else result.state.upper)[edge]
        record = Assertion(self._next_id, edge, side, threshold)
        self._install(record)
        self._next_id += 1
        self._state = result.state
        self._menu = exact_menu(self._state)
        return AcceptedAssertion(record, self._state, result.cycle)

    def delete(self, assertion_id: int) -> State:
        """Delete only this predicate; retain the exact previous witness."""
        if type(assertion_id) is not int or assertion_id not in self._active:
            raise KeyError("No live assertion with that identifier.")
        entry = self._active.pop(assertion_id)
        record = entry.record
        heap = self._heap(record)
        heap.remove(entry)
        lower, upper = list(self._state.lower), list(self._state.upper)
        threshold = heap.threshold()
        source_edge = self._state.network.edges[record.edge]
        if record.side == "lower":
            lower[record.edge] = source_edge.lower if threshold is None else max(source_edge.lower, threshold)
        else:
            upper[record.edge] = source_edge.upper if threshold is None else min(source_edge.upper, threshold)
        self._state = State(self._state.network, tuple(lower), tuple(upper), self._state.witness)
        self._menu = exact_menu(self._state)
        return self._state


def derived_schema(network: Network) -> dict:
    """Rows become balance junctions; signed column endpoints become ports."""
    return {
        "junctions": [
            {"vertex": name, "balance": b}
            for name, b in zip(network.vertices, network.b)
        ],
        "channels": [
            {
                "edge": e.name,
                "minus_port": network.vertices[e.tail],
                "plus_port": network.vertices[e.head],
                "source_interval": [e.lower, e.upper],
            }
            for e in network.edges
        ],
        "commitments": ["raise the lower endpoint by one", "lower the upper endpoint by one"],
        "completion_rule": "each channel interval is a singleton and Bx=b",
    }


@dataclass(frozen=True)
class UnsupportedEquations:
    """Outside this compiler's class; this says nothing about feasibility."""
    reason: str


@dataclass(frozen=True)
class EquationCompilation:
    columns: tuple[tuple[tuple[int, int], ...], ...]
    rhs: Vector
    row_signs: Vector
    network: Network

    @property
    def matrix(self) -> tuple[Vector, ...]:
        """Materialize the dense matrix on request, at O(nm) cost."""
        result = [[0] * len(self.columns) for _ in self.network.vertices]
        for e, column in enumerate(self.columns):
            for row, coefficient in column:
                result[row][e] = coefficient
        return tuple(tuple(row) for row in result)


def from_sparse_equations(
    columns: tuple[tuple[tuple[int, int], ...], ...],
    rhs: Vector,
    lower: Vector,
    upper: Vector,
    row_names: tuple[str, ...],
    variable_names: tuple[str, ...],
) -> EquationCompilation | UnsupportedEquations:
    """Compile sparse Ax=c in O(n+m) operations and O(n+m) records.

    Each column must have exactly two nonzero coefficients, both +1 or -1.
    Signs satisfy sigma[s] = -sigma[r] * A[r,e] * A[s,e]. The first row of
    each row-connected block is assigned -1; propagation fixes the rest.
    An inconsistent sign cycle is unsupported, even if Ax=c is feasible.
    A supported but infeasible source compiles and is refused by initialize.
    """
    n, m = len(row_names), len(variable_names)
    if len(rhs) != n:
        raise ValueError("Wrong number of equation rows.")
    if len(lower) != m or len(upper) != m or len(columns) != m:
        raise ValueError("Wrong number of equation columns or bounds.")
    if any(type(value) is not int for value in rhs + lower + upper):
        raise ValueError("Equation bounds and right-hand sides must be integers.")
    connections: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    endpoints: list[tuple[int, int, int]] = []
    for e, column in enumerate(columns):
        if len(column) != 2:
            return UnsupportedEquations(f"Column {variable_names[e]} does not have two nonzero coefficients.")
        (r, a), (s, b) = column
        if any(type(value) is not int for value in (r, s, a, b)):
            raise ValueError("Sparse row indices and coefficients must be integers.")
        if not (0 <= r < n and 0 <= s < n):
            raise ValueError("A sparse coefficient names a nonexistent row.")
        if r == s:
            return UnsupportedEquations(f"Column {variable_names[e]} must use two distinct rows.")
        if abs(a) != 1 or abs(b) != 1:
            return UnsupportedEquations(f"Column {variable_names[e]} has a non-unit coefficient.")
        factor = -a * b
        connections[r].append((s, factor))
        connections[s].append((r, factor))
        endpoints.append((r, s, a))
    signs = [0] * n
    for start in range(n):
        if signs[start] != 0:
            continue
        signs[start] = -1
        queue = deque([start])
        while queue:
            r = queue.popleft()
            for s, factor in connections[r]:
                expected = signs[r] * factor
                if signs[s] == 0:
                    signs[s] = expected
                    queue.append(s)
                elif signs[s] != expected:
                    return UnsupportedEquations("Row-sign constraints disagree around a cycle.")
    edges = []
    for column, (r, s, a) in enumerate(endpoints):
        if signs[r] * a == -1:
            tail, head = r, s
        else:
            tail, head = s, r
        edges.append(Edge(variable_names[column], tail, head, lower[column], upper[column]))
    network = Network(row_names, tuple(edges), tuple(sign * value for sign, value in zip(signs, rhs)))
    return EquationCompilation(columns, rhs, tuple(signs), network)
