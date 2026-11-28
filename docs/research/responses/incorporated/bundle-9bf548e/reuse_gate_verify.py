#!/usr/bin/env python3
"""Native pushout checks for the reusable-palette four-dimensional gate.

This checks explicit finite examples, not general recognition of faithful
palettes. Cell IDs are distinct domain records. Equal palette labels never
identify records: only the chosen boundary isomorphism does so in a pushout.
Python 3.10+, standard library only. Run with assertions enabled.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cached_property
import json


@dataclass(frozen=True)
class Cell:
    dim: int
    label: str
    neg: frozenset[int] = frozenset()
    pos: frozenset[int] = frozenset()


@dataclass(frozen=True)
class Molecule:
    cells: tuple[Cell, ...]

    @cached_property
    def dim(self):
        return max((c.dim for c in self.cells), default=-1)

    @cached_property
    def cofaces(self):
        result = {s: [set() for _ in self.cells] for s in "-+"}
        for j, c in enumerate(self.cells):
            for s, faces in (("-", c.neg), ("+", c.pos)):
                for i in faces:
                    result[s][i].add(j)
        return result

    @cached_property
    def closures(self):
        result = [None] * len(self.cells)

        def visit(i):
            if result[i] is None:
                result[i] = frozenset({i}).union(
                    *(visit(j) for j in self.cells[i].neg | self.cells[i].pos)
                )
            return result[i]

        return tuple(visit(i) for i in range(len(self.cells)))

    def boundary_ids(self, k, sign, subset=None):
        if k < 0:
            return frozenset()
        subset = frozenset(range(len(self.cells))) if subset is None else frozenset(subset)
        opposite = "+" if sign == "-" else "-"
        result = set()
        for i in subset:
            c = self.cells[i]
            if ((c.dim == k and not (self.cofaces[opposite][i] & subset)) or
                    (c.dim < k and not ((self.cofaces["-"][i] | self.cofaces["+"][i]) & subset))):
                result.update(self.closures[i])
        return frozenset(result)

    def subdiagram(self, subset):
        ids = tuple(sorted(subset))
        rename = {old: new for new, old in enumerate(ids)}
        cells = tuple(Cell(self.cells[i].dim, self.cells[i].label,
                           frozenset(rename[j] for j in self.cells[i].neg),
                           frozenset(rename[j] for j in self.cells[i].pos))
                      for i in ids)
        return Molecule(cells), ids

    def boundary(self, k, sign):
        return self.subdiagram(self.boundary_ids(k, sign))[0]

    def round(self):
        if self.dim < 0:
            return False
        for n in range(self.dim + 1):
            for k in range(n):
                for a in "-+":
                    for b in "-+":
                        if self.boundary_ids(k, a, self.boundary_ids(n, b)) != self.boundary_ids(k, a):
                            return False
        for k in range(self.dim):
            if self.boundary_ids(k, "-") & self.boundary_ids(k, "+") != (
                    self.boundary_ids(k - 1, "-") | self.boundary_ids(k - 1, "+")):
                return False
        return True

    def labels(self):
        return Counter((c.dim, c.label) for c in self.cells)

    def relations(self):
        result = {}
        for j, c in enumerate(self.cells):
            for s, faces in (("-", c.neg), ("+", c.pos)):
                for i in faces:
                    result[i, j] = s
        return result


def isomorphism(left, right):
    """Return an actual label-preserving signed-Hasse isomorphism, or None."""
    if len(left.cells) != len(right.cells) or left.labels() != right.labels():
        return None
    n = len(left.cells)
    if not n:
        return {}
    colors = [[(c.dim, c.label) for c in mol.cells] for mol in (left, right)]

    def compress(two_lists):
        table = {}
        answer = []
        for row in two_lists:
            out = []
            for value in row:
                if value not in table:
                    table[value] = len(table)
                out.append(table[value])
            answer.append(out)
        return answer

    colors = compress(colors)
    while True:
        signatures = []
        for mol, color in zip((left, right), colors):
            signatures.append([
                (color[i],
                 tuple(sorted(color[j] for j in c.neg)),
                 tuple(sorted(color[j] for j in c.pos)),
                 tuple(sorted(color[j] for j in mol.cofaces["-"][i])),
                 tuple(sorted(color[j] for j in mol.cofaces["+"][i])))
                for i, c in enumerate(mol.cells)
            ])
        new = compress(signatures)
        if Counter(new[0]) != Counter(new[1]):
            return None
        old_count = len(set(colors[0] + colors[1]))
        new_count = len(set(new[0] + new[1]))
        colors = new
        if old_count == new_count:
            break

    targets = defaultdict(set)
    for j, color in enumerate(colors[1]):
        targets[color].add(j)
    lr, rr = left.relations(), right.relations()
    mapping = {}
    used = set()

    def compatible(i, j):
        return all(lr.get((i, k)) == rr.get((j, v)) and
                   lr.get((k, i)) == rr.get((v, j))
                   for k, v in mapping.items())

    def search():
        if len(mapping) == n:
            return dict(mapping)
        available = []
        for i in range(n):
            if i not in mapping:
                choices = [j for j in targets[colors[0][i]] - used if compatible(i, j)]
                if not choices:
                    return None
                available.append((len(choices), i, choices))
        _, i, choices = min(available)
        for j in choices:
            mapping[i] = j
            used.add(j)
            result = search()
            if result is not None:
                return result
            used.remove(j)
            del mapping[i]
        return None

    answer = search()
    if answer is not None:
        assert len(set(answer.values())) == n
        assert {(answer[i], answer[j]): s for (i, j), s in lr.items()} == rr
        assert all(left.cells[i].dim == right.cells[j].dim and
                   left.cells[i].label == right.cells[j].label for i, j in answer.items())
    return answer


def require_iso(left, right, context):
    answer = isomorphism(left, right)
    if answer is None:
        raise AssertionError(f"Not isomorphic in {context}: {left.labels()} versus {right.labels()}")
    return answer


PUSHOUTS = 0


def glue(left, right, left_interface, right_interface):
    """Disjoint union modulo exactly the interface isomorphism."""
    global PUSHOUTS
    PUSHOUTS += 1
    li, old_l = left.subdiagram(left_interface)
    ri, old_r = right.subdiagram(right_interface)
    iso = require_iso(li, ri, "pushout interface")
    nl = len(left.cells)
    records = left.cells + right.cells
    parent = list(range(len(records)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in iso.items():
        parent[root(nl + old_r[j])] = root(old_l[i])
    roots = [root(i) for i in range(len(records))]
    numbering = {}
    for r in roots:
        if r not in numbering:
            numbering[r] = len(numbering)
    renaming = [numbering[r] for r in roots]
    output = [None] * len(numbering)
    for i, cell in enumerate(records):
        offset = 0 if i < nl else nl
        new = Cell(cell.dim, cell.label,
                   frozenset(renaming[offset + j] for j in cell.neg),
                   frozenset(renaming[offset + j] for j in cell.pos))
        place = renaming[i]
        assert new.neg.isdisjoint(new.pos)
        if output[place] is not None:
            assert output[place] == new, "The interface is not closed or does not preserve signed faces"
        output[place] = new
    assert len(output) == len(left.cells) + len(right.cells) - len(li.cells)
    return Molecule(tuple(output)), tuple(renaming[:nl]), tuple(renaming[nl:])


def paste(k, *factors):
    assert factors
    result = factors[0]
    for right in factors[1:]:
        result, _, _ = glue(result, right,
                            result.boundary_ids(k, "+"), right.boundary_ids(k, "-"))
    return result


class Palette:
    def __init__(self):
        self.atoms = {}
        self.attachments = {}

    def vertex(self, label):
        assert label not in self.atoms
        self.atoms[label] = Molecule((Cell(0, label),))
        return self.atoms[label]

    def cell(self, label, source, target):
        assert label not in self.atoms
        assert source.dim == target.dim
        n = source.dim + 1
        assert source.round() and target.round(), f"Nonround attachment for {label}"
        for k in range(n - 1):
            for sign in "-+":
                require_iso(source.boundary(k, sign), target.boundary(k, sign), f"parallelness of {label}")
        si = source.boundary_ids(n - 2, "-") | source.boundary_ids(n - 2, "+")
        ti = target.boundary_ids(n - 2, "-") | target.boundary_ids(n - 2, "+")
        sphere, smap, tmap = glue(source, target, si, ti)
        negative = frozenset(smap[i] for i, c in enumerate(source.cells) if c.dim == n - 1)
        positive = frozenset(tmap[i] for i, c in enumerate(target.cells) if c.dim == n - 1)
        assert negative.isdisjoint(positive)
        atom = Molecule(sphere.cells + (Cell(n, label, negative, positive),))
        assert len({c.label for c in atom.cells}) == len(atom.cells), f"Repeated principal label in {label}"
        assert atom.closures[-1] == frozenset(range(len(atom.cells)))
        assert atom.round(), f"Nonround atom {label}"
        require_iso(atom.boundary(n - 1, "-"), source, f"source attachment {label}")
        require_iso(atom.boundary(n - 1, "+"), target, f"target attachment {label}")
        self.atoms[label] = atom
        self.attachments[label] = (source, target)
        return atom

    def __getitem__(self, label):
        return self.atoms[label]

    def validate_map(self, mol):
        for i, cell in enumerate(mol.cells):
            principal = mol.subdiagram(mol.closures[i])[0]
            require_iso(principal, self.atoms[cell.label], f"principal map at {cell.label}")


def make_gate(u_length, v_length, composite=False):
    palette = Palette()
    for name in ("x", "y", "z", "w"):
        palette.vertex(name)
    for side, length in (("u", u_length), ("v", v_length)):
        for i in range(1, length):
            palette.vertex(f"{side}vertex{i}")
        vertices = ["y"] + [f"{side}vertex{i}" for i in range(1, length)] + ["z"]
        for i in range(length):
            palette.cell(f"{side}edge{i}", palette[vertices[i]], palette[vertices[i + 1]])
    u = paste(0, *(palette[f"uedge{i}"] for i in range(u_length)))
    v = paste(0, *(palette[f"vedge{i}"] for i in range(v_length)))
    arena_labels = set(palette.atoms) - {"x", "w"}

    for label, source, target in (
            ("a", "x", "y"), ("e", "x", "y"), ("c", "x", "y"),
            ("b", "z", "w"), ("f", "z", "w"), ("d", "z", "w"),
            ("p", "x", "w"), ("q", "x", "w")):
        palette.cell(label, palette[source], palette[target])
    a = palette.__getitem__
    p = paste
    palette.cell("alpha", a("p"), p(0, a("a"), u, a("b")))
    palette.cell("beta", a("a"), a("c"))
    palette.cell("gamma", a("b"), a("d"))
    palette.cell("delta", p(0, a("c"), v, a("d")), a("q"))
    palette.cell("eps0", a("a"), a("e"))
    palette.cell("zeta", a("b"), a("f"))
    palette.cell("eta", a("p"), p(0, a("e"), u, a("f")))
    palette.cell("theta", a("e"), a("c"))
    palette.cell("iota0", a("f"), a("d"))
    palette.cell("kappa", p(0, a("e"), v, a("f")), a("q"))
    palette.cell("eps1", a("a"), a("e"))
    palette.cell("iota1", a("f"), a("d"))
    for i in range(2):
        palette.cell(f"P{i}", a("beta"), p(1, a(f"eps{i}"), a("theta")))
        palette.cell(f"Q{i}", a("gamma"), p(1, a("zeta"), a(f"iota{i}")))
        palette.cell(f"R{i}", p(1, a("alpha"), p(0, a(f"eps{i}"), u, a("zeta"))), a("eta"))
        palette.cell(f"T{i}", p(1, p(0, a("theta"), v, a(f"iota{i}")), a("delta")), a("kappa"))
    palette.cell("A", p(1, a("alpha"), p(0, a("beta"), u, a("zeta"))),
                 p(1, a("eta"), p(0, a("theta"), u, a("f"))))
    palette.cell("B", p(1, p(0, a("theta"), v, a("gamma")), a("delta")),
                 p(1, p(0, a("e"), v, a("zeta")), a("kappa")))
    ds = [p(2, p(1, a("alpha"), p(0, a(f"P{i}"), u, a("zeta"))),
            p(1, a(f"R{i}"), p(0, a("theta"), u, a("f")))) for i in range(2)]
    es = [p(2, p(1, p(0, a("theta"), v, a(f"Q{j}")), a("delta")),
            p(1, p(0, a("e"), v, a("zeta")), a(f"T{j}"))) for j in range(2)]
    palette.cell("r0", ds[0], a("A"))
    palette.cell("r2", a("A"), ds[1])
    palette.cell("r1", es[0], a("B"))
    palette.cell("r3", a("B"), es[1])

    k_atom = palette.cell("arena_k", u, v)
    arena_labels.add("arena_k")
    if composite:
        assert u_length == 3 and v_length == 3
        palette.vertex("arena_inner")
        for label, source, target in (
                ("arena_a", "y", "uvertex2"),
                ("arena_b", "uvertex2", "arena_inner"),
                ("arena_c", "arena_inner", "uvertex1")):
            palette.cell(label, a(source), a(target))
        detour = p(0, a("arena_a"), a("arena_b"), a("arena_c"))
        expand = palette.cell("arena_expand", a("uedge0"), detour)
        collapse = palette.cell("arena_collapse", detour, a("uedge0"))
        suffix = p(0, a("uedge1"), a("uedge2"))
        cycle = p(1, p(0, expand, suffix), p(0, collapse, suffix))
        k = p(1, cycle, cycle, k_atom)
        arena_labels.update({"arena_inner", "arena_a", "arena_b", "arena_c",
                             "arena_expand", "arena_collapse"})
        assert any(count > 1 for count in k.labels().values())
        assert k.labels()[2, "arena_expand"] == 2
        assert k.labels()[0, "uvertex2"] == 3
    else:
        k = k_atom
    require_iso(k.boundary(1, "-"), u, "computation source")
    require_iso(k.boundary(1, "+"), v, "computation target")

    def sij(i, j):
        return p(2, p(1, a("alpha"), p(0, a(f"P{i}"), k, a(f"Q{j}")), a("delta")),
                 p(1, a(f"R{i}"), p(0, a("e"), k, a("f")), a(f"T{j}")))

    def left_context(z, j):
        return p(2,
                 p(1, a("alpha"), p(0, a("beta"), u, a(f"Q{j}")),
                   p(0, a("c"), k, a("d")), a("delta")),
                 p(1, z, p(0, a("c"), k, a(f"iota{j}")), a("delta")),
                 p(1, a("eta"), p(0, a("e"), k, a("f")), a(f"T{j}")))

    def right_context(z, i):
        return p(2,
                 p(1, a("alpha"), p(0, a(f"P{i}"), k, a("gamma")), a("delta")),
                 p(1, a("alpha"), p(0, a(f"eps{i}"), u, a("b")),
                   p(0, a("e"), k, a("b")), z),
                 p(1, a(f"R{i}"), p(0, a("e"), k, a("f")), a("kappa")))

    states = {(i, j): sij(i, j) for i in range(2) for j in range(2)}
    for i in range(2):
        for j in range(2):
            require_iso(left_context(ds[i], j), states[i, j], "left-context endpoint identity")
            require_iso(right_context(es[j], i), states[i, j], "right-context endpoint identity")
    fs = [p(3, left_context(a("r0"), j), left_context(a("r2"), j)) for j in range(2)]
    gs = [p(3, right_context(a("r1"), i), right_context(a("r3"), i)) for i in range(2)]
    for j in range(2):
        require_iso(fs[j].boundary(3, "-"), states[0, j], "F source")
        require_iso(fs[j].boundary(3, "+"), states[1, j], "F target")
    for i in range(2):
        require_iso(gs[i].boundary(3, "-"), states[i, 0], "G source")
        require_iso(gs[i].boundary(3, "+"), states[i, 1], "G target")
    c = p(3, gs[0], fs[1])
    d = p(3, fs[0], gs[1])
    require_iso(c, d, "C(k)=D(k), native domain isomorphism")
    require_iso(c.boundary(3, "-"), states[0, 0], "common 3-source")
    require_iso(c.boundary(3, "+"), states[1, 1], "common 3-target")
    assert Counter(x.label for x in c.cells if x.dim == 4) == Counter({f"r{i}": 1 for i in range(4)})
    assert Counter((x.dim, x.label) for x in c.cells if x.label in arena_labels) == k.labels()
    palette.validate_map(c)
    palette.validate_map(d)
    return {
        "u_length": u_length,
        "v_length": v_length,
        "computation": "two expansion-collapse cycles, then k" if composite else "one atom",
        "palette_atoms": len(palette.atoms),
        "computation_dimension_counts": dict(sorted(Counter(x.dim for x in k.cells).items())),
        "output_dimension_counts": dict(sorted(Counter(x.dim for x in c.cells).items())),
        "output_cells": len(c.cells),
        "repeated_domain_labels": {f"{dim}:{label}": count for (dim, label), count in c.labels().items() if count > 1},
        "native_isomorphism": True,
        "principal_atoms_regular_and_label_injective": True,
        "computation_retained_once": True,
        "four_top_cells": True,
    }


def main():
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    reports = [make_gate(i, j) for i in range(1, 4) for j in range(1, 4)]
    reports.append(make_gate(3, 3, composite=True))
    print(json.dumps({"examples": reports, "native_pushouts_checked": PUSHOUTS}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
