#!/usr/bin/env python3
"""Verify and minimize wire palettes for unary and scalar relation tables.

Scope
-----
Every generator must have arity 1 -> 1 or 0 -> 0.  The palette is finite and
nonempty.  Composition is Boolean relational composition; tensor is Cartesian
product.  Wire permutations are free.

Public API
----------
UnaryModel(size, unary, scalars={}, name="") accepts unary tables either as
iterables of (input, output) pairs in range(size), or as nonnegative bit masks:
bit (input * size + output) records membership.  Scalar tables are booleans.
verify_candidate(family, candidate, mode="equivalent") terminates with a proof
by finite saturation or an explicit pair of distinguishing diagrams.  Modes
"preserves" and "reflects" test the two implications separately.
synthesize_minimum(family) checks palettes in increasing order and returns the
minimum model, or a certified negative answer.  The exhaustive procedure can
be extremely expensive: a palette of size d has 2**(u*d*d+s) assignments of
tables for u unary and s scalar symbols.  max_size limits the search explicitly;
a negative capped search returns exists=None, never a false nonexistence claim.

Command line
------------
python3 tools/unary_wires.py --self-test
python3 tools/unary_wires.py verify input.json
python3 tools/unary_wires.py minimize input.json

JSON uses {"models": [...], "candidate": {...}} for verification and
{"models": [...]} for minimization.  A model is, for example,
{"size": 2, "unary": {"f": [[0, 1], [1, 0]]}, "scalars": {"s": true}}.
Use '-' instead of a filename to read standard input.  Both decisions,
positive and negative, exit with status 0.  Invalid input exits with status 2.

Why the verifier terminates and is exact
---------------------------------------
1. Unary words have values in the finite joint relation monoid M of all supplied
   models and the candidate.  Compute M and retain one word per value.
2. Normalize a parallel pair to matchings R_j(x_j,y_j) and
   S_j(x_j,y_pi(j)).  Cycles of pi give independent tensor factors.  A cycle has
   one of five statuses per model: 00, 01, 10, 11=, or 11!=.  The digits indicate
   nonemptiness.  A length-one cycle compares two relation tables directly.
3. On a longer cycle with nonempty sides, equality is equivalent to all R_j and
   S_j being rectangles, dom(R_j)=dom(S_j), and ran(S_j)=ran(R_pi(j)).  Necessity
   follows by projecting the equal products onto (x_j,y_j); those variables lie
   in different factors on the other side.  Sufficiency follows by writing both
   products as the same product of unary marginal sets.
4. These tests are recognized by a finite automaton over M x M: retain the first
   and last letters and conjunction masks for left nonemptiness, right
   nonemptiness, and the rectangle/marginal tests.  The implementation merges
   letters with identical relevant profiles; this preserves every cycle status.
5. Scalars form a finite Boolean-mask monoid.  Combining scalar-pair and cycle
   statuses under tensor requires a further closure in the finite monoid of
   at most 5**q status vectors, for q models.  Every diagram pair is covered.

Why the palette bound used for minimization is sufficient
-------------------------------------------------------
If a family has a faithful single Rel interpretation, some nonempty subfamily
has a faithful Cartesian product interpretation.  Choose an inclusion-minimal
subfamily J with the original equality kernel.  For each essential i in J,
choose a pair distinguished by i and equal in all other J coordinates.  If a
diagram p is nonempty in i, tensoring this pair by p proves that its faithful
single interpretation sends p to a nonempty relation.  Tensor cancellation in
Rel then shows that the coordinates where p is nonempty still separate every
original distinction.  Minimality forces that support to equal J.  Hence every
p is either empty in all J coordinates or nonempty in all of them, and products
both preserve and reflect equality.  The singleton-subfamily case is immediate.
Consequently the full product of the input palette sizes is an upper bound on
the minimum palette whenever a representation exists.  This bound does not
assert that the full product interpretation itself is faithful.

This file uses only the Python standard library (Python 3.10 or later).
"""

from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass, field
from itertools import permutations, product
import json
import math
from pathlib import Path
import random
import sys
from types import MappingProxyType
from typing import Any, Iterable, Mapping, Sequence
import unittest


STATUS_NAMES = ("00", "01", "10", "11=", "11!=")
EQUAL_STATUSES = frozenset((0, 3))


def relation_mask(size: int, table: int | Iterable[tuple[int, int]]) -> int:
    """Validate and encode a binary relation using row-major bit positions."""
    if type(table) is int:
        if table < 0 or table >= 1 << (size * size):
            raise ValueError(f"relation bit mask must lie in [0, 2**{size * size})")
        return int(table)
    try:
        pairs = iter(table)
    except TypeError as error:
        raise ValueError("unary table must be an integer bit mask or an iterable of pairs") from error
    answer = 0
    for pair in pairs:
        try:
            x, y = pair
        except (TypeError, ValueError) as error:
            raise ValueError("each unary-table entry must be an input/output pair") from error
        if type(x) is not int or type(y) is not int or not (0 <= x < size and 0 <= y < size):
            raise ValueError(f"relation entries must be integers in range({size})")
        answer |= 1 << (x * size + y)
    return answer


def relation_pairs(size: int, table: int) -> tuple[tuple[int, int], ...]:
    """Decode a relation mask in lexicographic order."""
    return tuple((x, y) for x in range(size) for y in range(size)
                 if table & (1 << (x * size + y)))


def identity_relation(size: int) -> int:
    return sum(1 << (x * size + x) for x in range(size))


def compose_relations(size: int, first: int, second: int) -> int:
    """Return 'first, then second', using existential Boolean composition."""
    row_mask = (1 << size) - 1
    rows = tuple((second >> (size * y)) & row_mask for y in range(size))
    answer = 0
    for x in range(size):
        intermediates = (first >> (size * x)) & row_mask
        output = 0
        while intermediates:
            bit = intermediates & -intermediates
            output |= rows[bit.bit_length() - 1]
            intermediates ^= bit
        answer |= output << (size * x)
    return answer


def _relation_profile(size: int, table: int) -> tuple[bool, bool, int, int]:
    row_mask = (1 << size) - 1
    rows = tuple((table >> (size * x)) & row_mask for x in range(size))
    domain = sum(1 << x for x, row in enumerate(rows) if row)
    image = 0
    for row in rows:
        image |= row
    rectangular = all(row == 0 or row == image for row in rows)
    return bool(table), rectangular, domain, image


@dataclass(frozen=True)
class UnaryModel:
    size: int
    unary: Mapping[str, int | Iterable[tuple[int, int]]]
    scalars: Mapping[str, bool] = field(default_factory=dict)
    name: str = ""

    def __post_init__(self):
        if type(self.size) is not int or self.size < 1:
            raise ValueError("a palette size must be a positive integer")
        if not isinstance(self.unary, Mapping) or not isinstance(self.scalars, Mapping):
            raise ValueError("unary and scalars must be mappings keyed by symbol names")
        if any(not isinstance(key, str) or not key for key in (*self.unary, *self.scalars)):
            raise ValueError("generator names must be nonempty strings")
        if self.unary.keys() & self.scalars.keys():
            raise ValueError("a generator cannot have both unary and scalar arity")
        if any(type(value) is not bool for value in self.scalars.values()):
            raise ValueError("scalar tables must be booleans")
        if not isinstance(self.name, str):
            raise ValueError("model name must be a string")
        object.__setattr__(self, "unary", MappingProxyType({
            key: relation_mask(self.size, value) for key, value in sorted(self.unary.items())
        }))
        object.__setattr__(self, "scalars", MappingProxyType(dict(sorted(self.scalars.items()))))

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UnaryModel:
        if not isinstance(data, Mapping):
            raise ValueError("each model must be a JSON object")
        unknown = set(data) - {"size", "unary", "scalars", "name"}
        if unknown:
            raise ValueError(f"unsupported model fields: {sorted(unknown)}")
        if "size" not in data:
            raise ValueError("each model requires a size")
        return cls(data["size"], data.get("unary", {}), data.get("scalars", {}), data.get("name", ""))

    def as_dict(self) -> dict[str, Any]:
        answer = {"size": self.size,
                  "unary": {key: [list(pair) for pair in relation_pairs(self.size, value)]
                            for key, value in self.unary.items()},
                  "scalars": dict(self.scalars)}
        if self.name:
            answer["name"] = self.name
        return answer


@dataclass(frozen=True)
class Diagram:
    """Path j starts at input j and ends at output permutation[j]."""
    paths: tuple[tuple[str, ...], ...]
    permutation: tuple[int, ...]
    scalars: tuple[str, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "paths", tuple(tuple(word) for word in self.paths))
        object.__setattr__(self, "permutation", tuple(self.permutation))
        object.__setattr__(self, "scalars", tuple(self.scalars))
        if sorted(self.permutation) != list(range(len(self.paths))):
            raise ValueError("output permutation must be a bijection of the path indices")

    def as_dict(self) -> dict[str, Any]:
        return {"boundary": [len(self.paths), len(self.paths)],
                "paths": [list(word) for word in self.paths],
                "output_permutation": list(self.permutation),
                "scalars": list(self.scalars)}


def _word_value(model: UnaryModel, word: Sequence[str]) -> int:
    answer = identity_relation(model.size)
    for name in word:
        if name not in model.unary:
            raise ValueError(f"unknown unary symbol {name!r}")
        answer = compose_relations(model.size, answer, model.unary[name])
    return answer


def _scalar_value(model: UnaryModel, names: Sequence[str]) -> bool:
    if any(name not in model.scalars for name in names):
        raise ValueError("diagram uses an unknown scalar symbol")
    return all(model.scalars[name] for name in names)


def evaluate_diagram(model: UnaryModel, diagram: Diagram) -> frozenset:
    """Enumerate the actual boundary relation; intended for small witnesses.

    This utility can require space exponential in the boundary width.  The
    verifier itself never enumerates these boundary relations.
    """
    tables = tuple(_word_value(model, word) for word in diagram.paths)
    if not _scalar_value(model, diagram.scalars):
        return frozenset()
    answer = set()
    for row in product(*(relation_pairs(model.size, table) for table in tables)):
        output = [0] * len(row)
        for j, (_, value) in enumerate(row):
            output[diagram.permutation[j]] = value
        answer.add((tuple(value for value, _ in row), tuple(output)))
    return frozenset(answer)


def relation_cycle_status(size: int, left: Sequence[int], right: Sequence[int]) -> int:
    """Status of identity-matched left factors versus one cyclic right matching."""
    if not left or len(left) != len(right):
        raise ValueError("a cycle requires equally many positive left and right factors")
    left_live, right_live = all(left), all(right)
    if not left_live:
        return 1 if right_live else 0
    if not right_live:
        return 2
    if len(left) == 1:
        return 3 if left[0] == right[0] else 4
    lprof = tuple(_relation_profile(size, table) for table in left)
    rprof = tuple(_relation_profile(size, table) for table in right)
    same = all(lprof[j][1] and rprof[j][1] and lprof[j][2] == rprof[j][2]
               and rprof[j][3] == lprof[(j + 1) % len(left)][3]
               for j in range(len(left)))
    return 3 if same else 4


def _tensor_status(first: tuple[int, ...], second: tuple[int, ...]) -> tuple[int, ...]:
    answer = []
    for a, b in zip(first, second):
        left_live = a in (2, 3, 4) and b in (2, 3, 4)
        right_live = a in (1, 3, 4) and b in (1, 3, 4)
        if not left_live:
            answer.append(1 if right_live else 0)
        elif not right_live:
            answer.append(2)
        else:
            answer.append(3 if a == 3 and b == 3 else 4)
    return tuple(answer)


def diagram_status(model: UnaryModel, left: Diagram, right: Diagram) -> int:
    """Compare two diagrams without enumerating their boundary tuples."""
    width = len(left.paths)
    if len(right.paths) != width:
        raise ValueError("only diagrams with the same boundary can be compared")
    lscalar, rscalar = _scalar_value(model, left.scalars), _scalar_value(model, right.scalars)
    answer = (3 if lscalar and rscalar else (2 if lscalar else (1 if rscalar else 0)),)
    lvalues = tuple(_word_value(model, word) for word in left.paths)
    rvalues = tuple(_word_value(model, word) for word in right.paths)
    inverse = [0] * width
    for j, output in enumerate(left.permutation):
        inverse[output] = j
    permutation = tuple(inverse[output] for output in right.permutation)
    visited = set()
    for start in range(width):
        if start in visited:
            continue
        indices = []
        j = start
        while j not in visited:
            visited.add(j)
            indices.append(j)
            j = permutation[j]
        status = relation_cycle_status(model.size, tuple(lvalues[j] for j in indices),
                                       tuple(rvalues[j] for j in indices))
        answer = _tensor_status(answer, (status,))
    return answer[0]


def _validate_family(models: Sequence[UnaryModel]) -> tuple[UnaryModel, ...]:
    models = tuple(models)
    if not models or any(not isinstance(model, UnaryModel) for model in models):
        raise ValueError("a family must be a nonempty sequence of UnaryModel values")
    unary, scalars = set(models[0].unary), set(models[0].scalars)
    if any(set(model.unary) != unary or set(model.scalars) != scalars for model in models):
        raise ValueError("all models must use exactly the same symbols and arities")
    return models


def _joint_monoid(models: Sequence[UnaryModel]):
    identity = tuple(identity_relation(model.size) for model in models)
    values = [identity]
    words = [()]
    seen = {identity}
    for old_index, old in enumerate(values):
        for name in models[0].unary:
            new = tuple(compose_relations(model.size, old[j], model.unary[name])
                        for j, model in enumerate(models))
            if new not in seen:
                seen.add(new)
                values.append(new)
                words.append(words[old_index] + (name,))
    return tuple(values), tuple(words)


@dataclass(frozen=True)
class _Factor:
    letters: tuple[tuple[int, int], ...] = ()
    left_scalars: tuple[str, ...] = ()
    right_scalars: tuple[str, ...] = ()


def _mask_status(q: int, left: int, right: int, equal: int) -> tuple[int, ...]:
    return tuple(0 if not left & (1 << j) and not right & (1 << j)
                 else 1 if not left & (1 << j)
                 else 2 if not right & (1 << j)
                 else 3 if equal & (1 << j) else 4
                 for j in range(q))


def _scalar_factors(models: Sequence[UnaryModel]):
    q = len(models)
    full = (1 << q) - 1
    masks = [full]
    words = {full: ()}
    for mask in masks:
        for name in models[0].scalars:
            generator = sum(1 << j for j, model in enumerate(models) if model.scalars[name])
            new = mask & generator
            if new not in words:
                masks.append(new)
                words[new] = words[mask] + (name,)
    for left, right in product(masks, repeat=2):
        yield _mask_status(q, left, right, full), _Factor(
            left_scalars=words[left], right_scalars=words[right])


def _cycle_factors(models: Sequence[UnaryModel], monoid: Sequence[tuple[int, ...]], stats: dict):
    q = len(models)
    profiles = tuple(tuple(_relation_profile(model.size, value[j])
                           for j, model in enumerate(models)) for value in monoid)
    seen_statuses = set()
    # Fixed points use full relation equality, not merely marginal information.
    for a, b in product(range(len(monoid)), repeat=2):
        status = tuple((0 if not monoid[b][j] else 1) if not monoid[a][j] else
                       (2 if not monoid[b][j] else (3 if monoid[a][j] == monoid[b][j] else 4))
                       for j in range(q))
        if status not in seen_statuses:
            seen_statuses.add(status)
            yield status, _Factor(letters=((a, b),))

    # For cycles of length >= 2 these profiles are an exact letter quotient.
    letters = []
    letter_keys = set()
    for a, b in product(range(len(monoid)), repeat=2):
        left = sum(1 << j for j in range(q) if profiles[a][j][0])
        right = sum(1 << j for j in range(q) if profiles[b][j][0])
        local = sum(1 << j for j in range(q) if profiles[a][j][1] and profiles[b][j][1]
                    and profiles[a][j][2] == profiles[b][j][2]) & left & right
        lranges = tuple(profiles[a][j][3] for j in range(q))
        rranges = tuple(profiles[b][j][3] for j in range(q))
        key = left, right, local, lranges, rranges
        if key not in letter_keys:
            letter_keys.add(key)
            letters.append((a, b, left, right, local, lranges, rranges))
    stats["cycle_letter_types"] = len(letters)
    edge_cache = {}

    def edge(previous: int, following: int) -> int:
        key = letters[previous][6], letters[following][5]
        if key not in edge_cache:
            edge_cache[key] = sum(1 << j for j in range(q) if key[0][j] == key[1][j])
        return edge_cache[key]

    for first, initial in enumerate(letters):
        parents = {}
        pending = deque()
        for second, letter in enumerate(letters):
            left, right = initial[2] & letter[2], initial[3] & letter[3]
            local = initial[4] & letter[4] & edge(first, second) & left & right
            state = second, left, right, local
            if state not in parents:
                parents[state] = None
                pending.append(state)
        while pending:
            state = pending.popleft()
            stats["cycle_states"] = stats.get("cycle_states", 0) + 1
            last, left, right, local = state
            status = _mask_status(q, left, right, local & edge(last, first))
            if status not in seen_statuses:
                seen_statuses.add(status)
                chain = []
                cursor = state
                while cursor is not None:
                    a, b = letters[cursor[0]][:2]
                    chain.append((a, b))
                    cursor = parents[cursor]
                chain.reverse()
                chain.insert(0, initial[:2])
                yield status, _Factor(letters=tuple(chain))
            for following, letter in enumerate(letters):
                new_left, new_right = left & letter[2], right & letter[3]
                new_local = local & letter[4] & edge(last, following) & new_left & new_right
                new = following, new_left, new_right, new_local
                if new not in parents:
                    parents[new] = state
                    pending.append(new)
    stats["cycle_statuses"] = len(seen_statuses)


def _assemble_diagrams(factors: Iterable[_Factor], words: Sequence[tuple[str, ...]]):
    left_paths, right_paths, right_permutation = [], [], []
    left_scalars, right_scalars = [], []
    for factor in factors:
        left_scalars.extend(factor.left_scalars)
        right_scalars.extend(factor.right_scalars)
        offset = len(left_paths)
        width = len(factor.letters)
        for j, (a, b) in enumerate(factor.letters):
            left_paths.append(words[a])
            right_paths.append(words[b])
            right_permutation.append(offset + (j + 1) % width)
    left = Diagram(tuple(left_paths), tuple(range(len(left_paths))), tuple(left_scalars))
    right = Diagram(tuple(right_paths), tuple(right_permutation), tuple(right_scalars))
    return left, right


@dataclass(frozen=True)
class Counterexample:
    left: Diagram
    right: Diagram
    statuses: tuple[int, ...]

    @property
    def source_equal(self) -> bool:
        return all(status in EQUAL_STATUSES for status in self.statuses[:-1])

    @property
    def candidate_equal(self) -> bool:
        return self.statuses[-1] in EQUAL_STATUSES

    def as_dict(self) -> dict[str, Any]:
        return {"left": self.left.as_dict(), "right": self.right.as_dict(),
                "source_equal": self.source_equal, "candidate_equal": self.candidate_equal,
                "model_statuses": [STATUS_NAMES[status] for status in self.statuses]}


@dataclass(frozen=True)
class VerificationResult:
    matches: bool
    mode: str
    witness: Counterexample | None
    stats: Mapping[str, int]

    def as_dict(self) -> dict[str, Any]:
        return {"matches": self.matches, "mode": self.mode,
                "witness": self.witness.as_dict() if self.witness else None,
                "stats": dict(self.stats)}


def verify_candidate(family: Sequence[UnaryModel], candidate: UnaryModel,
                     *, mode: str = "equivalent") -> VerificationResult:
    """Decide equality-kernel equivalence, preservation, or reflection exactly."""
    if mode not in ("equivalent", "preserves", "reflects"):
        raise ValueError("mode must be equivalent, preserves, or reflects")
    family = _validate_family(family)
    models = _validate_family((*family, candidate))
    q = len(models)
    monoid, words = _joint_monoid(models)
    stats = {"models": q, "joint_monoid_size": len(monoid), "cycle_states": 0,
             "cycle_letter_types": 0, "cycle_statuses": 0, "primitive_statuses": 0,
             "aggregate_statuses": 1}

    def discrepancy(status):
        source_equal = all(value in EQUAL_STATUSES for value in status[:-1])
        target_equal = status[-1] in EQUAL_STATUSES
        if mode == "preserves":
            return source_equal and not target_equal
        if mode == "reflects":
            return target_equal and not source_equal
        return source_equal != target_equal

    def failure(status, factors):
        left, right = _assemble_diagrams(factors, words)
        return VerificationResult(False, mode, Counterexample(left, right, status),
                                  MappingProxyType(dict(stats)))

    primitive = {}
    for generator in (_scalar_factors(models), _cycle_factors(models, monoid, stats)):
        for status, factor in generator:
            if status not in primitive:
                primitive[status] = factor
                stats["primitive_statuses"] = len(primitive)
                if discrepancy(status):
                    return failure(status, (factor,))

    identity = (3,) * q
    parents = {identity: None}
    pending = deque((identity,))
    while pending:
        old = pending.popleft()
        for factor_status in primitive:
            new = _tensor_status(old, factor_status)
            if new in parents:
                continue
            parents[new] = old, factor_status
            stats["aggregate_statuses"] = len(parents)
            if discrepancy(new):
                factors = []
                cursor = new
                while parents[cursor] is not None:
                    previous, used = parents[cursor]
                    factors.append(primitive[used])
                    cursor = previous
                factors.reverse()
                return failure(new, factors)
            pending.append(new)
    return VerificationResult(True, mode, None, MappingProxyType(dict(stats)))


@dataclass(frozen=True)
class SynthesisResult:
    model: UnaryModel | None
    candidates_checked: int
    upper_bound: int
    searched_through: int
    exhaustive: bool

    @property
    def exists(self) -> bool | None:
        if self.model is not None:
            return True
        return False if self.exhaustive else None

    def as_dict(self) -> dict[str, Any]:
        return {"exists": self.exists,
                "minimum_size": self.model.size if self.model is not None else None,
                "model": self.model.as_dict() if self.model is not None else None,
                "candidates_checked": self.candidates_checked,
                "palette_upper_bound": self.upper_bound,
                "searched_through": self.searched_through,
                "exhaustive": self.exhaustive}


def synthesize_minimum(family: Sequence[UnaryModel], *, max_size: int | None = None) -> SynthesisResult:
    """Synthesize the smallest palette; a capped failure has exists=None.

    With no cap this is a terminating algorithm, using the subproduct bound
    proved in the module documentation.  Its exhaustive enumeration is intended
    for small signatures and palettes, not as a practical complexity claim.
    """
    family = _validate_family(family)
    upper_bound = math.prod(model.size for model in family)
    if max_size is not None and (type(max_size) is not int or max_size < 1):
        raise ValueError("max_size must be a positive integer")
    limit = upper_bound if max_size is None else min(upper_bound, max_size)
    unary_names, scalar_names = tuple(family[0].unary), tuple(family[0].scalars)
    checked = 0
    for size in range(1, limit + 1):
        for tables in product(range(1 << (size * size)), repeat=len(unary_names)):
            for truths in product((False, True), repeat=len(scalar_names)):
                candidate = UnaryModel(size, dict(zip(unary_names, tables)),
                                       dict(zip(scalar_names, truths)))
                checked += 1
                if verify_candidate(family, candidate).matches:
                    return SynthesisResult(candidate, checked, upper_bound, size, True)
    return SynthesisResult(None, checked, upper_bound, limit, limit == upper_bound)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--self-test", action="store_true", help="run the built-in verification suite")
    commands = parser.add_subparsers(dest="command")
    verify = commands.add_parser("verify", help="compare a candidate with the family")
    verify.add_argument("input", help="JSON file, or '-' for standard input")
    verify.add_argument("--mode", choices=("equivalent", "preserves", "reflects"), default="equivalent")
    minimize = commands.add_parser("minimize", help="synthesize a minimum palette")
    minimize.add_argument("input", help="JSON file, or '-' for standard input")
    minimize.add_argument("--max-size", type=int, help="cap the search; failure below the bound is inconclusive")
    args = parser.parse_args(argv)
    if args.self_test:
        if args.command:
            parser.error("--self-test cannot be combined with a command")
        return 0 if _run_self_tests() else 1
    if not args.command:
        parser.error("choose verify, minimize, or --self-test")
    try:
        text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        data = json.loads(text)
        if not isinstance(data, dict) or "models" not in data or not isinstance(data["models"], list):
            raise ValueError("input must be an object with a models array")
        family = [UnaryModel.from_dict(model) for model in data["models"]]
        if args.command == "verify":
            if "candidate" not in data:
                raise ValueError("verification requires a candidate model")
            result = verify_candidate(family, UnaryModel.from_dict(data["candidate"]), mode=args.mode)
        else:
            result = synthesize_minimum(family, max_size=args.max_size)
    except (OSError, ValueError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result.as_dict(), indent=2))
    return 0


def _run_self_tests() -> bool:
    """Run independent finite checks and the mathematical control examples."""

    def direct_status(size, left, right):
        n = len(left)
        pairs = [tuple((x, y) for x in range(size) for y in range(size)
                       if table & (1 << (x * size + y))) for table in left]
        lhs = set()
        for row in product(*pairs):
            lhs.add((tuple(a for a, _ in row), tuple(b for _, b in row)))
        pairs = [tuple((x, y) for x in range(size) for y in range(size)
                       if table & (1 << (x * size + y))) for table in right]
        rhs = set()
        for row in product(*pairs):
            output = [0] * n
            for j, (_, value) in enumerate(row):
                output[(j + 1) % n] = value
            rhs.add((tuple(a for a, _ in row), tuple(output)))
        if not lhs:
            return 1 if rhs else 0
        if not rhs:
            return 2
        return 3 if lhs == rhs else 4

    def cycle_model(lengths):
        offset = 0
        pairs = []
        for length in lengths:
            pairs.extend((offset + j, offset + (j + 1) % length)
                         for j in range(length))
            offset += length
        return UnaryModel(offset, {"f": pairs})

    class UnaryVerifierTests(unittest.TestCase):
        def test_relation_composition_exhaustive_two_values(self):
            # Catches reversed composition and incorrect Boolean matrix products.
            for first in range(16):
                for second in range(16):
                    expected = 0
                    for x, z in product(range(2), repeat=2):
                        if any(first & (1 << (2 * x + y)) and
                               second & (1 << (2 * y + z)) for y in range(2)):
                            expected |= 1 << (2 * x + z)
                    self.assertEqual(compose_relations(2, first, second), expected)

        def test_cycle_criterion_exhaustive_width_one_and_two(self):
            # Catches marginal comparisons that incorrectly admit nonrectangles.
            for width in (1, 2):
                for tables in product(range(16), repeat=2 * width):
                    left, right = tables[:width], tables[width:]
                    self.assertEqual(relation_cycle_status(2, left, right),
                                     direct_status(2, left, right),
                                     (width, left, right))

        def test_cycle_criterion_random_width_three(self):
            # Catches wrong cyclic adjacency and empty-factor handling.
            rng = random.Random(310031)
            for size in (1, 2, 3):
                for _ in range(400):
                    left = tuple(rng.randrange(1 << (size * size)) for _ in range(3))
                    right = tuple(rng.randrange(1 << (size * size)) for _ in range(3))
                    self.assertEqual(relation_cycle_status(size, left, right),
                                     direct_status(size, left, right))

        def test_diagram_status_matches_direct_relation_enumeration(self):
            # Catches normalization mistakes with two unrelated output permutations.
            rng = random.Random(310032)
            for size in (1, 2, 3):
                for width in range(4):
                    for _ in range(35):
                        model = UnaryModel(size, {
                            "f": rng.randrange(1 << (size * size)),
                            "g": rng.randrange(1 << (size * size)),
                        }, {"s": bool(rng.randrange(2))})
                        orders = tuple(permutations(range(width)))
                        def random_diagram():
                            return Diagram(
                                tuple(tuple(rng.choice(("f", "g"))
                                            for _ in range(rng.randrange(4)))
                                      for _ in range(width)),
                                rng.choice(orders),
                                ("s",) if rng.randrange(2) else (),
                            )
                        left, right = random_diagram(), random_diagram()
                        lhs, rhs = evaluate_diagram(model, left), evaluate_diagram(model, right)
                        expected = (0 if not rhs else 1) if not lhs else (
                            2 if not rhs else (3 if lhs == rhs else 4))
                        self.assertEqual(diagram_status(model, left, right), expected)

        def test_primitive_cycle_generator_against_direct_width_three(self):
            # Catches a cycle-state construction that drops realizable status vectors.
            models = (
                UnaryModel(2, {"f": [(0, 1)], "g": [(0, 0), (1, 1)]}),
                UnaryModel(2, {"f": [(0, 0), (0, 1)], "g": [(1, 0)]}),
            )
            monoid, words = _joint_monoid(models)
            stats = {}
            generated = {status for status, _ in _cycle_factors(models, monoid, stats)}
            rng = random.Random(310033)
            for width in (1, 2, 3):
                for _ in range(400):
                    letters = tuple((rng.randrange(len(monoid)), rng.randrange(len(monoid)))
                                    for _ in range(width))
                    expected = tuple(direct_status(
                        model.size,
                        tuple(monoid[a][j] for a, _ in letters),
                        tuple(monoid[b][j] for _, b in letters))
                                     for j, model in enumerate(models))
                    self.assertIn(expected, generated)

        def test_cycle_witnesses_are_realizable(self):
            # Catches predecessor reconstruction that yields the wrong cyclic word.
            models = (
                UnaryModel(2, {"f": [(0, 1)], "g": [(0, 0), (1, 1)]}),
                UnaryModel(2, {"f": [(0, 0), (0, 1)], "g": [(1, 0)]}),
            )
            monoid, words = _joint_monoid(models)
            for expected, factor in _cycle_factors(models, monoid, {}):
                left, right = _assemble_diagrams((factor,), words)
                actual = tuple(diagram_status(model, left, right) for model in models)
                self.assertEqual(actual, expected)

        def test_tensor_status_product_matches_nonempty_cartesian_products(self):
            # Catches masked inequalities after a tensor factor becomes empty.
            fixtures = [
                (set(), set()), (set(), {0}), ({0}, set()),
                ({0}, {0}), ({0}, {1}),
            ]
            for a, b in product(range(5), repeat=2):
                lhs = set(product(fixtures[a][0], fixtures[b][0]))
                rhs = set(product(fixtures[a][1], fixtures[b][1]))
                expected = (0 if not rhs else 1) if not lhs else (
                    2 if not rhs else (3 if lhs == rhs else 4))
                self.assertEqual(_tensor_status((a,), (b,)), (expected,))

        def test_opposite_empty_unaries_have_no_representation(self):
            family = [UnaryModel(1, {"f": [(0, 0)], "g": []}),
                      UnaryModel(1, {"f": [], "g": [(0, 0)]})]
            result = synthesize_minimum(family)
            self.assertIs(result.exists, False)
            self.assertIsNone(result.model)
            self.assertEqual(result.candidates_checked, 4)

        def test_scalar_four_value_obstruction(self):
            family = [UnaryModel(1, {}, {"s": True, "t": False}),
                      UnaryModel(1, {}, {"s": False, "t": True})]
            result = synthesize_minimum(family)
            self.assertIs(result.exists, False)
            self.assertEqual(result.candidates_checked, 4)

        def test_tensor_closure_detects_selective_scalar_masking(self):
            # Every standalone cycle and scalar comparison agrees; a scalar
            # multiplied by a unary distinction creates the counterexample.
            flip = [(0, 1), (1, 0)]
            family = [UnaryModel(2, {"f": flip}, {"s": False}),
                      UnaryModel(2, {"f": flip}, {"s": True})]
            candidate = UnaryModel(2, {"f": flip}, {"s": False})
            result = verify_candidate(family, candidate)
            self.assertFalse(result.matches)
            witness = result.witness
            equal = tuple(evaluate_diagram(model, witness.left) ==
                          evaluate_diagram(model, witness.right)
                          for model in (*family, candidate))
            self.assertNotEqual(all(equal[:-1]), equal[-1])

        def test_permutation_only_minimum_is_two(self):
            result = synthesize_minimum([UnaryModel(2, {}), UnaryModel(3, {})])
            self.assertIs(result.exists, True)
            self.assertEqual(result.model.size, 2)
            self.assertEqual(result.candidates_checked, 2)

        def test_singleton_structural_minimum_is_one(self):
            result = synthesize_minimum([UnaryModel(1, {})])
            self.assertEqual(result.model.size, 1)

        def test_preservation_and_reflection_are_distinct(self):
            source, target = UnaryModel(2, {}), UnaryModel(1, {})
            self.assertTrue(verify_candidate([source], target, mode="preserves").matches)
            self.assertFalse(verify_candidate([source], target, mode="reflects").matches)
            self.assertFalse(verify_candidate([source], target).matches)

        def test_two_and_three_cycles_match_five_and_six_states(self):
            family = [cycle_model([2]), cycle_model([3])]
            self.assertTrue(verify_candidate(family, cycle_model([2, 3])).matches)
            self.assertTrue(verify_candidate(family, cycle_model([6])).matches)
            self.assertTrue(verify_candidate([cycle_model([2, 3])], cycle_model([6])).matches)
            self.assertFalse(verify_candidate(family, cycle_model([5])).matches)

        def test_random_model_has_its_own_kernel(self):
            # Exercises complete positive searches with zeros and nonrectangles.
            rng = random.Random(310034)
            for _ in range(24):
                model = UnaryModel(2, {"f": rng.randrange(16), "g": rng.randrange(16)},
                                   {"s": bool(rng.randrange(2)), "t": bool(rng.randrange(2))})
                self.assertTrue(verify_candidate([model, model], model).matches)

        def test_exhaustive_singleton_families(self):
            # Independent finite oracle: scalar masks compose by conjunction.
            models = [UnaryModel(1, {"f": f, "g": g}) for f, g in product(range(2), repeat=2)]
            for a, b, candidate in product(models, repeat=3):
                family = [a, b]
                values = {(1, 1, 1)}
                changed = True
                while changed:
                    changed = False
                    for old in tuple(values):
                        for name in ("f", "g"):
                            new = tuple(old[j] & m.unary[name]
                                        for j, m in enumerate((a, b, candidate)))
                            if new not in values:
                                values.add(new)
                                changed = True
                expected = all(((u[:2] == v[:2]) == (u[2] == v[2]))
                               for u, v in product(values, repeat=2))
                result = verify_candidate(family, candidate)
                self.assertEqual(result.matches, expected)
                if not result.matches:
                    witness = result.witness
                    actual = tuple(evaluate_diagram(m, witness.left) ==
                                   evaluate_diagram(m, witness.right)
                                   for m in (a, b, candidate))
                    self.assertNotEqual(all(actual[:2]), actual[2])

        def test_minimizer_handles_nontrivial_unary_table(self):
            source = cycle_model([2])
            result = synthesize_minimum([source])
            self.assertEqual(result.model.size, 2)
            self.assertTrue(verify_candidate([source], result.model).matches)

        def test_capped_search_does_not_claim_nonexistence(self):
            result = synthesize_minimum([UnaryModel(2, {})], max_size=1)
            self.assertIs(result.exists, None)
            self.assertFalse(result.exhaustive)

        def test_model_validation_and_json_roundtrip(self):
            with self.assertRaises(ValueError):
                UnaryModel(0, {})
            with self.assertRaises(ValueError):
                UnaryModel(2, {"f": [(0, 2)]})
            with self.assertRaises(ValueError):
                UnaryModel(2, {"f": 16})
            with self.assertRaises(ValueError):
                UnaryModel(2, {"f": True})
            with self.assertRaises(ValueError):
                UnaryModel(2, {"f": False})
            with self.assertRaises(ValueError):
                UnaryModel(2, {"f": []}, {"f": True})
            with self.assertRaises(ValueError):
                verify_candidate([UnaryModel(1, {})], UnaryModel(1, {"f": []}))
            model = UnaryModel(2, {"f": [(0, 1), (1, 0)]}, {"s": False}, name="cycle")
            restored = UnaryModel.from_dict(model.as_dict())
            self.assertEqual(model.as_dict(), restored.as_dict())

        def test_json_cli_verification_returns_a_distinguishing_pair(self):
            import subprocess
            data = {"models": [{"size": 2}], "candidate": {"size": 1}}
            run = subprocess.run([sys.executable, str(Path(__file__).resolve()), "verify", "-"],
                                 input=json.dumps(data), text=True, capture_output=True, check=False)
            self.assertEqual(run.returncode, 0, run.stderr)
            result = json.loads(run.stdout)
            self.assertFalse(result["matches"])
            self.assertFalse(result["witness"]["source_equal"])
            self.assertTrue(result["witness"]["candidate_equal"])

        def test_json_cli_synthesis_returns_the_minimum(self):
            import subprocess
            data = {"models": [{"size": 2}, {"size": 3}]}
            run = subprocess.run([sys.executable, str(Path(__file__).resolve()), "minimize", "-"],
                                 input=json.dumps(data), text=True, capture_output=True, check=False)
            self.assertEqual(run.returncode, 0, run.stderr)
            result = json.loads(run.stdout)
            self.assertIs(result["exists"], True)
            self.assertEqual(result["minimum_size"], 2)

        def test_json_cli_rejects_invalid_palettes(self):
            import subprocess
            data = {"models": [{"size": 0}]}
            run = subprocess.run([sys.executable, str(Path(__file__).resolve()), "minimize", "-"],
                                 input=json.dumps(data), text=True, capture_output=True, check=False)
            self.assertEqual(run.returncode, 2)
            self.assertNotIn("Traceback", run.stderr)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(UnaryVerifierTests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == "__main__":
    raise SystemExit(main())
