"""Second finite interpreter and exact verification of unordered subtree counts."""
from __future__ import annotations

from functools import lru_cache
from itertools import combinations, permutations, product
import json
from typing import Any, Callable


class CertificateError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CertificateError(message)


def key(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def integer(value: Any, name: str) -> int:
    require(not isinstance(value, bool), f"{name}: booleans are not integers")
    if isinstance(value, int):
        result = value
    elif isinstance(value, str) and value.isdecimal():
        result = int(value)
    else:
        raise CertificateError(f"{name}: expected a nonnegative integer or decimal string")
    require(result >= 0, f"{name}: negative value")
    return result


def unordered_signature(values: tuple[str, ...]) -> tuple[Any, ...]:
    require(bool(values) and len(values) & (len(values) - 1) == 0,
            "A displayed pair hierarchy has a positive power-of-two leaf count")
    if len(values) == 1:
        return ("leaf", values[0])
    half = len(values) // 2
    a, b = unordered_signature(values[:half]), unordered_signature(values[half:])
    return ("pair",) + tuple(sorted((a, b), key=repr))


@lru_cache(maxsize=None)
def all_switch_outputs(values: tuple[str, ...]) -> frozenset[tuple[str, ...]]:
    """Independent exhaustive semantics; no type interning or rank recurrence."""
    if len(values) == 1:
        return frozenset({values})
    half = len(values) // 2
    left = all_switch_outputs(values[:half])
    right = all_switch_outputs(values[half:])
    result = set()
    for a in left:
        for b in right:
            result.add(a + b)
            result.add(b + a)
    return frozenset(result)


def check_chart(certificate: dict[str, Any]) -> dict[str, Any]:
    require(isinstance(certificate, dict), "A chart certificate must be a JSON object")
    raw_values = certificate.get("values")
    require(isinstance(raw_values, list), "A chart needs its native leaf values")
    values = tuple(map(key, raw_values))
    expected_signature = unordered_signature(values)
    types = certificate.get("types")
    require(isinstance(types, list) and bool(types), "A chart needs a nonempty type DAG")
    signatures: list[tuple[Any, ...]] = []
    counts: list[int] = []
    widths: list[int] = []
    for index, node in enumerate(types):
        require(isinstance(node, dict), f"Type {index} is not a record")
        kind = node.get("kind")
        if kind == "leaf":
            require("label" in node, f"Leaf type {index} has no label")
            signature = ("leaf", key(node["label"]))
            count, width = 1, 1
        elif kind == "pair":
            children = node.get("children")
            require(isinstance(children, list) and len(children) == 2,
                    f"Pair type {index} needs two child IDs")
            a, b = (integer(child, f"Type {index} child") for child in children)
            require(a < index and b < index, f"Type {index} is not topologically ordered")
            require(a <= b, f"Type {index} child IDs are not in intern order")
            require(widths[a] == widths[b], f"Type {index} does not have equal-height children")
            signature = ("pair",) + tuple(sorted((signatures[a], signatures[b]), key=repr))
            count = counts[a] * counts[b] * (1 if a == b else 2)
            width = widths[a] + widths[b]
        else:
            raise CertificateError(f"Unsupported type kind {kind!r}")
        require(signature not in signatures, f"Type {index} repeats an interned unordered signature")
        require(integer(node.get("count"), f"Type {index} count") == count,
                f"Type {index} count recurrence is false")
        signatures.append(signature)
        counts.append(count)
        widths.append(width)
    root = integer(certificate.get("root"), "Root ID")
    require(root < len(types), "Root ID is out of range")
    require(signatures[root] == expected_signature, "Root type does not describe the native values")
    count = counts[root]
    require(integer(certificate.get("count"), "Chart count") == count, "Chart total count is false")
    require(integer(certificate.get("bits"), "Chart bits") == (count - 1).bit_length(),
            "Fixed-width bit count is false")
    reached: set[int] = set()
    def visit(index: int) -> None:
        if index in reached:
            return
        reached.add(index)
        if types[index]["kind"] == "pair":
            for child in types[index]["children"]:
                visit(child)
    visit(root)
    require(reached == set(range(len(types))), "Type DAG has unused retained records")

    def rank(index: int, displayed: tuple[str, ...]) -> int:
        require(len(displayed) == widths[index], "Selected native value has the wrong size")
        node = types[index]
        if node["kind"] == "leaf":
            require(displayed == (key(node["label"]),), "Selected leaf is outside its type orbit")
            return 0
        a, b = node["children"]
        half = len(displayed) // 2
        left, right = displayed[:half], displayed[half:]
        ls, rs = unordered_signature(left), unordered_signature(right)
        if a == b:
            require(ls == rs == signatures[a], "Equal child types do not match selected children")
            return rank(a, left) * counts[a] + rank(a, right)
        if ls == signatures[a] and rs == signatures[b]:
            orientation, of_a, of_b = 0, left, right
        elif ls == signatures[b] and rs == signatures[a]:
            orientation, of_a, of_b = 1, right, left
        else:
            raise CertificateError("Selected partner is outside the inferred switch orbit")
        return orientation * counts[a] * counts[b] + rank(a, of_a) * counts[b] + rank(b, of_b)

    def unrank(index: int, value: int) -> tuple[str, ...]:
        require(0 <= value < counts[index], "Rank is out of range")
        node = types[index]
        if node["kind"] == "leaf":
            return (key(node["label"]),)
        a, b = node["children"]
        if a == b:
            ra, rb = divmod(value, counts[a])
            return unrank(a, ra) + unrank(a, rb)
        orientation, remainder = divmod(value, counts[a] * counts[b])
        ra, rb = divmod(remainder, counts[b])
        av, bv = unrank(a, ra), unrank(b, rb)
        return av + bv if orientation == 0 else bv + av

    selected = certificate.get("selected")
    require(isinstance(selected, dict) and isinstance(selected.get("values"), list),
            "A chart needs the actual selected partner")
    selected_values = tuple(map(key, selected["values"]))
    selected_rank = integer(selected.get("rank"), "Selected rank")
    require(selected_rank < count, "Selected rank is out of range")
    require(rank(root, selected_values) == selected_rank, "Selected rank disagrees with the native partner")
    require(unrank(root, selected_rank) == selected_values, "Selected rank does not recover the native partner")
    exhaustive = len(values) <= 8
    checked = 0
    if exhaustive:
        orbit = all_switch_outputs(values)
        require(len(orbit) == count, "Count disagrees with exhaustive native switch semantics")
        require({rank(root, x) for x in orbit} == set(range(count)), "Ranks are not a bijection on the native orbit")
        for r in range(count):
            decoded = unrank(root, r)
            require(decoded in orbit and rank(root, decoded) == r, "Rank decoding fails")
        checked = count
    else:
        samples = {0, count - 1, selected_rank, count // 2, count // 3, (2 * count) // 3}
        for r in samples:
            decoded = unrank(root, r)
            require(unordered_signature(decoded) == expected_signature and rank(root, decoded) == r,
                    "A sampled large-chart rank is invalid")
        checked = len(samples)
    return {"leaves": len(values), "types": len(types), "count": str(count),
            "bits": (count - 1).bit_length(), "exhaustive": exhaustive,
            "ranks_checked": checked}


class IndependentNative:
    """Independent finite semantics for the delivered JSON constructor DSL.

    Native tagged tuples here are private to this checker. No class, action,
    compiler table, or search result is imported from the producer.
    """
    def __init__(self, data: dict[str, Any]):
        require(isinstance(data, dict), "Native description must be a JSON record")
        kind = data.get("kind")
        if kind == "iterate":
            height = integer(data.get("height"), "Iteration height")
            expanded: dict[str, Any] = {"kind": "atom"}
            for _ in range(height):
                expanded = {"kind": "triple", "args": [expanded], "mode": data.get("mode", "majority")}
            data, kind = expanded, expanded["kind"]
        arities = {"atom": 0, "power": 1, "blocks": 1, "triple": 1,
                   "multiset": 0, "product": 2, "sum": 2}
        require(kind in arities, f"Unknown native constructor {kind!r}")
        args = data.get("args", [])
        require(isinstance(args, list) and len(args) == arities[kind], "Incorrect native constructor arity")
        self.kind = kind
        self.args = tuple(IndependentNative(x) for x in args)
        self.degree = integer(data.get("degree", 0), "Native degree")
        self.mode = data.get("mode", "majority")
        require(self.mode in {"majority", "mixed", "reverse"}, "Invalid native triple law")
        self.palette = tuple((row["color"], tuple(row["permutation"])) for row in data.get("palette", []))
        if kind == "multiset":
            require(self.degree >= 3 and bool(self.palette), "Multiset primitive needs k>=3 and colors")
            require(len({c for c, _ in self.palette}) == len(self.palette), "Multiset color tags repeat")
            require(all(len(p) == self.degree and set(p) == set(range(self.degree)) for _, p in self.palette),
                    "Invalid output-to-input permutation vector")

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

    @staticmethod
    def block_form(row: tuple[Any, ...]) -> frozenset[Any]:
        labels = dict.fromkeys(row)
        return frozenset((frozenset(i for i, value in enumerate(row) if value == label), label)
                         for label in labels)

    def position_values(self, item: Any) -> tuple[Any, ...]:
        if self.kind == "power":
            return item
        require(self.kind == "blocks", "Positional policy requires a record or its named blocks")
        positions = {p: label for block, label in item for p in block}
        require(set(positions) == set(range(self.degree)), "Native block partition is incomplete")
        return tuple(positions[p] for p in range(self.degree))

    def items(self, labels: tuple[int, ...]) -> tuple[Any, ...]:
        if self.kind == "atom":
            return labels
        if self.kind in {"power", "blocks"}:
            rows = tuple(product(self.args[0].items(labels), repeat=self.degree))
            return rows if self.kind == "power" else tuple(self.block_form(row) for row in rows)
        if self.kind == "triple":
            entries = self.args[0].items(labels)
            return (tuple(("one", x) for x in entries)
                    + tuple(("pair", x, y) for x in entries for y in entries if x != y)
                    + tuple(("triple", color, frozenset(triple))
                            for triple in combinations(entries, 3) for color in ("red", "blue")))
        if self.kind == "multiset":
            k, d = self.degree, self.bound
            result = [("support", frozenset(s)) for size in range(1, min(k, len(labels)) + 1)
                      for s in combinations(labels, size)]
            result.extend(("word", tuple(s)) for s in permutations(labels, k))
            for size in range(k + 1, min(d, len(labels)) + 1):
                for support in combinations(labels, size):
                    for cuts in combinations(range(1, d), size - 1):
                        endpoints = (0,) + cuts + (d,)
                        weights = tuple(endpoints[j + 1] - endpoints[j] for j in range(size))
                        result.extend(("bag", c, frozenset(zip(support, weights))) for c, _ in self.palette)
            return tuple(result)
        if self.kind == "product":
            return tuple(product(self.args[0].items(labels), self.args[1].items(labels)))
        return tuple((i, x) for i, a in enumerate(self.args) for x in a.items(labels))

    def support(self, item: Any) -> frozenset[int]:
        if self.kind == "atom":
            return frozenset({item})
        if self.kind == "multiset":
            return (frozenset(x for x, _ in item[2]) if item[0] == "bag"
                    else frozenset(item[1]))
        if self.kind in {"power", "blocks"}:
            entries = self.position_values(item)
        elif self.kind == "triple":
            entries = ((item[1],) if item[0] == "one" else item[1:] if item[0] == "pair" else item[2])
        elif self.kind == "product":
            return self.args[0].support(item[0]) | self.args[1].support(item[1])
        else:
            return self.args[item[0]].support(item[1])
        result: frozenset[int] = frozenset()
        for x in entries:
            result |= self.args[0].support(x)
        return result

    def act(self, item: Any, f: tuple[int, ...]) -> Any:
        if self.kind == "atom":
            return f[item]
        if self.kind in {"power", "blocks"}:
            row = tuple(self.args[0].act(x, f) for x in self.position_values(item))
            return row if self.kind == "power" else self.block_form(row)
        if self.kind == "triple":
            child = self.args[0]
            if item[0] == "one":
                return ("one", child.act(item[1], f))
            if item[0] == "pair":
                a, b = (child.act(x, f) for x in item[1:])
                return ("one", a) if a == b else ("pair", a, b)
            multiplicities = {}
            for x in item[2]:
                y = child.act(x, f)
                multiplicities[y] = multiplicities.get(y, 0) + 1
            if len(multiplicities) == 1:
                return ("one", next(iter(multiplicities)))
            if len(multiplicities) == 3:
                return ("triple", item[1], frozenset(multiplicities))
            repeated = next(x for x, weight in multiplicities.items() if weight == 2)
            single = next(x for x, weight in multiplicities.items() if weight == 1)
            return (("pair", single, repeated) if self.mode == "reverse" or (self.mode == "mixed" and item[1] == "blue")
                    else ("pair", repeated, single))
        if self.kind == "multiset":
            if item[0] == "support":
                return ("support", frozenset(f[x] for x in item[1]))
            if item[0] == "word":
                values = tuple(f[x] for x in item[1])
                return ("word", values) if len(set(values)) == self.degree else ("support", frozenset(values))
            multiplicities = {}
            for x, weight in item[2]:
                multiplicities[f[x]] = multiplicities.get(f[x], 0) + weight
            if len(multiplicities) > self.degree:
                return ("bag", item[1], frozenset(multiplicities.items()))
            if len(multiplicities) == self.degree and set(multiplicities.values()) == set(range(1, self.degree + 1)):
                values = tuple(x for x, _ in sorted(multiplicities.items(), key=lambda p: p[1]))
                permutation = dict(self.palette)[item[1]]
                return ("word", tuple(values[i] for i in permutation))
            return ("support", frozenset(multiplicities))
        if self.kind == "product":
            return (self.args[0].act(item[0], f), self.args[1].act(item[1], f))
        return (item[0], self.args[item[0]].act(item[1], f))

    def preserved_type(self, item: Any) -> Any:
        if self.kind == "atom":
            return ("label",)
        if self.kind == "multiset":
            return ((("colored_multiset", item[1]) if item[0] == "bag"
                     else ("ordered_k_tuple",) if item[0] == "word" else ("unordered_support",)),)
        if self.kind in {"power", "blocks"}:
            return ("named_positions", tuple(self.args[0].preserved_type(x) for x in self.position_values(item)))
        if self.kind == "triple":
            if item[0] == "one":
                return ("singleton", self.args[0].preserved_type(item[1]))
            entries = item[1:] if item[0] == "pair" else item[2]
            types = tuple(sorted((self.args[0].preserved_type(x) for x in entries), key=repr))
            return ("pair", types) if item[0] == "pair" else ("triple", item[1], types)
        if self.kind == "product":
            return ("product", tuple(a.preserved_type(x) for a, x in zip(self.args, item)))
        return ("sum", item[0], self.args[item[0]].preserved_type(item[1]))


def check_generic_alignment(report: dict[str, Any]) -> dict[str, Any]:
    """Recompute finite synthesis, including exhaustive nonexistence checking."""
    specification = report.get("native_input", {})
    left = IndependentNative(specification.get("left"))
    right = IndependentNative(specification.get("right"))
    require(report.get("support_bounds") == {"left": left.bound, "right": right.bound},
            "Generic native support bounds disagree with the input expressions")
    bound = max(left.bound, right.bound)
    ls, rs = [], []
    for n in range(bound + 1):
        labels, full = tuple(range(n)), frozenset(range(n))
        ls.append(tuple(x for x in left.items(labels) if left.support(x) == full))
        rs.append(tuple(x for x in right.items(labels) if right.support(x) == full))
    evidence = report.get("alignment")
    require(isinstance(evidence, dict), "Missing generic alignment output")
    sizes = [[len(a), len(b)] for a, b in zip(ls, rs)]
    require(evidence.get("shape_sizes") == sizes, "Generic native shape counts are incorrect")
    if any(a != b for a, b in sizes):
        require(evidence.get("solutions") == [] and evidence.get("failure") == "different full-support shape cardinalities",
                "Incorrect size-obstruction report")
        return {"support_bound": bound, "shape_sizes": sizes, "solutions": 0, "checked_map_tables": 0}
    li = [{x: i for i, x in enumerate(row)} for row in ls]
    ri = [{x: i for i, x in enumerate(row)} for row in rs]
    maps = []
    for n in range(bound + 1):
        for m in range(n + 1):
            for f in product(range(m), repeat=n):
                if set(f) != set(range(m)):
                    continue
                fl = tuple(li[m][left.act(x, f)] for x in ls[n])
                fr = tuple(ri[m][right.act(x, f)] for x in rs[n])
                maps.append((n, m, fl, fr))
    type_policy = specification.get("preserve_colors", False)
    positional = specification.get("preserve_positions", False)
    if positional:
        require(left.kind in {"power", "blocks"} and right.kind in {"power", "blocks"}
                and left.degree == right.degree, "Position policy needs matching named record positions")
    candidates = []
    for n, row in enumerate(ls):
        accepted = []
        for p in permutations(range(len(row))):
            if type_policy and any(left.preserved_type(x) != right.preserved_type(rs[n][p[i]]) for i, x in enumerate(row)):
                continue
            if positional and any(left.position_values(x) != right.position_values(rs[n][p[i]]) for i, x in enumerate(row)):
                continue
            if all(all(p[fl[i]] == fr[p[i]] for i in range(len(row)))
                   for source, target, fl, fr in maps if source == target == n):
                accepted.append(p)
        candidates.append(accepted)
    require(evidence.get("equivariant_candidates") == [len(c) for c in candidates],
            "Generic equivariant candidate counts are false")
    require(evidence.get("surjection_tables") == len(maps), "Generic map-table count is false")
    solutions = []
    def extend(chosen: tuple[tuple[int, ...], ...]) -> None:
        n = len(chosen)
        if n > bound:
            solutions.append(tuple(chosen))
            return
        for p in candidates[n]:
            if all(all(chosen[m][fl[i]] == fr[p[i]] for i in range(len(p)))
                   for source, m, fl, fr in maps if source == n and m < n):
                extend(chosen + (p,))
    extend(())
    supplied_solutions = evidence.get("solutions")
    require(isinstance(supplied_solutions, list), "Generic solutions must be a list")
    for candidate in supplied_solutions:
        require(isinstance(candidate, list) and len(candidate) == bound + 1,
                "Generic bijection must specify every support size")
        for n, permutation in enumerate(candidate):
            require(isinstance(permutation, list) and len(permutation) == len(ls[n])
                    and all(type(i) is int for i in permutation)
                    and set(permutation) == set(range(len(rs[n]))),
                    "Generic candidate is not a complete native-shape bijection")
    frozen = [tuple(tuple(p) for p in candidate) for candidate in supplied_solutions]
    require(len(frozen) == len(set(frozen)) and set(frozen) == set(solutions),
            "Generic synthesis omitted, invented, or repeated a natural bijection")
    require(evidence.get("failure") == (None if solutions else "incompatible identification squares"),
            "Generic success/failure annotation is false")
    return {"support_bound": bound, "shape_sizes": sizes, "solutions": len(solutions),
            "checked_map_tables": len(maps), "equivariant_candidates": [len(c) for c in candidates]}
