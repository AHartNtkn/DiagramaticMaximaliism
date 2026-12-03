"""Derive finite matrix gates and check bounded port-graph equations."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
import itertools
from typing import Iterator, Sequence


BOUNDARY_BOUND = 3
TOTAL_GATE_BOUND = 6


def _natural(value: object, label: str) -> int:
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} must be a nonnegative integer")
    return value


def _integer(value: object, label: str) -> int:
    if type(value) is not int:
        raise ValueError(f"{label} must be an integer")
    return value


@dataclass(frozen=True)
class Semiring:
    elements: tuple[str, ...]
    zero: int
    one: int
    add: tuple[tuple[int, ...], ...]
    mul: tuple[tuple[int, ...], ...]

    @property
    def size(self) -> int:
        return len(self.elements)

    @classmethod
    def from_data(cls, data: object) -> Semiring:
        if not isinstance(data, dict):
            raise ValueError("scalar input must be a JSON object")
        expected = {"elements", "zero", "one", "add", "mul"}
        if set(data) != expected:
            raise ValueError(f"scalar input keys must be exactly {sorted(expected)}")
        elements = data["elements"]
        if not isinstance(elements, (list, tuple)) or not elements:
            raise ValueError("elements must be a nonempty list of distinct names")
        if any(not isinstance(s, str) or not s for s in elements):
            raise ValueError("each element name must be a nonempty string")
        if len(set(elements)) != len(elements):
            raise ValueError("element names must be distinct")
        r = len(elements)
        zero = _natural(data["zero"], "zero index")
        one = _natural(data["one"], "one index")
        if zero >= r or one >= r:
            raise ValueError("zero and one indices must name elements")
        tables = []
        for name in ("add", "mul"):
            raw = data[name]
            if not isinstance(raw, (list, tuple)) or len(raw) != r:
                raise ValueError(f"{name} must have {r} rows")
            rows = []
            for row in raw:
                if not isinstance(row, (list, tuple)) or len(row) != r:
                    raise ValueError(f"each {name} row must have {r} entries")
                if any(type(x) is not int or not 0 <= x < r for x in row):
                    raise ValueError(f"{name} entries must be element indices")
                rows.append(tuple(row))
            tables.append(tuple(rows))
        add, mul = tables
        for a in range(r):
            if add[a][zero] != a or add[zero][a] != a:
                raise ValueError("addition has no declared zero identity")
            if mul[a][one] != a or mul[one][a] != a:
                raise ValueError("multiplication has no declared one identity")
            if mul[a][zero] != zero or mul[zero][a] != zero:
                raise ValueError("zero is not multiplicatively absorbing")
            for b in range(r):
                if add[a][b] != add[b][a]:
                    raise ValueError("addition is not commutative")
                if mul[a][b] != mul[b][a]:
                    raise ValueError("multiplication is not commutative")
                for c in range(r):
                    if add[add[a][b]][c] != add[a][add[b][c]]:
                        raise ValueError("addition is not associative")
                    if mul[mul[a][b]][c] != mul[a][mul[b][c]]:
                        raise ValueError("multiplication is not associative")
                    if mul[a][add[b][c]] != add[mul[a][b]][mul[a][c]]:
                        raise ValueError("left distributivity fails")
                    if mul[add[a][b]][c] != add[mul[a][c]][mul[b][c]]:
                        raise ValueError("right distributivity fails")
        return cls(tuple(elements), zero, one, add, mul)

    def to_data(self) -> dict:
        return {
            "elements": list(self.elements),
            "zero": self.zero,
            "one": self.one,
            "add": [list(row) for row in self.add],
            "mul": [list(row) for row in self.mul],
        }


@dataclass(frozen=True)
class Matrix:
    m: int
    n: int
    rows: tuple[tuple[int, ...], ...]

    def __post_init__(self) -> None:
        _natural(self.m, "matrix input width")
        _natural(self.n, "matrix output width")
        rows = tuple(tuple(row) for row in self.rows)
        if len(rows) != self.n or any(len(row) != self.m for row in rows):
            raise ValueError("matrix rows do not match its declared boundary")
        if any(type(x) is not int for row in rows for x in row):
            raise ValueError("matrix entries must be integer element indices")
        object.__setattr__(self, "rows", rows)

    def to_data(self) -> dict:
        return {"m": self.m, "n": self.n, "rows": [list(row) for row in self.rows]}


@dataclass(frozen=True)
class Gate:
    key: str
    matrix: Matrix

    @property
    def m(self) -> int:
        return self.matrix.m

    @property
    def n(self) -> int:
        return self.matrix.n

    def to_data(self) -> dict:
        return {"key": self.key, **self.matrix.to_data()}


@dataclass(frozen=True)
class Graph:
    m: int
    n: int
    nodes: tuple[str, ...]
    edges: tuple[tuple[int, int, int, int], ...]

    def __post_init__(self) -> None:
        _natural(self.m, "graph input width")
        _natural(self.n, "graph output width")
        nodes = tuple(self.nodes)
        if any(not isinstance(key, str) for key in nodes):
            raise ValueError("gate labels must be strings")
        if any(not isinstance(edge, (list, tuple)) for edge in self.edges):
            raise ValueError("each edge must list source, port, target, port")
        edges = tuple(tuple(edge) for edge in self.edges)
        if any(len(edge) != 4 or any(type(x) is not int for x in edge) for edge in edges):
            raise ValueError("each edge must be four integers")
        object.__setattr__(self, "nodes", nodes)
        object.__setattr__(self, "edges", tuple(sorted(edges)))

    def to_data(self) -> dict:
        return {
            "m": self.m,
            "n": self.n,
            "nodes": list(self.nodes),
            "edges": [list(edge) for edge in self.edges],
        }

    @classmethod
    def from_data(cls, data: object) -> Graph:
        if not isinstance(data, dict) or set(data) != {"m", "n", "nodes", "edges"}:
            raise ValueError("graph keys must be exactly m, n, nodes, edges")
        if not isinstance(data["nodes"], list) or not isinstance(data["edges"], list):
            raise ValueError("nodes and edges must be lists")
        return cls(data["m"], data["n"], tuple(data["nodes"]), tuple(data["edges"]))


class Calculus:
    """A derived gate signature and a rule predicate; no preselected equations."""

    def __init__(self, semiring: Semiring):
        self.semiring = semiring
        derived = []
        for total in range(1, 4):
            for m in range(total + 1):
                n = total - m
                for entries in itertools.product(range(semiring.size), repeat=m * n):
                    rows = tuple(tuple(entries[j * m:(j + 1) * m]) for j in range(n))
                    suffix = "_".join(map(str, entries)) if entries else "e"
                    derived.append(Gate(f"g_{m}_{n}_{suffix}", Matrix(m, n, rows)))
        self.generators = tuple(derived)
        self._by_key = {gate.key: gate for gate in self.generators}
        self._by_matrix = {gate.matrix: gate for gate in self.generators}

    def gate(self, m: int, n: int, rows: Sequence[Sequence[int]]) -> Gate:
        matrix = Matrix(m, n, tuple(tuple(row) for row in rows))
        try:
            return self._by_matrix[matrix]
        except KeyError as exc:
            raise ValueError("matrix is not in the derived small-arity gate signature") from exc

    def gate_named(self, name: str) -> Gate:
        try:
            return self._by_key[name]
        except KeyError as exc:
            raise ValueError(f"unknown gate: {name}") from exc

    def validate_graph(self, graph: Graph, hole_shape=None) -> None:
        if not isinstance(graph, Graph):
            raise ValueError("expected a Graph record")
        k = len(graph.nodes)
        try:
            shapes = [(hole_shape if key == "$hole" and hole_shape is not None else
                       (self._by_key[key].m, self._by_key[key].n)) for key in graph.nodes]
        except KeyError as exc:
            raise ValueError(f"unknown gate: {exc.args[0]}") from exc
        sources = {(-1, i) for i in range(graph.m)}
        targets = {(k, j) for j in range(graph.n)}
        for vertex, (inputs, outputs) in enumerate(shapes):
            sources.update((vertex, j) for j in range(outputs))
            targets.update((vertex, i) for i in range(inputs))
        used_sources = Counter((s, i) for s, i, _, _ in graph.edges)
        used_targets = Counter((t, j) for _, _, t, j in graph.edges)
        if used_sources != Counter({port: 1 for port in sources}):
            raise ValueError("source ports must each be wired exactly once, with no extra ports")
        if used_targets != Counter({port: 1 for port in targets}):
            raise ValueError("target ports must each be wired exactly once, with no extra ports")
        for source, _, target, _ in graph.edges:
            if source >= 0 and target < k and source >= target:
                raise ValueError("gate edges must respect strict topological node order")

    def evaluate(self, graph: Graph) -> Matrix:
        """Propagate one coefficient vector per source port, without input enumeration."""
        self.validate_graph(graph)
        ring = self.semiring
        source_vectors = {
            (-1, j): tuple(ring.one if i == j else ring.zero for i in range(graph.m))
            for j in range(graph.m)
        }
        predecessors = {(t, j): (s, i) for s, i, t, j in graph.edges}
        for vertex, key in enumerate(graph.nodes):
            gate = self._by_key[key]
            inputs = tuple(source_vectors[predecessors[vertex, i]] for i in range(gate.m))
            for output, coefficients in enumerate(gate.matrix.rows):
                vector = []
                for boundary_input in range(graph.m):
                    value = ring.zero
                    for coefficient, input_vector in zip(coefficients, inputs):
                        value = ring.add[value][ring.mul[coefficient][input_vector[boundary_input]]]
                    vector.append(value)
                source_vectors[vertex, output] = tuple(vector)
        k = len(graph.nodes)
        return Matrix(graph.m, graph.n, tuple(source_vectors[predecessors[k, j]] for j in range(graph.n)))

    def local_rule(self, left: Graph, right: Graph) -> bool:
        """Inspect only these two patches; use no surrounding graph or proof history."""
        if (left.m, left.n) != (right.m, right.n):
            return False
        if left.m > BOUNDARY_BOUND or left.n > BOUNDARY_BOUND:
            return False
        if len(left.nodes) + len(right.nodes) > TOTAL_GATE_BOUND:
            return False
        try:
            return self.evaluate(left) == self.evaluate(right)
        except ValueError:
            return False

    def to_data(self) -> dict:
        return {
            "scalar_tables": self.semiring.to_data(),
            "generators": [gate.to_data() for gate in self.generators],
            "generator_count": len(self.generators),
            "rule_policy": {
                "maximum_inputs": BOUNDARY_BOUND,
                "maximum_outputs": BOUNDARY_BOUND,
                "maximum_total_gate_count": TOTAL_GATE_BOUND,
                "criterion": "parallel valid patches with equal matrices",
            },
        }


def compile_tables(tables: object) -> Calculus:
    return Calculus(Semiring.from_data(tables))


def identity(width: int) -> Graph:
    _natural(width, "identity width")
    return Graph(width, width, (), tuple((-1, i, 0, i) for i in range(width)))


def permutation(images: Sequence[int]) -> Graph:
    images = tuple(images)
    if any(type(i) is not int for i in images) or sorted(images) != list(range(len(images))):
        raise ValueError("permutation must list each output index exactly once")
    return Graph(len(images), len(images), (), tuple((-1, i, 0, j) for i, j in enumerate(images)))


def atom(gate: Gate) -> Graph:
    edges = [(-1, i, 0, i) for i in range(gate.m)]
    edges.extend((0, j, 1, j) for j in range(gate.n))
    return Graph(gate.m, gate.n, (gate.key,), tuple(edges))


def tensor(left: Graph, right: Graph) -> Graph:
    """Disjoint union with ordered, concatenated input and output boundaries."""
    a, b = len(left.nodes), len(right.nodes)
    edges = []
    for source, i, target, j in left.edges:
        edges.append((source, i, a + b if target == a else target, j))
    for source, i, target, j in right.edges:
        new_source = -1 if source == -1 else a + source
        new_i = left.m + i if source == -1 else i
        new_target = a + b if target == b else a + target
        new_j = left.n + j if target == b else j
        edges.append((new_source, new_i, new_target, new_j))
    return Graph(left.m + right.m, left.n + right.n, left.nodes + right.nodes, tuple(edges))


def compose(first: Graph, second: Graph) -> Graph:
    """Connect first's outputs to second's inputs; erase the intermediate boundary."""
    if first.n != second.m:
        raise ValueError("composition requires equal intermediate widths")
    a, b = len(first.nodes), len(second.nodes)
    joins = {j: (source, i) for source, i, target, j in first.edges if target == a}
    if set(joins) != set(range(first.n)):
        raise ValueError("first diagram has an incomplete output boundary")
    edges = [edge for edge in first.edges if edge[2] != a]
    for source, i, target, j in second.edges:
        if source == -1:
            source, i = joins[i]
        else:
            source += a
        target = a + b if target == b else a + target
        edges.append((source, i, target, j))
    return Graph(first.m, second.n, first.nodes + second.nodes, tuple(edges))


def splice(calculus: Calculus, context: Graph, patch: Graph) -> Graph:
    """Insert an acyclic patch into the single typed hole, including direct through wires."""
    if context.nodes.count("$hole") != 1:
        raise ValueError("a context must have exactly one $hole")
    calculus.validate_graph(patch)
    calculus.validate_graph(context, (patch.m, patch.n))
    hole = context.nodes.index("$hole")
    k = len(patch.nodes)
    outer_inputs = {j: (s, i) for s, i, t, j in context.edges if t == hole}
    patch_outputs = {j: (s, i) for s, i, t, j in patch.edges if t == k}

    def outer(v):
        return v if v < hole else v + k - 1

    def inside_source(s, i):
        if s == -1:
            v, port = outer_inputs[i]
            return outer(v), port
        return hole + s, i

    edges = []
    for s, i, t, j in context.edges:
        if t != hole:
            origin = inside_source(*patch_outputs[i]) if s == hole else (outer(s), i)
            edges.append((*origin, outer(t), j))
    for s, i, t, j in patch.edges:
        if t != k:
            edges.append((*inside_source(s, i), hole + t, j))
    result = Graph(context.m, context.n, context.nodes[:hole] + patch.nodes + context.nodes[hole + 1:], tuple(edges))
    calculus.validate_graph(result)
    return result


def parallel(*graphs: Graph) -> Graph:
    result = identity(0)
    for graph in graphs:
        result = tensor(result, graph)
    return result


def sequence(*graphs: Graph) -> Graph:
    if not graphs:
        raise ValueError("sequence requires at least one graph")
    result = graphs[0]
    for graph in graphs[1:]:
        result = compose(result, graph)
    return result


def canonical_key(graph: Graph) -> tuple:
    """Exact finite isomorphism key, retaining boundary and individual port order.

    This enumerates gate renumberings and keeps only topological ones.  Its
    factorial cost is intended for small witnesses, not large proof replay.
    Geometry, edge listing order, and the choice of topological node numbers
    do not change the key.  Node labels and ordered ports do change it.
    """
    k = len(graph.nodes)
    best = None
    for ordering in itertools.permutations(range(k)):
        renumber = {old: new for new, old in enumerate(ordering)}
        if any(s >= 0 and t < k and renumber[s] >= renumber[t] for s, _, t, _ in graph.edges):
            continue
        nodes = tuple(graph.nodes[old] for old in ordering)
        edges = tuple(sorted(
            (-1 if s == -1 else renumber[s], i, k if t == k else renumber[t], j)
            for s, i, t, j in graph.edges
        ))
        candidate = (graph.m, graph.n, nodes, edges)
        if best is None or candidate < best:
            best = candidate
    if best is None:
        raise ValueError("graph has no topological node order")
    return best


def enumerate_graphs(calculus: Calculus, m: int, n: int, max_gates: int) -> Iterator[Graph]:
    """Enumerate every topologically indexed port graph with <= max_gates.

    At a new gate, choose its label and an ordered injection from its input
    ports to currently unused source ports.  Add its output ports to that
    frontier.  Finally biject the remaining source ports with the output
    boundary.  This gives each graph record once.  Distinct topological
    numberings of isomorphic graphs are intentionally distinct records.
    """
    _natural(m, "enumeration input width")
    _natural(n, "enumeration output width")
    _natural(max_gates, "enumeration gate bound")

    def with_exact_count(count: int) -> Iterator[Graph]:
        def visit(nodes: tuple[str, ...], available: tuple[tuple[int, int], ...], edges: tuple) -> Iterator[Graph]:
            vertex = len(nodes)
            remaining = count - vertex
            if abs(len(available) - n) > 3 * remaining:
                return
            if remaining == 0:
                if len(available) == n:
                    for outputs in itertools.permutations(available):
                        final = tuple((s, i, count, j) for j, (s, i) in enumerate(outputs))
                        yield Graph(m, n, nodes, edges + final)
                return
            for gate in calculus.generators:
                if gate.m > len(available):
                    continue
                next_size = len(available) - gate.m + gate.n
                if abs(next_size - n) > 3 * (remaining - 1):
                    continue
                for inputs in itertools.permutations(available, gate.m):
                    consumed = set(inputs)
                    next_available = tuple(p for p in available if p not in consumed)
                    next_available += tuple((vertex, j) for j in range(gate.n))
                    next_edges = edges + tuple((s, i, vertex, j) for j, (s, i) in enumerate(inputs))
                    yield from visit(nodes + (gate.key,), next_available, next_edges)

        yield from visit((), tuple((-1, i) for i in range(m)), ())

    for count in range(max_gates + 1):
        yield from with_exact_count(count)


def witness_basis(calculus: Calculus) -> Iterator[tuple[str, Graph, Graph]]:
    """Audit witnesses for a known complete basis, independent of synthesis.

    All witnesses are concrete pairs checked by Calculus.local_rule.  This
    routine is not called by compile_tables, enumerate_graphs, or local_rule.
    It demonstrates that the fixed bounded catalogue includes the required
    equations; it is not the supplied or selected candidate rule list.
    """
    ring = calculus.semiring
    one = ring.one
    unit = atom(calculus.gate(0, 1, ((),)))
    counit = atom(calculus.gate(1, 0, ()))
    merge = atom(calculus.gate(2, 1, ((one, one),)))
    copy = atom(calculus.gate(1, 2, ((one,), (one,))))
    wire = identity(1)
    swap = permutation((1, 0))
    scalar = lambda a: atom(calculus.gate(1, 1, ((a,),)))

    yield "monoid.associativity", sequence(tensor(merge, wire), merge), sequence(tensor(wire, merge), merge)
    yield "monoid.left_unit", sequence(tensor(unit, wire), merge), wire
    yield "monoid.right_unit", sequence(tensor(wire, unit), merge), wire
    yield "monoid.commutativity", sequence(swap, merge), merge
    yield "comonoid.coassociativity", sequence(copy, tensor(copy, wire)), sequence(copy, tensor(wire, copy))
    yield "comonoid.left_counit", sequence(copy, tensor(counit, wire)), wire
    yield "comonoid.right_counit", sequence(copy, tensor(wire, counit)), wire
    yield "comonoid.cocommutativity", sequence(copy, swap), copy
    yield "bimonoid.distributive", sequence(merge, copy), sequence(tensor(copy, copy), permutation((0, 2, 1, 3)), tensor(merge, merge))
    yield "bimonoid.copy_unit", sequence(unit, copy), tensor(unit, unit)
    yield "bimonoid.counit_merge", sequence(merge, counit), tensor(counit, counit)
    yield "bimonoid.counit_unit", sequence(unit, counit), identity(0)
    for a in range(ring.size):
        s = scalar(a)
        yield f"scalar.{a}.merge", sequence(merge, s), sequence(tensor(s, s), merge)
        yield f"scalar.{a}.copy", sequence(s, copy), sequence(copy, tensor(s, s))
        yield f"scalar.{a}.unit", sequence(unit, s), unit
        yield f"scalar.{a}.counit", sequence(s, counit), counit
    yield "scalar.one", scalar(one), wire
    yield "scalar.zero", scalar(ring.zero), sequence(counit, unit)
    for a in range(ring.size):
        for b in range(ring.size):
            yield f"table.mul.{a}.{b}", sequence(scalar(a), scalar(b)), scalar(ring.mul[b][a])
            yield f"table.add.{a}.{b}", sequence(copy, tensor(scalar(a), scalar(b)), merge), scalar(ring.add[a][b])
    for gate in calculus.generators:
        if gate.m == 0:
            expansion = parallel(*(unit for _ in range(gate.n)))
        elif gate.n == 0:
            expansion = parallel(*(counit for _ in range(gate.m)))
        elif gate.m == gate.n == 1:
            expansion = scalar(gate.matrix.rows[0][0])
        elif gate.m == 2:
            a, b = gate.matrix.rows[0]
            expansion = sequence(tensor(scalar(a), scalar(b)), merge)
        else:
            a, b = (row[0] for row in gate.matrix.rows)
            expansion = sequence(copy, tensor(scalar(a), scalar(b)))
        yield f"expansion.{gate.key}", atom(gate), expansion


def discover_double_route(calculus: Calculus) -> dict:
    """Classify the exhaustive <=2-gate 1->1 set before choosing a representative."""
    classes: dict[Matrix, list[Graph]] = defaultdict(list)
    counts = Counter()
    for graph in enumerate_graphs(calculus, 1, 1, 2):
        classes[calculus.evaluate(graph)].append(graph)
        counts[len(graph.nodes)] += 1
    one = calculus.semiring.one
    copy = atom(calculus.gate(1, 2, ((one,), (one,))))
    merge = atom(calculus.gate(2, 1, ((one, one),)))
    double = compose(copy, merge)
    denotation = calculus.evaluate(double)
    if double not in classes[denotation]:
        raise AssertionError("exhaustive enumeration missed the double route")
    shortest = lambda group: min(group, key=lambda g: (len(g.nodes), canonical_key(g)))
    replacement = shortest(classes[denotation])
    if not calculus.local_rule(double, replacement):
        raise AssertionError("discovered replacement failed its local check")
    return {
        "generator_count": len(calculus.generators),
        "enumerated_count": sum(counts.values()),
        "counts_by_gate_count": [counts[i] for i in range(3)],
        "denotation_classes": [
            {
                "matrix": matrix.to_data(),
                "count": len(group),
                "shortest": shortest(group).to_data(),
            }
            for matrix, group in sorted(classes.items(), key=lambda item: item[0].rows)
        ],
        "double_route": double.to_data(),
        "value": denotation.rows[0][0],
        "value_name": calculus.semiring.elements[denotation.rows[0][0]],
        "shortest_replacement": replacement.to_data(),
        "replacement_licensed": True,
    }
