#!/usr/bin/env python3
"""Equality decider and finite verification for the Q40 reduction.

Python 3.10+; standard library only.

For binary-word pairs (u_i, v_i), the source monoid has generators
  a0, a1, d, b0, b1, e, t, x0, ..., x{k-1}, r, s
and relations BA = AB for A in {a0,a1,d}, B in {b0,b1,e}, and
  t x_i = L_d(u_i) L_e(v_i) t,
where L_d(bit) = d a_bit and L_e(bit) = e b_bit.
There are no relations involving the free anchors r,s.

normal_form and equal decide source-word equality for EVERY input list of
pairs, including noncodes and empty words. The oriented rules terminate:
the number of x_i symbols decreases on a t x_i step, and a BA step then
decreases the number of B-before-A pairs. Their left sides have no overlaps.

evaluate and equal_terms decide equality of well-typed unary SMC terms.
A permutation maps input positions to output positions. Compose(f,g) means
traverse f first, then g. Each path word is listed in traversal order.

The four auxiliary readings are refined to ten ONTO binary unary views.
Every binary view sends r to 0 and s to 1. The four auxiliary readings
themselves are not asserted to be onto.

recover reconstructs a supplied ten-reading tuple when its block preimages
are unique. It does not decide whether the supplied tile morphism is a code.
The self-tests provide finite regression evidence, not an injectivity proof
or an algorithm deciding the general existence problem.

Examples:
  python Q40-verifier.py
  python Q40-verifier.py --pairs '[["0","1"],["00","11"]]' \
      --left 't x0 x0' --right 't x1'
  python Q40-verifier.py --pairs '[["","0"],["1","1"]]' \
      --normal-form 'b0 a1 t x0 r t x1' --views
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from functools import cached_property
from itertools import product
import json
import random
from typing import Mapping, Sequence, TypeAlias


Word: TypeAlias = tuple[str, ...]
A_LETTERS = ("a0", "a1", "d")
B_LETTERS = ("b0", "b1", "e")
A_SET = frozenset(A_LETTERS)
B_SET = frozenset(B_LETTERS)


@dataclass(frozen=True)
class Id:
    arity: int


@dataclass(frozen=True)
class Perm:
    """image[i] is the output position reached by input position i."""

    image: tuple[int, ...]


@dataclass(frozen=True)
class Gen:
    name: str


@dataclass(frozen=True)
class Compose:
    first: Term
    second: Term


@dataclass(frozen=True)
class Tensor:
    left: Term
    right: Term


Term: TypeAlias = Id | Perm | Gen | Compose | Tensor


@dataclass(frozen=True)
class Arrow:
    input_arity: int
    output_arity: int
    permutation: tuple[int, ...]
    path_words: tuple[Word, ...]


@dataclass(frozen=True)
class BinaryView:
    name: str
    translation: Mapping[str, str]

    def apply(self, word: Sequence[str]) -> str:
        return "".join(self.translation[letter] for letter in word)


def word_term(word: Sequence[str]) -> Term:
    result: Term = Id(1)
    for letter in word:
        result = Compose(result, Gen(letter))
    return result


def read_word(word: Sequence[str] | str) -> Word:
    return tuple(word.split()) if isinstance(word, str) else tuple(word)


def translate(word: Sequence[str], translation: Mapping[str, Word]) -> Word:
    return tuple(token for letter in word for token in translation[letter])


def decode_shape(reading: Sequence[str]) -> tuple[str, ...]:
    """Invert p=PQ, z=QP, t=P on normal words having no adjacent tz.

    R and S are free delimiters and decode to r and s. A leading Q must
    start z; a leading PQ starts p; any remaining leading P starts t.
    """
    reading = tuple(reading)
    result: list[str] = []
    i = 0
    while i < len(reading):
        token = reading[i]
        if token in ("R", "S"):
            result.append(token.lower())
            i += 1
        elif token == "Q":
            if reading[i:i + 2] != ("Q", "P"):
                raise ValueError("A shape reading has an unpaired Q")
            result.append("z")
            i += 2
        elif token == "P":
            if reading[i:i + 2] == ("P", "Q"):
                result.append("p")
                i += 2
            else:
                result.append("t")
                i += 1
        else:
            raise ValueError(f"Unknown shape letter: {token!r}")
    return tuple(result)


def shape_blocks(shape: Sequence[str]) -> tuple[tuple[str, int], ...]:
    result: list[tuple[str, int]] = []
    for token in shape:
        if token in ("p", "z") and result and result[-1][0] == token:
            result[-1] = (token, result[-1][1] + 1)
        else:
            result.append((token, 1))
    return tuple(result)


def decode_base(reading: Word, side: str) -> Word:
    """Recover an A word from q1 or a B word from q2."""
    marker, delimiter = ("U", "d") if side == "a" else ("V", "e")
    result: list[str] = []
    i = 0
    while i < len(reading):
        token = reading[i]
        if token in (side + "0", side + "1"):
            result.append(token)
            i += 1
        elif reading[i:i + 2] == ("T", marker):
            result.append(delimiter)
            i += 2
        else:
            raise ValueError(f"Invalid {side.upper()}-block reading")
    return tuple(result)


def decode_tile_bits(reading: Word, side: str) -> str:
    marker = "U" if side == "a" else "V"
    if len(reading) % 3:
        raise ValueError("A tile-block reading has length not divisible by three")
    bits: list[str] = []
    for i in range(0, len(reading), 3):
        first, middle, last = reading[i:i + 3]
        if first != marker or last != "T" or middle not in (side + "0", side + "1"):
            raise ValueError("Invalid tile-block reading")
        bits.append(middle[-1])
    return "".join(bits)


@dataclass(frozen=True)
class Construction:
    pairs: tuple[tuple[str, str], ...]

    def __post_init__(self) -> None:
        pairs = tuple(tuple(pair) for pair in self.pairs)
        for pair in pairs:
            if len(pair) != 2 or any(not isinstance(w, str) for w in pair):
                raise ValueError("Each pair must consist of two binary strings")
            if any(set(w) - {"0", "1"} for w in pair):
                raise ValueError("Tile words may use only 0 and 1")
        object.__setattr__(self, "pairs", pairs)

    @cached_property
    def x_names(self) -> tuple[str, ...]:
        return tuple(f"x{i}" for i in range(len(self.pairs)))

    @cached_property
    def alphabet(self) -> tuple[str, ...]:
        return A_LETTERS + B_LETTERS + ("t",) + self.x_names + ("r", "s")

    @cached_property
    def x_indices(self) -> Mapping[str, int]:
        return {name: i for i, name in enumerate(self.x_names)}

    def checked_word(self, word: Sequence[str] | str) -> Word:
        result = read_word(word)
        for token in result:
            if token not in self.alphabet:
                raise ValueError(f"Unknown source generator: {token!r}")
        return result

    def expansion(self, i: int) -> Word:
        if not 0 <= i < len(self.pairs):
            raise ValueError("Tile index out of range")
        u, v = self.pairs[i]
        return tuple(token for bit in u for token in ("d", "a" + bit)) + tuple(
            token for bit in v for token in ("e", "b" + bit)
        )

    @cached_property
    def relations(self) -> tuple[tuple[Word, Word], ...]:
        return tuple(((b, a), (a, b)) for b in B_LETTERS for a in A_LETTERS) + tuple(
            (("t", name), self.expansion(i) + ("t",))
            for i, name in enumerate(self.x_names)
        )

    def normal_form(self, word: Sequence[str] | str) -> Word:
        result = list(self.checked_word(word))
        i = 0
        while i + 1 < len(result):
            left, right = result[i:i + 2]
            if left in B_SET and right in A_SET:
                result[i:i + 2] = [right, left]
                i = max(0, i - 1)
            elif left == "t" and right in self.x_indices:
                result[i:i + 2] = self.expansion(self.x_indices[right]) + ("t",)
                i = max(0, i - 1)
            else:
                i += 1
        return tuple(result)

    def equal(self, left: Sequence[str] | str, right: Sequence[str] | str) -> bool:
        return self.normal_form(left) == self.normal_form(right)

    @cached_property
    def raw_translations(self) -> tuple[Mapping[str, Word], ...]:
        first: dict[str, Word] = {token: () for token in self.alphabet}
        second: dict[str, Word] = {token: () for token in self.alphabet}
        for bit in "01":
            first["a" + bit] = ("a" + bit,)
            second["b" + bit] = ("b" + bit,)
        first["d"], second["e"] = ("T", "U"), ("T", "V")
        first["t"] = second["t"] = ("T",)
        for i, (u, v) in enumerate(self.pairs):
            first[f"x{i}"] = tuple(token for bit in u for token in ("U", "a" + bit, "T"))
            second[f"x{i}"] = tuple(token for bit in v for token in ("V", "b" + bit, "T"))
        for token in ("r", "s"):
            first[token] = second[token] = (token.upper(),)
        shapes: list[Mapping[str, Word]] = []
        for multiplier in (1, 2):
            weights = {z: multiplier * len(first[z]) + len(second[z]) for z in A_LETTERS + B_LETTERS}
            shape = {z: ("P", "Q") * weights[z] for z in weights}
            shape["t"] = ("P",)
            shape["r"], shape["s"] = ("R",), ("S",)
            for i, name in enumerate(self.x_names):
                exponent = sum(weights[z] for z in self.expansion(i))
                shape[name] = ("Q", "P") * exponent
            shapes.append(shape)
        return first, second, *shapes

    @cached_property
    def coordinate_codes(self) -> tuple[Mapping[str, str], ...]:
        alphabets = (("a0", "a1", "T", "U"), ("b0", "b1", "T", "V"), ("P", "Q"), ("P", "Q"))
        codes = []
        for alphabet, width in zip(alphabets, (3, 3, 2, 2)):
            code = {"R": "0" * width, "S": "1" * width}
            code.update({token: format(i, f"0{width}b") for i, token in enumerate(alphabet, 1)})
            codes.append(code)
        return tuple(codes)

    @cached_property
    def binary_views(self) -> tuple[BinaryView, ...]:
        views = []
        for j, (raw, code, width) in enumerate(zip(self.raw_translations, self.coordinate_codes, (3, 3, 2, 2)), 1):
            for coordinate in range(width):
                translation = {
                    source: "".join(code[token][coordinate] for token in raw[source])
                    for source in self.alphabet
                }
                views.append(BinaryView(f"q{j}.{coordinate + 1}", translation))
        return tuple(views)

    def raw_images(self, word: Sequence[str] | str) -> tuple[Word, ...]:
        word = self.checked_word(word)
        return tuple(translate(word, q) for q in self.raw_translations)

    def binary_images(self, word: Sequence[str] | str) -> tuple[str, ...]:
        word = self.checked_word(word)
        return tuple(view.apply(word) for view in self.binary_views)

    def decode_binary_images(self, readings: Sequence[str]) -> tuple[Word, ...]:
        if len(readings) != 10 or any(not isinstance(w, str) or set(w) - {"0", "1"} for w in readings):
            raise ValueError("Exactly ten binary strings are required")
        result = []
        offset = 0
        for width, code in zip((3, 3, 2, 2), self.coordinate_codes):
            group = readings[offset:offset + width]
            if len({len(word) for word in group}) != 1:
                raise ValueError("Coordinate readings for one auxiliary view have different lengths")
            inverse = {value: key for key, value in code.items()}
            tokens = []
            for column in zip(*group):
                vector = "".join(column)
                if vector not in inverse:
                    raise ValueError("A coordinate vector is not an encoded target letter")
                tokens.append(inverse[vector])
            result.append(tuple(tokens))
            offset += width
        return tuple(result)

    def unique_tile_preimage(self, u: str, v: str) -> Word:
        """Finite inversion of one supplied pair; never a global code test."""
        if any(not a and not b for a, b in self.pairs):
            raise ValueError("Unique inversion is unavailable with an empty-empty tile")
        paths: dict[tuple[int, int], list[Word]] = {(0, 0): [()]}
        for total in range(len(u) + len(v) + 1):
            for i in range(max(0, total - len(v)), min(len(u), total) + 1):
                j = total - i
                prefixes = paths.get((i, j), ())
                if not prefixes:
                    continue
                for index, (left, right) in enumerate(self.pairs):
                    if not u.startswith(left, i) or not v.startswith(right, j):
                        continue
                    destination = (i + len(left), j + len(right))
                    candidates = paths.setdefault(destination, [])
                    for prefix in prefixes:
                        candidate = prefix + (f"x{index}",)
                        if candidate not in candidates and len(candidates) < 2:
                            candidates.append(candidate)
        answers = paths.get((len(u), len(v)), [])
        if len(answers) != 1:
            raise ValueError("The supplied tile-block pair has zero or multiple preimages")
        return answers[0]

    def recover(self, readings: Sequence[str]) -> Word:
        raw = self.decode_binary_images(readings)
        shapes = [shape_blocks(decode_shape(word)) for word in raw[2:]]
        if len(shapes[0]) != len(shapes[1]):
            raise ValueError("The two shape readings have incompatible block sequences")
        result: list[str] = []
        offsets = [0, 0]
        for (kind, count0), (other_kind, count1) in zip(*shapes):
            if kind != other_kind:
                raise ValueError("The two shape readings have incompatible block kinds")
            if kind in ("p", "z"):
                lengths = (count1 - count0, 2 * count0 - count1)
                if min(lengths) < 0:
                    raise ValueError("Shape weights give a negative auxiliary block length")
            else:
                if count0 != 1 or count1 != 1:
                    raise ValueError("Invalid structural shape block")
                lengths = (1, 1)
            pieces = []
            for side in (0, 1):
                start, stop = offsets[side], offsets[side] + lengths[side]
                if stop > len(raw[side]):
                    raise ValueError("Shape weights overrun an auxiliary reading")
                pieces.append(raw[side][start:stop])
                offsets[side] = stop
            if kind == "p":
                result.extend(decode_base(pieces[0], "a") + decode_base(pieces[1], "b"))
            elif kind == "z":
                result.extend(self.unique_tile_preimage(decode_tile_bits(pieces[0], "a"), decode_tile_bits(pieces[1], "b")))
            else:
                expected = ("T",) if kind == "t" else (kind.upper(),)
                if pieces != [expected, expected]:
                    raise ValueError("An auxiliary reading disagrees with its structural shape")
                result.append(kind)
        recovered = tuple(result)
        if offsets != [len(raw[0]), len(raw[1])]:
            raise ValueError("Shape weights leave unconsumed auxiliary letters")
        if self.normal_form(recovered) != recovered or self.raw_images(recovered) != raw:
            raise ValueError("The readings do not reconstruct a consistent source normal form")
        return recovered

    def evaluate(self, term: Term) -> Arrow:
        """Iterative evaluation, with explicit typing and permutation checks."""
        pending: list[tuple[Term, bool]] = [(term, False)]
        values: list[Arrow] = []
        while pending:
            node, finish = pending.pop()
            if isinstance(node, Id):
                if not isinstance(node.arity, int) or node.arity < 0:
                    raise ValueError("Identity arity must be a nonnegative integer")
                values.append(Arrow(node.arity, node.arity, tuple(range(node.arity)), ((),) * node.arity))
            elif isinstance(node, Perm):
                image = tuple(node.image)
                if any(not isinstance(i, int) for i in image) or sorted(image) != list(range(len(image))):
                    raise ValueError("A permutation must list each output position exactly once")
                values.append(Arrow(len(image), len(image), image, ((),) * len(image)))
            elif isinstance(node, Gen):
                values.append(Arrow(1, 1, (0,), (self.normal_form((node.name,)),)))
            elif isinstance(node, (Compose, Tensor)):
                first, second = (node.first, node.second) if isinstance(node, Compose) else (node.left, node.right)
                if not finish:
                    pending.extend(((node, True), (second, False), (first, False)))
                    continue
                right, left = values.pop(), values.pop()
                if isinstance(node, Compose):
                    if left.output_arity != right.input_arity:
                        raise ValueError("Composition has unequal middle boundary arities")
                    permutation = tuple(right.permutation[j] for j in left.permutation)
                    words = tuple(self.normal_form(word + right.path_words[j]) for word, j in zip(left.path_words, left.permutation))
                    values.append(Arrow(left.input_arity, right.output_arity, permutation, words))
                else:
                    permutation = left.permutation + tuple(left.output_arity + j for j in right.permutation)
                    values.append(Arrow(left.input_arity + right.input_arity, left.output_arity + right.output_arity, permutation, left.path_words + right.path_words))
            else:
                raise ValueError(f"Unknown SMC term type: {type(node).__name__}")
        if len(values) != 1:
            raise ValueError("Malformed SMC term")
        return values[0]

    def equal_terms(self, left: Term, right: Term) -> bool:
        return self.evaluate(left) == self.evaluate(right)


def run_self_tests(verbose: bool = True) -> dict[str, int]:
    """Deterministic finite tests; no unbounded code-recognition assertion."""
    code_cases = (
        ("diagonal", (("0", "0"), ("1", "1"))),
        ("erased-first-projection", (("", "0"), ("1", "1"))),
        ("erased-second-projection", (("0", ""), ("1", ""))),
        ("shape-regression", (("10", "0"), ("0", "0"))),
        ("empty-tile-alphabet", ()),
    )
    stats = {"source_relations": 0, "exhaustive_words": 0, "distinct_normal_forms": 0, "random_words": 0, "noncode_witnesses": 0, "smc_checks": 0}
    rng = random.Random(402026)
    for name, pairs in code_cases:
        c = Construction(pairs)
        assert len(c.binary_views) == 10
        for view in c.binary_views:
            assert view.translation["r"] == "0" and view.translation["s"] == "1"
        for left, right in c.relations:
            assert c.equal(left, right), (name, left, right)
            assert c.raw_images(left) == c.raw_images(right), (name, left, right)
            assert c.binary_images(left) == c.binary_images(right), (name, left, right)
            stats["source_relations"] += 1
        by_reading: dict[tuple[str, ...], Word] = {}
        normal_forms: set[Word] = set()
        for length in range(4):
            for word in product(c.alphabet, repeat=length):
                normal = c.normal_form(word)
                readings = c.binary_images(word)
                assert c.normal_form(normal) == normal
                assert c.binary_images(normal) == readings
                assert c.recover(readings) == normal, (name, word, normal)
                assert by_reading.setdefault(readings, normal) == normal, (name, word)
                normal_forms.add(normal)
                stats["exhaustive_words"] += 1
        stats["distinct_normal_forms"] += len(normal_forms)
        for _ in range(250):
            original = tuple(rng.choice(c.alphabet) for _ in range(rng.randint(4, 40)))
            normal = c.normal_form(original)
            assert c.recover(c.binary_images(normal)) == normal, (name, normal)
            assert c.binary_images(original) == c.binary_images(normal)
            # Independent randomized redex selection checks the normalizer's scan.
            alternate = list(original)
            while True:
                choices = [(i, rhs) for i in range(len(alternate) - 1) for lhs, rhs in c.relations if tuple(alternate[i:i + 2]) == lhs]
                if not choices:
                    break
                i, rhs = rng.choice(choices)
                alternate[i:i + 2] = rhs
            assert tuple(alternate) == normal, (name, original)
            stats["random_words"] += 1

    negative_cases = (
        ((("0", "1"), ("00", "11")), ("x0", "x0"), ("x1",)),
        ((("", "0"), ("0", "")), ("x0", "x1"), ("x1", "x0")),
        ((("", ""),), ("x0",), ()),
    )
    for pairs, left, right in negative_cases:
        c = Construction(pairs)
        assert not c.equal(left, right)
        assert c.equal(("t",) + left, ("t",) + right)
        assert c.binary_images(left) == c.binary_images(right)
        for lhs, rhs in c.relations:
            assert c.raw_images(lhs) == c.raw_images(rhs)
            assert c.binary_images(lhs) == c.binary_images(rhs)
            stats["source_relations"] += 1
        stats["noncode_witnesses"] += 1

    c = Construction((("10", "0"), ("0", "0")))
    left, right = ("t", "b0", "x0"), ("d", "a1", "t", "b0", "x1")
    assert not c.equal(left, right)
    assert c.raw_images(left)[:2] == c.raw_images(right)[:2]
    assert c.raw_images(left)[2:] != c.raw_images(right)[2:]
    assert c.binary_images(left) != c.binary_images(right)
    assert c.recover(c.binary_images(left)) == left
    assert c.recover(c.binary_images(right)) == right

    swap, a, b = Perm((1, 0)), Gen("a0"), Gen("b1")
    smc_equalities = (
        (Compose(Tensor(a, b), swap), Compose(swap, Tensor(b, a))),
        (Compose(swap, swap), Id(2)),
        (Tensor(word_term(("t", "x0")), Id(1)), Tensor(word_term(c.expansion(0) + ("t",)), Id(1))),
        (Compose(Id(1), a), Compose(a, Id(1))),
        (Tensor(Id(0), a), Tensor(a, Id(0))),
    )
    for first, second in smc_equalities:
        assert c.equal_terms(first, second)
        stats["smc_checks"] += 1
    for first, second in ((Id(2), swap), (Tensor(a, Id(1)), Tensor(Id(1), a)), (a, Tensor(a, a))):
        assert not c.equal_terms(first, second)
        stats["smc_checks"] += 1
    try:
        c.evaluate(Compose(Id(2), a))
    except ValueError:
        stats["smc_checks"] += 1
    else:
        raise AssertionError("An ill-typed composition was accepted")
    for invalid in (("Q",), ("Q", "Q", "P")):
        try:
            decode_shape(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("A malformed shape reading was accepted")
    if verbose:
        print(f"PASS: {stats['source_relations']} source relations in 8 constructions; all ten translations respect them.")
        print("PASS: all ten views are onto: r maps to 0 and s maps to 1.")
        print(f"PASS: {stats['exhaustive_words']} words of length <= 3 in 5 code cases; {stats['distinct_normal_forms']} distinct normal forms; exact reconstruction.")
        print(f"PASS: {stats['random_words']} seeded longer-word cases; reconstruction and independent rewrite orders agree.")
        print(f"PASS: {stats['noncode_witnesses']} explicit noncancellation witnesses; ten readings identify each unequal pair.")
        print("PASS: the two-reading collision is separated by the shape readings.")
        print(f"PASS: {stats['smc_checks']} SMC equality, permutation, boundary, and typing checks.")
        print("These finite checks supplement the proof; they do not decide code injectivity.")
    return stats


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pairs", default='[["0","0"],["1","1"]]', help="JSON list of binary-word pairs")
    parser.add_argument("--left", help="left source word, with space-separated generator names")
    parser.add_argument("--right", help="right source word, with space-separated generator names")
    parser.add_argument("--normal-form", help="normalize a space-separated source word")
    parser.add_argument("--views", action="store_true", help="print the ten complete translations and primitive preimages")
    parser.add_argument("--self-test", action="store_true", help="run the deterministic finite regression suite")
    args = parser.parse_args(argv)
    if (args.left is None) != (args.right is None):
        parser.error("--left and --right must be supplied together")
    try:
        supplied_pairs = json.loads(args.pairs)
        if not isinstance(supplied_pairs, list):
            raise ValueError("--pairs must be a JSON list")
        c = Construction(tuple(supplied_pairs))
        if args.self_test or (args.left is None and args.normal_form is None and not args.views):
            run_self_tests()
        if args.left is not None:
            left, right = c.normal_form(args.left), c.normal_form(args.right)
            print(json.dumps({"equal": left == right, "left_normal_form": left, "right_normal_form": right}))
        if args.normal_form is not None:
            print(json.dumps({"normal_form": c.normal_form(args.normal_form)}))
        if args.views:
            print(json.dumps({"pairs": c.pairs, "source_alphabet": c.alphabet, "views": [
                {"name": view.name, "target_letters": ["0", "1"], "translation": view.translation, "primitive_preimages": {"0": ["r"], "1": ["s"]}}
                for view in c.binary_views
            ]}, indent=2))
    except (ValueError, TypeError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
