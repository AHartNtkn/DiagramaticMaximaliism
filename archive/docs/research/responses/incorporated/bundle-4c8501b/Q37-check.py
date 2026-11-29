#!/usr/bin/env python3
"""Finite checks for Q37-resolution.md. Python 3.10+, standard library only.

Run: python3 Q37-check.py

A triple (u, v, w) denotes the pair ([x(u)y(v)], w).  The only left
commutations are x_i y_j = y_j x_i, so equality and multiplication of
these triples are coordinatewise equality and concatenation.

This program checks the explicit finite construction.  The unbounded
undecidability argument is the proof in Q37-resolution.md.
"""

from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import product

Triple = tuple[str, str, str]
Tile = tuple[str, str]
ONE: Triple = ("", "", "")
BLOCK = "d" * 6 + "#"


def multiply(left: Triple, right: Triple) -> Triple:
    return tuple(a + b for a, b in zip(left, right))


def inequality_edges() -> tuple[tuple[int, str, str, int], ...]:
    edges = []
    for bit in "01":
        pending = 1 + int(bit)
        opposite = str(1 - int(bit))
        edges.extend([
            (0, bit, "", pending),
            (pending, "", bit, 0),
            (pending, "", opposite, 3),
            (3, bit, "", 3),
            (3, "", bit, 3),
            (0, bit, "", 4),
            (4, bit, "", 4),
            (0, "", bit, 5),
            (5, "", bit, 5),
        ])
    return tuple(edges)


EDGES = inequality_edges()
G: tuple[Triple, ...] = (
    (("", "", "s"),)
    + tuple((a, b, "d" * (6 - p) + "#" + "d" * q)
            for p, a, b, q in EDGES)
    + tuple(("", "", "d" * (6 - f) + "e") for f in (3, 4, 5))
)
# ASCII A, T, B are the right letters alpha, tau, beta in the proof.
H = G + (("", "", "A"), ("", "", "T"), ("", "", "B"))


@dataclass(frozen=True)
class Edge:
    source: int
    label: Triple
    target: int


class Automaton:
    def __init__(self, edges: tuple[Edge, ...], final: frozenset[int]):
        self.final = final
        self.outgoing: dict[int, list[Edge]] = {}
        for edge in edges:
            self.outgoing.setdefault(edge.source, []).append(edge)

    @lru_cache(maxsize=None)
    def accepts(self, value: Triple) -> bool:
        end = tuple(map(len, value))
        initial = (0, 0, 0, 0)
        queue = deque([initial])
        seen = {initial}
        while queue:
            state, i, j, k = queue.popleft()
            positions = (i, j, k)
            if positions == end and state in self.final:
                return True
            for edge in self.outgoing.get(state, ()):
                if all(word.startswith(label, position)
                       for word, label, position
                       in zip(value, edge.label, positions)):
                    target = (edge.target,) + tuple(
                        position + len(label)
                        for position, label in zip(positions, edge.label)
                    )
                    if target not in seen:
                        seen.add(target)
                        queue.append(target)
        return False


def finite_star(generators: tuple[Triple, ...]) -> Automaton:
    return Automaton(tuple(Edge(0, g, 0) for g in generators), frozenset({0}))


def kappa(u: str, v: str) -> Triple:
    return u, v, "s" + BLOCK * (len(u) + len(v)) + "d" * 6 + "e"


def lifted_tile(tile: Tile) -> Triple:
    u, v = tile
    return u, v, BLOCK * (len(u) + len(v))


def reduction(tiles: tuple[Tile, ...]) -> Automaton:
    if not tiles or any(not u or not v or set(u + v) - set("01")
                        for u, v in tiles):
        raise ValueError("Use a nonempty finite list of nonempty binary tiles")
    edges = [Edge(0, h, 0) for h in H]
    edges.extend([
        Edge(0, ("", "", "A"), 1),
        Edge(1, ("", "", "T"), 1),
        Edge(1, ("", "", "s"), 2),
        Edge(3, ("", "", "d" * 6 + "eB"), 0),
    ])
    for tile in tiles:
        edges.extend([Edge(2, lifted_tile(tile), 3),
                      Edge(3, lifted_tile(tile), 3)])
    return Automaton(tuple(edges), frozenset({0}))


def padded(value: Triple, count: int) -> Triple:
    u, v, w = value
    return u, v, "A" + "T" * count + w + "B"


def is_atom(automaton: Automaton, value: Triple) -> bool:
    if value == ONE or not automaton.accepts(value):
        return False
    for cuts in product(*(range(len(word) + 1) for word in value)):
        prefix = tuple(word[:cut] for word, cut in zip(value, cuts))
        suffix = tuple(word[cut:] for word, cut in zip(value, cuts))
        if prefix != ONE and suffix != ONE:
            if automaton.accepts(prefix) and automaton.accepts(suffix):
                return False
    return True


def binary_words(bound: int) -> tuple[str, ...]:
    return tuple("".join(bits) for n in range(bound + 1)
                 for bits in product("01", repeat=n))


def main() -> None:
    assert len(EDGES) == 18
    assert len(G) == len(set(G)) == 22
    assert len(H) == len(set(H)) == 25
    assert all(len(a) + len(b) == 1 for _, a, b, _ in EDGES)
    assert all(w for _, _, w in H)

    neq = Automaton(tuple(Edge(p, (a, b, ""), q)
                          for p, a, b, q in EDGES), frozenset({3, 4, 5}))
    g_star = finite_star(G)
    h_star = finite_star(H)
    words = binary_words(4)
    for u, v in product(words, repeat=2):
        assert neq.accepts((u, v, "")) == (u != v), (u, v)
        assert g_star.accepts(kappa(u, v)) == (u != v), (u, v)
    print("Inequality automaton and clock lemma: 961 pairs each; all passed.")

    tiles = (("0", "00"), ("00", "0"))
    count = 0
    for size in range(1, 5):
        for indices in product(range(len(tiles)), repeat=size):
            value = ("", "", "s")
            for i in indices:
                value = multiply(value, lifted_tile(tiles[i]))
            value = multiply(value, ("", "", "d" * 6 + "e"))
            u = "".join(tiles[i][0] for i in indices)
            v = "".join(tiles[i][1] for i in indices)
            assert value == kappa(u, v)
            assert g_star.accepts(value) == (u != v)
            count += 1
    print(f"PCP candidate expression: {count} nonempty tile sequences; all passed.")

    negative = reduction((("0", "0"),))
    positive = reduction((("0", "1"),))
    assert negative.accepts(ONE) and positive.accepts(ONE)
    assert all(negative.accepts(h) and positive.accepts(h) for h in H)
    for n in range(4):
        value = padded(kappa("0", "0"), n)
        assert negative.accepts(value)
        assert not h_star.accepts(value)
        assert is_atom(negative, value), n
    print("Four-state reduction: four negative-instance atoms checked by every split.")

    for size in range(1, 5):
        for n in range(4):
            value = padded(kappa("0" * size, "1" * size), n)
            assert positive.accepts(value) and h_star.accepts(value)
    print("Positive instance: 16 padded candidates generated by the fixed H.")
    print("Fixed sets: 18 transducer edges, 22 G-generators, 25 H-generators.")
    print("All finite checks passed. The general result is proved in Q37-resolution.md.")


if __name__ == "__main__":
    main()
