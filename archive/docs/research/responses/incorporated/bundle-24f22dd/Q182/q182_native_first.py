#!/usr/bin/env python3
"""Q182 round 02: native certificates, derived affine gestures, reader data.

Python 3.10+, standard library only.

  python3 q182_native_first.py --self-test
  python3 q182_native_first.py --compile inputs.json --output compiled.json --reader-data reader-data.json
  python3 q182_native_first.py --compile Q182-02-independent-inputs.json --output independent-compiled.json --reader-data independent-reader.json

Composition words are outermost to innermost. The compiler consumes only each
input's id, native_kind, source and target fields. Expected-result annotations
are not constructor inputs. Native verdicts and proof-search traces are kept
in producer output and omitted from reader data. The fibre constructor never
tests the target composite against the input value to decide mark placement.

An unknown affine transformation is recovered by one generic rational linear
solver from point/successor constraints. No projection, reflection, or cyclic
transformation matrix is stored by name. The supplied contrast triple is native
pointed-fibre data, not a matrix.

The mathematical report proves the unbounded normal-form and geometric claims.
The tests here are finite implementation audits. Piecewise translations on N
are checked exactly by interval composition, not by a finite sample.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from fractions import Fraction
from itertools import permutations, product
import hashlib
import json
from math import gcd
from pathlib import Path
from typing import Any, Iterable


class Unsupported(ValueError):
    """The declared proof/construction fragment does not classify this input."""


class Inconsistent(ValueError):
    """The supplied native instance violates a stated premise or typing rule."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def recognized_fields(record: dict, allowed: set[str], context: str) -> None:
    if not isinstance(record, dict):
        raise Inconsistent(f"{context} must be a JSON record.")
    extra = set(record) - allowed
    if extra:
        raise Unsupported(f"Unrecognized {context} fields: {sorted(extra)}. Their semantics are not inferred.")


def validate_labels(values: list, context: str) -> None:
    if not isinstance(values, list):
        raise Unsupported(f"{context} requires an explicit finite list.")
    if any(type(value) not in (int, str) for value in values):
        raise Unsupported(f"{context} labels must be integers or strings; booleans are not labels.")
    if len(set(values)) != len(values):
        raise Inconsistent(f"Repeated native label in {context}.")
    if len({str(value) for value in values}) != len(values):
        raise Inconsistent(f"Distinct native labels in {context} collide as JSON table keys.")


def rational_json(value: Fraction) -> int | str:
    return value.numerator if value.denominator == 1 else str(value)


def point_json(point: Iterable[Fraction]) -> list[int | str]:
    return [rational_json(Fraction(x)) for x in point]


def linear_solve(matrix: list[list[Fraction]], rhs: list[Fraction]) -> list[Fraction]:
    """Solve a square rational system by elimination; no geometry-specific cases."""
    n = len(matrix)
    if len(rhs) != n or any(len(row) != n for row in matrix):
        raise ValueError("Expected a square linear system.")
    a = [[Fraction(x) for x in row] + [Fraction(y)] for row, y in zip(matrix, rhs)]
    for column in range(n):
        pivot = next((r for r in range(column, n) if a[r][column]), None)
        if pivot is None:
            raise Unsupported("Affine reference points do not determine a unique transformation.")
        a[column], a[pivot] = a[pivot], a[column]
        scale = a[column][column]
        a[column] = [x / scale for x in a[column]]
        for row in range(n):
            if row != column:
                factor = a[row][column]
                a[row] = [x - factor * y for x, y in zip(a[row], a[column])]
    return [a[i][-1] for i in range(n)]


def interpolate_affine(points: list[tuple[Fraction, Fraction]],
                       successors: list[tuple[Fraction, Fraction]]) -> list[list[Fraction]]:
    if len(points) != 3 or len(successors) != 3:
        raise ValueError("This page action requires three affine-frame constraints.")
    equations = [[Fraction(x), Fraction(y), Fraction(1)] for x, y in points]
    return [linear_solve(equations, [Fraction(q[j]) for q in successors]) for j in range(2)]


def affine_apply(matrix: list[list[Fraction]], point: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
    x, y = point
    return tuple(row[0] * x + row[1] * y + row[2] for row in matrix)  # type: ignore[return-value]


def affine_compose(left: list[list[Fraction]], right: list[list[Fraction]]) -> list[list[Fraction]]:
    return [[sum(left[i][k] * right[k][j] for k in range(2)) for j in range(2)] +
            [sum(left[i][k] * right[k][2] for k in range(2)) + left[i][2]] for i in range(2)]


def affine_power(matrix: list[list[Fraction]], exponent: int) -> list[list[Fraction]]:
    result = [[Fraction(1), Fraction(0), Fraction(0)], [Fraction(0), Fraction(1), Fraction(0)]]
    for _ in range(exponent):
        result = affine_compose(matrix, result)
    return result


def derive_split_gesture() -> tuple[list[list[Fraction]], dict]:
    # This is the minimal native contrast pattern: two selected values and one
    # extra value attached to the first index. Its action is computed from f,g.
    native_f = [0, 1, 0]
    native_g = [0, 1]
    frame = [(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))]
    image_indices = [native_g[native_f[b]] for b in range(3)]
    matrix = interpolate_affine(frame, [frame[i] for i in image_indices])
    return matrix, {"native_f": native_f, "native_g": native_g,
                    "reference_points": [point_json(p) for p in frame],
                    "successor_indices": image_indices,
                    "method": "Solve six affine interpolation equations from native successor constraints."}


Word = tuple[str, ...]


class NativeWords:
    def __init__(self, maps: dict, laws: list[dict]):
        self.maps = maps
        self.rules: list[tuple[Word, Word]] = []
        for law in laws:
            recognized_fields(law, {"left", "right", "identity_type"}, "native equation")
            left, right = tuple(law["left"]), tuple(law["right"])
            if not left or len(right) >= len(left):
                raise Unsupported("Every supplied rewrite must strictly decrease nonempty word length.")
            left_type = self.word_type(left)
            if right:
                if self.word_type(right) != left_type:
                    raise Inconsistent("A native equation has different source and target types.")
            elif left_type[0] != left_type[1] or law.get("identity_type", left_type[0]) != left_type[0]:
                raise Inconsistent("A word equated with identity is not an endomap on that identity type.")
            self.rules.append((left, right))
        self.confluence = self.check_critical_pairs()
        if not self.confluence["all_joinable"]:
            raise Unsupported("The supplied decreasing rewrite orientation is not confluent; no equality verdict follows.")

    def word_type(self, word: Word) -> tuple[str, str]:
        if not word:
            raise ValueError("An empty word requires an explicit identity type.")
        for letter in word:
            if letter not in self.maps:
                raise Inconsistent(f"Unknown native map {letter}.")
        domain = self.maps[word[-1]]["domain"]
        current = domain
        for letter in reversed(word):
            f = self.maps[letter]
            if f["domain"] != current:
                raise Inconsistent(f"Ill-typed composition at {letter} in {word}.")
            current = f["codomain"]
        return domain, current

    def normalize(self, word: Word, trace: bool = False) -> tuple[Word, list[dict]]:
        current = word
        proof: list[dict] = []
        while True:
            step = None
            for position in range(len(current)):
                for left, right in self.rules:
                    if current[position:position + len(left)] == left:
                        after = current[:position] + right + current[position + len(left):]
                        step = {"before": list(current), "after": list(after), "position": position,
                                "left": list(left), "right": list(right)}
                        current = after
                        break
                if step is not None:
                    break
            if step is None:
                return current, proof
            if trace:
                proof.append(step)

    def check_critical_pairs(self) -> dict:
        checked = 0
        failures = []
        for i, (left, target) in enumerate(self.rules):
            for j, (other, replacement) in enumerate(self.rules):
                for offset in range(-len(other) + 1, len(left)):
                    lo, hi = min(0, offset), max(len(left), offset + len(other))
                    letters: list[str | None] = [None] * (hi - lo)
                    compatible = True
                    for start, w in ((0, left), (offset, other)):
                        for k, letter in enumerate(w):
                            index = start + k - lo
                            if letters[index] is not None and letters[index] != letter:
                                compatible = False
                                break
                            letters[index] = letter
                        if not compatible:
                            break
                    if not compatible:
                        continue
                    overlap = tuple(letters)  # every union position is assigned
                    try:
                        self.word_type(overlap)  # type: ignore[arg-type]
                    except Inconsistent:
                        continue
                    p, q = -lo, offset - lo
                    first = overlap[:p] + target + overlap[p + len(left):]
                    second = overlap[:q] + replacement + overlap[q + len(other):]
                    nf1, _ = self.normalize(first)  # type: ignore[arg-type]
                    nf2, _ = self.normalize(second)  # type: ignore[arg-type]
                    checked += 1
                    if nf1 != nf2:
                        failures.append({"rules": [i, j], "overlap": list(overlap),
                                         "normal_forms": [list(nf1), list(nf2)]})
        return {"strict_length_decrease": True, "typed_critical_pairs_checked": checked,
                "all_joinable": not failures, "failures": failures}

    def split_cuts(self, word: Word) -> list[dict]:
        domain, codomain = self.word_type(word)
        if domain != codomain:
            raise Inconsistent("The selected word is not an endomap.")
        cuts = []
        for k in range(1, len(word)):
            u, v = word[:k], word[k:]
            reverse = v + u
            nf, proof = self.normalize(reverse, trace=True)
            reverse_type = self.word_type(reverse)
            cuts.append({"cut_after": k, "g_word": list(u), "f_word": list(v),
                         "index_type": reverse_type[0], "state_type": domain,
                         "reverse_word": list(reverse), "normal_form": list(nf),
                         "is_split": not nf, "proof": proof})
        return cuts


def eval_finite_word(word: Word, value: Any, maps: dict) -> Any:
    for name in reversed(word):
        value = maps[name]["values"][str(value)]
    return value


def validate_finite_source(source: dict, algebra: NativeWords) -> None:
    sets = source["sets"]
    if source.get("all_set_enumerations_exhaustive") is not True:
        raise Unsupported("A finite list without an exhaustiveness declaration cannot license a finite census.")
    for name, values in sets.items():
        validate_labels(values, f"set {name}")
    for name, f in source["maps"].items():
        domain, codomain = sets[f["domain"]], sets[f["codomain"]]
        if set(f["values"]) != {str(a) for a in domain}:
            raise Inconsistent(f"Map {name} is not a total table on its declared domain.")
        if any(type(value) not in (int, str) or value not in codomain for value in f["values"].values()):
            raise Inconsistent(f"Map {name} returns a value outside its declared codomain.")
    for law in source["global_laws"]:
        left, right = tuple(law["left"]), tuple(law["right"])
        domain, _ = algebra.word_type(left)
        for a in sets[domain]:
            if eval_finite_word(left, a, source["maps"]) != eval_finite_word(right, a, source["maps"]):
                raise Inconsistent(f"The native model violates a supplied equation at {a}.")
    premise = source.get("cardinality_premise")
    if premise:
        recognized_fields(premise, {"left_set", "relation", "right_set"}, "cardinality premise")
        if premise["relation"] != "eq":
            raise Unsupported("The supported finite cardinality premise is equality.")
        if len(sets[premise["left_set"]]) != len(sets[premise["right_set"]]):
            raise Inconsistent("The native instance violates the stated equal-cardinality premise.")


def target_word(target: dict) -> tuple[Word, str]:
    if target["kind"] == "word_is_identity":
        recognized_fields(target, {"kind", "word", "type"}, "identity target")
        word = tuple(target["word"])
        if not word:
            raise Unsupported("An empty selected word is outside the nonempty split-search fragment; it is not refuted.")
        return word, "identity"
    if target["kind"] == "word_equation":
        recognized_fields(target, {"kind", "left", "right", "type"}, "equation target")
        left, right = tuple(target["left"]), tuple(target["right"])
        if right and left == right + right:
            return right, "idempotence"
    raise Unsupported("This split constructor supports identity or idempotence of a selected native word.")


def finite_fibre_scene(identifier: str, A: list, B: list, f_values: dict, g_values: dict,
                       f_word: list[str], g_word: list[str], question: dict) -> tuple[dict, dict]:
    """Construct using f-fibres and g selections only; never evaluate a goal predicate."""
    matrix, interpolation = derive_split_gesture()
    columns, points = [], []
    fibres = {a: [] for a in A}
    for b in B:
        fibres[f_values[str(b)]].append(b)
    for column, a in enumerate(A):
        selected = g_values[str(a)]
        fibre = fibres[a]
        if selected not in fibre:
            raise Inconsistent("A selected value is not in the fibre declared by the native premise.")
        extras = [b for b in fibre if b != selected]
        columns.append({"id": a, "x": column, "selected": selected})
        points.append({"id": selected, "x": column, "y": 0, "selected": True, "column": a})
        for rank, b in enumerate(extras, 1):
            points.append({"id": b, "x": column, "y": rank, "selected": False, "column": a})
    if {p["id"] for p in points} != set(B) or len(points) != len(B):
        raise Inconsistent("Fibre construction did not account for each native value exactly once.")
    reader = {"id": identifier, "kind": "pointed_fibres", "points": points, "columns": columns,
              "matrix": [point_json(row) for row in matrix],
              "native": {"f_word": f_word, "g_word": g_word,
                         "f_table": f_values, "g_table": g_values},
              "census": {"finite": True, "exhaustive": True, "state_count": len(B), "index_count": len(A)},
              "question": question,
              "premises": ["The displayed set enumerations are exhaustive.",
                           "For every index a, applying g and then f returns a."],
              "legend": {"column": "The value of f at each state mark in that column.",
                         "selected": "The state selected by g at the column's native index.",
                         "cursor": "Move the separate probe by the displayed solved affine map; native state marks remain fixed."}}
    return reader, interpolation


# A piece is [lower, upper), offset, meaning n |-> n + offset. None denotes
# an unbounded upper endpoint. These formulas form an exact compositional DSL.
Piece = tuple[int, int | None, int]


def canonical_pieces(pieces: Iterable[Piece]) -> tuple[Piece, ...]:
    result: list[Piece] = []
    for lo, hi, delta in sorted(pieces, key=lambda x: x[0]):
        if type(lo) is not int or (hi is not None and type(hi) is not int) or type(delta) is not int:
            raise Unsupported("Natural-number interval bounds and translation offsets must be integers.")
        if hi is not None and hi <= lo:
            continue
        if lo < 0 or lo + delta < 0:
            raise Inconsistent("A piecewise translation leaves the natural numbers.")
        if result and result[-1][1] == lo and result[-1][2] == delta:
            previous = result.pop()
            result.append((previous[0], hi, delta))
        else:
            result.append((lo, hi, delta))
    if not result or result[0][0] != 0 or result[-1][1] is not None:
        raise Inconsistent("The translation pieces do not exhaust N.")
    if any(result[i][1] != result[i + 1][0] for i in range(len(result) - 1)):
        raise Inconsistent("The translation pieces overlap or leave a gap.")
    return tuple(result)


def compose_pieces(outer: tuple[Piece, ...], inner: tuple[Piece, ...]) -> tuple[Piece, ...]:
    result = []
    for lo, hi, delta in inner:
        for a, b, epsilon in outer:
            lower = max(lo, a - delta)
            uppers = [bound for bound in (hi, None if b is None else b - delta) if bound is not None]
            upper = min(uppers) if uppers else None
            if upper is None or lower < upper:
                result.append((lower, upper, delta + epsilon))
    return canonical_pieces(result)


def word_pieces(word: Word, maps: dict) -> tuple[Piece, ...]:
    current = canonical_pieces([(0, None, 0)])
    for name in reversed(word):
        formula = maps[name]["formula"]
        recognized_fields(formula, {"kind", "pieces"}, "infinite formula")
        if formula["kind"] != "piecewise_translation":
            raise Unsupported("Infinite formulas must be finitely piecewise translations of N.")
        current = compose_pieces(canonical_pieces(tuple(p) for p in formula["pieces"]), current)
    return current


def eval_pieces(pieces: tuple[Piece, ...], n: int) -> int:
    if n < 0:
        raise ValueError("A natural-number argument must be nonnegative.")
    for lo, hi, delta in pieces:
        if n >= lo and (hi is None or n < hi):
            return n + delta
    raise AssertionError("A canonical formula must have a piece for every natural number.")


def preimages_pieces(pieces: tuple[Piece, ...], value: int) -> list[int]:
    result = []
    for lo, hi, delta in pieces:
        n = value - delta
        if n >= lo and (hi is None or n < hi):
            result.append(n)
    return sorted(set(result))


def infinite_fibre_scene(identifier: str, f: tuple[Piece, ...], g: tuple[Piece, ...],
                         f_word: list[str], g_word: list[str], question: dict,
                         visible_columns: int = 6) -> tuple[dict, dict]:
    matrix, interpolation = derive_split_gesture()
    columns, points = [], []
    for a in range(visible_columns):
        selected = eval_pieces(g, a)
        fibre = preimages_pieces(f, a)
        if selected not in fibre:
            raise Inconsistent("The infinite model violates its selected-fibre premise.")
        columns.append({"id": a, "x": a, "selected": selected})
        points.append({"id": selected, "x": a, "y": 0, "selected": True, "column": a})
        for rank, b in enumerate((b for b in fibre if b != selected), 1):
            points.append({"id": b, "x": a, "y": rank, "selected": False, "column": a})
    return {"id": identifier, "kind": "pointed_fibres", "points": points, "columns": columns,
            "matrix": [point_json(row) for row in matrix],
            "native": {"f_word": f_word, "g_word": g_word,
                       "f_formula": [list(p) for p in f], "g_formula": [list(p) for p in g]},
            "census": {"finite": False, "exhaustive": False, "state_count": None, "index_count": None,
                       "continuation": "All native indices a >= the displayed cutoff continue to the right.",
                       "displayed_fibres_complete": True},
            "question": question,
            "premises": ["The source and target are N, not a finite displayed window.",
                         "The displayed formulas hold globally, and f after g is the identity."],
            "legend": {"column": "The value of f at each native state mark.",
                       "selected": "The value of g at this native index.",
                       "cursor": "Only a separate probe moves; the labelled state marks remain fixed."}}, interpolation


def compile_split(entry: dict) -> dict:
    source, target = entry["source"], entry["target"]
    recognized_fields(source, {"sets", "maps", "global_laws", "all_set_enumerations_exhaustive",
                               "cardinality_premise", "visible_columns", "scope"}, "typed-map source")
    for name, native_map in source["maps"].items():
        recognized_fields(native_map, {"domain", "codomain", "values", "formula"}, f"map {name}")
        if native_map["domain"] not in source["sets"] or native_map["codomain"] not in source["sets"]:
            raise Inconsistent(f"Map {name} refers to an undeclared set.")
        if ("values" in native_map) == ("formula" in native_map):
            raise Inconsistent(f"Map {name} needs exactly one finite table or infinite formula.")
    algebra = NativeWords(source["maps"], source["global_laws"])
    word, target_kind = target_word(target)
    if algebra.word_type(word) != (target["type"], target["type"]):
        raise Inconsistent("The target's stated identity type is wrong.")
    cuts = algebra.split_cuts(word)
    selected = next((cut for cut in cuts if cut["is_split"]), None)
    if selected is None:
        raise Unsupported("No certified split cut was found; the native target has not been refuted.")
    f_word, g_word = tuple(selected["f_word"]), tuple(selected["g_word"])
    A_name, B_name = selected["index_type"], selected["state_type"]
    question = {"kind": target_kind, "word": list(word), "native_target": target}
    infinite = source.get("sets", {}).get(A_name) == "N" and source.get("sets", {}).get(B_name) == "N"
    if infinite:
        if any(declaration != "N" for declaration in source["sets"].values()):
            raise Unsupported("The exact infinite formula branch requires all declared types to denote N.")
        if any("formula" not in native_map for native_map in source["maps"].values()):
            raise Unsupported("Every map in an infinite source needs an exact N formula.")
        if source.get("cardinality_premise"):
            raise Unsupported("Finite cardinality premises are not interpreted for infinite source formulas.")
        visible = source.get("visible_columns", 6)
        if type(visible) is not int or visible < 1:
            raise Inconsistent("The displayed infinite fibre window needs a positive integer width.")
        for name in source["maps"]:
            word_pieces((name,), source["maps"])
        for law in source["global_laws"]:
            if word_pieces(tuple(law["left"]), source["maps"]) != word_pieces(tuple(law["right"]), source["maps"]):
                raise Inconsistent("An infinite source formula violates a stated global equation.")
        f = word_pieces(f_word, source["maps"])
        g = word_pieces(g_word, source["maps"])
        reader, interpolation = infinite_fibre_scene(entry["id"], f, g, list(f_word), list(g_word), question,
                                                    visible)
        p = compose_pieces(g, f)
        desired = p if target_kind == "idempotence" else canonical_pieces([(0, None, 0)])
        actual = compose_pieces(p, p) if target_kind == "idempotence" else p
        valid = actual == desired
        counterexample = None
        if not valid:
            # Compare all finite breakpoints, then the last unbounded interval.
            candidates = sorted({0} | {piece[0] for piece in actual + desired})
            bad = next(n for n in candidates if eval_pieces(actual, n) != eval_pieces(desired, n))
            counterexample = {"input": bad, "left_value": eval_pieces(actual, bad),
                              "right_value": eval_pieces(desired, bad)}
        scope = "The exact global piecewise-translation model; equations checked by interval composition."
        census = {"finite_exhaustion_available": False}
    else:
        if not isinstance(source["sets"][A_name], list) or not isinstance(source["sets"][B_name], list):
            raise Unsupported("Use exhaustive finite lists or the supported exact N formulas.")
        validate_finite_source(source, algebra)
        A, B = source["sets"][A_name], source["sets"][B_name]
        f = {str(b): eval_finite_word(f_word, b, source["maps"]) for b in B}
        g = {str(a): eval_finite_word(g_word, a, source["maps"]) for a in A}
        reader, interpolation = finite_fibre_scene(entry["id"], A, B, f, g, list(f_word), list(g_word), question)
        extras = [point["id"] for point in reader["points"] if not point["selected"]]
        valid = target_kind == "idempotence" or not extras
        counterexample = None
        if not valid:
            b = extras[0]
            counterexample = {"input": b, "left_value": g[str(f[str(b)])], "right_value": b}
        census = {"finite_exhaustion_available": True, "indices": len(A), "states": len(B),
                  "extra_values": len(extras), "accounting_equation": f"{len(B)} = {len(A)} + {len(extras)}"}
        scope = ("Every split pair with these finite cardinalities; the displayed data instantiate the uniform argument."
                 if valid else "The supplied full native model refutes the target.")
    reader["native"]["source_sets"] = deepcopy(source["sets"])
    reader["native"]["source_maps"] = deepcopy(source["maps"])
    reader["native"]["source_laws"] = deepcopy(source["global_laws"])
    if "cardinality_premise" in source:
        reader["native"]["cardinality_premise"] = deepcopy(source["cardinality_premise"])
    return {"id": entry["id"], "status": "PROVED" if valid else "REFUTED",
            "native_scope": scope, "native_confluence": algebra.confluence,
            "cut_search": cuts, "selected_split": selected,
            "census_certificate": census, "affine_interpolation": interpolation,
            "counterexample": counterexample, "reader": reader}


def cycle_decomposition(permutation: tuple[int, ...]) -> list[list[int]]:
    n = len(permutation)
    if sorted(permutation) != list(range(n)):
        raise Inconsistent("A declared permutation is not bijective.")
    visited: set[int] = set()
    cycles = []
    for start in range(n):
        if start in visited:
            continue
        cycle, current = [], start
        while current not in visited:
            visited.add(current)
            cycle.append(current)
            current = permutation[current]
        require(current == start, "A permutation cycle did not close at its first state.")
        cycles.append(cycle)
    return cycles


def lcm(a: int, b: int) -> int:
    return a // gcd(a, b) * b


def permutation_order(permutation: tuple[int, ...]) -> int:
    order = 1
    for cycle in cycle_decomposition(permutation):
        order = lcm(order, len(cycle))
    return order


def iterate(permutation: tuple[int, ...], value: int, count: int) -> int:
    cycle = [value]
    current = permutation[value]
    while current != value:
        cycle.append(current)
        current = permutation[current]
    return cycle[count % len(cycle)]


def satisfies_native_constraints(permutation: tuple[int, ...], constraints: dict) -> bool:
    fixed = sum(p == i for i, p in enumerate(permutation))
    if constraints.get("no_fixed", False) and fixed:
        return False
    condition = constraints.get("fixed_point_count")
    if condition is None:
        return True
    relation, value = condition["relation"], condition["value"]
    operations = {"eq": fixed == value, "le": fixed <= value, "ge": fixed >= value}
    if relation not in operations:
        raise Unsupported("Unknown native fixed-point count comparison.")
    return operations[relation]


def compile_permutation(entry: dict) -> dict:
    source, target = entry["source"], entry["target"]
    recognized_fields(source, {"set", "enumeration_exhaustive", "map_name", "constraints", "specimen", "scope"},
                      "permutation source")
    recognized_fields(target, {"kind", "map", "exponent"}, "permutation target")
    values = source["set"]
    validate_labels(values, "permutation domain")
    n = len(values)
    if source.get("enumeration_exhaustive") is not True:
        raise Unsupported("A finite permutation class needs an exhaustive finite domain.")
    if n > 7:
        raise Unsupported("The finite class enumerator has a declared bound of seven values.")
    constraints = source["constraints"]
    recognized_fields(constraints, {"total", "bijective", "no_fixed", "fixed_point_count"}, "permutation constraints")
    if constraints.get("total") is not True or constraints.get("bijective") is not True:
        raise Unsupported("This native class enumerator requires totality and bijectivity.")
    if "no_fixed" in constraints and type(constraints["no_fixed"]) is not bool:
        raise Unsupported("The no_fixed constraint must be Boolean.")
    fixed = constraints.get("fixed_point_count")
    if fixed is not None:
        recognized_fields(fixed, {"relation", "value"}, "fixed-point count constraint")
        if fixed["relation"] not in ("eq", "le", "ge") or type(fixed["value"]) is not int or fixed["value"] < 0:
            raise Unsupported("A fixed-point count needs eq/le/ge and a nonnegative integer.")
    if target["kind"] != "iterate_is_identity" or type(target["exponent"]) is not int or target["exponent"] < 0:
        raise Unsupported("The periodic branch requires a nonnegative integer return exponent.")
    if target["map"] != source["map_name"]:
        raise Unsupported("The target map differs from the declared native permutation.")
    exponent = target["exponent"]
    admissible = [p for p in permutations(range(n)) if satisfies_native_constraints(p, constraints)]
    if not admissible:
        raise Inconsistent("The native permutation constraints have no model.")
    universal_period = 1
    for p in admissible:
        universal_period = lcm(universal_period, permutation_order(p))
    bad_model = next((p for p in admissible if exponent % permutation_order(p)), None)
    valid = bad_model is None
    counterexample = None
    if bad_model is not None:
        x = next(i for i in range(n) if iterate(bad_model, i, exponent) != i)
        counterexample = {"permutation": {str(values[i]): values[bad_model[i]] for i in range(n)},
                          "input": values[x], "after": values[iterate(bad_model, x, exponent)]}
    table = source.get("specimen")
    if table is None:
        specimen = bad_model if bad_model is not None else admissible[0]
    else:
        if set(table) != {str(x) for x in values}:
            raise Inconsistent("The specimen is not total.")
        if any(type(value) not in (int, str) for value in table.values()):
            raise Inconsistent("The specimen uses a value outside the supported native label types.")
        try:
            specimen = tuple(values.index(table[str(x)]) for x in values)
        except ValueError as error:
            raise Inconsistent("The specimen leaves the declared set.") from error
        if specimen not in admissible:
            raise Inconsistent("The specimen violates the native class constraints.")
    cycles = cycle_decomposition(specimen)
    # A single solved page action is exact for a three-point native specimen.
    # Larger finite native classes are still decided, but no false universal
    # one-action realization is asserted by this implementation.
    if n != 3:
        reader = {"id": entry["id"], "kind": "native_cycles", "native": {
            "labels": values, "successor": list(specimen),
            "cycles": [[values[i] for i in cycle] for cycle in cycles]},
            "census": {"finite": True, "exhaustive": True, "state_count": n},
            "question": target,
            "drawing_status": "Separate cycle panels are required by this implementation; no single affine action is claimed."}
        interpolation = None
    else:
        frame = [(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))]
        matrix = interpolate_affine(frame, [frame[specimen[i]] for i in range(3)])
        reader = {"id": entry["id"], "kind": "affine_permutation", "points": [
            {"id": values[i], "x": rational_json(frame[i][0]), "y": rational_json(frame[i][1])} for i in range(3)],
            "columns": [], "matrix": [point_json(row) for row in matrix],
            "native": {"map_name": source["map_name"], "labels": values, "successor": list(specimen),
                       "source_table": {str(values[i]): values[specimen[i]] for i in range(3)},
                       "constraints": deepcopy(constraints)},
            "census": {"finite": True, "exhaustive": True, "state_count": 3},
            "question": target,
            "premises": ["The three displayed labels exhaust the native set.",
                         "The native map is a bijection.", f"Native fixed-point condition: {constraints.get('fixed_point_count', 'none')}"],
            "legend": {"cursor": "One application moves the probe by the solved affine map; native state marks remain fixed."}}
        interpolation = {"reference_points": [point_json(p) for p in frame],
                         "native_successor_indices": list(specimen), "matrix": reader["matrix"]}
    return {"id": entry["id"], "status": "PROVED" if valid else "REFUTED",
            "native_scope": "Every permutation in the fully enumerated native constraint class.",
            "native_model_count": len(admissible), "minimum_universal_positive_return_exponent": universal_period,
            "requested_exponent": exponent, "counterexample": counterexample,
            "specimen_cycle_lengths": [len(c) for c in cycles], "affine_interpolation": interpolation,
            "reader": reader}


def compile_entry(entry: dict) -> dict:
    # Deliberately construct a whitelist. Neither extra annotations nor fields
    # containing expected native answers can reach a constructor.
    native = {key: deepcopy(entry[key]) for key in ("id", "native_kind", "source", "target")}
    try:
        if entry.get("word_order", "outermost_to_innermost") != "outermost_to_innermost":
            raise Unsupported("Only outermost-to-innermost native word notation is supported.")
        if native["native_kind"] == "typed_unary_maps":
            return compile_split(native)
        if native["native_kind"] == "finite_permutation_class":
            return compile_permutation(native)
        raise Unsupported("Unknown native input kind.")
    except Unsupported as error:
        return {"id": native["id"], "status": "UNSUPPORTED", "reason": str(error),
                "native_target_refuted": False}
    except Inconsistent as error:
        return {"id": native["id"], "status": "INCONSISTENT_PREMISES", "reason": str(error),
                "native_target_refuted": False}
    except (KeyError, TypeError, IndexError) as error:
        return {"id": native["id"], "status": "INCONSISTENT_PREMISES",
                "reason": f"Invalid native input schema: {type(error).__name__}: {error}", "native_target_refuted": False}


def expand_entries(payload: dict) -> list[dict]:
    entries = payload.get("inputs", [payload])
    result = []
    for entry in entries:
        result.append({key: entry[key] for key in ("id", "native_kind", "source", "target", "word_order") if key in entry})
        changed = entry.get("changed_hypothesis")
        if changed:
            result.append({"id": entry["id"] + "_changed", "native_kind": entry["native_kind"],
                           "source": changed["source"], "target": changed["target"],
                           "word_order": entry.get("word_order", "outermost_to_innermost")})
            if "additional_changed_target" in changed:
                result.append({"id": entry["id"] + "_changed_target", "native_kind": entry["native_kind"],
                               "source": changed["source"], "target": changed["additional_changed_target"],
                               "word_order": entry.get("word_order", "outermost_to_innermost")})
    return result


def compile_payload(payload: dict) -> tuple[dict, dict]:
    results = [compile_entry(entry) for entry in expand_entries(payload)]
    return ({"schema": "q182-native-first-producer-v1", "results": results},
            {"schema": "q182-native-first-reader-v1", "scenarios": [r["reader"] for r in results if "reader" in r],
             "contract": "Source premises and marks only; no producer verdicts, proof-search traces or target-composite tables."})


def make_split_input(identifier: str, f: list[int], g: list[int], kind: str = "identity") -> dict:
    A, B = list(range(len(g))), list(range(len(f)))
    source = {"sets": {"A": A, "B": B}, "all_set_enumerations_exhaustive": True,
              "maps": {"f": {"domain": "B", "codomain": "A", "values": {str(b): f[b] for b in B}},
                       "g": {"domain": "A", "codomain": "B", "values": {str(a): g[a] for a in A}}},
              "global_laws": [{"left": ["f", "g"], "right": [], "identity_type": "A"}]}
    if len(A) == len(B):
        source["cardinality_premise"] = {"left_set": "A", "relation": "eq", "right_set": "B"}
    target = ({"kind": "word_is_identity", "word": ["g", "f"], "type": "B"} if kind == "identity" else
              {"kind": "word_equation", "left": ["g", "f", "g", "f"], "right": ["g", "f"], "type": "B"})
    return {"id": identifier, "native_kind": "typed_unary_maps", "source": source, "target": target}


def make_infinite_input(identifier: str, cutoff: int = 0, kind: str = "identity") -> dict:
    if cutoff < 0:
        raise ValueError("The tail cutoff must be nonnegative.")
    up = ([[0, cutoff, 0]] if cutoff else []) + [[cutoff, None, 1]]
    down = [[0, cutoff + 1, 0], [cutoff + 1, None, -1]]
    source = {"sets": {"N": "N"}, "maps": {
        "f": {"domain": "N", "codomain": "N", "formula": {"kind": "piecewise_translation", "pieces": down}},
        "g": {"domain": "N", "codomain": "N", "formula": {"kind": "piecewise_translation", "pieces": up}}},
        "global_laws": [{"left": ["f", "g"], "right": [], "identity_type": "N"}], "visible_columns": 6}
    target = ({"kind": "word_is_identity", "word": ["g", "f"], "type": "N"} if kind == "identity" else
              {"kind": "word_equation", "left": ["g", "f", "g", "f"], "right": ["g", "f"], "type": "N"})
    return {"id": identifier, "native_kind": "typed_unary_maps", "source": source, "target": target}


def default_inputs() -> dict:
    finite = make_split_input("finite_six", [4, 2, 0, 5, 3, 1], [2, 5, 1, 4, 0, 3])
    unequal = make_split_input("finite_surplus", [0, 2, 0, 1, 2], [2, 3, 1])
    inputs = [finite, unequal, make_infinite_input("infinite_shift"),
              make_infinite_input("infinite_idempotence", kind="idempotence")]
    for identifier, permutation, fixed in [("cycle_three", [1, 2, 0], {"relation": "eq", "value": 0}),
                                          ("swap_with_fixed", [1, 0, 2], {"relation": "le", "value": 1})]:
        inputs.append({"id": identifier, "native_kind": "finite_permutation_class", "source": {
            "set": [0, 1, 2], "enumeration_exhaustive": True, "map_name": "r",
            "constraints": {"total": True, "bijective": True, "fixed_point_count": fixed},
            "specimen": {str(i): p for i, p in enumerate(permutation)}},
            "target": {"kind": "iterate_is_identity", "map": "r", "exponent": 3}})
    return {"schema": "q182-native-first-inputs-v1", "inputs": inputs}


def audit_reader_finite(reader: dict, f: list[int], g: list[int]) -> None:
    points = {p["id"]: p for p in reader["points"]}
    columns = {c["id"]: c for c in reader["columns"]}
    matrix = [[Fraction(x) for x in row] for row in reader["matrix"]]
    require(len(points) == len(f), "Reader lost native value identities.")
    for b in range(len(f)):
        point = points[b]
        require(point["column"] == f[b], "The reader cannot reconstruct f.")
        coordinate = (Fraction(point["x"]), Fraction(point["y"]))
        output = affine_apply(matrix, coordinate)
        matches = [q["id"] for q in points.values() if output == (Fraction(q["x"]), Fraction(q["y"]))]
        require(matches == [g[f[b]]], "Affine cursor endpoint disagrees with the native composite.")
    for a in range(len(g)):
        require(columns[a]["selected"] == g[a], "The reader cannot reconstruct g.")


def self_test(directory: Path) -> dict:
    counts = []
    total = 0
    for m in range(1, 5):
        for n in range(m, 5):
            count = 0
            for g in permutations(range(n), m):
                remaining = [b for b in range(n) if b not in g]
                for attachments in product(range(m), repeat=len(remaining)):
                    f = [0] * n
                    for a, b in enumerate(g):
                        f[b] = a
                    for b, a in zip(remaining, attachments):
                        f[b] = a
                    entry = make_split_input("audit", f, list(g))
                    result = compile_entry(entry)
                    require(result["status"] == ("PROVED" if m == n else "REFUTED"), "Wrong finite split verdict.")
                    audit_reader_finite(result["reader"], f, list(g))
                    alternate = deepcopy(entry)
                    alternate["target"] = {"kind": "word_equation", "left": ["g", "f", "g", "f"],
                                           "right": ["g", "f"], "type": "B"}
                    alternate_result = compile_entry(alternate)
                    require(alternate_result["status"] == "PROVED", "Idempotence was not reconstructed.")
                    require({k: v for k, v in result["reader"].items() if k != "question"} ==
                            {k: v for k, v in alternate_result["reader"].items() if k != "question"},
                            "Changing identity to idempotence changed the source-derived image.")
                    count += 1
            counts.append({"index_size": m, "state_size": n, "all_split_pairs": count})
            total += count
    empty = compile_entry(make_split_input("empty", [], []))
    require(empty["status"] == "PROVED" and not empty["reader"]["points"], "Empty finite case failed.")
    # Typed critical pairs, including a nonconfluent native presentation.
    signature = {name: {"domain": "X", "codomain": "X"} for name in ("a", "b", "c")}
    try:
        NativeWords(signature, [{"left": ["a", "b"], "right": []}, {"left": ["b", "c"], "right": []}])
        raise AssertionError("Nonconfluent native orientation accepted.")
    except Unsupported:
        pass
    cyclic = NativeWords(signature, [{"left": ["a", "a", "a"], "right": []}])
    require(cyclic.confluence["all_joinable"], "Joinable self-overlaps were rejected.")
    missing = make_split_input("missing", [0, 1], [0, 1])
    missing["target"]["word"] = ["f", "g"]
    missing["target"]["type"] = "A"
    require(compile_entry(missing)["status"] == "UNSUPPORTED", "A missing split was mistaken for refutation.")
    # Same source information under a renamed native alphabet.
    renamed = make_split_input("renamed", [1, 0], [1, 0])
    renamed["source"]["maps"] = {"alpha": renamed["source"]["maps"]["f"], "omega": renamed["source"]["maps"]["g"]}
    renamed["source"]["global_laws"][0]["left"] = ["alpha", "omega"]
    renamed["target"]["word"] = ["omega", "alpha"]
    renamed_result = compile_entry(renamed)
    require(renamed_result["status"] == "PROVED", "Native symbol renaming changed the method.")
    require(renamed_result["selected_split"]["f_word"] == ["alpha"], "Renamed split was not derived.")
    # Guardrails are semantic: unsupported syntax is never treated as a false
    # target, and a query about one map is not answered using another map.
    guarded = []
    def expect_guard(name: str, entry: dict, expected: str) -> None:
        result = compile_entry(entry)
        require(result["status"] == expected, f"Wrong outcome for native guard: {name}.")
        require(result["native_target_refuted"] is False, f"Guard {name} was misreported as refutation.")
        guarded.append({"case": name, "status": result["status"]})

    wrong_map = deepcopy(default_inputs()["inputs"][-1])
    wrong_map["target"]["map"] = "undeclared"
    expect_guard("target names undeclared permutation", wrong_map, "UNSUPPORTED")
    for exponent in (-1, 1.5, True, "9"):
        wrong_exponent = deepcopy(default_inputs()["inputs"][-1])
        wrong_exponent["target"]["exponent"] = exponent
        expect_guard(f"invalid exponent {exponent!r}", wrong_exponent, "UNSUPPORTED")
    unknown_constraint = deepcopy(default_inputs()["inputs"][-1])
    unknown_constraint["source"]["constraints"]["must_be_a_three_cycle"] = True
    expect_guard("unrecognized native constraint", unknown_constraint, "UNSUPPORTED")
    unknown_source = make_split_input("unknown_source", [0, 1], [0, 1])
    unknown_source["source"]["additional_semantic_premise"] = "not interpreted"
    expect_guard("unrecognized source premise", unknown_source, "UNSUPPORTED")
    collisions = make_split_input("collision", [0, 1], [0, 1])
    collisions["source"]["sets"]["A"] = [1, "1"]
    expect_guard("JSON table key collision", collisions, "INCONSISTENT_PREMISES")
    wrong_order = make_split_input("wrong_order", [0, 1], [0, 1])
    wrong_order["word_order"] = "innermost_to_outermost"
    expect_guard("unrecognized word convention", wrong_order, "UNSUPPORTED")
    empty_word = make_split_input("empty_word", [0, 1], [0, 1])
    empty_word["target"]["word"] = []
    expect_guard("empty selected word outside split fragment", empty_word, "UNSUPPORTED")
    mixed = make_infinite_input("mixed_types")
    mixed["source"]["sets"]["Other"] = [0, 1]
    expect_guard("infinite formulas with a non-N declared type", mixed, "UNSUPPORTED")
    # Exact symbolic infinite checks; every listed interval covers its whole domain.
    infinite = []
    for cutoff in (0, 1, 7, 1000):
        result = compile_entry(make_infinite_input(f"tail_{cutoff}", cutoff))
        require(result["status"] == "REFUTED", "A tail-shift defect was missed.")
        require(result["counterexample"] == {"input": cutoff, "left_value": cutoff + 1, "right_value": cutoff},
                "Wrong symbolic tail-shift witness.")
        alternate = compile_entry(make_infinite_input(f"tail_{cutoff}", cutoff, "idempotence"))
        require(alternate["status"] == "PROVED",
                "Infinite idempotence failed.")
        require({k: v for k, v in result["reader"].items() if k != "question"} ==
                {k: v for k, v in alternate["reader"].items() if k != "question"},
                "The infinite source image changed with the requested inference.")
        infinite.append({"cutoff": cutoff, "counterexample": result["counterexample"], "method": "exact interval composition"})
    defaults = [compile_entry(e) for e in default_inputs()["inputs"]]
    cyclic_result, swap_result = defaults[-2:]
    require(cyclic_result["native_model_count"] == 2 and cyclic_result["minimum_universal_positive_return_exponent"] == 3,
            "Wrong three-state derangement class.")
    require(swap_result["native_model_count"] == 5 and swap_result["minimum_universal_positive_return_exponent"] == 6,
            "Wrong changed three-state class.")
    require(cyclic_result["status"] == "PROVED" and swap_result["status"] == "REFUTED", "Wrong changed return verdict.")
    unrestricted = deepcopy(default_inputs()["inputs"][-1])
    del unrestricted["source"]["constraints"]["fixed_point_count"]
    unrestricted_result = compile_entry(unrestricted)
    require(unrestricted_result["native_model_count"] == 6 and
            unrestricted_result["minimum_universal_positive_return_exponent"] == 6,
            "The unrestricted three-state class was not completely enumerated.")
    no_fixed = deepcopy(default_inputs()["inputs"][-2])
    del no_fixed["source"]["constraints"]["fixed_point_count"]
    no_fixed["source"]["constraints"]["no_fixed"] = True
    no_fixed_result = compile_entry(no_fixed)
    require(no_fixed_result["native_model_count"] == 2 and
            no_fixed_result["minimum_universal_positive_return_exponent"] == 3,
            "The no_fixed constraint was not interpreted.")
    affine_checks = []
    identity = affine_power([[Fraction(0)] * 3 for _ in range(2)], 0)
    split_matrix, _ = derive_split_gesture()
    require(affine_power(split_matrix, 2) == split_matrix, "Derived split gesture is not idempotent.")
    for result in defaults[-2:]:
        matrix = [[Fraction(x) for x in row] for row in result["reader"]["matrix"]]
        period = lcm(*result["specimen_cycle_lengths"]) if len(result["specimen_cycle_lengths"]) == 2 else result["specimen_cycle_lengths"][0]
        require(affine_power(matrix, period) == identity, "Solved affine action has the wrong native period.")
        affine_checks.append({"id": result["id"], "matrix": result["reader"]["matrix"], "native_period": period})
    independent_results = []
    digests = {"engine_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    independent_path = directory / "Q182-02-independent-inputs.json"
    if independent_path.exists():
        payload = json.loads(independent_path.read_text())
        producer, readers = compile_payload(payload)
        native_only = {"schema": "q182-native-only-inputs-v1", "inputs": expand_entries(payload)}
        native_only_path = directory / "independent-native-only.json"
        write_json(native_only_path, native_only)
        require(compile_payload(json.loads(native_only_path.read_text())) == (producer, readers),
                "Compiling stripped native inputs changed the result.")
        digests["independent_input_sha256"] = hashlib.sha256(independent_path.read_bytes()).hexdigest()
        digests["independent_native_only_sha256"] = hashlib.sha256(native_only_path.read_bytes()).hexdigest()
        procedure = directory / "Q182-02-procedure.md"
        if procedure.exists():
            digests["frozen_procedure_sha256"] = hashlib.sha256(procedure.read_bytes()).hexdigest()
        # The compiler does not read audit-only fields; replace all with nonsense.
        changed = deepcopy(payload)
        for item in changed["inputs"]:
            item["audit_only_native_witness"] = {"wrong": "This field must never affect compilation."}
        require(compile_payload(changed) == (producer, readers), "Expected-result annotations leaked into construction.")
        independent_results = [{"id": r["id"], "status": r["status"],
                                "cut": r.get("selected_split", {}).get("cut_after"),
                                "native_model_count": r.get("native_model_count"),
                                "return_exponent": r.get("minimum_universal_positive_return_exponent")}
                               for r in producer["results"]]
        wanted = ["PROVED", "REFUTED", "PROVED", "PROVED", "REFUTED"]
        require([r["status"] for r in producer["results"]] == wanted, "Independent inputs failed.")
        require(producer["results"][0]["selected_split"]["cut_after"] == 2, "Composite split was not discovered.")
        changed_reader = producer["results"][1]["reader"]
        changed_target_reader = producer["results"][2]["reader"]
        require({k: v for k, v in changed_reader.items() if k not in ("id", "question")} ==
                {k: v for k, v in changed_target_reader.items() if k not in ("id", "question")},
                "The independent changed-inference figure was not source invariant.")
        (directory / "independent-compiled.json").write_text(json.dumps(producer, indent=2) + "\n")
        (directory / "independent-reader.json").write_text(json.dumps(readers, indent=2) + "\n")
    return {"status": "PASS", "all_finite_split_pairs_checked": total, "empty_case_checked": True,
            "file_sha256": digests, "semantic_guard_checks": guarded,
            "finite_split_counts": counts,
            "tests": ["Native typed rewrite termination and critical pairs", "Unsupported is distinct from refuted",
                      "Native alphabet renaming", "Identity and idempotence inference require different evidence",
                      "Every reader state is distinct; all f and g data recoverable",
                      "Identity and idempotence use the same source-derived image",
                      "Exact affine endpoint equals native composite for every finite audited state",
                      "Exact symbolic infinite interval composition", "Expected-answer annotations ignored"],
            "symbolic_infinite_checks": infinite, "derived_affine_checks": affine_checks,
            "independent_inputs": independent_results,
            "limits": ["Finite implementation audits supplement the unbounded mathematical proof.",
                       "The finite permutation-class enumerator is limited to seven values.",
                       "The implemented single-action permutation reader figure is for three native states.",
                       "A failed split certificate search does not refute the native target.",
                       "Finite subsets of an infinite scene never license a closed finite census."]}


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--self-test", action="store_true", help="run all exact finite checks and write checks.json")
    mode.add_argument("--compile", type=Path, help="compile a native input or input bundle")
    parser.add_argument("--output", type=Path, help="producer JSON destination")
    parser.add_argument("--reader-data", type=Path, help="reader-only JSON destination")
    args = parser.parse_args()
    directory = Path(__file__).resolve().parent
    if args.compile:
        producer, reader = compile_payload(json.loads(args.compile.read_text()))
        output = args.output or directory / "compiled.json"
        write_json(output, producer)
        if args.reader_data:
            write_json(args.reader_data, reader)
        print(json.dumps({"producer_output": str(output),
                          "verdicts": [{"id": r["id"], "status": r["status"]} for r in producer["results"]]}, indent=2))
    else:
        inputs = default_inputs()
        write_json(directory / "inputs.json", inputs)
        producer, reader = compile_payload(inputs)
        write_json(directory / "compiled.json", producer)
        write_json(args.reader_data or directory / "reader-data.json", reader)
        checks = self_test(directory)
        output = args.output or directory / "checks.json"
        write_json(output, checks)
        print(json.dumps({"status": checks["status"], "all_finite_split_pairs_checked": checks["all_finite_split_pairs_checked"],
                          "independent_inputs": checks["independent_inputs"], "checks": str(output)}, indent=2))


if __name__ == "__main__":
    main()
