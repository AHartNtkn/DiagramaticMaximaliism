#!/usr/bin/env python3
"""Bounded-band source compiler and editable, inspectable transfer-card device.

No third-party packages. Costs count the declared scalar/card machine, not
Python instructions. Native source reads are scalar fields consumed at build;
all later accesses are to the retained artifact.
"""
from __future__ import annotations

import copy
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class Cost:
    scalar_reads: int = 0
    scalar_writes: int = 0
    adds: int = 0
    muls: int = 0
    card_reads: int = 0
    card_writes: int = 0
    address_steps: int = 0
    source_reads: int = 0
    output_items: int = 0

    def data(self) -> dict[str, int]:
        return asdict(self)


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _integer(value: Any, name: str) -> int:
    if type(value) is not int:
        raise ValueError(f"{name} must be an integer")
    return value


def validate_source(source: dict[str, Any]) -> tuple[str, int, list[str], list[bool], list[list[int]]]:
    if not isinstance(source, dict) or source.get("schema") != "interventions.source/1":
        raise ValueError("expected native schema interventions.source/1")
    if source.keys() - {"schema", "algebra", "width", "labels", "editable", "edges"}:
        raise ValueError("unrecognized source field")
    algebra = source.get("algebra")
    if algebra not in ("bool", "f3"):
        raise ValueError("algebra must be bool or f3")
    width = _integer(source.get("width"), "width")
    if width < 1:
        raise ValueError("width must be positive")
    labels = source.get("labels")
    if not isinstance(labels, list) or not labels or any(type(x) is not str for x in labels):
        raise ValueError("labels must be a nonempty list of strings")
    if len(set(labels)) != len(labels):
        raise ValueError("labels must be distinct")
    n = len(labels)
    editable = source.get("editable", [True] * n)
    if (not isinstance(editable, list) or len(editable) != n
            or any(type(x) is not bool for x in editable)):
        raise ValueError("editable must be a Boolean list with one entry per label")
    edges = source.get("edges")
    if not isinstance(edges, list):
        raise ValueError("edges must be a list")
    incoming = [[0] * width for _ in range(n)]
    seen: set[tuple[int, int]] = set()
    for edge in edges:
        if not isinstance(edge, list) or len(edge) != 3:
            raise ValueError("each edge must be [source, target, value]")
        i, j, value = (_integer(x, "edge entry") for x in edge)
        if not (0 <= i < j < n):
            raise ValueError(f"edge {i}->{j} is not a legal forward edge")
        if j - i > width:
            raise ValueError(f"edge {i}->{j} exceeds declared width {width}")
        if (i, j) in seen:
            raise ValueError(f"duplicate edge {i}->{j}")
        seen.add((i, j))
        if not (0 <= value < (2 if algebra == "bool" else 3)):
            raise ValueError(f"invalid {algebra} edge value {value}")
        incoming[j][i - (j - width)] = value
    return algebra, width, list(labels), list(editable), incoming


class Engine:
    def __init__(self, algebra: str, width: int, labels: list[str],
                 editable: list[bool], incoming: list[list[int]],
                 gates: list[int], tree: dict[str, Any] | None,
                 construction: dict[str, Any]):
        self.algebra = algebra
        self.width = width
        self.labels = labels
        self.editable = editable
        self.incoming = incoming
        self.gates = gates
        self.tree = tree
        self.construction = construction

    @property
    def n(self) -> int:
        return len(self.labels)

    def add(self, a: int, b: int) -> int:
        return int(bool(a or b)) if self.algebra == "bool" else (a + b) % 3

    def mul(self, a: int, b: int) -> int:
        return int(bool(a and b)) if self.algebra == "bool" else (a * b) % 3

    def _mm(self, a: list[list[int]], b: list[list[int]], c: Cost) -> list[list[int]]:
        w = self.width
        out = [[0] * w for _ in range(w)]
        c.scalar_writes += w * w
        for i in range(w):
            for j in range(w):
                total = 0
                for k in range(w):
                    c.scalar_reads += 2
                    c.muls += 1
                    c.adds += 1
                    total = self.add(total, self.mul(a[i][k], b[k][j]))
                out[i][j] = total
                c.scalar_writes += 1
        return out

    def _row_product(self, v: list[int], matrix: list[list[int]], c: Cost,
                     predecessors: bool = False) -> tuple[list[int], list[int | None]]:
        w = self.width
        out = [0] * w
        pred: list[int | None] = [None] * w if predecessors else []
        c.scalar_writes += w + (w if predecessors else 0)
        for j in range(w):
            total = 0
            chosen = None
            for i in range(w):
                c.scalar_reads += 2
                c.muls += 1
                c.adds += 1
                term = self.mul(v[i], matrix[i][j])
                total = self.add(total, term)
                if predecessors and chosen is None and term:
                    chosen = i
            out[j] = total
            c.scalar_writes += 1
            if predecessors:
                pred[j] = chosen
                c.scalar_writes += 1
        return out, pred

    def _column_product(self, matrix: list[list[int]], v: list[int], c: Cost) -> list[int]:
        w = self.width
        out = [0] * w
        c.scalar_writes += w
        for i in range(w):
            total = 0
            for j in range(w):
                c.scalar_reads += 2
                c.muls += 1
                c.adds += 1
                total = self.add(total, self.mul(matrix[i][j], v[j]))
            out[i] = total
            c.scalar_writes += 1
        return out

    def _leaf(self, j: int, c: Cost) -> list[list[int]]:
        w = self.width
        out = [[0] * w for _ in range(w)]
        c.scalar_writes += w * w
        for p in range(1, w):
            out[p][p - 1] = 1
            c.scalar_writes += 1
        for p in range(w):
            c.scalar_reads += 2
            c.muls += 1
            out[p][w - 1] = self.mul(self.gates[j], self.incoming[j][p])
            c.scalar_writes += 1
        return out

    def _build(self, lo: int, hi: int, c: Cost) -> dict[str, Any]:
        c.address_steps += 1
        if hi == lo + 1:
            node = {"lo": lo, "hi": hi, "matrix": self._leaf(lo, c),
                    "left": None, "right": None}
        else:
            mid = (lo + hi) // 2
            left, right = self._build(lo, mid, c), self._build(mid, hi, c)
            c.card_reads += 2
            node = {"lo": lo, "hi": hi,
                    "matrix": self._mm(left["matrix"], right["matrix"], c),
                    "left": left, "right": right}
        c.card_writes += 1
        return node

    @classmethod
    def from_source(cls, source: dict[str, Any]) -> "Engine":
        algebra, width, labels, editable, incoming = validate_source(source)
        c = Cost(source_reads=3 + len(labels) + 3 * len(source["edges"])
                 + (len(labels) if "editable" in source else 0))
        c.scalar_writes += len(labels) * width + len(labels) * 2 + len(source["edges"])
        engine = cls(algebra, width, labels, editable, incoming,
                     [1] * len(labels), None, {})
        if engine.n > 1:
            engine.tree = engine._build(1, engine.n, c)
        engine.construction = {
            "cost": c.data(),
            "native_edges_listed": len(source["edges"]),
            "native_json_bytes": len(canonical_bytes(source)),
            "label_utf8_bytes": sum(len(x.encode("utf-8")) for x in labels),
            "source_access_unit": (
                "one supplied scalar field ingested once; parsing and validation "
                "are construction overhead"
            ),
        }
        return engine

    def to_dict(self) -> dict[str, Any]:
        return copy.deepcopy({"schema": "interventions.cards/1", "algebra": self.algebra,
                              "width": self.width, "labels": self.labels,
                              "editable": self.editable, "incoming": self.incoming,
                              "gates": self.gates, "tree": self.tree,
                              "construction": self.construction})

    @classmethod
    def from_artifact(cls, artifact: dict[str, Any]) -> "Engine":
        a = copy.deepcopy(artifact)
        if not isinstance(a, dict) or a.get("schema") != "interventions.cards/1":
            raise ValueError("expected artifact schema interventions.cards/1")
        algebra, w, labels = a.get("algebra"), a.get("width"), a.get("labels")
        if algebra not in ("bool", "f3") or type(w) is not int or w < 1:
            raise ValueError("invalid artifact algebra or width")
        if (not isinstance(labels, list) or not labels
                or any(type(x) is not str for x in labels)
                or len(set(labels)) != len(labels)):
            raise ValueError("invalid artifact labels")
        n, bound = len(labels), 2 if algebra == "bool" else 3
        if (not isinstance(a.get("incoming"), list) or len(a["incoming"]) != n
                or any(not isinstance(row, list) or len(row) != w
                       or any(type(x) is not int or not 0 <= x < bound for x in row)
                       for row in a["incoming"])):
            raise ValueError("invalid artifact incoming coefficients")
        for j, row in enumerate(a["incoming"]):
            if any(row[p] for p in range(w) if j - w + p < 0):
                raise ValueError("nonzero coefficient for a negative vertex")
        if (not isinstance(a.get("gates"), list) or len(a["gates"]) != n
                or any(type(x) is not int or x not in (0, 1) for x in a["gates"])):
            raise ValueError("invalid artifact gates")
        if (not isinstance(a.get("editable"), list) or len(a["editable"]) != n
                or any(type(x) is not bool for x in a["editable"])):
            raise ValueError("invalid artifact editable mask")
        if any(not a["editable"][j] and a["gates"][j] != 1 for j in range(n)):
            raise ValueError("an immutable artifact gate was changed")
        def shape(node: Any, lo: int, hi: int) -> None:
            if (not isinstance(node, dict) or type(node.get("lo")) is not int
                    or type(node.get("hi")) is not int
                    or node["lo"] != lo or node["hi"] != hi):
                raise ValueError("invalid tree interval")
            m = node.get("matrix")
            if (not isinstance(m, list) or len(m) != w
                    or any(not isinstance(row, list) or len(row) != w
                           or any(type(x) is not int or not 0 <= x < bound for x in row)
                           for row in m)):
                raise ValueError("invalid matrix card")
            if hi == lo + 1:
                if node.get("left") is not None or node.get("right") is not None:
                    raise ValueError("leaf has children")
            else:
                mid = (lo + hi) // 2
                shape(node.get("left"), lo, mid)
                shape(node.get("right"), mid, hi)
        if n == 1:
            if a.get("tree") is not None:
                raise ValueError("one-vertex artifact must have no product tree")
        else:
            shape(a.get("tree"), 1, n)
        return cls(algebra, w, labels, a["editable"], a["incoming"], a["gates"],
                   a.get("tree"), a.get("construction", {}))

    def _vertex(self, v: Any) -> int:
        v = _integer(v, "vertex")
        if not 0 <= v < self.n:
            raise ValueError(f"vertex {v} is outside 0..{self.n - 1}")
        return v

    def _bool_update(self, node: dict[str, Any], j: int, c: Cost,
                     changed: list[list[int]]) -> None:
        c.address_steps += 1
        if node["hi"] == node["lo"] + 1:
            node["matrix"] = self._leaf(j, c)
        else:
            branch = "left" if j < node["left"]["hi"] else "right"
            self._bool_update(node[branch], j, c, changed)
            c.card_reads += 2
            node["matrix"] = self._mm(node["left"]["matrix"], node["right"]["matrix"], c)
        c.card_writes += 1
        changed.append([node["lo"], node["hi"]])

    def _outer_add(self, matrix: list[list[int]], u: list[int], v: list[int], c: Cost) -> None:
        for i in range(self.width):
            for j in range(self.width):
                c.scalar_reads += 3
                c.muls += 1
                c.adds += 1
                matrix[i][j] = (matrix[i][j] + u[i] * v[j]) % 3
                c.scalar_writes += 1

    def _field_update(self, node: dict[str, Any], j: int, u: list[int], v: list[int],
                      c: Cost, changed: list[list[int]]) -> tuple[list[int], list[int]]:
        c.address_steps += 1
        if node["hi"] > node["lo"] + 1:
            if j < node["left"]["hi"]:
                u, v = self._field_update(node["left"], j, u, v, c, changed)
                c.card_reads += 1
                v, _ = self._row_product(v, node["right"]["matrix"], c)
            else:
                u, v = self._field_update(node["right"], j, u, v, c, changed)
                c.card_reads += 1
                u = self._column_product(node["left"]["matrix"], u, c)
        self._outer_add(node["matrix"], u, v, c)
        c.card_writes += 1
        changed.append([node["lo"], node["hi"]])
        return u, v

    def set_gate(self, vertex: int, value: int) -> dict[str, Any]:
        j = self._vertex(vertex)
        value = _integer(value, "gate value")
        if value not in (0, 1):
            raise ValueError("gate value must be 0 or 1")
        if not self.editable[j]:
            raise ValueError(f"vertex {j} is not an allowed intervention target")
        c = Cost(scalar_reads=2, address_steps=1)
        old = self.gates[j]
        changed: list[list[int]] = []
        if old != value:
            self.gates[j] = value
            c.scalar_writes += 1
            if j > 0:
                assert self.tree is not None
                if self.algebra == "bool":
                    self._bool_update(self.tree, j, c, changed)
                else:
                    delta = (value - old) % 3
                    c.adds += 1
                    u = [(delta * a) % 3 for a in self.incoming[j]]
                    v = [0] * self.width
                    v[-1] = 1
                    c.scalar_reads += self.width
                    c.muls += self.width
                    c.scalar_writes += 2 * self.width + 1
                    self._field_update(self.tree, j, u, v, c, changed)
        return {"op": "set", "vertex": j, "value": value, "old": old,
                "changed": old != value, "changed_intervals": changed, "cost": c.data()}

    def _cover(self, node: dict[str, Any], lo: int, hi: int,
                out: list[dict[str, Any]], c: Cost) -> None:
        c.address_steps += 1
        if hi <= node["lo"] or node["hi"] <= lo:
            return
        if lo <= node["lo"] and node["hi"] <= hi:
            out.append(node)
            return
        self._cover(node["left"], lo, hi, out, c)
        self._cover(node["right"], lo, hi, out, c)

    def _expand(self, node: dict[str, Any], i: int, j: int,
                edges: list[tuple[int, int]], c: Cost) -> None:
        c.card_reads += 1
        c.scalar_reads += 1
        if node["matrix"][i][j] != 1:
            raise ValueError("invalid positive Boolean card during witness extraction")
        if node["hi"] == node["lo"] + 1:
            t = node["lo"]
            if i > 0 and j == i - 1:
                return
            if j != self.width - 1:
                raise ValueError("leaf witness is neither a shift nor a native edge")
            source = t - self.width + i
            c.scalar_reads += 2
            if source < 0 or not self.incoming[t][i] or not self.gates[t]:
                raise ValueError("leaf witness does not denote an enabled native edge")
            edges.append((source, t))
            return
        left, right = node["left"], node["right"]
        c.card_reads += 2
        for k in range(self.width):
            c.scalar_reads += 2
            c.muls += 1
            if left["matrix"][i][k] and right["matrix"][k][j]:
                self._expand(left, i, k, edges, c)
                self._expand(right, k, j, edges, c)
                return
        raise ValueError("positive product card has no Boolean witness pivot")

    def _recurrence_trace(self, a: int, b: int, c: Cost) -> dict[str, Any]:
        if a > b:
            return {"kind": "topological-order", "from": a, "to": b}
        values = [self.gates[a]]
        c.scalar_reads += 1
        c.scalar_writes += 1
        for j in range(a + 1, b + 1):
            total = 0
            for p in range(self.width):
                i = j - self.width + p
                if a <= i < j:
                    c.scalar_reads += 2
                    c.muls += 1
                    c.adds += 1
                    total = self.add(total, self.mul(self.incoming[j][p], values[i - a]))
            c.scalar_reads += 1
            c.muls += 1
            c.scalar_writes += 1
            values.append(self.mul(self.gates[j], total))
        c.output_items += len(values)
        return {"kind": "native-recurrence", "from": a, "to": b, "values": values}

    def query(self, a: int, b: int, evidence: bool = False) -> dict[str, Any]:
        a, b = self._vertex(a), self._vertex(b)
        if type(evidence) is not bool:
            raise ValueError("evidence must be Boolean")
        c = Cost(address_steps=2, output_items=1)
        cards: list[dict[str, Any]] = []
        predecessors: list[list[int | None]] = []
        if a > b:
            answer = 0
        elif a == b:
            answer = self.gates[a]
            c.scalar_reads += 1
        else:
            assert self.tree is not None
            self._cover(self.tree, a + 1, b + 1, cards, c)
            v = [0] * self.width
            v[-1] = self.gates[a]
            c.scalar_reads += 1
            c.scalar_writes += self.width + 1
            for card in cards:
                c.card_reads += 1
                v, pred = self._row_product(v, card["matrix"], c,
                                           evidence and self.algebra == "bool")
                if evidence and self.algebra == "bool":
                    predecessors.append(pred)
            answer = v[-1]
            c.scalar_reads += 1
        record: dict[str, Any] = {"op": "query", "from": a, "to": b,
                                  "evidence": evidence, "answer": answer,
                                  "range_cards": [[x["lo"], x["hi"]] for x in cards]}
        query_cost = c.data()
        if evidence:
            if self.algebra == "bool" and answer:
                path = [a]
                if a < b:
                    selected: list[tuple[dict[str, Any], int, int]] = []
                    j = self.width - 1
                    for card, pred in reversed(list(zip(cards, predecessors))):
                        i = pred[j]
                        c.scalar_reads += 1
                        if i is None:
                            raise ValueError("Boolean predecessor is missing")
                        selected.append((card, i, j))
                        j = i
                    if j != self.width - 1:
                        raise ValueError("witness starts in an unseeded register")
                    edges: list[tuple[int, int]] = []
                    for card, i, j in reversed(selected):
                        self._expand(card, i, j, edges, c)
                    for i, j in edges:
                        if path[-1] != i:
                            raise ValueError("projected native witness is discontinuous")
                        path.append(j)
                    if path[-1] != b:
                        raise ValueError("projected native witness has the wrong endpoint")
                c.output_items += len(path)
                record["path"] = path
            else:
                record["trace"] = self._recurrence_trace(a, b, c)
        record["query_cost"] = query_cost
        record["evidence_cost"] = {key: value - query_cost[key]
                                   for key, value in c.data().items()}
        record["cost"] = c.data()
        return record


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path: str | Path, value: Any) -> None:
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def execute_workload(artifact: dict[str, Any], workload: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    if not isinstance(workload, list):
        raise ValueError("workload must be a list of operations")
    engine = Engine.from_artifact(artifact)
    records = []
    for operation in workload:
        if not isinstance(operation, dict):
            raise ValueError("each operation must be a dictionary")
        if operation.get("op") == "set":
            records.append(engine.set_gate(operation["vertex"], operation["value"]))
        elif operation.get("op") == "query":
            records.append(engine.query(operation["from"], operation["to"],
                                        operation.get("evidence", False)))
        else:
            raise ValueError(f"unknown operation {operation.get('op')!r}")
    final = engine.to_dict()
    transcript = {"schema": "interventions.operations/1", "records": records}
    return transcript, final
