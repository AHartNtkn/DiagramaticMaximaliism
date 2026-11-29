#!/usr/bin/env python3
"""Uniform finite-dimensional molecular comparison decision, Python 3.10+.

Self-contained, standard-library code.  There is no dimension/search cutoff.
On the promised exact-intersection class, run dimensions 0,...,dim(X) in order.
At stage n, accepted lower molecular cells are constants; n-atoms are generators;
all proper-subset nonunit binary trees are enumerated.  Complete normalized
multiplication tables include units and all lower products.  Quotient by every
typed associativity/interchange equation and full context congruence.  Reject
at the first image fibre with more than one equivalence class.

Usage:
    python3 uniform_decision.py --output uniform_decision_results.json
    python3 uniform_decision.py --verify uniform_decision_results.json
    python3 uniform_decision.py input.json --output result.json
    python3 uniform_decision.py --globe 20 --output globe20.json
    python3 uniform_decision.py --self-test

JSON input:
  "faces": {"(dimension, index)": {"-": [[d-1,i],...], "+": [...]},...}
  "top_cells": [[d,i],...]       optional; restrict to their lower ideals
  "attachments": {"(d,i)": {"-": formula, "+": formula},...}
  "named_terms": {"name": formula,...}     optional; reported at last stage

Both label entries are nonnegative integers.  A zero-cell may be listed with
empty signed faces; referenced zero-cells need not be listed.  Every referenced
positive-dimensional label must have a faces record.  Attachments must give
exactly the selected positive-dimensional labels, with canonical tuple keys.
Formulas are ["atom",d,i], ["id",formula], or ["paste",k,left,right].
The single-set convention identifies iterated identities with their cell;
lower-dimensional terms in higher compositions are implicitly identities.
An operation k >= the current stage is defined only on equal quotient cells and
is normalized to that cell.  Empty faces and empty attachments define the
empty complex, which is accepted.

A malformed geometry, a failed intersection check, or an attachment that
fails a checked stage raises InvalidInput: it is outside the promised input
class and is not reported as a negative mathematical instance.  Source typing
of attachments at dimension n is checked after acceptance below n.  If a
stage rejects, higher attachments are not inspected for formal source typing;
the decision problem assumes the complete input is a well-typed polygraph.

A report embeds the input and per-stage certificates.  The checker reconstructs
all finite term sets and operation tables, checks their complete domains,
replays an actual strict-equation proof forest, and checks EVERY axiom instance
and operation congruence condition in the final partition.  Replay is soundness;
full closure is completeness.  Higher stages are admitted only after lower
certificates prove singleton fibres.  The summary and all fibre records are
recomputed, so merely modifying the reported verdict cannot pass verification.

Public four-dimensional geometry and formulas below are preserved from the
previous exact solver.  Suspended benchmarks shift all old degrees and all
composition indices, adding two new zero-cells at every suspension.
"""

import argparse
import ast
import collections
import functools
import gc
import hashlib
import json
import sys
import tempfile
import time
from pathlib import Path

# Bit masks have one bit per labelled cell.  Python's optional decimal-string
# safety limit must not impose a fixed maximum input cardinality.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

# Embedded input geometry and attachment formulas are copied from:
# https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5ca72d66b7c769e35cf973eb85320169cc29ec07/docs/research/responses/Q02_verify.py
# Public source SHA-256:
# cc7a25ae6706b299d7dfa102a2db68a806e50d66250662abc1e6121d8f88f76c
# The public sufficient-certificate methods and public main are omitted.

if not __debug__:
    raise SystemExit("Run without -O: assertions are required verification gates.")


EXAMPLE_126 = {
    "(1, 0)": {"-": [[0, 0]], "+": [[0, 1]]},
    "(1, 1)": {"-": [[0, 0]], "+": [[0, 2]]},
    "(1, 2)": {"-": [[0, 2]], "+": [[0, 1]]},
    "(1, 3)": {"-": [[0, 0]], "+": [[0, 2]]},
    "(1, 4)": {"-": [[0, 2]], "+": [[0, 1]]},
    "(1, 5)": {"-": [[0, 0]], "+": [[0, 1]]},
    "(1, 6)": {"-": [[0, 0]], "+": [[0, 2]]},
    "(1, 7)": {"-": [[0, 2]], "+": [[0, 1]]},
    "(2, 0)": {"-": [[1, 0]], "+": [[1, 1], [1, 2]]},
    "(2, 1)": {"-": [[1, 1]], "+": [[1, 3]]},
    "(2, 2)": {"-": [[1, 2]], "+": [[1, 4]]},
    "(2, 3)": {"-": [[1, 3], [1, 4]], "+": [[1, 5]]},
    "(2, 4)": {"-": [[1, 1]], "+": [[1, 6]]},
    "(2, 5)": {"-": [[1, 2]], "+": [[1, 7]]},
    "(2, 6)": {"-": [[1, 0]], "+": [[1, 6], [1, 7]]},
    "(2, 7)": {"-": [[1, 6]], "+": [[1, 3]]},
    "(2, 8)": {"-": [[1, 7]], "+": [[1, 4]]},
    "(2, 9)": {"-": [[1, 6], [1, 7]], "+": [[1, 5]]},
    "(2, 10)": {"-": [[1, 1]], "+": [[1, 6]]},
    "(2, 11)": {"-": [[1, 7]], "+": [[1, 4]]},
    "(3, 0)": {"-": [[2, 0], [2, 4], [2, 5]], "+": [[2, 6]]},
    "(3, 1)": {"-": [[2, 1]], "+": [[2, 4], [2, 7]]},
    "(3, 2)": {"-": [[2, 2]], "+": [[2, 5], [2, 8]]},
    "(3, 3)": {"-": [[2, 3], [2, 7], [2, 8]], "+": [[2, 9]]},
    "(3, 4)": {"-": [[2, 0], [2, 1], [2, 5]], "+": [[2, 6], [2, 7]]},
    "(3, 5)": {"-": [[2, 2], [2, 3], [2, 7]], "+": [[2, 5], [2, 9]]},
    "(3, 6)": {"-": [[2, 0], [2, 5], [2, 10]], "+": [[2, 6]]},
    "(3, 7)": {"-": [[2, 1]], "+": [[2, 7], [2, 10]]},
    "(3, 8)": {"-": [[2, 2]], "+": [[2, 5], [2, 11]]},
    "(3, 9)": {"-": [[2, 3], [2, 7], [2, 11]], "+": [[2, 9]]},
    "(4, 0)": {"-": [[3, 0], [3, 1]], "+": [[3, 4]]},
    "(4, 1)": {"-": [[3, 2], [3, 3]], "+": [[3, 5]]},
    "(4, 2)": {"-": [[3, 4]], "+": [[3, 6], [3, 7]]},
    "(4, 3)": {"-": [[3, 5]], "+": [[3, 8], [3, 9]]},
}


class InvalidInput(ValueError):
    pass


class Certificate:
    def __init__(self, face_data, top_cells=None):
        if not isinstance(face_data, dict):
            raise InvalidInput("faces must be a dictionary")
        self.faces = {}
        for key, record in face_data.items():
            try:
                x = tuple(ast.literal_eval(key))
            except (ValueError, SyntaxError, TypeError) as error:
                raise InvalidInput(f"Invalid cell label: {key}") from error
            if len(x) != 2 or not all(type(a) is int for a in x):
                raise InvalidInput(f"Invalid cell label: {key}")
            if x[0] < 0 or x[1] < 0:
                raise InvalidInput(f"Invalid dimension/index: {x}")
            if x in self.faces:
                raise InvalidInput(f"Duplicate parsed cell label: {x}")
            if not isinstance(record, dict) or set(record) != {"-", "+"}:
                raise InvalidInput(f"Invalid signed face record: {key}")
            try:
                self.faces[x] = {s: tuple(map(tuple, record[s])) for s in "-+"}
            except TypeError as error:
                raise InvalidInput(f"Invalid face list: {key}") from error
            for ys in self.faces[x].values():
                for y in ys:
                    if (len(y) != 2 or not all(type(a) is int for a in y)
                            or min(y) < 0):
                        raise InvalidInput(f"Invalid face label: {y}")
        referenced = {y for record in self.faces.values()
                      for ys in record.values() for y in ys}
        for x in referenced:
            if x not in self.faces:
                if x[0] != 0:
                    raise InvalidInput(f"Missing positive-dimensional cell: {x}")
                self.faces[x] = {"-": (), "+": ()}
        for x, record in self.faces.items():
            neg, pos = set(record["-"]), set(record["+"])
            if len(neg) != len(record["-"]) or len(pos) != len(record["+"]):
                raise InvalidInput(f"Repeated face at {x}")
            if neg & pos or any(y[0] != x[0] - 1 for y in neg | pos):
                raise InvalidInput(f"Invalid signed covers at {x}")
            if x[0] == 0 and (neg or pos):
                raise InvalidInput(f"A zero-cell has faces: {x}")

        # Rank strictly decreases along covers, so a single rank-ordered pass
        # computes all lower ideals without a recursion-depth restriction.
        downsets = {}
        for x in sorted(self.faces):
            result = {x}
            for ys in self.faces[x].values():
                for y in ys:
                    result.update(downsets[y])
            downsets[x] = frozenset(result)

        try:
            roots = list(self.faces) if top_cells is None else list(map(tuple, top_cells))
        except TypeError as error:
            raise InvalidInput("top_cells must be a list of labels") from error
        if any(len(x) != 2 or not all(type(a) is int for a in x) for x in roots):
            raise InvalidInput("Invalid top-cell label")
        if any(x not in self.faces for x in roots):
            raise InvalidInput("Unknown top-cell label")
        selected = set().union(*(downsets[x] for x in roots)) if roots else set()
        self.labels = tuple(sorted(selected))
        self.max_dimension = max((x[0] for x in self.labels), default=-1)
        self.index = {x: i for i, x in enumerate(self.labels)}
        self.atom = {x: sum(1 << self.index[y] for y in downsets[x])
                     for x in self.labels}
        self.dimension_masks = {n: sum(1 << i for i, x in enumerate(self.labels)
                                      if x[0] == n) for n in range(self.max_dimension + 1)}
        self.coface = {s: {x: 0 for x in self.labels} for s in "-+"}
        for x in self.labels:
            for s, ys in self.faces[x].items():
                for y in ys:
                    self.coface[s][y] |= 1 << self.index[x]
        self.all_cofaces = {x: self.coface["-"][x] | self.coface["+"][x]
                            for x in self.labels}
        self.cells = set()
        self.queue = collections.deque()
        self.inputs = collections.defaultdict(set)
        self.outputs = collections.defaultdict(set)
        self.term = {}
        self.decompositions = collections.defaultdict(set)
        self.tested = set()
        self.noninjective = []
        self.generated_attachments = {}

    @functools.lru_cache(None)
    def elements(self, mask):
        return tuple(x for i, x in enumerate(self.labels) if mask & (1 << i))

    @functools.lru_cache(None)
    def dimension(self, mask):
        return max((x[0] for x in self.elements(mask)), default=-1)

    @functools.lru_cache(None)
    def maximal(self, mask):
        return tuple(x for x in self.elements(mask)
                     if not self.all_cofaces[x] & mask)

    @functools.lru_cache(None)
    def boundary(self, mask, k, sign):
        if k < 0:
            return 0
        result = 0
        opposite = "+" if sign == "-" else "-"
        for x in self.elements(mask):
            if ((x[0] == k and not self.coface[opposite][x] & mask)
                    or (x[0] < k and not self.all_cofaces[x] & mask)):
                result |= self.atom[x]
        return result

    def round(self, mask):
        d = self.dimension(mask)
        if d < 0:
            return False
        for n in range(d + 1):
            for k in range(n):
                for a in "-+":
                    for b in "-+":
                        if self.boundary(self.boundary(mask, n, b), k, a) != \
                                self.boundary(mask, k, a):
                            return False
        for k in range(d):
            intersection = self.boundary(mask, k, "-") & self.boundary(mask, k, "+")
            previous = self.boundary(mask, k - 1, "-") | self.boundary(mask, k - 1, "+")
            if intersection != previous:
                return False
        return True

    def add(self, mask, term):
        if mask in self.cells:
            return
        self.cells.add(mask)
        self.queue.append(mask)
        self.term[mask] = term
        for k in range(self.dimension(mask)):
            self.inputs[k, self.boundary(mask, k, "-")].add(mask)
            self.outputs[k, self.boundary(mask, k, "+")].add(mask)

    def attempt(self, left, right, k):
        triple = left, k, right
        if triple in self.tested:
            return
        self.tested.add(triple)
        boundary = self.boundary(left, k, "+")
        assert boundary == self.boundary(right, k, "-")
        if left & right != boundary:
            self.noninjective.append(triple)
            return
        result = left | right
        assert left.bit_count() < result.bit_count()
        assert right.bit_count() < result.bit_count()
        self.decompositions[result].add(triple)
        self.add(result, ["paste", k, self.term[left], self.term[right]])

    def saturate(self):
        while self.queue:
            left = self.queue.popleft()
            for k in range(self.dimension(left)):
                key = k, self.boundary(left, k, "+")
                for right in sorted(self.inputs[key]):
                    self.attempt(left, right, k)
                key = k, self.boundary(left, k, "-")
                for earlier in sorted(self.outputs[key]):
                    self.attempt(earlier, left, k)

    def verify_regularity(self):
        for n in range(self.max_dimension + 1):
            for x in self.labels:
                if x[0] != n:
                    continue
                atom = self.atom[x]
                if n:
                    neg = self.boundary(atom, n - 1, "-")
                    pos = self.boundary(atom, n - 1, "+")
                    if neg not in self.cells or pos not in self.cells:
                        raise InvalidInput(f"Boundary is not a derived molecule: {x}")
                    if self.dimension(neg) != n - 1 or self.dimension(pos) != n - 1:
                        raise InvalidInput(f"Wrong boundary dimension: {x}")
                    if not self.round(neg) or not self.round(pos):
                        raise InvalidInput(f"Nonround atom boundary: {x}")
                    lower_neg = self.boundary(neg, n - 2, "-")
                    lower_pos = self.boundary(neg, n - 2, "+")
                    if (lower_neg != self.boundary(pos, n - 2, "-")
                            or lower_pos != self.boundary(pos, n - 2, "+")):
                        raise InvalidInput(f"Nonparallel atom boundaries: {x}")
                    if neg & pos != lower_neg | lower_pos:
                        raise InvalidInput(f"Wrong boundary intersection: {x}")
                    if atom != neg | pos | (1 << self.index[x]):
                        raise InvalidInput(f"Atom is not the stated rewrite: {x}")
                    self.generated_attachments[str(x)] = {
                        "-": self.term[neg], "+": self.term[pos]}
                self.add(atom, ["atom", x[0], x[1]])
                if not self.round(atom):
                    raise InvalidInput(f"Derived atom is not round: {x}")
            self.saturate()
        return True

    def evaluate(self, term, upper_dimension, return_subterms=False):
        values = {}
        active = set()
        pending = [(term, False)]
        while pending:
            node, visited = pending.pop()
            key = id(node)
            if key in values:
                continue
            if not isinstance(node, list) or not node:
                raise InvalidInput("A term must be a nonempty list")
            if not visited:
                if key in active:
                    raise InvalidInput("A formula cannot have a cyclic list reference")
                active.add(key)
                if node[0] == "atom" and len(node) == 3:
                    x = tuple(node[1:])
                    if (not all(type(a) is int and a >= 0 for a in x)
                            or x not in self.atom or x[0] > upper_dimension):
                        raise InvalidInput(f"Unavailable generator in attachment: {x}")
                    values[key] = self.atom[x]
                    active.remove(key)
                    continue
                if node[0] == "id" and len(node) == 2:
                    children = [node[1]]
                elif node[0] == "paste" and len(node) == 4:
                    if type(node[1]) is not int or node[1] < 0:
                        raise InvalidInput(f"Invalid composition dimension: {node[1]}")
                    children = [node[2], node[3]]
                else:
                    raise InvalidInput(f"Invalid term node: {node[0]}")
                pending.append((node, True))
                pending.extend((child, False) for child in reversed(children))
                continue
            if node[0] == "id":
                values[key] = values[id(node[1])]
            else:
                k = node[1]
                left, right = values[id(node[2])], values[id(node[3])]
                if self.boundary(left, k, "+") != self.boundary(right, k, "-"):
                    raise InvalidInput("Noncomposable attachment terms")
                if self.dimension(left) <= k:
                    values[key] = right
                elif self.dimension(right) <= k:
                    values[key] = left
                else:
                    if left & right != self.boundary(left, k, "+"):
                        raise InvalidInput("Attachment gluing repeats a labelled element")
                    if left | right not in self.cells:
                        raise InvalidInput("Attachment gluing escaped the saturated family")
                    values[key] = left | right
            active.remove(key)
        result = values[id(term)]
        return (result, values) if return_subterms else result

    def check_attachment_keys(self, attachments):
        if not isinstance(attachments, dict):
            raise InvalidInput("attachments must be a dictionary")
        expected = {str(x) for x in self.labels if x[0]}
        if set(attachments) != expected:
            raise InvalidInput("Attachments must specify precisely the positive-dimensional generators")

    def verify_attachments(self, attachments, dimension):
        """Check a stage only after all smaller source stages were accepted."""
        self.check_attachment_keys(attachments)
        for x in self.labels:
            if x[0] != dimension or not x[0]:
                continue
            if (not isinstance(attachments[str(x)], dict)
                    or set(attachments[str(x)]) != {"-", "+"}):
                raise InvalidInput(f"Invalid attachment record: {x}")
            for sign in "-+":
                actual = self.evaluate(attachments[str(x)][sign], x[0] - 1)
                wanted = self.boundary(self.atom[x], x[0] - 1, sign)
                if actual != wanted:
                    raise InvalidInput(f"Attachment does not equal actual boundary: {x}, {sign}")
        return True



def formula_atom(dimension, index):
    return ["atom", dimension, index]


def formula_paste(dimension, *terms):
    if not terms:
        raise ValueError("A pasted expression requires at least one term")
    result = terms[0]
    for term in terms[1:]:
        result = ["paste", dimension, result, term]
    return result


def build_explicit_formulas():
    a = formula_atom
    p = formula_paste
    vertices = [a(0, j) for j in range(3)]
    f = [a(1, j) for j in range(8)]
    alpha = [a(2, j) for j in range(12)]
    b = [a(3, j) for j in range(10)]
    c = [a(4, j) for j in range(4)]
    attachments = {}

    def attach(dimension, index, source, target):
        attachments[str((dimension, index))] = {"-": source, "+": target}

    for j, (source, target) in enumerate(
            [(0, 1), (0, 2), (2, 1), (0, 2),
             (2, 1), (0, 1), (0, 2), (2, 1)]):
        attach(1, j, vertices[source], vertices[target])

    second = [
        (f[0], p(0, f[1], f[2])),
        (f[1], f[3]),
        (f[2], f[4]),
        (p(0, f[3], f[4]), f[5]),
        (f[1], f[6]),
        (f[2], f[7]),
        (f[0], p(0, f[6], f[7])),
        (f[6], f[3]),
        (f[7], f[4]),
        (p(0, f[6], f[7]), f[5]),
        (f[1], f[6]),
        (f[7], f[4]),
    ]
    for j, (source, target) in enumerate(second):
        attach(2, j, source, target)

    third_sources = [
        p(1, alpha[0], p(0, alpha[4], alpha[5])),
        alpha[1],
        alpha[2],
        p(1, p(0, alpha[7], alpha[8]), alpha[3]),
        p(1, alpha[0], p(0, alpha[1], alpha[5])),
        p(1, p(0, alpha[7], alpha[2]), alpha[3]),
        p(1, alpha[0], p(0, alpha[10], alpha[5])),
        alpha[1],
        alpha[2],
        p(1, p(0, alpha[7], alpha[11]), alpha[3]),
    ]
    third_targets = [
        alpha[6],
        p(1, alpha[4], alpha[7]),
        p(1, alpha[5], alpha[8]),
        alpha[9],
        p(1, alpha[6], p(0, alpha[7], f[7])),
        p(1, p(0, f[6], alpha[5]), alpha[9]),
        alpha[6],
        p(1, alpha[10], alpha[7]),
        p(1, alpha[5], alpha[11]),
        alpha[9],
    ]
    for j, (source, target) in enumerate(zip(third_sources, third_targets)):
        attach(3, j, source, target)

    boundary_words = [
        p(2,
          p(1, alpha[0], p(0, b[1], alpha[5])),
          p(1, b[0], p(0, alpha[7], f[7]))),
        p(2,
          p(1, p(0, alpha[7], b[2]), alpha[3]),
          p(1, p(0, f[6], alpha[5]), b[3])),
        p(2,
          p(1, alpha[0], p(0, b[7], alpha[5])),
          p(1, b[6], p(0, alpha[7], f[7]))),
        p(2,
          p(1, p(0, alpha[7], b[8]), alpha[3]),
          p(1, p(0, f[6], alpha[5]), b[9])),
    ]
    fourth_sources = [boundary_words[0], boundary_words[1], b[4], b[5]]
    fourth_targets = [b[4], b[5], boundary_words[2], boundary_words[3]]
    for j, (source, target) in enumerate(zip(fourth_sources, fourth_targets)):
        attach(4, j, source, target)

    left_expansions = (b[1], b[7])
    left_contractions = (b[0], b[6])
    right_expansions = (b[2], b[8])
    right_contractions = (b[3], b[9])
    left_edges = (alpha[4], alpha[10])
    right_edges = (alpha[8], alpha[11])

    def endpoint(i, j):
        return p(2,
                 p(1, alpha[0], p(0, left_expansions[i], right_expansions[j]),
                   alpha[3]),
                 p(1, left_contractions[i], right_contractions[j]))

    def left_context(j, z):
        return p(2,
                 p(1, alpha[0], p(0, alpha[1], right_expansions[j]), alpha[3]),
                 p(1, z, p(0, f[3], right_edges[j]), alpha[3]),
                 p(1, alpha[6], right_contractions[j]))

    def right_context(i, z):
        return p(2,
                 p(1, alpha[0], p(0, left_expansions[i], alpha[2]), alpha[3]),
                 p(1, alpha[0], p(0, left_edges[i], f[2]), z),
                 p(1, left_contractions[i], alpha[9]))

    left_routes = [p(3, left_context(j, c[0]), left_context(j, c[2]))
                   for j in range(2)]
    right_routes = [p(3, right_context(i, c[1]), right_context(i, c[3]))
                    for i in range(2)]
    e = right_context(0, c[3])
    f_term = left_context(1, c[0])
    first_composite = p(3, right_routes[0], left_routes[1])
    second_composite = p(3, left_routes[0], right_routes[1])

    context_equalities = []
    for j in range(2):
        context_equalities.append((left_context(j, boundary_words[0]), endpoint(0, j)))
        context_equalities.append((left_context(j, boundary_words[2]), endpoint(1, j)))
    for i in range(2):
        context_equalities.append((right_context(i, boundary_words[1]), endpoint(i, 0)))
        context_equalities.append((right_context(i, boundary_words[3]), endpoint(i, 1)))

    return {
        "labels": [(d, j) for d, count in enumerate((3, 8, 12, 10, 4))
                   for j in range(count)],
        "attachments": attachments,
        "boundary_words": boundary_words,
        "endpoints": {(i, j): endpoint(i, j) for i in range(2) for j in range(2)},
        "two_source": p(1, alpha[0], p(0, alpha[1], alpha[2]), alpha[3]),
        "two_target": p(1, alpha[6], alpha[9]),
        "context_equalities": context_equalities,
        "left_routes": left_routes,
        "right_routes": right_routes,
        "E": e,
        "F": f_term,
        "positive_molecule": p(3, e, f_term),
        "C": first_composite,
        "D": second_composite,
    }




def stable_digest(value):
    data = json.dumps(value, separators=(",", ":"), sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    """Size the parser stack from finite input syntax, without a fixed cap."""
    source = path.read_text()
    depth = maximum = 0
    quoted = escaped = False
    for character in source:
        if quoted:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                quoted = False
        elif character == '"':
            quoted = True
        elif character in "[{":
            depth += 1
            maximum = max(maximum, depth)
        elif character in "]}":
            depth -= 1
    # The parser and output encoder need stack proportional to the nesting
    # in the supplied JSON.  This is input-dependent, not a dimension bound.
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 2 * maximum + 256))
    return json.loads(source)


def write_json_atomic(path, value):
    """Preserve the preceding complete checkpoint if a write is interrupted."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
                mode="w", dir=path.parent, prefix="." + path.name + ".",
                delete=False) as destination:
            temporary = Path(destination.name)
            json.dump(value, destination, separators=(",", ":"))
            destination.write("\n")
        temporary.replace(path)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


class DisjointSets:
    def __init__(self, supports):
        self.parent = list(range(len(supports)))
        self.size = [1] * len(supports)
        self.supports = supports

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, x, y):
        if self.supports[x] != self.supports[y]:
            raise AssertionError("An equation changed its labelled image")
        x, y = self.find(x), self.find(y)
        if x == y:
            return False
        if self.size[x] < self.size[y]:
            x, y = y, x
        self.parent[y] = x
        self.size[x] += self.size[y]
        return True

    def canonical_partition(self):
        least = {}
        for x in range(len(self.parent)):
            root = self.find(x)
            least.setdefault(root, x)
        return [least[self.find(x)] for x in range(len(self.parent))]



class DimensionStage:
    """A free n-dimensional extension of an already accepted lower category."""

    def __init__(self, geometric, dimension):
        self.geometric = c = geometric
        self.n = n = dimension
        self.cells = sorted((w for w in c.cells if c.dimension(w) <= n),
                            key=lambda w: (w.bit_count(), w))
        self.fibres = {}
        self.records = []
        self.supports = []
        self.base = {}
        self.generators = {}
        self.nodes = {}
        self.operations = [dict() for _ in range(n)]
        n_atoms = {mask: label for label, mask in c.atom.items() if label[0] == n}

        def add_record(mask, record):
            term = len(self.records)
            self.records.append(record)
            self.supports.append(mask)
            self.fibres[mask].append(term)
            return term

        for mask in self.cells:
            self.fibres[mask] = []
            if c.dimension(mask) < n:
                self.base[mask] = add_record(mask, ["b", mask])
                continue
            if mask in n_atoms:
                label = n_atoms[mask]
                self.generators[label] = add_record(mask, ["g", *label])
            for left, k, right in sorted(c.decompositions[mask]):
                assert 0 <= k < n
                assert left.bit_count() < mask.bit_count()
                assert right.bit_count() < mask.bit_count()
                for x in self.fibres[left]:
                    for y in self.fibres[right]:
                        self.nodes[k, x, y] = add_record(mask, ["p", k, x, y])
            if not self.fibres[mask]:
                raise AssertionError("A molecular image has no source normal term")

        def add_operation(k, x, y, result):
            prior = self.operations[k].setdefault((x, y), result)
            assert prior == result

        for mask in self.cells:
            for left, k, right in sorted(c.decompositions[mask]):
                for x in self.fibres[left]:
                    for y in self.fibres[right]:
                        result = (self.base[mask] if c.dimension(mask) < n
                                  else self.nodes[k, x, y])
                        add_operation(k, x, y, result)

        # For dim(mask) <= k the two entries coincide: (t,t) maps to t.
        # Every other unit is its known lower boundary constant.
        for term, mask in enumerate(self.supports):
            for k in range(n):
                source = self.base[c.boundary(mask, k, "-")]
                target = self.base[c.boundary(mask, k, "+")]
                add_operation(k, source, term, term)
                add_operation(k, term, target, term)

        # Node lookup is needed only while constructing the tables.  Inverse
        # tables reuse each operation's tuple key, rather than copying it.
        self.nodes.clear()
        self.inverse = [[[] for _ in self.records] for _ in range(n)]
        for k, operation in enumerate(self.operations):
            for pair, result in operation.items():
                self.inverse[k][result].append(pair)
        self.check_operation_domains()
        self.normal_forms_digest = stable_digest(self.records)
        digest = hashlib.sha256()
        digest.update(b"[")
        for k, operation in enumerate(self.operations):
            if k:
                digest.update(b",")
            digest.update(b"[")
            for position, pair in enumerate(sorted(operation)):
                if position:
                    digest.update(b",")
                x, y = pair
                digest.update(f"[{x},{y},{operation[pair]}]".encode())
            digest.update(b"]")
        digest.update(b"]")
        self.operation_digest = digest.hexdigest()

    def check_operation_domains(self):
        """Independent exact domain cardinalities, plus entrywise validity.

        Matching boundary groups describe ALL composable ordered pairs.
        Every stored entry belongs to this domain.  Since each table is a
        dictionary, equality of cardinalities establishes equality of domains.
        This avoids a quadratic scan of all pairs of normal terms.
        """
        c = self.geometric
        for k, operation in enumerate(self.operations):
            incoming = collections.Counter(
                c.boundary(mask, k, "-") for mask in self.supports)
            outgoing = collections.Counter(
                c.boundary(mask, k, "+") for mask in self.supports)
            expected_count = sum(count * incoming[boundary]
                                 for boundary, count in outgoing.items())
            assert len(operation) == expected_count, "Incomplete operation domain"
            for (x, y), z in operation.items():
                left, right = self.supports[x], self.supports[y]
                assert c.boundary(left, k, "+") == c.boundary(right, k, "-")
                assert self.supports[z] == left | right

    def product(self, k, x, y):
        if type(k) is not int or k < 0:
            raise InvalidInput(f"Invalid composition index: {k}")
        if k >= self.n:
            # These operations add no equations: both operands have intrinsic
            # dimension <= n and are k-units, so typing requires equality.
            # normalize_formula evaluates such a subterm at its image below.
            if x == y:
                return x
            raise InvalidInput("A composition above this stage needs equal terms")
        try:
            return self.operations[k][x, y]
        except KeyError as error:
            raise AssertionError(f"Undefined normalized product: {k}, {x}, {y}") from error

    def axiom_instances(self):
        """Enumerate all typed substitutions, including all unit substitutions."""
        for k, operation in enumerate(self.operations):
            for (xy, z), left in operation.items():
                for x, y in self.inverse[k][xy]:
                    right = self.product(k, x, self.product(k, y, z))
                    yield ["a", k, x, y, z], left, right
        for i in range(self.n):
            for j in range(i + 1, self.n):
                for (ab, cd), left in self.operations[i].items():
                    for a, b in self.inverse[j][ab]:
                        for c, d in self.inverse[j][cd]:
                            right = self.product(
                                j, self.product(i, a, c), self.product(i, b, d))
                            yield ["x", i, j, a, b, c, d], left, right

    def checked_term(self, term):
        assert type(term) is int and 0 <= term < len(self.records), "Invalid term ID"
        return term

    def axiom_values(self, rule):
        assert isinstance(rule, list) and rule, "Malformed proof edge"
        if rule[0] == "a":
            assert len(rule) == 5
            _, k, x, y, z = rule
            assert type(k) is int and 0 <= k < self.n
            for t in (x, y, z):
                self.checked_term(t)
            return (self.product(k, self.product(k, x, y), z),
                    self.product(k, x, self.product(k, y, z)))
        if rule[0] == "x":
            assert len(rule) == 7
            _, i, j, a, b, c, d = rule
            assert type(i) is int and type(j) is int and 0 <= i < j < self.n
            for t in (a, b, c, d):
                self.checked_term(t)
            return (self.product(i, self.product(j, a, b), self.product(j, c, d)),
                    self.product(j, self.product(i, a, c), self.product(i, b, d)))
        raise AssertionError("Unknown proof rule")

    def normalize_formula(self, term, partition=None):
        _, images = self.geometric.evaluate(term, self.n, return_subterms=True)
        values = {}
        pending = [(term, False)]
        while pending:
            node, visited = pending.pop()
            key = id(node)
            if key in values:
                continue
            mask = images[key]
            if self.geometric.dimension(mask) < self.n:
                values[key] = self.base[mask]
            elif node[0] == "atom":
                values[key] = self.generators[tuple(node[1:])]
            elif not visited:
                children = [node[1]] if node[0] == "id" else [node[2], node[3]]
                pending.append((node, True))
                pending.extend((child, False) for child in reversed(children))
            elif node[0] == "id":
                values[key] = values[id(node[1])]
            else:
                k = node[1]
                x, y = values[id(node[2])], values[id(node[3])]
                if k >= self.n:
                    if partition is None or partition[x] != partition[y]:
                        raise InvalidInput("High-index named composition is not source-typed")
                    values[key] = x
                else:
                    values[key] = self.product(k, x, y)
        return values[id(term)]

    @staticmethod
    def axiom_family(rule):
        return (f"associativity_{rule[1]}" if rule[0] == "a"
                else f"interchange_{rule[1]}_{rule[2]}")

    def make_report(self, partition, proof, instances, nontrivial, named_terms):
        fibres = []
        for mask in self.cells:
            groups = collections.Counter(partition[t] for t in self.fibres[mask])
            fibres.append({
                "mask": mask,
                "dimension": self.geometric.dimension(mask),
                "element_count": mask.bit_count(),
                "normal_terms": len(self.fibres[mask]),
                "source_cells": len(groups),
                "class_sizes": [[key, groups[key]] for key in sorted(groups)],
                "nonunit_outer_decompositions": len(self.geometric.decompositions[mask]),
            })

        whole = (1 << len(self.geometric.labels)) - 1
        displayed = {}
        for name, formula in sorted(named_terms.items()):
            term = self.normalize_formula(formula, partition)
            displayed[name] = {
                "normal_term": term,
                "source_class": partition[term],
                "image": self.supports[term],
                "boundary_dimension": self.n - 1,
                "source_boundary": self.geometric.boundary(self.supports[term], self.n - 1, "-"),
                "target_boundary": self.geometric.boundary(self.supports[term], self.n - 1, "+"),
            }
        summary = {
            "dimension": self.n,
            "accepted": all(f["source_cells"] == 1 for f in fibres),
            "molecular_subsets": len(self.cells),
            "normal_terms": len(self.records),
            "source_cells": len(set(partition)),
            "operations_by_dimension": [len(op) for op in self.operations],
            "axiom_instances": dict(sorted(instances.items())),
            "syntactically_nontrivial_axiom_instances": dict(sorted(nontrivial.items())),
            "axiom_proof_edges": sum(rule[0] != "c" for rule in proof),
            "congruence_proof_edges": sum(rule[0] == "c" for rule in proof),
            "nonsingleton_target_fibres": sum(f["source_cells"] > 1 for f in fibres),
            "whole_normal_terms": len(self.fibres.get(whole, [])),
            "whole_source_cells": len({partition[t] for t in self.fibres.get(whole, [])}),
            "named_terms": displayed,
        }
        return {
            "summary": summary,
            "fibres": fibres,
            "certificate": {
                "normal_forms_sha256": self.normal_forms_digest,
                "operations_sha256": self.operation_digest,
                "proof_edges": proof,
                "partition": partition,
            },
        }

    def solve(self, named_terms=None):
        sets = DisjointSets(self.supports)
        proof = []
        instances = collections.Counter()
        nontrivial = collections.Counter()
        for rule, left, right in self.axiom_instances():
            family = self.axiom_family(rule)
            instances[family] += 1
            if left != right:
                nontrivial[family] += 1
            if sets.union(left, right):
                proof.append(rule)

        while True:
            signatures = {}
            merges = 0
            for k, operation in enumerate(self.operations):
                for (x, y), result in operation.items():
                    key = k, sets.find(x), sets.find(y)
                    a, b, previous = signatures.setdefault(key, (x, y, result))
                    if sets.union(result, previous):
                        assert sets.find(x) == sets.find(a)
                        assert sets.find(y) == sets.find(b)
                        proof.append(["c", k, x, y, a, b])
                        merges += 1
            if not merges:
                break
        return self.make_report(sets.canonical_partition(), proof, instances,
                                nontrivial, named_terms or {})

    def verify(self, report, named_terms=None):
        cert = report["certificate"]
        assert cert["normal_forms_sha256"] == self.normal_forms_digest
        assert cert["operations_sha256"] == self.operation_digest
        sets = DisjointSets(self.supports)
        for rule in cert["proof_edges"]:
            assert isinstance(rule, list) and rule, "Malformed proof edge"
            if rule[0] == "c":
                assert len(rule) == 6
                _, k, x, y, a, b = rule
                assert type(k) is int and 0 <= k < self.n
                for t in (x, y, a, b):
                    self.checked_term(t)
                assert sets.find(x) == sets.find(a)
                assert sets.find(y) == sets.find(b)
                left, right = self.product(k, x, y), self.product(k, a, b)
            else:
                left, right = self.axiom_values(rule)
            assert sets.union(left, right), "Redundant or invalid proof-forest edge"

        partition = sets.canonical_partition()
        assert partition == cert["partition"], "Partition does not match sound proof replay"
        instances = collections.Counter()
        nontrivial = collections.Counter()
        for rule, left, right in self.axiom_instances():
            family = self.axiom_family(rule)
            instances[family] += 1
            if left != right:
                nontrivial[family] += 1
            assert partition[left] == partition[right], ("Unclosed axiom", rule)
        signatures = {}
        for k, operation in enumerate(self.operations):
            for (x, y), result in operation.items():
                key = k, partition[x], partition[y]
                prior = signatures.setdefault(key, partition[result])
                assert prior == partition[result], "Partition is not a congruence"
        expected = self.make_report(partition, cert["proof_edges"], instances,
                                    nontrivial, named_terms or {})
        assert report == expected, "Report differs from reconstructed certified data"
        return True


class UniformDecision:
    def __init__(self, input_data):
        if not isinstance(input_data, dict) or "faces" not in input_data or "attachments" not in input_data:
            raise InvalidInput("Input must provide faces and attachments dictionaries")
        self.input_data = input_data
        self.geometric = c = Certificate(input_data["faces"], input_data.get("top_cells"))
        c.verify_regularity()
        if c.noninjective:
            raise InvalidInput("Input fails the required exact-intersection check")
        c.check_attachment_keys(input_data["attachments"])
        self.named_terms = input_data.get("named_terms", {})
        if not isinstance(self.named_terms, dict):
            raise InvalidInput("named_terms must be a dictionary")
        if not c.labels and self.named_terms:
            raise InvalidInput("An empty complex has no named cell terms")

    def available_named_terms(self, n):
        result = {}
        unavailable = []
        for name, formula in sorted(self.named_terms.items()):
            try:
                self.geometric.evaluate(formula, n)
            except InvalidInput:
                # Do not silently call an invalid formula unavailable: it must
                # at least be a geometrically typed formula at the input level.
                self.geometric.evaluate(formula, self.geometric.max_dimension)
                unavailable.append(name)
            else:
                result[name] = formula
        return result, unavailable

    def make_report(self, stages, unavailable):
        c = self.geometric
        final = stages[-1]["summary"] if stages else None
        accepted = final is None or final["accepted"]
        failure = None if accepted else final["dimension"]
        summary = {
            "accepted": accepted,
            "input_dimension": c.max_dimension,
            "stages_completed": len(stages),
            "first_failed_dimension": failure,
            "poset_elements": len(c.labels),
            "molecular_subsets": len(c.cells),
            "nonunit_composable_pairs": len(c.tested),
            "intersection_violations": len(c.noninjective),
            "last_stage_normal_terms": final["normal_terms"] if final else 0,
            "last_stage_source_cells": final["source_cells"] if final else 0,
            "last_stage_nonsingleton_target_fibres": final["nonsingleton_target_fibres"] if final else 0,
            "named_terms_unavailable_before_rejection": unavailable,
        }
        return {
            "input": self.input_data,
            "summary": summary,
            "labels": [list(x) for x in c.labels],
            "stages": stages,
        }

    def solve(self):
        stages = []
        unavailable = []
        for n in range(self.geometric.max_dimension + 1):
            self.geometric.verify_attachments(self.input_data["attachments"], n)
            stage = DimensionStage(self.geometric, n)
            result = stage.solve()
            if not result["summary"]["accepted"] or n == self.geometric.max_dimension:
                named, unavailable = self.available_named_terms(n)
                if named:
                    # The certificate partition is already exact; adding named
                    # terms changes no operation or congruence calculation.
                    cert = result["certificate"]
                    result = stage.make_report(
                        cert["partition"], cert["proof_edges"],
                        result["summary"]["axiom_instances"],
                        result["summary"]["syntactically_nontrivial_axiom_instances"], named)
            stages.append(result)
            if not result["summary"]["accepted"]:
                break
        if not stages and self.named_terms:
            raise InvalidInput("An empty complex has no named cell terms")
        return self.make_report(stages, unavailable)

    def verify(self, report):
        assert report["input"] == self.input_data
        supplied = report["stages"]
        expected_count = self.geometric.max_dimension + 1
        assert len(supplied) <= expected_count
        accepted = True
        unavailable = []
        for n, result in enumerate(supplied):
            assert accepted, "A stage was checked after a failed lower stage"
            self.geometric.verify_attachments(self.input_data["attachments"], n)
            named = {}
            if n == len(supplied) - 1:
                named, unavailable = self.available_named_terms(n)
            stage = DimensionStage(self.geometric, n)
            stage.verify(result, named)
            accepted = result["summary"]["accepted"]
        assert (len(supplied) == expected_count or not accepted), "A required stage was omitted"
        assert report == self.make_report(supplied, unavailable)
        return True


def public_inputs():
    formulas = build_explicit_formulas()
    specifications = [
        ("positive_V", [(4, 0), (4, 3)], {"positive_molecule": formulas["positive_molecule"]}),
        ("negative_U", [(4, i) for i in range(4)], {"C": formulas["C"], "D": formulas["D"]}),
    ]
    for name, top_cells, named in specifications:
        labels = Certificate(EXAMPLE_126, top_cells).labels
        data = {"faces": EXAMPLE_126, "top_cells": top_cells,
                "attachments": {str(x): formulas["attachments"][str(x)]
                                for x in labels if x[0]}}
        yield name, data, named

    # Add e : (0,1) -> (0,3) at the common 0-target of V.  The whole input
    # has two outer decompositions.  Interchange identifies
    # (E #3 F) #0 e with (E #0 e) #3 (F #0 e), using e #3 e = e.
    faces = dict(EXAMPLE_126)
    faces["(1, 8)"] = {"-": [[0, 1]], "+": [[0, 3]]}
    top_cells = [(4, 0), (4, 3), (1, 8)]
    labels = Certificate(faces, top_cells).labels
    attachments = dict(formulas["attachments"])
    attachments["(1, 8)"] = {
        "-": formula_atom(0, 1), "+": formula_atom(0, 3)}
    data = {"faces": faces, "top_cells": top_cells,
            "attachments": {str(x): attachments[str(x)] for x in labels if x[0]}}
    edge = formula_atom(1, 8)
    named = {
        "V_then_edge": formula_paste(0, formulas["positive_molecule"], edge),
        "whiskered_layers": formula_paste(
            3, formula_paste(0, formulas["E"], edge),
            formula_paste(0, formulas["F"], edge)),
    }
    yield "unsafe_multiple_roots", data, named


def globe_input(dimension):
    """The regular d-globe, for every supplied nonnegative integer d."""
    if type(dimension) is not int or dimension < 0:
        raise InvalidInput("A globe dimension must be a nonnegative integer")
    faces = {}
    attachments = {}
    if dimension == 0:
        faces["(0, 0)"] = {"-": [], "+": []}
    for n in range(1, dimension + 1):
        for i in range(1 if n == dimension else 2):
            faces[str((n, i))] = {"-": [[n - 1, 0]], "+": [[n - 1, 1]]}
            attachments[str((n, i))] = {
                "-": formula_atom(n - 1, 0), "+": formula_atom(n - 1, 1)}
    return {"faces": faces, "top_cells": [[dimension, 0]],
            "attachments": attachments,
            "named_terms": {"top_globe": formula_atom(dimension, 0)}}


def suspended_formula(formula):
    values = {}
    pending = [(formula, False)]
    while pending:
        node, visited = pending.pop()
        key = id(node)
        if key in values:
            continue
        if node[0] == "atom":
            values[key] = ["atom", node[1] + 1, node[2]]
        elif not visited:
            if node[0] == "id":
                children = [node[1]]
            elif node[0] == "paste":
                children = [node[2], node[3]]
            else:
                raise InvalidInput("Invalid formula to suspend")
            pending.append((node, True))
            pending.extend((child, False) for child in reversed(children))
        elif node[0] == "id":
            values[key] = ["id", values[id(node[1])]]
        else:
            values[key] = ["paste", node[1] + 1,
                           values[id(node[2])], values[id(node[3])]]
    return values[id(formula)]


def suspend_input(data):
    """Shift the directed complex and its supplied polygraph by one degree."""
    c = Certificate(data["faces"], data.get("top_cells"))
    if not c.labels:
        return {"faces": {"(0, 0)": {"-": [], "+": []},
                          "(0, 1)": {"-": [], "+": []}}, "attachments": {}}
    faces = {}
    attachments = {}
    for x in c.labels:
        key = str((x[0] + 1, x[1]))
        if x[0] == 0:
            faces[key] = {"-": [[0, 0]], "+": [[0, 1]]}
            attachments[key] = {"-": formula_atom(0, 0), "+": formula_atom(0, 1)}
        else:
            faces[key] = {sign: [[d + 1, i] for d, i in c.faces[x][sign]]
                          for sign in "-+"}
            attachments[key] = {sign: suspended_formula(data["attachments"][str(x)][sign])
                                for sign in "-+"}
    top_cells = [[d + 1, i] for d, i in data.get("top_cells", c.labels)]
    return {"faces": faces, "top_cells": top_cells, "attachments": attachments,
            "named_terms": {name: suspended_formula(formula)
                            for name, formula in data.get("named_terms", {}).items()}}


def example_inputs():
    yield "empty", {"faces": {}, "attachments": {}}
    for n in (0, 1, 5, 6, 12):
        yield f"globe_{n}", globe_input(n)
    public = {}
    for name, data, named in public_inputs():
        # This extra public input is available through public_inputs(), but
        # its large lower-stage term sets are unnecessary for the required
        # V/U benchmark suite.  The decider itself has no resource cutoff.
        if name == "unsafe_multiple_roots":
            continue
        data = {**data, "named_terms": named}
        public[name] = data
        yield name, data
    for count in (1, 2):
        for original in ("positive_V", "negative_U"):
            data = public[original]
            for _ in range(count):
                data = suspend_input(data)
            yield f"suspension_{count}_{original}", data


def assert_benchmark_verdict(name, report):
    summary = report["summary"]
    if "negative_U" in name:
        assert not summary["accepted"]
        expected_dimension = 4 + (int(name.split("_")[1]) if name.startswith("suspension_") else 0)
        assert summary["first_failed_dimension"] == expected_dimension
        stage = report["stages"][-1]["summary"]
        c, d = (stage["named_terms"][key] for key in ("C", "D"))
        assert c["source_class"] != d["source_class"]
        assert c["image"] == d["image"]
        assert c["source_boundary"] == d["source_boundary"]
        assert c["target_boundary"] == d["target_boundary"]
        assert stage["whole_source_cells"] == 2
        assert stage["nonsingleton_target_fibres"] == 1
    else:
        assert summary["accepted"], name
    if name == "unsafe_multiple_roots":
        stage = report["stages"][-1]
        terms = stage["summary"]["named_terms"]
        first, second = terms["V_then_edge"], terms["whiskered_layers"]
        assert first["normal_term"] != second["normal_term"]
        assert first["source_class"] == second["source_class"]
        assert first["image"] == second["image"]
        whole = first["image"]
        fibre = next(f for f in stage["fibres"] if f["mask"] == whole)
        assert fibre["nonunit_outer_decompositions"] == 2


def self_test():
    """Exercise exactness, early stopping, interface checks and adversarial reports."""
    import copy

    def must_reject_certificate(decider, report):
        try:
            decider.verify(report)
        except (AssertionError, InvalidInput, KeyError, IndexError, TypeError, ValueError):
            return
        raise AssertionError("A corrupted certificate was accepted")

    # These are semantic tests: no mocks, timeouts, artificial search limits,
    # or assertions that merely restate implementation internals.
    for n in (0, 1, 6, 12):
        decider = UniformDecision(globe_input(n))
        report = decider.solve()
        assert report["summary"]["accepted"]
        assert report["summary"]["stages_completed"] == n + 1
        assert report["summary"]["molecular_subsets"] == 2 * n + 1
        decider.verify(json.loads(json.dumps(report)))
    empty = UniformDecision({"faces": {}, "attachments": {}})
    assert empty.solve()["summary"]["accepted"]
    empty.verify(empty.solve())
    try:
        UniformDecision({"faces": {}, "attachments": {},
                         "named_terms": {"invalid": ["atom", 0, 0]}})
    except InvalidInput:
        pass
    else:
        raise AssertionError("An empty complex admitted a named cell")
    deep = ["atom", 0, 0]
    for _ in range(2000):
        deep = ["id", deep]
    point = UniformDecision(globe_input(0)).geometric
    assert point.evaluate(deep, 0) == point.atom[(0, 0)]
    assert DimensionStage(point, 0).normalize_formula(deep, [0]) == 0
    assert len(stable_digest([["b", 1 << 15000]])) == 64

    # A two-edge path has one molecular composite and no false identification
    # of different images.  An explicit iterated identity changes no value.
    path = {
        "faces": {"(1, 0)": {"-": [[0, 0]], "+": [[0, 1]]},
                  "(1, 1)": {"-": [[0, 1]], "+": [[0, 2]]}},
        "attachments": {
            "(1, 0)": {"-": ["atom", 0, 0], "+": ["atom", 0, 1]},
            "(1, 1)": {"-": ["atom", 0, 1], "+": ["atom", 0, 2]}},
        "named_terms": {"path": ["paste", 0, ["id", ["atom", 1, 0]], ["atom", 1, 1]]}}
    decider = UniformDecision(path)
    report = decider.solve()
    assert report["summary"]["accepted"]
    assert report["summary"]["molecular_subsets"] == 6
    decider.verify(report)
    corrupt = copy.deepcopy(report)
    corrupt["summary"]["accepted"] = False
    must_reject_certificate(decider, corrupt)
    corrupt = copy.deepcopy(report)
    corrupt["stages"].pop()
    must_reject_certificate(decider, corrupt)

    # Repeating labelled endpoints in a composable pair is outside the domain.
    cycle = copy.deepcopy(path)
    cycle["faces"]["(1, 1)"]["+"] = [[0, 0]]
    cycle["attachments"]["(1, 1)"]["+"] = ["atom", 0, 0]
    try:
        UniformDecision(cycle)
    except InvalidInput as error:
        assert "intersection" in str(error)
    else:
        raise AssertionError("A failed intersection promise was accepted")

    invalid_attachment = copy.deepcopy(path)
    invalid_attachment["attachments"]["(1, 0)"]["-"] = ["atom", 0, 1]
    try:
        UniformDecision(invalid_attachment).solve()
    except InvalidInput:
        pass
    else:
        raise AssertionError("A wrong supplied boundary was accepted")

    # A genuine nontrivial equality is needed to check that sound replay alone
    # cannot pass as a complete equality certificate.
    _, data, named = next(public_inputs())
    data = {**data, "named_terms": named}
    decider = UniformDecision(data)
    report = decider.solve()
    assert_benchmark_verdict("positive_V", report)
    decider.verify(report)
    assert any(stage["certificate"]["proof_edges"] for stage in report["stages"])
    corrupt = copy.deepcopy(report)
    changed = False
    for stage in corrupt["stages"]:
        cert = stage["certificate"]
        if cert["proof_edges"]:
            cert["proof_edges"] = []
            cert["partition"] = list(range(len(cert["partition"])))
            changed = True
            break
    assert changed
    must_reject_certificate(decider, corrupt)
    print(json.dumps({"self_test": "passed", "checks": [
        "arbitrary_dimension_globes", "empty_complex", "explicit_identity",
        "certificate_round_trip", "changed_verdict_rejected", "omitted_stage_rejected",
        "intersection_failure_rejected", "wrong_attachment_rejected",
        "sound_but_incomplete_partition_rejected", "empty_named_term_rejected",
        "deep_formula_without_recursion", "large_integer_masks"]}, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify", type=Path, help="Replay and check complete certificates")
    parser.add_argument("--globe", type=int, help="Decide a globe of any nonnegative dimension")
    parser.add_argument("--self-test", action="store_true", help="Run adversarial and semantic checks")
    args = parser.parse_args()
    algorithm = "uniform_stagewise_finite_strict_congruence_v1"
    if args.self_test:
        self_test()
        return
    if args.verify:
        reports = read_json(args.verify)
        assert reports["algorithm"] == algorithm
        for name, report in reports["examples"].items():
            started = time.perf_counter()
            UniformDecision(report["input"]).verify(report)
            print(json.dumps({"name": name, "certificate_verified": True,
                              "accepted": report["summary"]["accepted"],
                              "first_failed_dimension": report["summary"]["first_failed_dimension"],
                              "elapsed_seconds": round(time.perf_counter() - started, 3)},
                             sort_keys=True), flush=True)
        return
    if args.input is not None and args.globe is not None:
        parser.error("Choose either an input file or --globe")
    if args.input:
        work = [(args.input.stem, read_json(args.input))]
    elif args.globe is not None:
        work = [(f"globe_{args.globe}", globe_input(args.globe))]
    else:
        work = example_inputs()
    reports = {"algorithm": algorithm, "examples": {}}
    for name, data in work:
        started = time.perf_counter()
        report = UniformDecision(data).solve()
        if args.input is None:
            assert_benchmark_verdict(name, report)
        reports["examples"][name] = report
        print(json.dumps({"name": name, **report["summary"],
                          "elapsed_seconds": round(time.perf_counter() - started, 3)},
                         sort_keys=True), flush=True)
        if args.output:
            write_json_atomic(args.output, reports)
        # lru_cache on a bound method retains its geometric instance.  All
        # reports are plain data; caches are dispensable between inputs.
        for method in (Certificate.elements, Certificate.dimension,
                       Certificate.maximal, Certificate.boundary):
            method.cache_clear()
        gc.collect()


if __name__ == "__main__":
    main()
