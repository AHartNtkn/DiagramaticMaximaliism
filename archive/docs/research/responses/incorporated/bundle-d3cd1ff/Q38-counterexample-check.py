#!/usr/bin/env python3
"""Exact equality evaluator for the finite source in Q38-analysis.md, Section 9.

Python 3, standard library only. Run this file to check its defining equations
and finite samples of the normal-form composition law. The unbounded
soundness/completeness argument is the proof in Section 9 of the document.

Term constructors:
  ("gen", name)                 name in GENERATORS
  ("id", word)                  word is a tuple of "s" and "t"
  ("perm", word, permutation)    output[j] is input[permutation[j]]
  ("tensor", left, right)
  ("then", first, second)        second after first

equal_terms(left, right) decides equality of any parallel well-typed terms.
"""

from dataclasses import dataclass
from itertools import product
from random import Random


DIMENSION = {"s": -1, "t": 1}


@dataclass(frozen=True)
class Diagram:
    dom: tuple
    cod: tuple
    labels: tuple
    scalar: int = 0

    @staticmethod
    def make(dom, cod, labels, scalar=0):
        dom, cod, labels = tuple(dom), tuple(cod), tuple(labels)
        if len(labels) != len(dom) + len(cod):
            raise ValueError("One partition label is required per boundary position")
        names, sorts, canonical = {}, {}, []
        for sort, label in zip(dom + cod, labels):
            if sort not in DIMENSION:
                raise ValueError("Unknown wire sort")
            if label in sorts and sorts[label] != sort:
                raise ValueError("A partition class cannot identify different sorts")
            sorts[label] = sort
            if label not in names:
                names[label] = len(names)
            canonical.append(names[label])
        return Diagram(dom, cod, tuple(canonical), int(scalar))

    @property
    def vertices(self):
        return max(self.labels, default=-1) + 1

    @property
    def inputs(self):
        return self.labels[:len(self.dom)]

    @property
    def outputs(self):
        return self.labels[len(self.dom):]

    def __matmul__(self, other):
        shift = self.vertices
        ri = tuple(x + shift for x in other.inputs)
        ro = tuple(x + shift for x in other.outputs)
        return Diagram.make(
            self.dom + other.dom,
            self.cod + other.cod,
            self.inputs + ri + self.outputs + ro,
            self.scalar + other.scalar,
        )

    def then(self, other):
        if self.cod != other.dom:
            raise ValueError("Composition has unequal middle boundary words")
        shift = self.vertices
        parent = list(range(shift + other.vertices))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for left, right in zip(self.outputs, other.inputs):
            parent[root(right + shift)] = root(left)

        vertex_sort = {}
        for diagram, offset in ((self, 0), (other, shift)):
            for sort, label in zip(diagram.dom + diagram.cod, diagram.labels):
                vertex_sort[root(label + offset)] = sort

        boundary = tuple(root(i) for i in self.inputs) + tuple(
            root(i + shift) for i in other.outputs
        )
        detached = set(vertex_sort) - set(boundary)
        scalar = self.scalar + other.scalar + sum(
            DIMENSION[vertex_sort[i]] for i in detached
        )
        return Diagram.make(self.dom, other.cod, boundary, scalar)


def identity(word):
    word = tuple(word)
    return Diagram.make(word, word, tuple(range(len(word))) * 2)


def permutation(word, order):
    word, order = tuple(word), tuple(order)
    if sorted(order) != list(range(len(word))):
        raise ValueError("Not a permutation of the boundary positions")
    return Diagram.make(
        word, tuple(word[i] for i in order), tuple(range(len(word))) + order
    )


def spider(sort, inputs, outputs, scalar=0):
    if inputs + outputs == 0:
        return Diagram.make((), (), (), scalar + DIMENSION[sort])
    return Diagram.make(
        (sort,) * inputs, (sort,) * outputs, (0,) * (inputs + outputs), scalar
    )


GENERATORS = {
    "mu_s": spider("s", 2, 1),
    "delta_s": spider("s", 1, 2),
    "epsilon_s": spider("s", 1, 0),
    "a": spider("s", 0, 1, 1),
    "mu_t": spider("t", 2, 1),
    "eta_t": spider("t", 0, 1),
    "delta_t": spider("t", 1, 2),
    "epsilon_t": spider("t", 1, 0),
}


def evaluate(term):
    match term:
        case ("gen", name):
            return GENERATORS[name]
        case ("id", word):
            return identity(word)
        case ("perm", word, order):
            return permutation(word, order)
        case ("tensor", left, right):
            return evaluate(left) @ evaluate(right)
        case ("then", first, second):
            return evaluate(first).then(evaluate(second))
        case _:
            raise ValueError("Malformed term")


def equal_terms(left, right):
    first, second = evaluate(left), evaluate(right)
    if first.dom != second.dom or first.cod != second.cod:
        raise ValueError("Equality is defined here only for parallel terms")
    return first == second


def input_free_s_blocks(diagram):
    input_blocks = set(diagram.inputs)
    return len({
        label for sort, label in zip(diagram.cod, diagram.outputs)
        if sort == "s" and label not in input_blocks
    })


def normal_form(diagram):
    exponent = diagram.scalar - input_free_s_blocks(diagram)
    if exponent < 0:
        raise ValueError("Diagram is not in the source image described in Section 9")
    return diagram.dom, diagram.cod, diagram.labels, exponent


def typed_partitions(sorts):
    def visit(index, labels, block_sorts):
        if index == len(sorts):
            yield tuple(labels)
            return
        sort = sorts[index]
        for block, existing_sort in enumerate(block_sorts):
            if sort == existing_sort:
                yield from visit(index + 1, labels + [block], block_sorts)
        yield from visit(index + 1, labels + [len(block_sorts)], block_sorts + [sort])
    yield from visit(0, [], [])


def check_defining_equations():
    equations = []
    for sort in ("s", "t"):
        mu = GENERATORS[f"mu_{sort}"]
        delta = GENERATORS[f"delta_{sort}"]
        epsilon = GENERATORS[f"epsilon_{sort}"]
        one = identity((sort,))
        swap = permutation((sort, sort), (1, 0))
        equations.extend([
            ((mu @ one).then(mu), (one @ mu).then(mu)),
            (swap.then(mu), mu),
            (delta.then(delta @ one), delta.then(one @ delta)),
            (delta.then(swap), delta),
            (delta.then(epsilon @ one), one),
            (delta.then(one @ epsilon), one),
            (mu.then(delta), (one @ delta).then(mu @ one)),
            (mu.then(delta), (delta @ one).then(one @ mu)),
            (delta.then(mu), one),
        ])
        if sort == "t":
            eta = GENERATORS["eta_t"]
            equations.extend([
                ((eta @ one).then(mu), one),
                ((one @ eta).then(mu), one),
            ])
    z = GENERATORS["eta_t"].then(GENERATORS["epsilon_t"])
    equations.extend([
        ((GENERATORS["a"] @ identity(("s",))).then(GENERATORS["mu_s"]),
         z @ identity(("s",))),
        (GENERATORS["a"].then(GENERATORS["epsilon_s"]), identity(())),
    ])
    for index, (left, right) in enumerate(equations):
        assert left == right, ("Defining equation", index, left, right)
    assert equal_terms(
        ("then", ("gen", "a"), ("gen", "epsilon_s")), ("id", ())
    )
    return len(equations)


def main():
    equation_count = check_defining_equations()
    words = [()] + [tuple(w) for n in (1, 2) for w in product(("s", "t"), repeat=n)]
    hom = {}
    for dom in words:
        for cod in words:
            diagrams = []
            for labels in typed_partitions(dom + cod):
                graph = Diagram.make(dom, cod, labels)
                graph = Diagram.make(dom, cod, labels, input_free_s_blocks(graph))
                normal_form(graph)
                assert identity(dom).then(graph) == graph
                assert graph.then(identity(cod)) == graph
                diagrams.append(graph)
            hom[dom, cod] = diagrams
    rng = Random(38)
    for _ in range(3000):
        a, b, c, d = (rng.choice(words) for _ in range(4))
        f, g, h = (rng.choice(hom[x, y]) for x, y in ((a, b), (b, c), (c, d)))
        fg = f.then(g)
        normal_form(fg)
        assert fg.then(h) == f.then(g.then(h))
        normal_form(fg.then(h))
    assert normal_form(GENERATORS["a"])[-1] == 0
    assert GENERATORS["a"].scalar == 1
    assert GENERATORS["mu_s"].scalar == 0
    print(f"PASS: {equation_count} defining equations")
    print(f"PASS: identity laws on {sum(map(len, hom.values()))} normal forms")
    print("PASS: 3000 composition, associativity, and nonnegative-exponent checks")
    print("These finite checks supplement, and do not replace, the proof in Section 9.")


if __name__ == "__main__":
    main()
