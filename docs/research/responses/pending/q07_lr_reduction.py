#!/usr/bin/env python3
"""A finite LR PCP base and its uniform equality decider.

The original signature has no Inv symbol. Inv is a formal canonical token
created only after checking a particular supplied finite PCP certificate.
Base(P).presentation() is finite and linear-regular. A has a term inverse
exactly when P has a nonempty solution, although Base.equal decides all
equations without searching for such a solution.

FullTheory adds F,H and H(x,x)=F(A(x)). It also has a uniform equality decider.
See Q07-request-02.md for the complete proof. Unknown symbols are treated as opaque
free extension symbols, so arbitrary malformed one-sorted data is supported.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from itertools import product
import json
import random
from typing import Iterable, Mapping, Sequence


@dataclass(frozen=True, slots=True, eq=False)
class Term:
    op: str
    args: tuple["Term", ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.op, str):
            raise TypeError("A term operation must be a string.")
        if not isinstance(self.args, tuple):
            object.__setattr__(self, "args", tuple(self.args))
        if not all(isinstance(a, Term) for a in self.args):
            raise TypeError("Every argument must be a Term.")
        if self.op.startswith("$") and self.args:
            raise ValueError("A variable cannot have arguments.")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Term):
            return NotImplemented
        pending = [(self, other)]
        visited: set[tuple[int, int]] = set()
        while pending:
            left, right = pending.pop()
            if left is right:
                continue
            key = (id(left), id(right))
            if key in visited:
                continue
            visited.add(key)
            if left.op != right.op or len(left.args) != len(right.args):
                return False
            pending.extend(zip(left.args, right.args))
        return True

    def __hash__(self) -> int:
        values: dict[int, int] = {}
        pending = [(self, False)]
        while pending:
            node, expanded = pending.pop()
            key = id(node)
            if key in values:
                continue
            if expanded:
                values[key] = hash((node.op, tuple(values[id(a)] for a in node.args)))
            else:
                pending.append((node, True))
                pending.extend((a, False) for a in reversed(node.args))
        return values[id(self)]

    def __repr__(self) -> str:
        return format_term(self)


def app(op: str, *args: Term) -> Term:
    return Term(op, tuple(args))


def var(name: str) -> Term:
    return Term(name if name.startswith("$") else "$" + name)


NIL, END, YES = Term("nil"), Term("end"), Term("yes")


def format_term(term: Term) -> str:
    pieces: list[str] = []
    pending: list[Term | str] = [term]
    while pending:
        item = pending.pop()
        if isinstance(item, str):
            pieces.append(item)
            continue
        pieces.append(item.op)
        if item.args:
            pieces.append("(")
            pending.append(")")
            for i in range(len(item.args) - 1, -1, -1):
                pending.append(item.args[i])
                if i:
                    pending.append(",")
    return "".join(pieces)


def substitute(term: Term, mapping: Mapping[str, Term]) -> Term:
    """Simultaneous substitution. Keys may be x or $x."""
    prepared = {
        key if key.startswith("$") else "$" + key: value
        for key, value in mapping.items()
    }
    values: dict[int, Term] = {}
    pending = [(term, False)]
    while pending:
        node, expanded = pending.pop()
        key = id(node)
        if key in values:
            continue
        if node.op.startswith("$"):
            values[key] = prepared.get(node.op, node)
        elif expanded:
            values[key] = Term(node.op, tuple(values[id(a)] for a in node.args))
        else:
            pending.append((node, True))
            pending.extend((a, False) for a in reversed(node.args))
    return values[id(term)]


def variable_counts(term: Term) -> dict[str, int]:
    result: dict[str, int] = {}
    pending = [term]
    while pending:
        node = pending.pop()
        if node.op.startswith("$"):
            result[node.op] = result.get(node.op, 0) + 1
        else:
            pending.extend(node.args)
    return result


class Base:
    """The one-sorted finite linear-regular theory U_P."""

    def __init__(self, tiles: Sequence[tuple[str, str]]) -> None:
        checked: list[tuple[str, str]] = []
        for tile in tiles:
            if len(tile) != 2:
                raise ValueError("Each tile must have two words.")
            upper, lower = tile
            if not isinstance(upper, str) or not isinstance(lower, str):
                raise TypeError("Tile words must be strings.")
            if not upper or not lower or set(upper + lower) - {"0", "1"}:
                raise ValueError("Use nonempty binary tile words.")
            checked.append((upper, lower))
        self.tiles = tuple(checked)
        self._indices = {f"I_{i}": i for i in range(len(self.tiles))}
        self._maps = {f"Map_{i}": i for i in range(len(self.tiles))}
        self._letters = {"L_0": "0", "L_1": "1"}
        self._signature = {
            "nil": 0, "end": 0, "yes": 0, "L_0": 1, "L_1": 1,
            "V": 1, "Dup": 1, "Check": 1, "Q": 1, "EraseI": 1, "EraseL": 1,
            "Pair": 3, "Compare": 3, "Bad": 3,
            "A": 1, "B": 2, "K": 2, "J": 2,
            **{name: 1 for name in self._indices},
            **{name: 1 for name in self._maps},
        }

    def signature(self) -> dict[str, int]:
        return dict(self._signature)

    def index_word(self, indices: Iterable[int], tail: Term = NIL) -> Term:
        result = tail
        for i in reversed(tuple(indices)):
            if i < 0 or i >= len(self.tiles):
                raise ValueError(f"Unknown tile index {i}.")
            result = app(f"I_{i}", result)
        return result

    @staticmethod
    def output_word(word: str, tail: Term = END) -> Term:
        if set(word) - {"0", "1"}:
            raise ValueError("An output word must be binary.")
        result = tail
        for a in reversed(word):
            result = app(f"L_{a}", result)
        return result

    def index_sequence(self, term: Term) -> tuple[int, ...] | None:
        result: list[int] = []
        node = term
        while self._is_index_head(node):
            result.append(self._indices[node.op])
            node = node.args[0]
        return tuple(result) if node == NIL else None

    def accepts_code(self, term: Term) -> bool:
        """Check one supplied canonical certificate; never enumerate others."""
        indices = self.index_sequence(term)
        if not indices:
            return False
        upper = "".join(self.tiles[i][0] for i in indices)
        lower = "".join(self.tiles[i][1] for i in indices)
        return upper == lower

    def _is_index_head(self, term: Term) -> bool:
        return term.op in self._indices and len(term.args) == 1

    def _is_letter_head(self, term: Term) -> bool:
        return term.op in self._letters and len(term.args) == 1

    def decode_v_image(self, term: Term) -> Term | None:
        """Decode the non-yes V image, returning a smaller canonical source."""
        if term == YES:
            return None
        if term.op == "Q" and len(term.args) == 1:
            source = term.args[0]
            indices = self.index_sequence(source)
            return source if indices is not None and not self.accepts_code(source) else None
        if term.op == "V" and len(term.args) == 1:
            source = term.args[0]
            return source if source != NIL and not self._is_index_head(source) else None
        if term.op != "Check" or len(term.args) != 1:
            return None
        node = term.args[0]
        indices: list[int] = []
        while node.op in self._maps and len(node.args) == 1:
            indices.append(self._maps[node.op])
            node = node.args[0]
        if not indices or node.op != "Dup" or len(node.args) != 1:
            return None
        tail = node.args[0]
        if tail == NIL or self._is_index_head(tail):
            return None
        return self.index_word(indices, tail)

    @staticmethod
    def _prepend(letter: str, payload: Term) -> Term:
        if letter == "A":
            return payload.args[0] if payload.op == "Inv" else app("A", payload)
        if letter == "Inv":
            return payload.args[0] if payload.op == "A" else app("Inv", payload)
        raise ValueError("Only A and Inv are unparameterized action tokens.")

    def _b(self, certificate: Term, payload: Term) -> Term:
        if self.accepts_code(certificate):
            return self._prepend("Inv", payload)
        return app("B", certificate, payload)

    def _k(self, symbol: str, parameter: Term, payload: Term) -> Term:
        if parameter == YES:
            return payload
        source = self.decode_v_image(parameter)
        if source is None:
            return app(symbol, parameter, payload)
        if symbol == "K":
            return self._prepend("A", app("B", source, payload))
        return app("B", source, self._prepend("A", payload))

    def _map(self, i: int, argument: Term) -> Term:
        if argument.op != "Pair" or len(argument.args) != 3:
            return app(f"Map_{i}", argument)
        x, y, z = argument.args
        upper, lower = self.tiles[i]
        return app("Pair", app(f"I_{i}", x),
                   self.output_word(upper, y), self.output_word(lower, z))

    def _dup(self, argument: Term) -> Term:
        indices: list[int] = []
        tail = argument
        while self._is_index_head(tail):
            indices.append(self._indices[tail.op])
            tail = tail.args[0]
        result = app("Pair", NIL, END, END) if tail == NIL else app("Dup", tail)
        for i in reversed(indices):
            result = self._map(i, result)
        return result

    def _erase_i(self, argument: Term) -> Term:
        tail = argument
        while self._is_index_head(tail):
            tail = tail.args[0]
        return YES if tail == NIL else app("EraseI", tail)

    def _erase_l(self, argument: Term) -> Term:
        tail = argument
        while self._is_letter_head(tail):
            tail = tail.args[0]
        return YES if tail == END else app("EraseL", tail)

    @staticmethod
    def _bad(x: Term, y: Term, z: Term) -> Term:
        return app("Q", x) if y == YES and z == YES else app("Bad", x, y, z)

    def _compare(self, x: Term, y: Term, z: Term) -> Term:
        while self._is_letter_head(y) and self._is_letter_head(z) and y.op == z.op:
            y, z = y.args[0], z.args[0]
        if y == END and z == END:
            return self._erase_i(x)
        if self._is_letter_head(y) and self._is_letter_head(z):
            return self._bad(x, self._erase_l(y.args[0]), self._erase_l(z.args[0]))
        if y == END and self._is_letter_head(z):
            return self._bad(x, YES, self._erase_l(z.args[0]))
        if self._is_letter_head(y) and z == END:
            return self._bad(x, self._erase_l(y.args[0]), YES)
        return app("Compare", x, y, z)

    def _check(self, argument: Term) -> Term:
        return self._compare(*argument.args) if argument.op == "Pair" else app("Check", argument)

    def _v(self, argument: Term) -> Term:
        if argument == NIL:
            return app("Q", NIL)
        if self._is_index_head(argument):
            return self._check(self._dup(argument))
        return app("V", argument)

    def _norm_node(self, op: str, args: tuple[Term, ...]) -> Term:
        """Normalize a node whose arguments are already canonical."""
        expected = self._signature.get(op)
        if expected is not None and len(args) != expected:
            raise ValueError(f"{op} has arity {expected}, received {len(args)}.")
        if op == "Inv" and len(args) != 1:
            raise ValueError("The internal Inv token has arity one.")
        if op in ("A", "Inv"):
            return self._prepend(op, args[0])
        if op == "B":
            return self._b(args[0], args[1])
        if op in ("K", "J"):
            return self._k(op, args[0], args[1])
        if op == "Dup":
            return self._dup(args[0])
        if op in self._maps:
            return self._map(self._maps[op], args[0])
        if op == "V":
            return self._v(args[0])
        if op == "Check":
            return self._check(args[0])
        if op == "Compare":
            return self._compare(*args)
        if op == "Bad":
            return self._bad(*args)
        if op == "EraseI":
            return self._erase_i(args[0])
        if op == "EraseL":
            return self._erase_l(args[0])
        return Term(op, args)

    def norm(self, term: Term) -> Term:
        """Bottom-up normalization, with no recursion through input depth."""
        if not isinstance(term, Term):
            raise TypeError("norm expects a Term.")
        values: dict[int, Term] = {}
        pending = [(term, False)]
        while pending:
            node, expanded = pending.pop()
            key = id(node)
            if key in values:
                continue
            if expanded:
                values[key] = self._norm_node(node.op, tuple(values[id(a)] for a in node.args))
            else:
                pending.append((node, True))
                pending.extend((a, False) for a in reversed(node.args))
        return values[id(term)]

    def equal(self, left: Term, right: Term) -> bool:
        return self.norm(left) == self.norm(right)

    def presentation(self) -> list[tuple[Term, Term]]:
        """Every defining equation, as explicit finite terms."""
        x, y, z, c = (var(name) for name in ("x", "y", "z", "c"))
        equations = [
            (app("Dup", NIL), app("Pair", NIL, END, END)),
            (app("V", NIL), app("Q", NIL)),
            (app("Check", app("Pair", x, y, z)), app("Compare", x, y, z)),
            (app("Compare", x, END, END), app("EraseI", x)),
            (app("Bad", x, YES, YES), app("Q", x)),
            (app("EraseI", NIL), YES),
            (app("EraseL", END), YES),
        ]
        for i, (upper, lower) in enumerate(self.tiles):
            ix = app(f"I_{i}", x)
            equations.extend([
                (app("Dup", ix), app(f"Map_{i}", app("Dup", x))),
                (app(f"Map_{i}", app("Pair", x, y, z)),
                 app("Pair", ix, self.output_word(upper, y), self.output_word(lower, z))),
                (app("V", ix), app("Check", app("Dup", ix))),
                (app("EraseI", ix), app("EraseI", x)),
            ])
        for letter in ("0", "1"):
            ly, lz = app(f"L_{letter}", y), app(f"L_{letter}", z)
            equations.extend([
                (app("Compare", x, ly, lz), app("Compare", x, y, z)),
                (app("Compare", x, END, lz), app("Bad", x, YES, app("EraseL", z))),
                (app("Compare", x, ly, END), app("Bad", x, app("EraseL", y), YES)),
                (app("EraseL", app(f"L_{letter}", x)), app("EraseL", x)),
            ])
        for first, second in (("0", "1"), ("1", "0")):
            equations.append((
                app("Compare", x, app(f"L_{first}", y), app(f"L_{second}", z)),
                app("Bad", x, app("EraseL", y), app("EraseL", z)),
            ))
        equations.extend([
            (app("A", app("B", c, x)), app("K", app("V", c), x)),
            (app("B", c, app("A", x)), app("J", app("V", c), x)),
            (app("K", YES, x), x),
            (app("J", YES, x), x),
        ])
        return equations


class FullTheory(Base):
    """The reduction instance: U_P plus H(x,x)=F(A(x))."""

    def signature(self) -> dict[str, int]:
        return {**super().signature(), "F": 1, "H": 2}

    def _norm_node(self, op: str, args: tuple[Term, ...]) -> Term:
        if op == "F":
            if len(args) != 1:
                raise ValueError("F has arity one.")
            return app("F", args[0])
        if op == "H":
            if len(args) != 2:
                raise ValueError("H has arity two.")
            if args[0] == args[1]:
                return app("F", self._prepend("A", args[0]))
            return app("H", *args)
        return super()._norm_node(op, args)

    def presentation(self) -> list[tuple[Term, Term]]:
        x = var("x")
        return super().presentation() + [(app("H", x, x), app("F", app("A", x)))]


def self_test() -> dict[str, int]:
    rng = random.Random(20261128)
    checked_equations = checked_certificates = checked_decodings = 0
    x, y = var("x"), var("y")
    examples = [
        Base([("0", "0")]), Base([("0", "1")]),
        Base([("0", "00"), ("00", "0")]),
        FullTheory([("0", "0")]), FullTheory([("0", "1")]),
        FullTheory([("0", "00"), ("00", "0")]),
    ]
    for theory in examples:
        equations = theory.presentation()
        for left, right in Base(theory.tiles).presentation():
            lc, rc = variable_counts(left), variable_counts(right)
            assert lc == rc and all(count == 1 for count in lc.values())
        certificates: list[Term] = []
        for length in range(5):
            for indices in product(range(len(theory.tiles)), repeat=length):
                certificate = theory.index_word(indices)
                certificates.append(certificate)
                expected = YES if theory.accepts_code(certificate) else app("Q", certificate)
                assert theory.norm(app("V", certificate)) == expected
                checked_certificates += 1
        samples = [
            x, y, NIL, END, YES, app("Pair", x, y, YES), app("Dup", x),
            app("Check", x), app("Compare", x, END, END),
            app("Compare", x, app("L_0", y), app("L_1", x)),
            app("Bad", x, YES, YES), app("EraseI", x), app("EraseL", x),
            app("A", x), app("B", x, y), app("K", x, y), app("J", x, y),
            app("K", YES, x), app("J", YES, y), app("F", x), app("H", x, y),
            app("H", x, x), app("F", app("A", x)), *certificates,
        ]
        for i in range(len(theory.tiles)):
            samples.extend([
                app(f"I_{i}", x), app(f"I_{i}", app(f"I_{i}", END)),
                app(f"Map_{i}", app("Pair", x, y, YES)),
                app("Check", app(f"Map_{i}", app("Dup", x))),
            ])
        signatures = list(theory.signature().items()) + [("F", 1), ("H", 2)]
        for _ in range(180):
            op, arity = rng.choice(signatures)
            samples.append(Term(op, tuple(rng.choice(samples) for _ in range(arity))))
        for sample in samples:
            canonical = theory.norm(sample)
            assert theory.norm(canonical) == canonical
            value = theory.norm(app("V", canonical))
            if value != YES:
                assert theory.decode_v_image(value) == canonical
            else:
                assert theory.accepts_code(canonical)
            checked_decodings += 1
        for left, right in equations:
            for _ in range(75):
                replacement = {name: rng.choice(samples) for name in ("x", "y", "z", "c")}
                il, ir = substitute(left, replacement), substitute(right, replacement)
                assert theory.equal(il, ir), (left, right, replacement, theory.norm(il), theory.norm(ir))
                checked_equations += 1
    positive, negative, double = examples[:3]
    first, second = positive.index_word([0]), positive.index_word([0, 0])
    assert positive.equal(app("A", app("B", first, x)), x)
    assert positive.equal(app("B", first, app("A", x)), x)
    assert positive.equal(app("B", first, x), app("B", second, x))
    assert double.accepts_code(double.index_word([0, 1]))
    assert not negative.equal(app("A", x), x)
    assert not negative.equal(app("A", app("B", negative.index_word([0]), x)), x)
    deep = negative.index_word([0] * 2500, x)
    deep_nf = negative.norm(app("V", deep))
    assert negative.decode_v_image(deep_nf) == deep
    assert hash(deep) == hash(negative.index_word([0] * 2500, x))
    return {
        "axiom_instances": checked_equations, "finite_certificates": checked_certificates,
        "non_yes_image_checks": checked_decodings, "deep_index_prefix": 2500,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if not args.self_test:
        parser.error("Run --self-test, or import Base, FullTheory, Term, app, and var.")
    print(json.dumps({"passed": True, **self_test()}, sort_keys=True))


if __name__ == "__main__":
    main()
