#!/usr/bin/env python3
"""Exact Q02 decision by finite normal terms and strict-equation congruence.

Python 3.10+, standard library only; this file is self-contained.  Its embedded
signed-poset checks and two public inputs come from the pinned public verifier
identified below.  A third input appends an edge to the positive example.
No frame-acyclic or unique-decomposition certificate is used by this program.

Examples:
    python3 exact_decision.py --output exact_decision_results.json
    python3 exact_decision.py --verify exact_decision_results.json
    python3 exact_decision.py input.json --output result.json

External input has the same faces/top_cells/attachments schema as the public
verifier.  An input failing the intersection check is outside this algorithm's
specified domain and raises InvalidInput; it is not reported as nonfaithful.

Term IDs are deterministic.  A base term denotes the unique source cell over a
molecular subset of dimension at most three.  A four-atom is a generator.
Every remaining term is a nonunit binary composition.  The complete normalized
operation tables include the omitted units.  Axiom enumeration joins those
tables, so unit substitutions and lower-dimensional whiskering are included.

The output records a proof forest of actual strict equations and congruence
steps, together with the resulting partition.  --verify reconstructs the
finite term/operation sets, replays the proof forest, checks every associativity
and interchange instance, and checks closure under every operation.  Thus it
checks both that the partition identifies no unjustified pair and that it
omits no strict equality.
"""

import argparse
import ast
import collections
import functools
import hashlib
import json
from pathlib import Path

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


class ExactDecision:
    def __init__(self, input_data):
        self.input_data = input_data
        self.geometric = c = Certificate(input_data["faces"], input_data.get("top_cells"))
        if any(not 0 <= label[0] <= 4 for label in c.labels):
            raise InvalidInput("The exact decider requires dimension at most four")
        c.verify_regularity()
        c.verify_attachments(input_data["attachments"])
        if c.noninjective:
            raise InvalidInput("Input fails the required intersection check")

        self.cells = sorted(c.cells, key=lambda w: (w.bit_count(), w))
        self.fibres = {}
        self.records = []
        self.supports = []
        self.base = {}
        self.generators = {}
        self.nodes = {}
        self.operations = [dict() for _ in range(4)]
        four_atoms = {mask: label for label, mask in c.atom.items() if label[0] == 4}

        def add_record(mask, record):
            term = len(self.records)
            self.records.append(record)
            self.supports.append(mask)
            self.fibres[mask].append(term)
            return term

        for mask in self.cells:
            self.fibres[mask] = []
            if c.dimension(mask) <= 3:
                self.base[mask] = add_record(mask, ["b", mask])
                continue
            if mask in four_atoms:
                label = four_atoms[mask]
                self.generators[label] = add_record(mask, ["g", *label])
            for left, k, right in sorted(c.decompositions[mask]):
                assert left.bit_count() < mask.bit_count()
                assert right.bit_count() < mask.bit_count()
                for x in self.fibres[left]:
                    for y in self.fibres[right]:
                        self.nodes[k, x, y] = add_record(mask, ["p", k, x, y])
            if not self.fibres[mask]:
                raise AssertionError("A target fibre has no source normal term")

        def add_operation(k, x, y, result):
            prior = self.operations[k].setdefault((x, y), result)
            assert prior == result

        # Every nonunit normalized product, including base/base products.
        for mask in self.cells:
            for left, k, right in sorted(c.decompositions[mask]):
                for x in self.fibres[left]:
                    for y in self.fibres[right]:
                        result = (self.base[mask] if c.dimension(mask) <= 3
                                  else self.nodes[k, x, y])
                        add_operation(k, x, y, result)

        # All and only unit products.  If dim(mask) <= k these two are the
        # same operation (t,t)->t.  Otherwise the boundary constants differ
        # from t and have dimension at most k.
        for term, mask in enumerate(self.supports):
            for k in range(4):
                source = self.base[c.boundary(mask, k, "-")]
                target = self.base[c.boundary(mask, k, "+")]
                add_operation(k, source, term, term)
                add_operation(k, term, target, term)

        self.inverse = [collections.defaultdict(list) for _ in range(4)]
        for k, operation in enumerate(self.operations):
            for (x, y), result in operation.items():
                self.inverse[k][result].append((x, y))
        self.normal_forms_digest = stable_digest(self.records)
        self.operation_digest = stable_digest([
            [[x, y, z] for (x, y), z in sorted(operation.items())]
            for operation in self.operations
        ])

    def product(self, k, x, y):
        try:
            return self.operations[k][x, y]
        except (KeyError, IndexError) as error:
            raise AssertionError(f"Undefined normalized product: {k}, {x}, {y}") from error

    def axiom_instances(self):
        """Yield every typed associativity/interchange substitution exactly once.

        Inverses are inverses of normalized multiplication, including units
        and products of base cells.  They are not merely tree decompositions.
        """
        for k, operation in enumerate(self.operations):
            for (xy, z), left in operation.items():
                for x, y in self.inverse[k][xy]:
                    right = self.product(k, x, self.product(k, y, z))
                    yield ["a", k, x, y, z], left, right
        for i in range(4):
            for j in range(i + 1, 4):
                for (ab, cd), left in self.operations[i].items():
                    for a, b in self.inverse[j][ab]:
                        for c, d in self.inverse[j][cd]:
                            right = self.product(
                                j, self.product(i, a, c), self.product(i, b, d))
                            yield ["x", i, j, a, b, c, d], left, right

    def axiom_values(self, rule):
        if rule[0] == "a":
            _, k, x, y, z = rule
            return (self.product(k, self.product(k, x, y), z),
                    self.product(k, x, self.product(k, y, z)))
        if rule[0] == "x":
            _, i, j, a, b, c, d = rule
            if not 0 <= i < j <= 3:
                raise AssertionError("Invalid interchange dimensions")
            return (self.product(i, self.product(j, a, b), self.product(j, c, d)),
                    self.product(j, self.product(i, a, c), self.product(i, b, d)))
        raise AssertionError("Unknown axiom")

    def normalize_formula(self, term):
        if term[0] == "atom":
            label = tuple(term[1:])
            return (self.generators[label] if label[0] == 4
                    else self.base[self.geometric.atom[label]])
        if term[0] == "id":
            return self.normalize_formula(term[1])
        if term[0] == "paste":
            return self.product(term[1], self.normalize_formula(term[2]),
                                self.normalize_formula(term[3]))
        raise InvalidInput("Unknown formula constructor")

    def solve(self, named_terms=None):
        sets = DisjointSets(self.supports)
        proof = []
        instances = collections.Counter()
        nontrivial_instances = collections.Counter()
        for rule, left, right in self.axiom_instances():
            family = (f"associativity_{rule[1]}" if rule[0] == "a"
                      else f"interchange_{rule[1]}_{rule[2]}")
            instances[family] += 1
            if left != right:
                nontrivial_instances[family] += 1
            if sets.union(left, right):
                proof.append(rule)

        axiom_merges = len(proof)
        congruence_pass_merges = []
        while True:
            signatures = {}
            merges = 0
            for k, operation in enumerate(self.operations):
                for (x, y), result in operation.items():
                    key = k, sets.find(x), sets.find(y)
                    earlier = signatures.setdefault(key, (x, y, result))
                    a, b, previous_result = earlier
                    if sets.union(result, previous_result):
                        assert sets.find(x) == sets.find(a)
                        assert sets.find(y) == sets.find(b)
                        proof.append(["c", k, x, y, a, b])
                        merges += 1
            congruence_pass_merges.append(merges)
            if not merges:
                break

        partition = sets.canonical_partition()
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
        for name, formula in (named_terms or {}).items():
            term = self.normalize_formula(formula)
            displayed[name] = {
                "normal_term": term, "source_class": partition[term],
                "image": self.supports[term],
                "source_3": self.geometric.boundary(self.supports[term], 3, "-"),
                "target_3": self.geometric.boundary(self.supports[term], 3, "+"),
            }
        summary = {
            "accepted": all(f["source_cells"] == 1 for f in fibres),
            "poset_elements": len(self.geometric.labels),
            "molecular_subsets": len(self.cells),
            "nonunit_composable_pairs": len(self.geometric.tested),
            "intersection_violations": len(self.geometric.noninjective),
            "normal_terms": len(self.records),
            "source_cells": len(set(partition)),
            "operations_by_dimension": [len(op) for op in self.operations],
            "axiom_instances": dict(sorted(instances.items())),
            "syntactically_nontrivial_axiom_instances": dict(sorted(nontrivial_instances.items())),
            "axiom_proof_edges": axiom_merges,
            "congruence_pass_merges": congruence_pass_merges,
            "nonsingleton_target_fibres": sum(f["source_cells"] > 1 for f in fibres),
            "whole_normal_terms": len(self.fibres.get(whole, [])),
            "whole_source_cells": len({partition[t] for t in self.fibres.get(whole, [])}),
            "named_terms": displayed,
        }
        return {
            "input": self.input_data,
            "named_formulas": named_terms or {},
            "summary": summary,
            "labels": self.geometric.labels,
            "fibres": fibres,
            "certificate": {
                "normal_forms_sha256": self.normal_forms_digest,
                "operations_sha256": self.operation_digest,
                "proof_edges": proof,
                "partition": partition,
            },
        }

    def verify(self, report):
        cert = report["certificate"]
        assert cert["normal_forms_sha256"] == self.normal_forms_digest
        assert cert["operations_sha256"] == self.operation_digest
        sets = DisjointSets(self.supports)
        for rule in cert["proof_edges"]:
            if rule[0] == "c":
                _, k, x, y, a, b = rule
                assert sets.find(x) == sets.find(a)
                assert sets.find(y) == sets.find(b)
                left, right = self.product(k, x, y), self.product(k, a, b)
            else:
                left, right = self.axiom_values(rule)
            assert sets.union(left, right), "Redundant or invalid proof-forest edge"

        partition = sets.canonical_partition()
        assert partition == cert["partition"]
        for rule, left, right in self.axiom_instances():
            assert partition[left] == partition[right], ("Unclosed axiom", rule)
        signatures = {}
        for k, operation in enumerate(self.operations):
            for (x, y), result in operation.items():
                key = k, partition[x], partition[y]
                prior = signatures.setdefault(key, partition[result])
                assert prior == partition[result], "Partition is not a congruence"

        expected_groups = {
            mask: collections.Counter(partition[t] for t in ids)
            for mask, ids in self.fibres.items()
        }
        expected_counts = {mask: len(groups) for mask, groups in expected_groups.items()}
        assert len(report["fibres"]) == len(expected_counts)
        assert {f["mask"] for f in report["fibres"]} == set(expected_counts)
        for fibre in report["fibres"]:
            mask = fibre["mask"]
            assert fibre["normal_terms"] == len(self.fibres[mask])
            assert fibre["source_cells"] == expected_counts[mask]
            groups = expected_groups[mask]
            assert fibre["class_sizes"] == [[key, groups[key]] for key in sorted(groups)]
            assert fibre["dimension"] == self.geometric.dimension(mask)
            assert fibre["element_count"] == mask.bit_count()
            assert fibre["nonunit_outer_decompositions"] == len(self.geometric.decompositions[mask])
        assert report["summary"]["accepted"] == all(n == 1 for n in expected_counts.values())
        assert report["summary"]["normal_terms"] == len(self.records)
        assert report["summary"]["source_cells"] == len(set(partition))
        assert set(report["named_formulas"]) == set(report["summary"]["named_terms"])
        for name, item in report["summary"]["named_terms"].items():
            term = item["normal_term"]
            assert term == self.normalize_formula(report["named_formulas"][name])
            assert item["source_class"] == partition[term]
            assert item["image"] == self.supports[term]
            assert item["source_3"] == self.geometric.boundary(self.supports[term], 3, "-")
            assert item["target_3"] == self.geometric.boundary(self.supports[term], 3, "+")
        return True


def example_inputs():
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify", type=Path, help="Check a generated exact certificate")
    args = parser.parse_args()
    if args.verify:
        reports = json.loads(args.verify.read_text())
        assert reports["algorithm"] == "finite_normal_forms_and_strict_congruence_v1"
        for name, report in reports["examples"].items():
            ExactDecision(report["input"]).verify(report)
            print(json.dumps({"name": name, "certificate_verified": True,
                              "accepted": report["summary"]["accepted"]}, sort_keys=True))
        return
    if args.input:
        data = json.loads(args.input.read_text())
        work = [(args.input.stem, data, {})]
    else:
        work = example_inputs()
    reports = {"algorithm": "finite_normal_forms_and_strict_congruence_v1", "examples": {}}
    for name, data, named in work:
        report = ExactDecision(data).solve(named)
        reports["examples"][name] = report
        print(json.dumps({"name": name, **report["summary"]}, sort_keys=True), flush=True)
    if not args.input:
        assert reports["examples"]["positive_V"]["summary"]["accepted"]
        negative = reports["examples"]["negative_U"]["summary"]
        assert not negative["accepted"]
        assert negative["named_terms"]["C"]["source_class"] != negative["named_terms"]["D"]["source_class"]
        multiple = reports["examples"]["unsafe_multiple_roots"]["summary"]
        assert multiple["accepted"]
        first, second = (multiple["named_terms"][name]
                         for name in ("V_then_edge", "whiskered_layers"))
        assert first["source_class"] == second["source_class"]
        assert first["image"] == second["image"]
    if args.output:
        args.output.write_text(json.dumps(reports, indent=2) + "\n")


if __name__ == "__main__":
    main()
