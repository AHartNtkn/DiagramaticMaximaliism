"""Full-support shapes and a factored chart for synchronized binary partners."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, permutations, product
from typing import Any, Callable, Hashable, Iterable
from constructors import Bag, One, Pair, Support, Triple, Word, kernel_blocks, multiset_map, recover_record, t_map


@dataclass(frozen=True)
class Native:
    """An effective finite-support constructor expression.

    kind: atom, power, blocks, triple, multiset, product, or sum.
    power/blocks use degree named positions. triple uses one of the three
    native collision profiles. Products and sums have two arguments.
    """
    kind: str
    args: tuple[Native, ...] = ()
    degree: int = 0
    mode: str = "majority"
    palette: tuple[tuple[str, tuple[int, ...]], ...] = ()

    def __post_init__(self) -> None:
        arities = {"atom": 0, "power": 1, "blocks": 1, "triple": 1,
                   "multiset": 0, "product": 2, "sum": 2}
        if self.kind not in arities or len(self.args) != arities[self.kind]:
            raise ValueError("Invalid native constructor or arity")
        if self.kind in {"power", "blocks"} and self.degree < 0:
            raise ValueError("A finite degree must be nonnegative")
        if self.mode not in {"majority", "mixed", "reverse"}:
            raise ValueError("Invalid triple collision profile")
        if self.kind == "multiset":
            if self.degree < 3 or not self.palette or len({c for c, _ in self.palette}) != len(self.palette):
                raise ValueError("Multiset primitive requires k >= 3 and distinct color tags")
            if any(set(p) != set(range(self.degree)) or len(p) != self.degree for _, p in self.palette):
                raise ValueError("Every multiset color needs a permutation of k roles")

    @classmethod
    def parse(cls, data: dict[str, Any]) -> Native:
        kind = data["kind"]
        if kind == "iterate":
            height = data["height"]
            if not isinstance(height, int) or height < 0:
                raise ValueError("Iteration height must be a nonnegative integer")
            ans = cls("atom")
            for _ in range(height):
                ans = cls("triple", (ans,), mode=data.get("mode", "majority"))
            return ans
        args = tuple(cls.parse(x) for x in data.get("args", []))
        palette = tuple((entry["color"], tuple(entry["permutation"])) for entry in data.get("palette", []))
        return cls(kind, args, data.get("degree", 0), data.get("mode", "majority"), palette)

    @property
    def bound(self) -> int:
        if self.kind == "atom":
            return 1
        if self.kind == "multiset":
            return self.degree * (self.degree + 1) // 2
        if self.kind in {"power", "blocks"}:
            return self.degree * self.args[0].bound
        if self.kind == "triple":
            return 3 * self.args[0].bound
        if self.kind == "product":
            return sum(a.bound for a in self.args)
        return max(a.bound for a in self.args)

    def items(self, labels: tuple[Hashable, ...]) -> tuple[Any, ...]:
        if self.kind == "atom":
            return labels
        if self.kind == "multiset":
            k, d = self.degree, self.bound
            result: list[Any] = []
            for size in range(1, min(k, len(labels)) + 1):
                result.extend(Support(frozenset(s)) for s in combinations(labels, size))
            result.extend(Word(tuple(t)) for t in permutations(labels, k))
            for size in range(k + 1, min(d, len(labels)) + 1):
                for support in combinations(labels, size):
                    for cuts in combinations(range(1, d), size - 1):
                        endpoints = (0,) + cuts + (d,)
                        weights = tuple(endpoints[i + 1] - endpoints[i] for i in range(size))
                        result.extend(Bag(c, frozenset(zip(support, weights))) for c, _ in self.palette)
            return tuple(result)
        if self.kind in {"power", "blocks"}:
            rows = product(self.args[0].items(labels), repeat=self.degree)
            return tuple(rows) if self.kind == "power" else tuple(kernel_blocks(r) for r in rows)
        if self.kind == "triple":
            a = self.args[0].items(labels)
            return (tuple(One(x) for x in a)
                    + tuple(Pair(x, y) for x in a for y in a if x != y)
                    + tuple(Triple(c, frozenset(t))
                            for t in combinations(a, 3) for c in ("red", "blue")))
        if self.kind == "product":
            return tuple(product(self.args[0].items(labels), self.args[1].items(labels)))
        return tuple((i, x) for i, a in enumerate(self.args) for x in a.items(labels))

    def act(self, item: Any, f: Callable[[Hashable], Hashable]) -> Any:
        if self.kind == "atom":
            return f(item)
        if self.kind == "multiset":
            return multiset_map(item, f, self.degree, dict(self.palette))
        if self.kind == "power":
            return tuple(self.args[0].act(x, f) for x in item)
        if self.kind == "blocks":
            row = recover_record(item, self.degree)
            return kernel_blocks(tuple(self.args[0].act(x, f) for x in row))
        if self.kind == "triple":
            return t_map(item, lambda x: self.args[0].act(x, f), self.mode)
        if self.kind == "product":
            return tuple(a.act(x, f) for a, x in zip(self.args, item))
        i, x = item
        return i, self.args[i].act(x, f)

    def support(self, item: Any) -> frozenset[Hashable]:
        if self.kind == "atom":
            return frozenset((item,))
        if self.kind == "multiset":
            if isinstance(item, Bag):
                return frozenset(label for label, _ in item.weights)
            if isinstance(item, Word):
                return frozenset(item.entries)
            return item.labels
        if self.kind == "power":
            children = item
        elif self.kind == "blocks":
            children = tuple(label for _, label in item)
        elif self.kind == "triple":
            children = ((item.label,) if isinstance(item, One) else
                        (item.first, item.second) if isinstance(item, Pair) else item.labels)
        elif self.kind == "product":
            return frozenset().union(*(a.support(x) for a, x in zip(self.args, item)))
        else:
            i, x = item
            return self.args[i].support(x)
        return frozenset().union(*(self.args[0].support(x) for x in children))

    def type_signature(self, item: Any) -> Any:
        """Declared constructor/color types, excluding arbitrary label names.

        Ordered pair branches may be exchanged by a reader, so their type
        signatures form a multiset here. Named power positions remain named.
        This is a structural preservation policy, not a cross-item pair table.
        """
        if self.kind == "atom":
            return ("label",)
        if self.kind == "multiset":
            return (default_types(item),)
        if self.kind in {"power", "blocks"}:
            row = item if self.kind == "power" else recover_record(item, self.degree)
            return ("named_positions", tuple(self.args[0].type_signature(x) for x in row))
        if self.kind == "triple":
            inner = self.args[0]
            if isinstance(item, One):
                return ("singleton", inner.type_signature(item.label))
            children = (item.first, item.second) if isinstance(item, Pair) else tuple(item.labels)
            # These are signatures of fixed named constructor tags, not labels.
            signatures = tuple(sorted((inner.type_signature(x) for x in children), key=repr))
            return (("pair", signatures) if isinstance(item, Pair)
                    else ("triple", item.color, signatures))
        if self.kind == "product":
            return ("product", tuple(a.type_signature(x) for a, x in zip(self.args, item)))
        i, x = item
        return ("sum", i, self.args[i].type_signature(x))


def surjections(n: int, m: int) -> Iterable[tuple[int, ...]]:
    if m > n:
        return
    for f in product(range(m), repeat=n):
        if len(set(f)) == m:
            yield f


def default_types(item: Any) -> Any:
    """Only genuine explicit triple colors are mandatory in the base test."""
    if isinstance(item, Triple):
        return "triple", item.color
    if isinstance(item, Pair):
        return "pair"
    if isinstance(item, One):
        return "singleton"
    if isinstance(item, Bag):
        return "colored_multiset", item.color
    if isinstance(item, Word):
        return "ordered_k_tuple"
    if isinstance(item, Support):
        return "unordered_support"
    return "unrestricted"


def finite_alignment(left: Native, right: Native,
                     preserve_types: bool = False,
                     preserve_positions: bool = False) -> dict[str, Any]:
    """Complete baseline on the compiled support tables.

    Enumerates equivariant candidate bijections, then requires every surjection
    square. Compilation and search are intentionally charged, with no polynomial
    claim. This works for the finite DSL; large expressions can be expensive.
    """
    bound = max(left.bound, right.bound)
    lhs: list[tuple[Any, ...]] = []
    rhs: list[tuple[Any, ...]] = []
    for n in range(bound + 1):
        labels = tuple(range(n))
        support = frozenset(labels)
        lhs.append(tuple(x for x in left.items(labels) if left.support(x) == support))
        rhs.append(tuple(x for x in right.items(labels) if right.support(x) == support))
    sizes = [(len(a), len(b)) for a, b in zip(lhs, rhs)]
    if any(a != b for a, b in sizes):
        return {"solutions": [], "shape_sizes": sizes,
                "failure": "different full-support shape cardinalities"}
    li = [{a: i for i, a in enumerate(row)} for row in lhs]
    ri = [{a: i for i, a in enumerate(row)} for row in rhs]
    operations: dict[tuple[int, int, tuple[int, ...]], tuple[tuple[int, ...], tuple[int, ...]]] = {}
    for n in range(bound + 1):
        for m in range(n + 1):
            for f in surjections(n, m):
                fl = tuple(li[m][left.act(a, f.__getitem__)] for a in lhs[n])
                fr = tuple(ri[m][right.act(a, f.__getitem__)] for a in rhs[n])
                operations[n, m, f] = fl, fr
    candidates: list[list[tuple[int, ...]]] = []
    for n in range(bound + 1):
        valid = []
        for p in permutations(range(len(rhs[n]))):
            if preserve_types and any(left.type_signature(lhs[n][i]) != right.type_signature(rhs[n][j])
                                      for i, j in enumerate(p)):
                continue
            if preserve_positions:
                if left.kind not in {"power", "blocks"} or right.kind not in {"power", "blocks"} or left.degree != right.degree:
                    raise ValueError("Named-position preservation requires matching finite position sets")
                def row(native: Native, item: Any) -> tuple[Any, ...]:
                    return item if native.kind == "power" else recover_record(item, native.degree)
                if any(row(left, lhs[n][i]) != row(right, rhs[n][j]) for i, j in enumerate(p)):
                    continue
            if all(all(p[fl[i]] == fr[p[i]] for i in range(len(p)))
                   for (a, b, _), (fl, fr) in operations.items() if a == b == n):
                valid.append(p)
        candidates.append(valid)
    solutions: list[list[list[int]]] = []

    def search(chosen: list[tuple[int, ...]]) -> None:
        n = len(chosen)
        if n == bound + 1:
            solutions.append([list(p) for p in chosen])
            return
        for p in candidates[n]:
            if all(all(chosen[m][fl[i]] == fr[p[i]] for i in range(len(p)))
                   for (a, m, _), (fl, fr) in operations.items() if a == n and m < n):
                search(chosen + [p])

    search([])
    return {"shape_sizes": sizes, "surjection_tables": len(operations),
            "equivariant_candidates": [len(x) for x in candidates],
            "solutions": solutions,
            "failure": None if solutions else "incompatible identification squares"}


def infer_binary_switches(source_mode: str, target_mode: str) -> dict[str, Any]:
    """Infer local role effects by running both native laws on fresh tokens."""
    mapping = ("u", "u", "v")
    inferred: dict[str, int] = {}
    evidence = []
    for color in ("red", "blue"):
        origin = Triple(color, frozenset(range(3)))
        a = t_map(origin, mapping.__getitem__, source_mode)
        b = t_map(origin, mapping.__getitem__, target_mode)
        if not isinstance(a, Pair) or not isinstance(b, Pair):
            raise ValueError("The native law does not emit two surviving roles")
        if (a.first, a.second) == (b.first, b.second):
            bit = 0
        elif (a.first, a.second) == (b.second, b.first):
            bit = 1
        else:
            raise ValueError("The native law is outside the binary role class")
        inferred[color] = bit
        evidence.append({"color": color, "source": [a.first, a.second],
                         "target": [b.first, b.second], "switch": bit})
    return {"source_mode": source_mode, "target_mode": target_mode,
            "inferred": inferred, "evidence": evidence,
            "independent_local_switch": set(inferred.values()) == {0, 1}}


class FiniteReader:
    """Lift a checked finite support solution to actual native items.

    Any enumeration of the support gives the same result, because every
    permutation square is validated. No order on labels is required.
    """
    def __init__(self, left: Native, right: Native, solution: list[list[int]]):
        self.left, self.right = left, right
        bound = max(left.bound, right.bound)
        self.left_rows = [tuple(a for a in left.items(tuple(range(n)))
                                if left.support(a) == frozenset(range(n)))
                          for n in range(bound + 1)]
        self.right_rows = [tuple(a for a in right.items(tuple(range(n)))
                                 if right.support(a) == frozenset(range(n)))
                           for n in range(bound + 1)]
        if len(solution) != bound + 1:
            raise ValueError("Solution does not cover every support size")
        self.solution = tuple(tuple(p) for p in solution)
        self.inverse = []
        for n, p in enumerate(self.solution):
            if len(p) != len(self.left_rows[n]) or sorted(p) != list(range(len(self.right_rows[n]))):
                raise ValueError("A shape map is not a bijection")
            inverse = [0] * len(p)
            for i, j in enumerate(p):
                inverse[j] = i
            self.inverse.append(tuple(inverse))
        for n in range(bound + 1):
            for m in range(n + 1):
                for q in surjections(n, m):
                    for i, a in enumerate(self.left_rows[n]):
                        image_index = self.left_rows[m].index(left.act(a, q.__getitem__))
                        demanded = self.right_rows[m][self.solution[m][image_index]]
                        actual = right.act(self.right_rows[n][self.solution[n][i]], q.__getitem__)
                        if actual != demanded:
                            raise ValueError("A naturality square fails")

    def _read(self, item: Any, reverse: bool) -> Any:
        source, target = (self.right, self.left) if reverse else (self.left, self.right)
        source_rows, target_rows = ((self.right_rows, self.left_rows) if reverse
                                    else (self.left_rows, self.right_rows))
        maps = self.inverse if reverse else self.solution
        # This is an arbitrary support chart, not a sorting-based pairing.
        labels = tuple(source.support(item))
        chart = {label: i for i, label in enumerate(labels)}
        shape = source.act(item, chart.__getitem__)
        n = len(labels)
        source_index = source_rows[n].index(shape)
        matched = target_rows[n][maps[n][source_index]]
        return target.act(matched, labels.__getitem__)

    def forward(self, item: Any) -> Any:
        return self._read(item, False)

    def backward(self, item: Any) -> Any:
        return self._read(item, True)


def full_binary(values: tuple[Hashable, ...]) -> Any:
    """Recover B^h's native singleton/pair term, with exact native equality."""
    if not values or len(values) & (len(values) - 1):
        raise ValueError("A positive power of two leaves is required")
    def go(start: int, size: int) -> Any:
        if size == 1:
            return values[start]
        m = size // 2
        left, right = go(start, m), go(start + m, m)
        return One(left) if left == right else Pair(left, right)
    return go(0, len(values))


def expand_binary(item: Any, height: int) -> tuple[Hashable, ...]:
    if height < 0:
        raise ValueError("Negative binary depth")
    output: list[Hashable] = []
    def go(value: Any, level: int) -> None:
        if level == 0:
            output.append(value)
        elif isinstance(value, One):
            go(value.label, level - 1)
            go(value.label, level - 1)
        elif isinstance(value, Pair):
            go(value.first, level - 1)
            go(value.second, level - 1)
        else:
            raise ValueError("Expected only native singleton/pair constructors")
    go(item, height)
    return tuple(output)


class OrbitChart:
    """A quotient of all binary-tree role assignments by current native equality.

    Node IDs are coding choices in a first-positional-traversal chart. They are
    never chosen by sorting labels. Equal subtree TYPES reuse one codebook;
    the two independently stored output ranks need not be equal.
    """
    def __init__(self, values: tuple[Hashable, ...]):
        if not values or len(values) & (len(values) - 1):
            raise ValueError("A positive power of two leaves is required")
        self.values = values
        self.types: list[dict[str, Any]] = []
        self._intern: dict[Any, int] = {}
        self.root = self._type(values, create=True)
        self.count = self.types[self.root]["count"]
        self.bits = (self.count - 1).bit_length()

    def _scan(self, values: tuple[Hashable, ...], create: bool) -> dict[tuple[int, int], int]:
        result: dict[tuple[int, int], int] = {}

        def go(start: int, size: int) -> int:
            if size == 1:
                key = ("leaf", values[start])
                node = {"kind": "leaf", "label": values[start], "count": 1}
            else:
                m = size // 2
                a, b = go(start, m), go(start + m, m)
                a, b = min(a, b), max(a, b)
                key = ("pair", a, b)
                ca, cb = self.types[a]["count"], self.types[b]["count"]
                node = {"kind": "pair", "children": [a, b],
                        "count": ca * cb * (1 if a == b else 2)}
            if key not in self._intern:
                if not create:
                    raise ValueError("Value is outside this native orbit")
                self._intern[key] = len(self.types)
                self.types.append(node)
            answer = self._intern[key]
            result[start, size] = answer
            return answer

        go(0, len(values))
        return result

    def _type(self, values: tuple[Hashable, ...], create: bool) -> int:
        return self._scan(values, create)[0, len(values)]

    def rank(self, values: tuple[Hashable, ...]) -> int:
        if len(values) != len(self.values):
            raise ValueError("Value is outside this native orbit")
        scanned = self._scan(values, False)
        if scanned[0, len(values)] != self.root:
            raise ValueError("Value is outside this native orbit")

        def go(node_id: int, start: int, size: int) -> int:
            node = self.types[node_id]
            if node["kind"] == "leaf":
                if values[start] != node["label"]:
                    raise ValueError("Wrong leaf label")
                return 0
            a, b = node["children"]
            ca, cb = self.types[a]["count"], self.types[b]["count"]
            m = size // 2
            if a == b:
                return go(a, start, m) * ca + go(a, start + m, m)
            orientation = int(scanned[start, m] != a)
            u, v = (start + m, start) if orientation else (start, start + m)
            return orientation * ca * cb + go(a, u, m) * cb + go(b, v, m)

        return go(self.root, 0, len(values))

    def unrank(self, rank: int) -> tuple[Hashable, ...]:
        if not isinstance(rank, int) or not 0 <= rank < self.count:
            raise ValueError("Rank is outside the retained-state codebook")

        output: list[Hashable] = []

        def go(node_id: int, r: int) -> None:
            node = self.types[node_id]
            if node["kind"] == "leaf":
                output.append(node["label"])
                return
            a, b = node["children"]
            ca, cb = self.types[a]["count"], self.types[b]["count"]
            if a == b:
                i, j = divmod(r, ca)
                go(a, i)
                go(a, j)
                return
            orientation, residual = divmod(r, ca * cb)
            i, j = divmod(residual, cb)
            if orientation:
                go(b, j)
                go(a, i)
            else:
                go(a, i)
                go(b, j)

        go(self.root, rank)
        return tuple(output)

    def transport(self, rank: int, f: Callable[[Hashable], Hashable]) -> tuple[OrbitChart, int]:
        source = tuple(map(f, self.values))
        target = tuple(map(f, self.unrank(rank)))
        changed = OrbitChart(source)
        return changed, changed.rank(target)

    def realizing_colors(self, partner):
        """Choose local merger colors that realize the selected whole partner."""
        src = self._scan(self.values, create=False)
        dst = self._scan(partner, create=False)
        colors = {}

        def visit(i, j, width, path):
            if width == 1:
                return
            half = width // 2
            swapped = src[i, half] != dst[j, half]
            colors[path] = "blue" if swapped else "red"
            left, right = (j + half, j) if swapped else (j, j + half)
            visit(i, left, half, path + "0")
            visit(i + half, right, half, path + "1")

        visit(0, 0, len(self.values), "")
        return colors

    def exchange(self, rank: int) -> tuple[OrbitChart, int]:
        """Show the partner and retain enough to return to this native source.

        The displayed-side chart is reconstructed, so the reverse reader needs
        no hidden ordering of labels and no copy of the previous chart.
        """
        partner_chart = OrbitChart(self.unrank(rank))
        return partner_chart, partner_chart.rank(self.values)

    def certificate(self, selected: tuple[Hashable, ...] | None = None) -> dict[str, Any]:
        target = self.values if selected is None else selected
        return {"values": list(self.values),
                "types": [dict(node, count=str(node["count"])) for node in self.types],
                "root": self.root, "count": str(self.count), "bits": self.bits,
                "selected": {"values": list(target), "rank": str(self.rank(target))}}
