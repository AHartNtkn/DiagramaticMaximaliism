"""Exact metrics and registered orientation constraints for sorted finite objects."""


from __future__ import annotations


import itertools as it
from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable


def parity(x: int) -> int:
    return x.bit_count() & 1


def basis(vectors: Iterable[int]) -> tuple[int, ...]:
    """Unique reduced binary basis, with highest-bit pivots."""
    pivots: dict[int, int] = {}
    for value in vectors:
        v = value
        for p in sorted(pivots, reverse=True):
            if v >> p & 1:
                v ^= pivots[p]
        if v:
            p = v.bit_length() - 1
            for q in list(pivots):
                if pivots[q] >> p & 1:
                    pivots[q] ^= v
            pivots[p] = v
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def span(rows: Iterable[int]) -> frozenset[int]:
    result = {0}
    for row in rows:
        result |= {x ^ row for x in tuple(result)}
    return frozenset(result)


def null_basis(rows: Iterable[int], n: int) -> tuple[int, ...]:
    reduced = basis(rows)
    pivots = {r.bit_length() - 1: r for r in reduced}
    return basis((1 << j) | sum((1 << p) for p, row in pivots.items()
                              if row >> j & 1)
                 for j in range(n) if j not in pivots)


@dataclass(frozen=True)
class Relation:
    name: str
    argument_sorts: tuple[str, ...]
    tuples: frozenset[tuple[str, ...]]


@dataclass(frozen=True)
class Structure:
    sorts: tuple[tuple[str, tuple[str, ...]], ...]
    relations: tuple[Relation, ...]

    def validate(self):
        domains = dict(self.sorts)
        assert len(domains) == len(self.sorts)
        elements = [e for _, es in self.sorts for e in es]
        assert len(set(elements)) == len(elements)
        assert len({r.name for r in self.relations}) == len(self.relations)
        for r in self.relations:
            assert all(s in domains for s in r.argument_sorts)
            for t in r.tuples:
                assert len(t) == len(r.argument_sorts)
                assert all(e in domains[s] for e, s in zip(t, r.argument_sorts))

    @property
    def elements(self):
        return tuple(e for _, es in self.sorts for e in es)

    def permutations(self, partial=None):
        partial = partial or {}
        if not set(partial) <= set(self.elements):
            return
        choices = [list(it.permutations(es)) for _, es in self.sorts]
        for selections in it.product(*choices):
            mapping = dict(zip(self.elements, it.chain.from_iterable(selections)))
            if all(mapping[e] == target for e, target in partial.items()):
                yield mapping

    def legal(self, mapping):
        if set(mapping) != set(self.elements):
            return False
        if any({mapping[e] for e in es} != set(es) for _, es in self.sorts):
            return False
        return all(frozenset(tuple(mapping[e] for e in t) for t in r.tuples)
                   == r.tuples for r in self.relations)

    def automorphisms(self):
        return [p for p in self.permutations() if self.legal(p)]

    def false_tuple(self, mapping):
        for r in self.relations:
            for t in sorted(r.tuples):
                image = tuple(mapping[e] for e in t)
                if image not in r.tuples:
                    return r.name, t, image
        return None


def exhaustive_refusal(source: Structure, partial: dict[str, str]):
    leaves = []
    for p in source.permutations(partial):
        witness = source.false_tuple(p)
        if witness is None:
            raise ValueError("Partial placement has a source automorphism extension")
        leaves.append((tuple(p[e] for e in source.elements), witness))
    return {"partial": partial, "leaves": leaves}


def verify_exhaustive_refusal(source: Structure, certificate) -> bool:
    expected = {tuple(p[e] for e in source.elements)
                for p in source.permutations(certificate["partial"])}
    received = [tuple(entry[0]) for entry in certificate["leaves"]]
    if len(received) != len(set(received)) or set(received) != expected:
        return False
    relations = {r.name: r for r in source.relations}
    for images, (relation, t, displayed_image) in certificate["leaves"]:
        p = dict(zip(source.elements, images))
        r = relations[relation]
        t = tuple(t)
        actual_image = tuple(p[e] for e in t)
        if t not in r.tuples or actual_image != tuple(displayed_image) or actual_image in r.tuples:
            return False
    return True


@dataclass
class MetricFigure:
    names: tuple[str, ...]
    colors: tuple[tuple[str, ...], ...]
    squared: tuple[tuple[Fraction, ...], ...]


def incidence_metric(source: Structure) -> MetricFigure:
    source.validate()
    names, colors, edges = [], [], set()
    index = {}

    def add(name, color):
        index[name] = len(names)
        names.append(name)
        colors.append(color)
        return index[name]

    for sort, es in source.sorts:
        for e in es:
            add("element:" + e, ("element", sort))
    for r in source.relations:
        for ti, t in enumerate(sorted(r.tuples)):
            ti_node = add(f"tuple:{r.name}:{ti}", ("tuple", r.name))
            for j, e in enumerate(t):
                port = add(f"port:{r.name}:{ti}:{j}", ("port", r.name, str(j)))
                edges.add(tuple(sorted((ti_node, port))))
                edges.add(tuple(sorted((port, index["element:" + e]))))
    n = len(names)
    epsilon = Fraction(1, 2 * max(n, 1))
    squared = tuple(tuple(Fraction(0) if i == j else
                          Fraction(1) + (epsilon if tuple(sorted((i, j))) in edges else 0)
                          for j in range(n)) for i in range(n))
    return MetricFigure(tuple(names), tuple(colors), squared)


def orthogonal_points(c: frozenset[int], n: int):
    frozen = [i for i in range(n) if all(not (x >> i & 1) for x in c)]
    classes: list[list[int]] = []
    for i in range(n):
        if i in frozen:
            continue
        for cls in classes:
            if all(((x >> i) ^ (x >> cls[0])) & 1 == 0 for x in c):
                cls.append(i)
                break
        else:
            classes.append([i])
    dimension = len(classes) + bool(frozen)
    points = []
    for i in range(n):
        if i in frozen:
            axis = len(classes)
            radii = (2 * i + 1, 2 * i + 2)
        else:
            axis = next(j for j, cls in enumerate(classes) if i in cls)
            radii = (i + 1, -(i + 1))
        for radius in radii:
            point = [0] * dimension
            point[axis] = radius
            points.append(tuple(point))
    points.append((0,) * dimension)
    return points


def affine_dimension(points):
    if not points:
        return 0
    rows = [[Fraction(x-y) for x, y in zip(p, points[0])] for p in points[1:]]
    rank = 0
    for column in range(len(points[0])):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        value = rows[rank][column]
        rows[rank] = [x/value for x in rows[rank]]
        for i in range(rank+1, len(rows)):
            factor = rows[i][column]
            if factor:
                rows[i] = [x-factor*y for x, y in zip(rows[i], rows[rank])]
        rank += 1
    return rank


@dataclass(frozen=True)
class Panel:
    roles: tuple[str, ...]
    oriented: bool = True


@dataclass
class Atlas:
    originals: tuple[str, ...]
    helpers: tuple[str, ...]
    panels: tuple[Panel, ...]

    def rows(self):
        index = {r: i for i, r in enumerate(self.originals + self.helpers)}
        return tuple(sum(1 << index[r] for r in p.roles)
                     for p in self.panels if p.oriented)

    def counts(self):
        n, a, p = len(self.originals), len(self.helpers), len(self.panels)
        s = sum(len(panel.roles) for panel in self.panels)
        oriented_s = sum(len(panel.roles) for panel in self.panels if panel.oriented)
        free_intervals = sum(not panel.oriented and len(panel.roles) == 1
                             for panel in self.panels)
        return {"original_pairs": n, "helper_pairs": a, "panels": p,
                "free_interval_panels": free_intervals,
                "orientation_axis_references": oriented_s,
                "axis_references": s, "panel_endpoint_marks": 2 * s,
                "master_palette_marks": 2 * (n + a), "centers": p,
                "orientation_badges": sum(panel.oriented for panel in self.panels),
                "registration_references": 2 * s,
                "max_intrinsic_dimension": max((len(panel.roles) for panel in self.panels), default=0)}


def split_parity(roles: tuple[str, ...], dimension: int, prefix="a"):
    assert dimension >= 3 and len(roles) >= 3
    n = len(roles)
    a = max(0, (n - dimension + dimension - 3) // (dimension - 2))
    if not a:
        return (), (Panel(roles),)
    helpers = tuple(f"{prefix}{i}" for i in range(a))
    panels = [Panel(roles[:dimension - 1] + (helpers[0],))]
    pos = dimension - 1
    for i in range(1, a):
        chunk = roles[pos:pos + dimension - 2]
        pos += len(chunk)
        panels.append(Panel((helpers[i - 1],) + chunk + (helpers[i],)))
    panels.append(Panel((helpers[-1],) + roles[pos:]))
    return helpers, tuple(panels)


def complete_panel_references(originals, helpers, panels):
    """Every role gets a geometric reference; a free interval imposes no flip law."""
    panels = list(panels)
    referenced = {role for panel in panels for role in panel.roles}
    panels.extend(Panel((role,), False) for role in tuple(originals) + tuple(helpers)
                  if role not in referenced)
    return tuple(panels)


def direct_atlas(checks, n, dimension=None):
    originals = tuple(f"x{i}" for i in range(n))
    helpers, panels = [], []
    for j, row in enumerate(checks):
        roles = tuple(originals[i] for i in range(n) if row >> i & 1)
        if dimension is not None and len(roles) > dimension:
            aux, local = split_parity(roles, dimension, f"p{j}a")
            helpers.extend(aux)
            panels.extend(local)
        elif roles:
            panels.append(Panel(roles))
    return Atlas(originals, tuple(helpers),
                 complete_panel_references(originals, helpers, panels))


def minimum_residual_basis(c, n):
    dual = span(null_basis(basis(c), n))
    low_basis = basis(h for h in dual if h.bit_count() <= 2)
    chosen = []
    running = low_basis
    for row in sorted(dual, key=lambda h: (h.bit_count(), h)):
        enlarged = basis(running + (row,))
        if len(enlarged) > len(running):
            chosen.append(row)
            running = enlarged
    return low_basis, tuple(chosen)
