"""Weighted path normalization and local, independently replayable proof steps."""
from __future__ import annotations

import heapq
import itertools
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple, Union


class CheckError(ValueError):
    """A table, graph, or purported proof violates its explicit contract."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CheckError(message)


def integer(value: Any, name: str) -> int:
    require(type(value) is int and value >= 0, name + " must be a nonnegative integer")
    return value


def keys(value: Any, expected: Iterable[str], name: str) -> None:
    require(type(value) is dict, name + " must be a JSON object")
    require(set(value) == set(expected), name + " has missing or unexpected keys")


def array(value: Any, name: str) -> list:
    require(type(value) is list, name + " must be a JSON array")
    return value


@dataclass(frozen=True)
class Semiring:
    name: str
    elements: Tuple[str, ...]
    zero: str
    one: str
    add_table: Tuple[Tuple[str, ...], ...]
    mul_table: Tuple[Tuple[str, ...], ...]
    _index: Mapping[str, int] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        require(type(self.name) is str, "semiring name must be a string")
        require(type(self.elements) is tuple and len(self.elements) > 0,
                "scalar alphabet must be a nonempty tuple")
        require(all(type(a) is str for a in self.elements), "scalar names must be strings")
        require(len(set(self.elements)) == len(self.elements), "scalar names must be distinct")
        require(type(self.zero) is str and self.zero in self.elements, "zero is not a scalar")
        require(type(self.one) is str and self.one in self.elements, "one is not a scalar")
        n = len(self.elements)
        for name, table in (("add", self.add_table), ("mul", self.mul_table)):
            require(type(table) is tuple and len(table) == n, name + " table has wrong height")
            for row in table:
                require(type(row) is tuple and len(row) == n, name + " table has wrong width")
                require(all(type(a) is str and a in self.elements for a in row),
                        name + " table is not closed on the scalar alphabet")
        object.__setattr__(self, "_index", MappingProxyType(dict(zip(self.elements, range(n)))))
        add, mul, z, u = self.add, self.mul, self.zero, self.one
        for a in self.elements:
            require(add(a, z) == a, "right additive identity fails at " + repr(a))
            require(add(z, a) == a, "left additive identity fails at " + repr(a))
            require(mul(a, u) == a, "right multiplicative identity fails at " + repr(a))
            require(mul(u, a) == a, "left multiplicative identity fails at " + repr(a))
            require(mul(a, z) == z, "right zero annihilation fails at " + repr(a))
            require(mul(z, a) == z, "left zero annihilation fails at " + repr(a))
        for a, b in itertools.product(self.elements, repeat=2):
            require(add(a, b) == add(b, a), "addition is not commutative at " + repr((a, b)))
            require(mul(a, b) == mul(b, a), "multiplication is not commutative at " + repr((a, b)))
        for a, b, c in itertools.product(self.elements, repeat=3):
            where = repr((a, b, c))
            require(add(add(a, b), c) == add(a, add(b, c)), "additive associativity fails at " + where)
            require(mul(mul(a, b), c) == mul(a, mul(b, c)), "multiplicative associativity fails at " + where)
            require(mul(a, add(b, c)) == add(mul(a, b), mul(a, c)),
                    "left distributivity fails at " + where)
            require(mul(add(a, b), c) == add(mul(a, c), mul(b, c)),
                    "right distributivity fails at " + where)

    @classmethod
    def from_data(cls, data: Any) -> Semiring:
        keys(data, ("name", "elements", "zero", "one", "add", "mul"), "semiring")
        elements = tuple(array(data["elements"], "elements"))
        addition = tuple(tuple(array(row, "add row")) for row in array(data["add"], "add"))
        multiplication = tuple(tuple(array(row, "mul row")) for row in array(data["mul"], "mul"))
        return cls(data["name"], elements, data["zero"], data["one"], addition, multiplication)

    def add(self, a: str, b: str) -> str:
        require(a in self._index and b in self._index, "addition operand is not a scalar")
        return self.add_table[self._index[a]][self._index[b]]

    def mul(self, a: str, b: str) -> str:
        require(a in self._index and b in self._index, "multiplication operand is not a scalar")
        return self.mul_table[self._index[a]][self._index[b]]

    @property
    def axiom_checks(self) -> int:
        n = len(self.elements)
        return 6 * n + 2 * n * n + 4 * n * n * n

    def to_data(self) -> dict:
        return {"name": self.name, "elements": list(self.elements), "zero": self.zero,
                "one": self.one, "add": [list(row) for row in self.add_table],
                "mul": [list(row) for row in self.mul_table]}


@dataclass(frozen=True)
class Edge:
    id: int
    src: int
    tgt: int
    label: str

    @classmethod
    def from_data(cls, data: Any) -> Edge:
        keys(data, ("id", "src", "tgt", "label"), "edge")
        integer(data["id"], "edge id")
        integer(data["src"], "edge source")
        integer(data["tgt"], "edge target")
        require(type(data["label"]) is str, "edge label must be a string")
        return cls(data["id"], data["src"], data["tgt"], data["label"])

    def to_data(self) -> dict:
        return {"id": self.id, "src": self.src, "tgt": self.tgt, "label": self.label}


@dataclass(frozen=True)
class Graph:
    inputs: Tuple[int, ...]
    outputs: Tuple[int, ...]
    internal: Tuple[int, ...]
    edges: Tuple[Edge, ...]

    @property
    def vertices(self) -> Tuple[int, ...]:
        return self.inputs + self.outputs + self.internal

    @classmethod
    def from_data(cls, data: Any) -> Graph:
        keys(data, ("inputs", "outputs", "internal", "edges"), "graph")
        return cls(tuple(array(data["inputs"], "inputs")),
                   tuple(array(data["outputs"], "outputs")),
                   tuple(array(data["internal"], "internal")),
                   tuple(Edge.from_data(e) for e in array(data["edges"], "edges")))

    def to_data(self) -> dict:
        return {"inputs": list(self.inputs), "outputs": list(self.outputs),
                "internal": sorted(self.internal),
                "edges": [e.to_data() for e in sorted(self.edges, key=lambda e: e.id)]}

    def topological_order(self) -> Tuple[int, ...]:
        indegree = dict.fromkeys(self.vertices, 0)
        outgoing: Dict[int, List[int]] = {v: [] for v in self.vertices}
        for e in self.edges:
            indegree[e.tgt] += 1
            outgoing[e.src].append(e.tgt)
        ready = [v for v, d in indegree.items() if d == 0]
        heapq.heapify(ready)
        answer = []
        while ready:
            v = heapq.heappop(ready)
            answer.append(v)
            for w in outgoing[v]:
                indegree[w] -= 1
                if indegree[w] == 0:
                    heapq.heappush(ready, w)
        require(len(answer) == len(self.vertices), "graph has a directed cycle")
        return tuple(answer)

    def validate(self, s: Semiring) -> None:
        for name, values in (("inputs", self.inputs), ("outputs", self.outputs),
                             ("internal", self.internal), ("edges", self.edges)):
            require(type(values) is tuple, name + " must be an immutable tuple")
        for v in self.vertices:
            integer(v, "vertex id")
        require(len(set(self.vertices)) == len(self.vertices),
                "input, output, and internal vertex ids must all be distinct")
        vertices, inputs, outputs = set(self.vertices), set(self.inputs), set(self.outputs)
        edge_ids = set()
        for e in self.edges:
            require(type(e) is Edge, "edge record has wrong type")
            integer(e.id, "edge id")
            integer(e.src, "edge source")
            integer(e.tgt, "edge target")
            require(e.id not in edge_ids, "duplicate edge id")
            edge_ids.add(e.id)
            require(e.src in vertices and e.tgt in vertices, "edge endpoint is not a declared vertex")
            require(type(e.label) is str and e.label in s.elements, "edge label is not a scalar")
            require(e.tgt not in inputs, "an input vertex has incoming edges")
            require(e.src not in outputs, "an output vertex has outgoing edges")
        self.topological_order()


@dataclass(frozen=True)
class ScalarRule:
    id: str
    kind: str
    first: str
    second: str
    result: str

    def to_data(self) -> dict:
        return {"id": self.id, "kind": self.kind, "operands": [self.first, self.second],
                "result": self.result}


@dataclass(frozen=True)
class Language:
    semiring: Semiring
    rules: Tuple[ScalarRule, ...]
    _rules: Mapping[str, ScalarRule] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "_rules", MappingProxyType({r.id: r for r in self.rules}))

    def rule_id(self, kind: str, a: str, b: str) -> str:
        require(kind in ("ADD", "MUL"), "unknown scalar rule kind")
        s = self.semiring
        require(a in s.elements and b in s.elements, "scalar rule operand is unknown")
        return kind + ":" + str(s._index[a]) + ":" + str(s._index[b])

    def check_rule(self, rule_id: Any, kind: str, a: str, b: str, result: str) -> None:
        require(type(rule_id) is str and rule_id in self._rules, "unknown compiled scalar rule")
        rule = self._rules[rule_id]
        require((rule.kind, rule.first, rule.second, rule.result) == (kind, a, b, result),
                "compiled scalar rule does not license the claimed operands and result")

def compile_tables(data: Any) -> Language:
    """Compile every ordered table cell; no scalar-model names are inspected."""
    s = Semiring.from_data(data)
    rules = []
    for kind, table in (("ADD", s.add_table), ("MUL", s.mul_table)):
        for i, a in enumerate(s.elements):
            for j, b in enumerate(s.elements):
                rules.append(ScalarRule(kind + ":" + str(i) + ":" + str(j), kind, a, b, table[i][j]))
    return Language(s, tuple(rules))


def boundary_graph(s: Semiring, inputs: int, outputs: int,
                   entries: Iterable[Tuple[int, int, str]]) -> Graph:
    """Entry (row, column, a) denotes one column->row edge; repeats give parallel edges."""
    integer(inputs, "input width")
    integer(outputs, "output width")
    edges = []
    for i, (row, column, label) in enumerate(entries):
        integer(row, "row")
        integer(column, "column")
        require(row < outputs and column < inputs, "boundary entry is out of range")
        edges.append(Edge(i, column, inputs + row, label))
    g = Graph(tuple(range(inputs)), tuple(range(inputs, inputs + outputs)), (), tuple(edges))
    g.validate(s)
    return g


def apply_step(language: Language, source: Graph, step: Any) -> Graph:
    """Trusted local reconstruction. No semantic evaluator is called here."""
    s = language.semiring
    source.validate(s)
    require(type(step) is dict and type(step.get("kind")) is str, "step requires a rule kind")
    old = {e.id: e for e in source.edges}
    removed: set = set()
    inserted: List[Edge] = []
    internal = source.internal
    kind = step["kind"]
    if kind == "ELIM":
        keys(step, ("kind", "vertex", "incoming", "outgoing", "products"), "ELIM step")
        v = integer(step["vertex"], "eliminated vertex")
        require(v in source.internal, "ELIM can eliminate only an internal vertex")
        incoming = sorted(e.id for e in source.edges if e.tgt == v)
        outgoing = sorted(e.id for e in source.edges if e.src == v)
        ins, outs = array(step["incoming"], "incoming incidence"), array(step["outgoing"], "outgoing incidence")
        for e in ins + outs:
            integer(e, "incident edge id")
        require(ins == incoming and outs == outgoing, "ELIM certificate does not list the complete sorted incidence")
        products = array(step["products"], "ELIM products")
        required_pairs = set(itertools.product(incoming, outgoing))
        require(len(products) == len(required_pairs), "ELIM needs one result for every incoming/outgoing pair")
        seen_pairs, new_ids = set(), set()
        for product in products:
            keys(product, ("incoming", "outgoing", "edge", "rule"), "ELIM product")
            i = integer(product["incoming"], "incoming edge id")
            j = integer(product["outgoing"], "outgoing edge id")
            pair = (i, j)
            require(pair in required_pairs and pair not in seen_pairs, "ELIM product pair is absent or repeated")
            seen_pairs.add(pair)
            a, b = old[i], old[j]
            e = Edge.from_data(product["edge"])
            require(e.id not in old and e.id not in new_ids, "ELIM result edge id is not fresh")
            new_ids.add(e.id)
            require((e.src, e.tgt) == (a.src, b.tgt), "ELIM product has wrong endpoints")
            language.check_rule(product["rule"], "MUL", b.label, a.label, e.label)
            inserted.append(e)
        require(seen_pairs == required_pairs, "ELIM products are incomplete")
        removed = set(incoming + outgoing)
        internal = tuple(w for w in internal if w != v)
    elif kind == "ADD":
        keys(step, ("kind", "edges", "edge", "rule"), "ADD step")
        ids = array(step["edges"], "ADD edge ids")
        require(len(ids) == 2, "ADD requires exactly two edge ids")
        for i in ids:
            integer(i, "ADD edge id")
        require(ids[0] != ids[1] and all(i in old for i in ids), "ADD requires two distinct existing edges")
        a, b = old[ids[0]], old[ids[1]]
        require((a.src, a.tgt) == (b.src, b.tgt), "ADD edges are not parallel")
        e = Edge.from_data(step["edge"])
        require(e.id not in old, "ADD result edge id is not fresh")
        require((e.src, e.tgt) == (a.src, a.tgt), "ADD result has wrong endpoints")
        language.check_rule(step["rule"], "ADD", a.label, b.label, e.label)
        removed, inserted = set(ids), [e]
    elif kind == "ZERO":
        keys(step, ("kind", "edge"), "ZERO step")
        i = integer(step["edge"], "ZERO edge id")
        require(i in old and old[i].label == s.zero, "ZERO requires an existing zero-labelled edge")
        removed = {i}
    else:
        raise CheckError("unknown rewrite kind: " + kind)
    result = Graph(source.inputs, source.outputs, internal,
                   tuple(e for e in source.edges if e.id not in removed) + tuple(inserted))
    result.validate(s)
    return result


def replay(language: Language, source: Graph, steps: Any) -> Graph:
    source.validate(language.semiring)
    state = source
    for i, step in enumerate(array(steps, "proof steps")):
        try:
            state = apply_step(language, state, step)
        except CheckError as exc:
            raise CheckError("step " + str(i) + ": " + str(exc)) from exc
    return state


def canonical_form(s: Semiring, g: Graph) -> dict:
    g.validate(s)
    require(not g.internal, "claimed normal form still has internal vertices")
    input_index = {v: i for i, v in enumerate(g.inputs)}
    output_index = {v: i for i, v in enumerate(g.outputs)}
    entries, seen = [], set()
    for e in g.edges:
        require(e.src in input_index and e.tgt in output_index, "normal-form edge is not between boundaries")
        require(e.label != s.zero, "claimed normal form has a zero edge")
        pair = (output_index[e.tgt], input_index[e.src])
        require(pair not in seen, "claimed normal form has parallel edges")
        seen.add(pair)
        entries.append([pair[0], pair[1], e.label])
    return {"inputs": len(g.inputs), "outputs": len(g.outputs), "entries": sorted(entries)}


def validate_normal_form_data(s: Semiring, data: Any) -> None:
    keys(data, ("inputs", "outputs", "entries"), "claimed normal form")
    inputs = integer(data["inputs"], "normal-form input width")
    outputs = integer(data["outputs"], "normal-form output width")
    entries = array(data["entries"], "normal-form entries")
    seen = set()
    for raw in entries:
        entry = array(raw, "normal-form entry")
        require(len(entry) == 3, "normal-form entry must have row, column, and scalar")
        row = integer(entry[0], "normal-form row")
        column = integer(entry[1], "normal-form column")
        require(row < outputs and column < inputs, "normal-form entry is out of range")
        require(type(entry[2]) is str and entry[2] in s.elements and entry[2] != s.zero,
                "normal-form entry must use a nonzero scalar")
        require((row, column) not in seen, "normal-form entries repeat a coordinate")
        seen.add((row, column))
    require(entries == sorted(entries), "normal-form entries must be sorted")


@dataclass(frozen=True)
class Normalization:
    result: Graph
    steps: List[dict]


def normalize(language: Language, source: Graph,
              order: Union[str, Sequence[int]] = "ascending") -> Normalization:
    """Untrusted proof producer; it does not call apply_step or replay."""
    s = language.semiring
    source.validate(s)
    if order == "ascending":
        elimination_order = sorted(source.internal)
    elif order == "descending":
        elimination_order = sorted(source.internal, reverse=True)
    else:
        require(not isinstance(order, str), "unknown elimination order")
        elimination_order = list(order)
        require(all(type(v) is int for v in elimination_order)
                and sorted(elimination_order) == sorted(source.internal),
                "elimination order must list every internal vertex exactly once")
    edges = {e.id: e for e in source.edges}
    fresh = max(edges, default=-1) + 1
    steps = []
    def collect_parallel():
        nonlocal fresh
        groups: Dict[Tuple[int, int], List[Edge]] = {}
        for e in sorted(edges.values(), key=lambda e: e.id):
            groups.setdefault((e.src, e.tgt), []).append(e)
        for endpoint in sorted(groups):
            group = groups[endpoint]
            current = group[0]
            for following in group[1:]:
                result = Edge(fresh, current.src, current.tgt, s.add(current.label, following.label))
                fresh += 1
                steps.append({"kind": "ADD", "edges": [current.id, following.id],
                              "edge": result.to_data(),
                              "rule": language.rule_id("ADD", current.label, following.label)})
                del edges[current.id]
                del edges[following.id]
                edges[result.id] = result
                current = result
        for e in sorted(tuple(edges.values()), key=lambda e: e.id):
            if e.label == s.zero:
                steps.append({"kind": "ZERO", "edge": e.id})
                del edges[e.id]

    collect_parallel()
    for v in elimination_order:
        incoming = sorted((e for e in edges.values() if e.tgt == v), key=lambda e: e.id)
        outgoing = sorted((e for e in edges.values() if e.src == v), key=lambda e: e.id)
        products, new_edges = [], []
        for a in incoming:
            for b in outgoing:
                result = Edge(fresh, a.src, b.tgt, s.mul(b.label, a.label))
                fresh += 1
                new_edges.append(result)
                products.append({"incoming": a.id, "outgoing": b.id, "edge": result.to_data(),
                                 "rule": language.rule_id("MUL", b.label, a.label)})
        steps.append({"kind": "ELIM", "vertex": v, "incoming": [e.id for e in incoming],
                      "outgoing": [e.id for e in outgoing], "products": products})
        for e in incoming + outgoing:
            del edges[e.id]
        edges.update((e.id, e) for e in new_edges)
        collect_parallel()
    result = Graph(source.inputs, source.outputs, (), tuple(sorted(edges.values(), key=lambda e: e.id)))
    canonical_form(s, result)
    return Normalization(result, steps)
