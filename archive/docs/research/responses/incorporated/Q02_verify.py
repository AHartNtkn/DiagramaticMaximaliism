#!/usr/bin/env python3
"""Finite certificate for the fixed Mol/X comparison in Q02.

Python 3.10+, standard library only.  Run without arguments to check the
29-element positive example and the 37-element Example 126 obstruction.

An external JSON input has keys `faces`, `top_cells`, and `attachments`.
`faces` uses the same format as EXAMPLE_126 below; omitted dimension-zero
records are inferred.  `top_cells` is optional and restricts the input to
the union of the listed principal ideals.  `attachments` is mandatory for
external inputs, and maps each positive-dimensional cell, written as a
Python tuple string, to {"-": term, "+": term}.  The term grammar is

    ["atom", dimension, index]
    ["paste", composition_dimension, left_term, right_term]
    ["id", term]

Identities use the single-set convention of arXiv:2408.16775v1, Section 1.
The built-in inputs use the explicit boundary formulas displayed in Q02.md.
The --dump option records every finite intermediate certificate.

The algorithm verifies regularity by dimension induction, enumerates every
molecular subset by injective boundary gluing, checks closure against all
noninjective gluings, and applies the finite safe/unique-paste criterion.
The proof of that criterion uses the paper's Theorem 3.19; this program does
not claim that a rejected input has a nonfree molecular category.
"""

import argparse
import ast
import collections
import functools
import json
from pathlib import Path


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
        self.faces = {}
        for key, record in face_data.items():
            x = tuple(ast.literal_eval(key))
            if len(x) != 2 or not all(isinstance(a, int) for a in x):
                raise InvalidInput(f"Invalid cell label: {key}")
            if not 0 <= x[0] <= 4 or x[1] < 0:
                raise InvalidInput(f"Invalid dimension/index: {x}")
            self.faces[x] = {s: tuple(map(tuple, record[s])) for s in "-+"}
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

        @functools.lru_cache(None)
        def downset(x):
            if x not in self.faces:
                raise InvalidInput(f"Unknown cell: {x}")
            result = {x}
            for ys in self.faces[x].values():
                for y in ys:
                    result.update(downset(y))
            return frozenset(result)

        roots = list(self.faces) if top_cells is None else list(map(tuple, top_cells))
        selected = set().union(*(downset(x) for x in roots)) if roots else set()
        self.labels = tuple(sorted(selected))
        self.index = {x: i for i, x in enumerate(self.labels)}
        self.atom = {x: sum(1 << self.index[y] for y in downset(x))
                     for x in self.labels}
        self.dimension_masks = {n: sum(1 << i for i, x in enumerate(self.labels)
                                      if x[0] == n) for n in range(5)}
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
        for n in range(5):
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

    def evaluate(self, term, upper_dimension):
        if not isinstance(term, list) or not term:
            raise InvalidInput("A term must be a nonempty list")
        if term[0] == "atom" and len(term) == 3:
            x = tuple(term[1:])
            if x not in self.atom or x[0] > upper_dimension:
                raise InvalidInput(f"Unavailable generator in attachment: {x}")
            return self.atom[x]
        if term[0] == "id" and len(term) == 2:
            return self.evaluate(term[1], upper_dimension)
        if term[0] == "paste" and len(term) == 4:
            k = term[1]
            if not isinstance(k, int) or k < 0:
                raise InvalidInput(f"Invalid composition dimension: {k}")
            left = self.evaluate(term[2], upper_dimension)
            right = self.evaluate(term[3], upper_dimension)
            if self.boundary(left, k, "+") != self.boundary(right, k, "-"):
                raise InvalidInput("Noncomposable attachment terms")
            if self.dimension(left) <= k:
                return right
            if self.dimension(right) <= k:
                return left
            if left & right != self.boundary(left, k, "+"):
                raise InvalidInput("Attachment gluing repeats a labelled element")
            if left | right not in self.cells:
                raise InvalidInput("Attachment gluing escaped the saturated family")
            return left | right
        raise InvalidInput(f"Invalid term node: {term[0]}")

    def verify_attachments(self, attachments):
        expected = {str(x) for x in self.labels if x[0]}
        if set(attachments) != expected:
            raise InvalidInput("Attachments must specify precisely the positive-dimensional generators")
        for x in self.labels:
            if not x[0]:
                continue
            for sign in "-+":
                actual = self.evaluate(attachments[str(x)][sign], x[0] - 1)
                wanted = self.boundary(self.atom[x], x[0] - 1, sign)
                if actual != wanted:
                    raise InvalidInput(f"Attachment does not equal actual boundary: {x}, {sign}")
        return True

    def root_graph(self, mask):
        maxima = self.maximal(mask)
        frame = 0
        for i, x in enumerate(maxima):
            for y in maxima[i + 1:]:
                frame |= self.atom[x] & self.atom[y]
        r = self.dimension(frame)
        vertices = tuple(x for x in maxima if x[0] > r)
        stratum = self.dimension_masks.get(r, 0)
        edges = []
        for x in vertices:
            out = self.boundary(self.atom[x], r, "+") & stratum
            for y in vertices:
                incoming = self.boundary(self.atom[y], r, "-") & stratum
                if out & incoming:
                    edges.append((x, y))
        outgoing = {x: [] for x in vertices}
        indegree = {x: 0 for x in vertices}
        for x, y in edges:
            outgoing[x].append(y)
            indegree[y] += 1
        queue = collections.deque(x for x in vertices if not indegree[x])
        visited = []
        while queue:
            x = queue.popleft()
            visited.append(x)
            for y in outgoing[x]:
                indegree[y] -= 1
                if indegree[y] == 0:
                    queue.append(y)
        return {"frame_dimension": r, "vertices": vertices, "edges": edges,
                "acyclic": len(visited) == len(vertices), "topological_prefix": visited}

    def decide(self, attachments):
        self.verify_regularity()
        self.verify_attachments(attachments if attachments is not None
                                else self.generated_attachments)
        graphs = {mask: self.root_graph(mask) for mask in self.cells}
        cyclic = {mask for mask in self.cells if not graphs[mask]["acyclic"]}
        safe = {mask: not any(bad & mask == bad for bad in cyclic)
                for mask in self.cells}
        good = {}
        reasons = {}
        for mask in sorted(self.cells, key=lambda x: (x.bit_count(), x)):
            if safe[mask]:
                good[mask] = True
                reasons[mask] = "frame-acyclic molecules"
            elif len(self.decompositions[mask]) == 1:
                left, k, right = next(iter(self.decompositions[mask]))
                good[mask] = good[left] and good[right]
                reasons[mask] = ["unique paste", left, k, right]
            else:
                good[mask] = False
                reasons[mask] = "multiple nonunit decompositions"
        accepted = not self.noninjective and all(good.values())
        summary = {
            "accepted": accepted,
            "poset_elements": len(self.labels),
            "poset_elements_by_dimension": [sum(x[0] == n for x in self.labels) for n in range(5)],
            "molecular_subsets": len(self.cells),
            "molecular_subsets_by_dimension": [sum(self.dimension(m) == n for m in self.cells) for n in range(5)],
            "nonunit_composable_pairs": len(self.tested),
            "noninjective_gluings": len(self.noninjective),
            "cyclic_root_graphs": len(cyclic),
            "unsafe_subsets": sum(not b for b in safe.values()),
            "uncertified_subsets": sum(not b for b in good.values()),
        }
        details = {
            "summary": summary,
            "labels": self.labels,
            "attachments": attachments if attachments is not None else self.generated_attachments,
            "cells": sorted(self.cells),
            "canonical_terms": {str(m): self.term[m] for m in self.cells},
            "decompositions": {str(m): sorted(self.decompositions[m]) for m in self.cells},
            "cyclic_root_graphs": {str(m): graphs[m] for m in sorted(cyclic)},
            "safe": {str(m): b for m, b in safe.items()},
            "good": {str(m): b for m, b in good.items()},
            "reasons": {str(m): r for m, r in reasons.items()},
            "noninjective_gluings": self.noninjective,
        }
        return summary, details



"""Exact attachment and pasting formulas for the two Q02 examples.

All 37 labels, with the numbering of HK23 Example 126, occur in `labels`.
The 34 positive-dimensional labels have complete source/target ASTs.
The three zero-dimensional labels have no source or target attachment.

`verify_explicit_formulas` accepts the Certificate class and face table as
arguments so that this module can be copied into a self-contained verifier.
"""

import json
from functools import lru_cache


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


def verify_explicit_formulas(certificate_type, face_data):
    formulas = build_explicit_formulas()
    full = certificate_type(face_data, [(4, j) for j in range(4)])
    full_summary, _ = full.decide(formulas["attachments"])
    assert len(full.labels) == 37
    assert list(full.labels) == formulas["labels"]
    assert len(formulas["attachments"]) == 34

    positive = certificate_type(face_data, [(4, 0), (4, 3)])
    positive_attachments = {str(x): formulas["attachments"][str(x)]
                            for x in positive.labels if x[0]}
    positive_summary, _ = positive.decide(positive_attachments)
    assert len(positive.labels) == 29
    assert len(positive_attachments) == 26
    assert positive_summary["accepted"]
    assert not full_summary["accepted"]

    def full_evaluate(term):
        return full.evaluate(term, 4)

    source = full_evaluate(formulas["two_source"])
    target = full_evaluate(formulas["two_target"])
    for endpoint in formulas["endpoints"].values():
        value = full_evaluate(endpoint)
        assert full.boundary(value, 2, "-") == source
        assert full.boundary(value, 2, "+") == target
    for left, right in formulas["context_equalities"]:
        assert full_evaluate(left) == full_evaluate(right)

    whole_full = (1 << len(full.labels)) - 1
    assert full_evaluate(formulas["C"]) == whole_full
    assert full_evaluate(formulas["D"]) == whole_full
    source_three = full_evaluate(formulas["endpoints"][0, 0])
    target_three = full_evaluate(formulas["endpoints"][1, 1])
    assert full.boundary(whole_full, 3, "-") == source_three
    assert full.boundary(whole_full, 3, "+") == target_three

    whole_positive = (1 << len(positive.labels)) - 1
    e = positive.evaluate(formulas["E"], 4)
    f_term = positive.evaluate(formulas["F"], 4)
    assert positive.evaluate(formulas["positive_molecule"], 4) == whole_positive
    assert positive.decompositions[whole_positive] == {(e, 3, f_term)}
    assert set(positive.maximal(e)) == {(3, 0), (3, 1), (4, 3)}
    assert set(positive.maximal(f_term)) == {(3, 8), (3, 9), (4, 0)}
    assert positive.boundary(e, 3, "+") == positive.boundary(f_term, 3, "-")

    intersection = positive.atom[4, 0] & positive.atom[4, 3]
    assert intersection == positive.atom[2, 5] | positive.atom[2, 7]
    frame = positive.root_graph(whole_positive)
    assert frame["frame_dimension"] == 2
    assert set(frame["edges"]) == {((4, 0), (4, 3)), ((4, 3), (4, 0))}

    def all_layering_orders(certificate, whole):
        @lru_cache(None)
        def orders(mask):
            top_labels = tuple(x[1] for x in certificate.elements(mask) if x[0] == 4)
            if len(top_labels) <= 1:
                return frozenset({top_labels})
            result = set()
            for left, k, right in certificate.decompositions[mask]:
                if k == 3:
                    result.update(a + b for a in orders(left) for b in orders(right))
            return frozenset(result)
        return orders(whole)

    positive_orders = all_layering_orders(positive, whole_positive)
    full_orders = all_layering_orders(full, whole_full)
    assert positive_orders == {(3, 0)}
    assert full_orders == {(1, 3, 0, 2), (0, 2, 1, 3)}
    assert len(full.decompositions[whole_full]) == 6
    assert {k for _, k, _ in full.decompositions[whole_full]} == {3}

    def displayed_order(term):
        if term[0] == "atom":
            return (term[2],) if term[1] == 4 else ()
        if term[0] == "id":
            return displayed_order(term[1])
        _, k, left, right = term
        first, second = displayed_order(left), displayed_order(right)
        assert k == 3 or not first or not second
        return first + second

    assert displayed_order(formulas["C"]) == (1, 3, 0, 2)
    assert displayed_order(formulas["D"]) == (0, 2, 1, 3)
    assert displayed_order(formulas["positive_molecule"]) == (3, 0)
    return {
        "explicit_positive": positive_summary,
        "explicit_negative": full_summary,
        "positive_three_layerings": sorted(positive_orders),
        "negative_three_layerings": sorted(full_orders),
        "verified_context_equalities": len(formulas["context_equalities"]),
        "verified_endpoint_cells": len(formulas["endpoints"]),
        "verified_positive_attachments": len(positive_attachments),
        "verified_full_attachments": len(formulas["attachments"]),
        "negative_composites_have_same_labelled_domain": True,
        "negative_composites_have_same_three_endpoints": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--dump", type=Path, help="Write full finite certificate as JSON")
    args = parser.parse_args()
    reports = {}
    if args.input:
        data = json.loads(args.input.read_text())
        if "attachments" not in data:
            raise InvalidInput("External input must provide its fixed attachment formulas")
        work = [(args.input.stem, data["faces"], data.get("top_cells"), data["attachments"])]
    else:
        formulas = build_explicit_formulas()
        all_attachments = formulas["attachments"]
        positive_labels = Certificate(EXAMPLE_126, [(4, 0), (4, 3)]).labels
        positive_attachments = {str(x): all_attachments[str(x)]
                                for x in positive_labels if x[0]}
        work = [
            ("positive_V", EXAMPLE_126, [(4, 0), (4, 3)], positive_attachments),
            ("negative_U", EXAMPLE_126, [(4, i) for i in range(4)], all_attachments),
        ]
    for name, faces, top_cells, attachments in work:
        certificate = Certificate(faces, top_cells)
        summary, details = certificate.decide(attachments)
        print(json.dumps({"name": name, **summary}, sort_keys=True))
        reports[name] = details
    if not args.input:
        checks = verify_explicit_formulas(Certificate, EXAMPLE_126)
        assert checks["explicit_positive"]["molecular_subsets_by_dimension"] == [3, 17, 95, 86, 15]
        assert checks["explicit_positive"]["nonunit_composable_pairs"] == 478
        assert checks["explicit_positive"]["cyclic_root_graphs"] == 1
        assert checks["explicit_positive"]["unsafe_subsets"] == 1
        assert checks["explicit_negative"]["molecular_subsets_by_dimension"] == [3, 17, 170, 250, 85]
        assert checks["explicit_negative"]["nonunit_composable_pairs"] == 1404
        reports["explicit_checks"] = checks
        concise = {k: v for k, v in checks.items() if not k.startswith("explicit_")}
        print(json.dumps({"explicit_checks_passed": True, **concise}, sort_keys=True))
    if args.dump:
        args.dump.write_text(json.dumps(reports, indent=2) + "\n")


if __name__ == "__main__":
    main()
