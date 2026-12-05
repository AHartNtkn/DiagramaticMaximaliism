#!/usr/bin/env python3
"""Q189 R2: discover reusable affine parts and exact promoted interfaces.

Python 3.10+, standard library only. All arithmetic is exact modulo a prime.

  python3 q189_discovery.py demo --out-dir demo
  python3 q189_discovery.py discover native.json --out-dir discovered
  python3 q189_discovery.py assemble public-kit.json authored.json --out-dir built
  python3 q189_discovery.py selftest

The implementation deliberately enumerates finite native relations, circuit rays
and circuit bases. Those searches can be exponential. The accompanying report
states the unbounded proofs and charges these discovery costs explicitly.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from html import escape
from itertools import combinations, product
import json
import math
from pathlib import Path
from typing import Iterable, Mapping, Sequence


Vector = tuple[int, ...]


class NativeError(ValueError):
    """The finite source or public assembly violates a declared condition."""


def prime(p: int) -> int:
    if not isinstance(p, int) or isinstance(p, bool) or p < 2:
        raise NativeError("The field order must be an integer prime")
    if any(p % divisor == 0 for divisor in range(2, math.isqrt(p) + 1)):
        raise NativeError("This implementation supports prime fields, not composite moduli")
    return p


def names(values: Iterable[str]) -> tuple[str, ...]:
    result = tuple(values)
    if any(not isinstance(value, str) or not value for value in result):
        raise NativeError("Observation names must be nonempty strings")
    if len(result) != len(set(result)):
        raise NativeError("Observation names must be distinct")
    return result


def vector(values: Iterable[int], width: int, p: int) -> Vector:
    result = tuple(values)
    if len(result) != width or any(not isinstance(value, int) or isinstance(value, bool)
                                   for value in result):
        raise NativeError(f"Expected exactly {width} integer field entries")
    return tuple(value % p for value in result)


def dot(left: Sequence[int], right: Sequence[int], p: int) -> int:
    if len(left) != len(right):
        raise NativeError("Dot product lengths differ")
    return sum(a * b for a, b in zip(left, right)) % p


def add(left: Sequence[int], right: Sequence[int], p: int) -> Vector:
    if len(left) != len(right):
        raise NativeError("Vector lengths differ")
    return tuple((a + b) % p for a, b in zip(left, right))


def sub(left: Sequence[int], right: Sequence[int], p: int) -> Vector:
    if len(left) != len(right):
        raise NativeError("Vector lengths differ")
    return tuple((a - b) % p for a, b in zip(left, right))


def rref(rows: Iterable[Iterable[int]], width: int, p: int) -> tuple[Vector, ...]:
    data = [list(vector(row, width, p)) for row in rows]
    pivot_row = 0
    for column in range(width):
        chosen = next((row for row in range(pivot_row, len(data))
                       if data[row][column]), None)
        if chosen is None:
            continue
        data[pivot_row], data[chosen] = data[chosen], data[pivot_row]
        inverse = pow(data[pivot_row][column], -1, p)
        data[pivot_row] = [(value * inverse) % p for value in data[pivot_row]]
        for row in range(len(data)):
            if row == pivot_row or not data[row][column]:
                continue
            factor = data[row][column]
            data[row] = [(a - factor * b) % p
                         for a, b in zip(data[row], data[pivot_row])]
        pivot_row += 1
        if pivot_row == len(data):
            break
    return tuple(tuple(row) for row in data[:pivot_row])


def nullspace(rows: Iterable[Iterable[int]], width: int, p: int) -> tuple[Vector, ...]:
    reduced = rref(rows, width, p)
    pivots = [next(column for column, value in enumerate(row) if value) for row in reduced]
    basis = []
    for free in range(width):
        if free in pivots:
            continue
        value = [0] * width
        value[free] = 1
        for pivot, row in zip(pivots, reduced):
            value[pivot] = -row[free] % p
        basis.append(tuple(value))
    return rref(basis, width, p)


def linear_combination(coefficients: Sequence[int], rows: Sequence[Vector],
                       width: int, p: int) -> Vector:
    if len(coefficients) != len(rows):
        raise NativeError("Linear-combination lengths differ")
    return tuple(sum(coefficient * row[column]
                     for coefficient, row in zip(coefficients, rows)) % p
                 for column in range(width))


def span(rows: Sequence[Vector], width: int, p: int) -> tuple[Vector, ...]:
    basis = rref(rows, width, p)
    return tuple(sorted(linear_combination(coefficients, basis, width, p)
                        for coefficients in product(range(p), repeat=len(basis))))


def solve(coefficients: Iterable[Iterable[int]], constants: Iterable[int],
          variables: int, p: int) -> tuple[Vector, tuple[Vector, ...]] | None:
    matrix = [vector(row, variables, p) for row in coefficients]
    rhs = tuple(constants)
    if len(matrix) != len(rhs):
        raise NativeError("Equation and constant counts differ")
    augmented = rref((row + (constant % p,) for row, constant in zip(matrix, rhs)),
                     variables + 1, p)
    if any(not any(row[:-1]) and row[-1] for row in augmented):
        return None
    origin = [0] * variables
    for row in augmented:
        if not any(row[:-1]):
            continue
        pivot = next(index for index, value in enumerate(row[:-1]) if value)
        origin[pivot] = row[-1]
    return tuple(origin), nullspace(matrix, variables, p)


@dataclass(frozen=True)
class AffineRelation:
    p: int
    names: tuple[str, ...]
    origin: Vector | None
    direction: tuple[Vector, ...]

    def __post_init__(self) -> None:
        p = prime(self.p)
        identifiers = names(self.names)
        object.__setattr__(self, "names", identifiers)
        if self.origin is None:
            object.__setattr__(self, "direction", ())
            return
        origin = vector(self.origin, len(identifiers), p)
        basis = rref(self.direction, len(identifiers), p)
        # The lexicographically least representative of the affine coset is
        # obtained by clearing pivot coordinates against the reduced row basis.
        normalized = list(origin)
        for row in basis:
            pivot = next(index for index, value in enumerate(row) if value)
            coefficient = normalized[pivot]
            normalized = [(a - coefficient * b) % p for a, b in zip(normalized, row)]
        object.__setattr__(self, "origin", tuple(normalized))
        object.__setattr__(self, "direction", basis)

    @classmethod
    def from_rows(cls, p: int, identifiers: Iterable[str], rows: Iterable[Iterable[int]]
                  ) -> AffineRelation:
        p = prime(p)
        identifiers = names(identifiers)
        supplied = frozenset(vector(row, len(identifiers), p) for row in rows)
        if not supplied:
            return cls(p, identifiers, None, ())
        origin = min(supplied)
        direction = rref((sub(row, origin, p) for row in supplied), len(identifiers), p)
        relation = cls(p, identifiers, origin, direction)
        if len(supplied) != p ** len(direction):
            missing = next(row for row in relation.rows() if row not in supplied)
            raise NativeError(f"The native table is not affine; its affine closure adds {missing}")
        return relation

    @classmethod
    def from_equations(cls, p: int, identifiers: Iterable[str],
                       equations: Iterable[tuple[Iterable[int], int]]) -> AffineRelation:
        p = prime(p)
        identifiers = names(identifiers)
        equations = tuple(equations)
        solution = solve((row for row, _ in equations),
                         (constant for _, constant in equations), len(identifiers), p)
        if solution is None:
            return cls(p, identifiers, None, ())
        return cls(p, identifiers, solution[0], solution[1])

    @property
    def empty(self) -> bool:
        return self.origin is None

    @property
    def dimension(self) -> int | None:
        return None if self.empty else len(self.direction)

    def rows(self) -> tuple[Vector, ...]:
        if self.empty:
            return ()
        assert self.origin is not None
        return tuple(sorted(add(self.origin, row, self.p)
                            for row in span(self.direction, len(self.names), self.p)))

    def equations(self) -> tuple[tuple[Vector, int], ...]:
        if self.empty:
            return ((tuple(0 for _ in self.names), 1),)
        assert self.origin is not None
        annihilator = nullspace(self.direction, len(self.names), self.p)
        return tuple((row, dot(row, self.origin, self.p)) for row in annihilator)

    def project(self, selected: Iterable[str]) -> AffineRelation:
        selected = names(selected)
        if not set(selected) <= set(self.names):
            raise NativeError("Projection refers to an undeclared observation")
        if self.empty:
            return AffineRelation(self.p, selected, None, ())
        indices = tuple(self.names.index(name) for name in selected)
        assert self.origin is not None
        return AffineRelation(self.p, selected,
                              tuple(self.origin[index] for index in indices),
                              tuple(tuple(row[index] for index in indices)
                                    for row in self.direction))

    def fiber_kernel(self, boundary: Iterable[str]) -> tuple[Vector, ...]:
        boundary = names(boundary)
        if not set(boundary) <= set(self.names):
            raise NativeError("The boundary refers to an undeclared observation")
        if self.empty:
            return ()
        equations = [row for row, _ in self.equations()]
        for name in boundary:
            index = self.names.index(name)
            equations.append(tuple(int(column == index) for column in range(len(self.names))))
        return nullspace(equations, len(self.names), self.p)

    def same(self, other: AffineRelation) -> bool:
        return (self.p, self.names, self.origin, self.direction) == (
            other.p, other.names, other.origin, other.direction)

    def promote(self, boundary: Iterable[str], probes: Iterable[str] = (),
                inherited_exponent: int | None = 0, identifier: str = "M") -> dict:
        boundary = names(boundary)
        probes = names(probes)
        if not (set(boundary) | set(probes)) <= set(self.names):
            raise NativeError("A promoted observation is not native to this fragment")
        if inherited_exponent is not None and inherited_exponent < 0:
            raise NativeError("A hidden multiplicity exponent cannot be negative")
        if self.empty:
            projected = self.project(boundary)
            empty_decoders = {probe: {"constant": 0, "coefficients": {}} for probe in probes}
            public_part = part_type(projected, identifier, 0)
            public_part["public_probes"] = empty_decoders
            return {"boundary": list(boundary), "requested_probes": list(probes),
                    "handles": [], "minimum_extra_field_values": 0,
                    "boundary_fiber_exponent": None, "remaining_fiber_exponent": None,
                    "inherited_exponent": inherited_exponent, "native_count": 0,
                    "probe_decoders": empty_decoders, "relation": projected.to_json(),
                    "part_type": public_part}
        kernel = self.fiber_kernel(boundary)
        restrictions: list[Vector] = []
        handles: list[str] = []
        for probe in probes:
            index = self.names.index(probe)
            restriction = tuple(row[index] for row in kernel)
            if len(rref(restrictions + [restriction], len(kernel), self.p)) > len(restrictions):
                restrictions.append(restriction)
                handles.append(probe)
        public = boundary + tuple(handle for handle in handles if handle not in boundary)
        projected = self.project(public)
        decoders = {}
        assert self.origin is not None
        for probe in probes:
            index = self.names.index(probe)
            public_indices = tuple(self.names.index(name) for name in public)
            coefficients = [tuple(row[column] for column in public_indices)
                            for row in self.direction]
            rhs = [row[index] for row in self.direction]
            found = solve(coefficients, rhs, len(public), self.p)
            if found is None:
                raise AssertionError("The selected phase handles failed to recover a promised probe")
            weights = found[0]
            offset = (self.origin[index] - sum(weight * self.origin[column]
                       for weight, column in zip(weights, public_indices))) % self.p
            decoders[probe] = {"constant": offset,
                               "coefficients": {name: weight for name, weight in zip(public, weights)
                                                if weight}}
        remaining = len(self.direction) - len(projected.direction)
        exponent = None if inherited_exponent is None else inherited_exponent + remaining
        public_part = part_type(projected, identifier, exponent)
        public_part["public_probes"] = decoders
        return {
            "boundary": list(boundary), "requested_probes": list(probes),
            "handles": handles, "minimum_extra_field_values": len(handles),
            "fiber_kernel_basis": [list(row) for row in kernel],
            "boundary_fiber_exponent": len(kernel),
            "remaining_fiber_exponent": remaining,
            "inherited_exponent": inherited_exponent,
            "native_count": None if inherited_exponent is None
                            else self.p ** (len(self.direction) + inherited_exponent),
            "probe_decoders": decoders, "relation": projected.to_json(),
            "part_type": public_part,
        }

    def to_json(self) -> dict:
        return {"prime": self.p, "names": list(self.names), "empty": self.empty,
                "dimension": self.dimension,
                "origin": None if self.origin is None else list(self.origin),
                "direction_basis": [list(row) for row in self.direction],
                "equations": [{"coefficients": list(row), "constant": constant}
                              for row, constant in self.equations()],
                "rows": [list(row) for row in self.rows()]}


def part_type(relation: AffineRelation, identifier: str,
              exponent: int | None = 0) -> dict:
    return {"id": identifier, "arity": len(relation.names),
            "parameter_names": list(relation.names),
            "equations": [{"coefficients": list(row), "constant": constant}
                          for row, constant in relation.equations()],
            "hidden_multiplicity_exponent": exponent,
            "semantics": "An instance agrees the listed parameter observations with its argument names"}


def circuit_rows(relation: AffineRelation) -> tuple[Vector, ...]:
    if relation.empty:
        raise NativeError("Circuit discovery requires a nonempty affine source; false is a separate native result")
    dual = tuple(row for row, _ in relation.equations())
    rays = set()
    for row in span(dual, len(relation.names), relation.p):
        if not any(row):
            continue
        first = next(value for value in row if value)
        inverse = pow(first, -1, relation.p)
        rays.add(tuple(value * inverse % relation.p for value in row))
    supports = {row: frozenset(index for index, value in enumerate(row) if value) for row in rays}
    minimal = [row for row in rays
               if not any(supports[other] < supports[row] for other in rays)]
    return tuple(sorted(minimal, key=lambda row: (len(supports[row]), tuple(sorted(supports[row])), row)))


def normalized_type(coefficients: Vector, constant: int, p: int
                    ) -> tuple[Vector, int, tuple[int, ...]]:
    """Normalize a single equation modulo nonzero scalar and argument permutation."""
    choices = []
    for scalar in range(1, p):
        permutation = tuple(sorted(range(len(coefficients)),
                                   key=lambda i: ((scalar * coefficients[i]) % p, i)))
        weights = tuple(scalar * coefficients[i] % p for i in permutation)
        choices.append((weights, scalar * constant % p, permutation))
    return min(choices)


def discover(relation: AffineRelation, allowed_pins: Iterable[int] = (),
             free_scalar_resource: bool = False) -> dict:
    if relation.empty:
        raise NativeError("A source table must be nonempty for circuit decomposition discovery")
    allowed_pins = tuple(sorted(set(value % relation.p for value in allowed_pins)))
    rows = circuit_rows(relation)
    rank = len(relation.equations())
    assert relation.origin is not None
    raw = []
    type_keys = set()
    for index, row in enumerate(rows):
        support = tuple(i for i, value in enumerate(row) if value)
        local = tuple(row[i] for i in support)
        constant = dot(row, relation.origin, relation.p)
        weights, rhs, permutation = normalized_type(local, constant, relation.p)
        key = (weights, rhs)
        type_keys.add(key)
        projected = relation.project(relation.names[i] for i in support)
        local_relation = AffineRelation.from_equations(relation.p, projected.names, [(local, constant)])
        if not projected.same(local_relation):
            raise AssertionError("A support-minimal dual row did not give the native projection")
        raw.append({"id": f"c{index + 1}", "coefficients": list(row),
                    "constant": constant, "support": [relation.names[i] for i in support],
                    "arity": len(support), "projection_certified": True,
                    "type_key": key,
                    "type_arguments": [relation.names[support[i]] for i in permutation]})
    ordered_types = sorted(type_keys, key=lambda key: (len(key[0]), key))
    type_ids = {key: f"T{index + 1}" for index, key in enumerate(ordered_types)}
    types = []
    for weights, constant in ordered_types:
        identifier = type_ids[(weights, constant)]
        types.append({"id": identifier, "arity": len(weights),
                      "equations": [{"coefficients": list(weights), "constant": constant}],
                      "hidden_multiplicity_exponent": 0,
                      "provenance": [item["id"] for item in raw if item["type_key"] == (weights, constant)],
                      "permitted_argument_permutations": [list(permutation)
                          for permutation in permutations_by_relation(weights, constant, relation.p)]})
    for item in raw:
        item["type"] = type_ids[item.pop("type_key")]
    bases = []
    for chosen in combinations(range(len(rows)), rank):
        if len(rref((rows[index] for index in chosen), len(relation.names), relation.p)) != rank:
            continue
        cost = sum(raw[index]["arity"] for index in chosen)
        equations = [(rows[index], raw[index]["constant"]) for index in chosen]
        rebuilt = AffineRelation.from_equations(relation.p, relation.names, equations)
        if not rebuilt.same(relation):
            raise AssertionError("A circuit basis did not reconstruct the native source")
        bases.append({"circuits": [raw[index]["id"] for index in chosen],
                      "incidences": cost,
                      "distinct_types": len({raw[index]["type"] for index in chosen})})
    if not bases:
        raise AssertionError("The discovered circuits did not span the native annihilator")
    minimum = min(basis["incidences"] for basis in bases)
    minima = [basis for basis in bases if basis["incidences"] == minimum]
    circuit_by_id = {item["id"]: item for item in raw}
    authored = {"names": list(relation.names), "parts": [
        {"type": circuit_by_id[circuit]["type"],
         "arguments": circuit_by_id[circuit]["type_arguments"]}
        for circuit in minima[0]["circuits"]],
        "boundary": list(relation.names), "preserve_probes": []}
    if not isinstance(free_scalar_resource, bool):
        raise NativeError("An explicit free-scalar resource must be a Boolean declaration")
    free_coordinate = next((name for index, name in enumerate(relation.names)
                            if any(row[index] for row in relation.direction)), None)
    kit = {"prime": relation.p, "allowed_pins": list(allowed_pins),
           "free_scalar_available": free_scalar_resource or free_coordinate is not None,
           "free_scalar_evidence": {"explicit_native_resource": free_scalar_resource,
                                    "full_coordinate_projection": free_coordinate},
           "part_types": types,
           "observation_identity": "Equal argument names refer to one native variable; all unlisted coincidences are absent",
           "scope": "Projection-derived affine parts; each primitive instance has unweighted native tuple semantics"}
    return {"native": relation.to_json(), "circuits": raw,
            "circuit_count": len(rows), "annihilator_rank": rank,
            "bases": bases, "basis_count": len(bases),
            "incidence_histogram": dict(sorted(Counter(basis["incidences"] for basis in bases).items())),
            "minimum_incidence": minimum, "minimum_bases": minima,
            "public_kit": kit, "one_minimum_assembly": authored}


def permutations_by_relation(coefficients: Vector, constant: int, p: int
                             ) -> Iterable[tuple[int, ...]]:
    from itertools import permutations
    original = (coefficients, constant)
    for permutation in permutations(range(len(coefficients))):
        altered = tuple(coefficients[index] for index in permutation)
        if any(tuple(scalar * value % p for value in altered) == original[0]
               and scalar * constant % p == original[1] for scalar in range(1, p)):
            yield permutation


@dataclass(frozen=True)
class Assembly:
    relation: AffineRelation
    inherited_exponent: int | None

    def promote(self, boundary: Iterable[str], probes: Iterable[str] = (),
                identifier: str = "M") -> dict:
        return self.relation.promote(boundary, probes, self.inherited_exponent, identifier)

    def total_count(self) -> int | None:
        if self.relation.empty:
            return 0
        if self.inherited_exponent is None:
            return None
        return self.relation.p ** (len(self.relation.direction) + self.inherited_exponent)


def assemble(kit: Mapping, authored: Mapping) -> Assembly:
    p = prime(kit["prime"])
    identifiers = names(authored["names"])
    types = {item["id"]: item for item in kit["part_types"]}
    if len(types) != len(kit["part_types"]):
        raise NativeError("The public kit repeats a part-type identity")
    equations = []
    exponent: int | None = 0
    referenced = set()
    for instance in authored.get("parts", []):
        if instance["type"] not in types:
            raise NativeError("An assembly uses a part type absent from its public kit")
        part = types[instance["type"]]
        arguments = tuple(instance["arguments"])
        if len(arguments) != part["arity"] or not set(arguments) <= set(identifiers):
            raise NativeError("A part instance has the wrong arity or an undeclared observation")
        referenced.update(arguments)
        for equation in part["equations"]:
            local = vector(equation["coefficients"], part["arity"], p)
            combined = [0] * len(identifiers)
            for weight, name in zip(local, arguments):
                combined[identifiers.index(name)] += weight
            equations.append((tuple(value % p for value in combined), equation["constant"] % p))
        parameter_names = tuple(part.get("parameter_names", []))
        parameter_arguments = dict(zip(parameter_names, arguments))
        for probe, target in instance.get("probes", {}).items():
            if probe not in part.get("public_probes", {}):
                raise NativeError("A macro instance requests a probe not preserved by its public type")
            if target not in identifiers:
                raise NativeError("A macro probe is bound to an undeclared observation")
            decoder = part["public_probes"][probe]
            combined = [0] * len(identifiers)
            combined[identifiers.index(target)] = 1
            for parameter, coefficient in decoder["coefficients"].items():
                if parameter not in parameter_arguments:
                    raise NativeError("A probe decoder refers to an absent public parameter")
                combined[identifiers.index(parameter_arguments[parameter])] -= coefficient
            equations.append((tuple(value % p for value in combined), decoder["constant"] % p))
            referenced.add(target)
        weight = part.get("hidden_multiplicity_exponent", 0)
        if weight is not None and (not isinstance(weight, int) or weight < 0):
            raise NativeError("A part has an invalid hidden multiplicity exponent")
        exponent = None if exponent is None or weight is None else exponent + weight
    for pin in authored.get("pins", []):
        if pin["name"] not in identifiers:
            raise NativeError("A pin refers to an undeclared observation")
        value = pin["value"] % p
        if value not in kit.get("allowed_pins", []):
            raise NativeError("The native brief does not permit this fixed-value pin")
        index = identifiers.index(pin["name"])
        referenced.add(pin["name"])
        equations.append((tuple(int(column == index) for column in range(len(identifiers))), value))
    unreferenced = set(identifiers) - referenced
    if unreferenced and not kit.get("free_scalar_available", False):
        raise NativeError("The native brief supplies no free scalar for the unused observations: "
                          + ", ".join(sorted(unreferenced)))
    return Assembly(AffineRelation.from_equations(p, identifiers, equations), exponent)


def render_svg(kit: Mapping, authored: Mapping, title: str) -> str:
    """Draw every local equation and bound probe; proximity adds no identity."""
    p = kit["prime"]
    types = {item["id"]: item for item in kit["part_types"]}
    parts = list(authored.get("parts", []))
    boundary = set(authored.get("boundary", authored["names"]))

    def shown_name(name: str) -> str:
        if name.isascii() and name.isidentifier():
            return name
        return json.dumps(name, ensure_ascii=True)

    def expression(coefficients: Iterable[tuple[str, int]], offset: int = 0) -> str:
        combined: dict[str, int] = {}
        for name, coefficient in coefficients:
            combined[name] = (combined.get(name, 0) + coefficient) % p
        terms = ([str(offset % p)] if offset % p else [])
        for name, coefficient in combined.items():
            if coefficient:
                terms.append(shown_name(name) if coefficient == 1
                             else f"{coefficient}*{shown_name(name)}")
        return " + ".join(terms) or "0"

    blocks = []
    for index, instance in enumerate(parts):
        part = types[instance["type"]]
        arguments = tuple(instance["arguments"])
        radius = max(80, 18 * part["arity"])
        label_radius = radius + 40
        use_slots = any(len(shown_name(name)) > 8 for name in arguments)
        equation_arguments = tuple(f"s{slot + 1}" for slot in range(len(arguments))) if use_slots else arguments
        labels = list(equation_arguments) if use_slots else [shown_name(name) for name in arguments]
        details = []
        if use_slots:
            details.extend(f"s{slot + 1} names {shown_name(name)}" for slot, name in enumerate(arguments))
        for number, equation in enumerate(part["equations"], start=1):
            lhs = expression(zip(equation_arguments, equation["coefficients"]))
            details.append(f"E{number}: {lhs} = {equation['constant'] % p} (mod {p})")
        if not part["equations"]:
            details.append("No equation: all argument values are allowed.")
        parameter_arguments = dict(zip(part.get("parameter_names", []), equation_arguments))
        for probe, target in instance.get("probes", {}).items():
            decoder = part["public_probes"][probe]
            rhs = expression(((parameter_arguments[name], coefficient)
                              for name, coefficient in decoder["coefficients"].items()),
                             decoder["constant"])
            details.append(f"Probe {shown_name(probe)}: {shown_name(target)} = {rhs} (mod {p})")
        multiplicity = part.get("hidden_multiplicity_exponent", 0)
        if multiplicity is None:
            details.append("Hidden assignment counts were erased.")
        elif multiplicity:
            details.append(f"Hidden assignments per allowed tuple: {p}^{multiplicity}")
        blocks.append({"instance": instance, "part": part, "labels": labels,
                       "radius": radius, "label_radius": label_radius,
                       "details": details,
                       "heading": f"Part {index + 1}: {shown_name(instance['type'])}",
                       "height": 2 * label_radius + 85 + 21 * len(details)})

    pins = list(authored.get("pins", []))
    referenced = {name for instance in parts for name in instance["arguments"]}
    referenced.update(target for instance in parts for target in instance.get("probes", {}).values())
    referenced.update(pin["name"] for pin in pins)
    footer = [f"Free observation: {shown_name(name)}" for name in authored["names"] if name not in referenced]
    footer += [f"Native pin: {shown_name(pin['name'])} = {pin['value'] % p} (mod {p})" for pin in pins]
    headings = [f"Field: integers modulo {p}. Equal names denote one observation.",
                "Spacing adds no equation. Each listed equation must hold simultaneously.",
                "Boundary: " + (", ".join(shown_name(name) for name in authored.get("boundary", authored["names"])) or "(empty)")]
    longest_detail = max((len(line) for block in blocks for line in block["details"] + [block["heading"]]), default=0)
    cell_width = math.ceil(max(330, 8.1 * longest_detail + 42,
                              max((2 * block["label_radius"] + 110 for block in blocks), default=0)))
    columns = min(2, max(1, len(blocks)))
    width = math.ceil(max(710, columns * cell_width + 50,
                          8.5 * max((len(line) for line in headings + footer), default=0) + 48,
                          13 * len(title) + 48))
    row_heights = [max(block["height"] for block in blocks[start:start + columns])
                   for start in range(0, len(blocks), columns)]
    row_tops = []
    cursor = 135
    for row_height in row_heights:
        row_tops.append(cursor)
        cursor += row_height + 18
    footer_top = cursor + 10
    height = math.ceil(footer_top + 24 * len(footer) + 82)
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             '<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:22px;font-weight:600}.body{font-size:14px}.name{font-size:16px;font-weight:600}.equation{font-family:monospace;font-size:13px}</style>']
    text_id = 0

    def label(x: float, y: float, value: str, style: str = "body",
              anchor: str = "start", colour: str = "#172033") -> None:
        nonlocal text_id
        text_id += 1
        lines.append(f'<text id="text{text_id}" x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" class="{style}" style="fill:{colour}">{escape(value)}</text>')

    label(24, 34, title, "title")
    for index, heading in enumerate(headings):
        label(24, 59 + 23 * index, heading, "equation")
    for index, block in enumerate(blocks):
        part = block["part"]
        radius, label_radius = block["radius"], block["label_radius"]
        left = 25 + (index % columns) * cell_width
        top = row_tops[index // columns]
        cx, cy = left + cell_width / 2, top + label_radius + 35
        label(left + 8, top + 12, block["heading"], "name")
        if part["arity"] >= 3:
            points = [(cx + radius * math.cos(-math.pi / 2 + 2 * math.pi * vertex / part["arity"]),
                       cy + radius * math.sin(-math.pi / 2 + 2 * math.pi * vertex / part["arity"]))
                      for vertex in range(part["arity"])]
            points_text = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
            lines.append(f'<polygon points="{points_text}" fill="#f1f5f9" stroke="#334155" stroke-width="2"/>')
        elif part["arity"] == 1:
            lines.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{radius:.2f}" fill="#f1f5f9" stroke="#334155" stroke-width="2"/>')
        else:
            lines.append(f'<rect x="{cx - radius:.2f}" y="{cy - radius / 2:.2f}" width="{2 * radius:.2f}" height="{radius:.2f}" rx="30" fill="#f1f5f9" stroke="#334155" stroke-width="2"/>')
        label(cx, cy - 7, f"{part['arity']} slots", "name", "middle")
        equation_count = len(part["equations"])
        equation_label = "free" if equation_count == 0 else "E1" if equation_count == 1 else f"E1-E{equation_count}"
        label(cx, cy + 16, equation_label, "body", "middle")
        for slot, (name, visible) in enumerate(zip(block["instance"]["arguments"], block["labels"])):
            if part["arity"] == 1:
                angle = -math.pi / 2
            elif part["arity"] == 2:
                angle = math.pi * slot
            else:
                angle = -math.pi / 2 + 2 * math.pi * (slot + 0.5) / part["arity"]
            colour = "#1d4ed8" if name in boundary else "#172033"
            label(cx + label_radius * math.cos(angle), cy + label_radius * math.sin(angle),
                  visible, "name", "middle", colour)
        details_top = cy + label_radius + 33
        for number, detail in enumerate(block["details"]):
            label(left + 8, details_top + 21 * number, detail, "equation")
    for index, detail in enumerate(footer):
        label(24, footer_top + 24 * index, detail, "equation")
    label(24, height - 46, "Blue argument marks are exposed. Repeated native names refer to the same value.")
    label(24, height - 23, "s1, s2, ... are local slots when mapped above. Quoted names use JSON escaping.")
    lines.append('</svg>')
    return "\n".join(lines) + "\n"


def native_input(data: Mapping) -> AffineRelation:
    if "prime" in data and "p" in data and data["prime"] != data["p"]:
        raise NativeError("Conflicting field-order declarations")
    if "names" in data and "variables" in data and data["names"] != data["variables"]:
        raise NativeError("Conflicting native observation orders")
    p = data["prime"] if "prime" in data else data["p"]
    identifiers = data["names"] if "names" in data else data["variables"]
    return AffineRelation.from_rows(p, identifiers, data["rows"])


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_discovery(data: Mapping, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    relation = native_input(data)
    result = discover(relation, data.get("allowed_pins", []), data.get("free_scalar_resource", False))
    write_json(out_dir / "native.json", data)
    write_json(out_dir / "discovery.json", result)
    write_json(out_dir / "public-kit.json", result["public_kit"])
    write_json(out_dir / "minimum-assembly.json", result["one_minimum_assembly"])
    (out_dir / "minimum-assembly.svg").write_text(
        render_svg(result["public_kit"], result["one_minimum_assembly"], "Parts discovered from a native table"),
        encoding="utf-8")
    return {"directory": str(out_dir.resolve()), "circuits": result["circuit_count"],
            "bases": result["basis_count"], "minimum_incidence": result["minimum_incidence"],
            "minimum_bases": len(result["minimum_bases"])}


def write_assembly(kit: Mapping, authored: Mapping, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    assembly = assemble(kit, authored)
    boundary = authored.get("boundary", authored["names"])
    probes = authored.get("preserve_probes", [])
    promoted = assembly.promote(boundary, probes)
    write_json(out_dir / "authored.json", authored)
    write_json(out_dir / "native-readback.json", assembly.relation.to_json())
    write_json(out_dir / "promoted.json", promoted)
    macro_kit = {"prime": kit["prime"], "allowed_pins": kit.get("allowed_pins", []),
                 "free_scalar_available": kit.get("free_scalar_available", False),
                 "part_types": [promoted["part_type"]]}
    write_json(out_dir / "macro-kit.json", macro_kit)
    (out_dir / "authored.svg").write_text(render_svg(kit, authored, "An independently authored assembly"), encoding="utf-8")
    return {"directory": str(out_dir.resolve()), "empty": assembly.relation.empty,
            "total_native_count": assembly.total_count(),
            "handles": promoted["handles"],
            "remaining_fiber_exponent": promoted["remaining_fiber_exponent"]}


SOURCE_SIX = {
    "prime": 2, "names": list("abcdef"), "allowed_pins": [0, 1],
    "rows": [[int(bit) for bit in word] for word in (
        "000000", "001011", "010110", "011101", "100101", "101110", "110011", "111000")],
}


def demo(out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    main = write_discovery(SOURCE_SIX, out_dir / "six-observation-source")
    relation = native_input(SOURCE_SIX)
    discovery = discover(relation, [0, 1])
    write_json(out_dir / "macro-feasibility-and-count.json", relation.promote(tuple("def")))
    write_json(out_dir / "macro-all-native-probes.json", relation.promote(tuple("def"), tuple("abc")))
    changed = dict(SOURCE_SIX)
    changed["rows"] = [row for row in SOURCE_SIX["rows"] if row[0] == 0]
    changed_result = write_discovery(changed, out_dir / "native-change-a-zero")
    quad = {"prime": 2, "names": list("wxyz"), "allowed_pins": [],
            "rows": [list(row) for row in product(range(2), repeat=4) if sum(row) % 2 == 0]}
    transfer = write_discovery(quad, out_dir / "even-four-transfer")
    # Repeat exactly the same discovery operation after an independently
    # declared native resource change: a zero pin becomes available.
    quad_relation = native_input(quad)
    pinned_four = AffineRelation.from_equations(
        2, quad_relation.names, quad_relation.equations() + (((0, 0, 0, 1), 0),))
    pinned_projection = pinned_four.project(tuple("wxy"))
    zero_brief = {"prime": 2, "names": list(pinned_projection.names),
                  "allowed_pins": [0], "rows": [list(row) for row in pinned_projection.rows()]}
    zero_discovery = write_discovery(zero_brief, out_dir / "even-four-with-zero" / "derived-triangle")
    zero_found = discover(pinned_projection, [0])
    triangle = next(part for part in zero_found["public_kit"]["part_types"] if part["arity"] == 3)
    split_author = {"names": list("wxyzh"),
                    "parts": [{"type": triangle["id"], "arguments": ["w", "x", "h"]},
                              {"type": triangle["id"], "arguments": ["h", "y", "z"]}],
                    "boundary": list("wxyz"), "preserve_probes": ["h"]}
    zero_split = write_assembly(zero_found["public_kit"], split_author,
                               out_dir / "even-four-with-zero" / "two-triangle-split")
    split_relation = assemble(zero_found["public_kit"], split_author).relation
    assert split_relation.project(tuple("wxyz")).same(quad_relation)
    assert split_relation.promote(tuple("wxyz"))["remaining_fiber_exponent"] == 0
    write_json(out_dir / "even-four-with-zero" / "native-derivation.json", {
        "operation": "Set the fourth native observation z to zero, hide it, then apply discovery to the resulting native relation",
        "source": quad, "additional_native_resource": {"pin": 0},
        "pinned_relation": pinned_four.to_json(),
        "derived_relation": pinned_projection.to_json(),
        "split_recovers_original_relation": True,
        "split_has_unique_hidden_h_for_each_boundary_state": True})
    triple_type = next(part for part in discovery["public_kit"]["part_types"] if part["arity"] == 3)
    # A new author chooses a construction not used as the source relation.
    authored = {"names": ["u", "v", "w", "z", "s", "t"],
                "parts": [{"type": triple_type["id"], "arguments": arguments} for arguments in
                          (["u", "v", "s"], ["s", "w", "t"], ["t", "z", "u"])],
                "boundary": ["u", "v", "w", "z"], "preserve_probes": []}
    author_result = write_assembly(discovery["public_kit"], authored, out_dir / "new-author")
    readback = assemble(discovery["public_kit"], authored)
    expected = AffineRelation.from_equations(2, authored["boundary"], [((0, 1, 1, 1), 0)])
    assert readback.relation.project(authored["boundary"]).same(expected)
    # Reuse the promoted macro as a public part in a second fresh construction.
    macro = readback.promote(authored["boundary"], identifier="Completed")
    macro_kit = {"prime": 2, "allowed_pins": [0, 1], "free_scalar_available": True,
                "part_types": [macro["part_type"]]}
    reused = {"names": ["r", "s", "t", "u"],
              "parts": [{"type": "Completed", "arguments": ["r", "s", "t", "u"]}],
              "pins": [{"name": "s", "value": 1}], "boundary": ["r", "t", "u"]}
    reuse_result = write_assembly(macro_kit, reused, out_dir / "reused-completed-part")
    summary = {"source": main, "source_incidence_histogram": discovery["incidence_histogram"],
               "native_change": changed_result, "transfer": transfer,
               "transfer_with_zero": {"derived_unit": zero_discovery, "authored_split": zero_split},
               "fresh_author": author_result, "completed_part_reuse": reuse_result,
               "quad_admissibility": {
                   "without_pins": "Global bit complement preserves the source and its agreement/projection closure",
                   "with_pin_zero": "Ternary parity is obtained by setting the fourth argument to zero",
                   "split_four_parity": "Exists h: x1+x2+h=0 and h+x3+x4=0"}}
    write_json(out_dir / "demo-results.json", summary)
    return summary


def all_linear_subspaces(p: int, width: int) -> tuple[tuple[Vector, ...], ...]:
    universe = tuple(product(range(p), repeat=width))
    found: set[tuple[Vector, ...]] = {()}
    pending = [()]
    while pending:
        basis = pending.pop()
        represented = set(span(basis, width, p))
        for value in universe:
            if value in represented:
                continue
            extended = rref(basis + (value,), width, p)
            if extended not in found:
                found.add(extended)
                pending.append(extended)
    return tuple(sorted(found))


def all_affine_relations(p: int, width: int) -> Iterable[AffineRelation]:
    identifiers = tuple(f"x{index}" for index in range(width))
    universe = set(product(range(p), repeat=width))
    yield AffineRelation(p, identifiers, None, ())
    for basis in all_linear_subspaces(p, width):
        unassigned = set(universe)
        while unassigned:
            origin = min(unassigned)
            relation = AffineRelation(p, identifiers, origin, basis)
            unassigned.difference_update(relation.rows())
            yield relation


def selftest() -> dict:
    counts = Counter()
    for p, maximum in ((2, 4), (3, 3)):
        for width in range(maximum + 1):
            for relation in all_affine_relations(p, width):
                counts["affine_relations"] += 1
                rows = relation.rows()
                rebuilt = AffineRelation.from_rows(p, relation.names, rows)
                assert rebuilt.same(relation)
                direct = tuple(row for row in product(range(p), repeat=width)
                               if all(dot(equation, row, p) == constant
                                      for equation, constant in relation.equations()))
                assert direct == rows
                for mask in range(1 << width):
                    boundary = tuple(relation.names[index] for index in range(width) if mask >> index & 1)
                    indices = tuple(relation.names.index(name) for name in boundary)
                    actual = Counter(tuple(row[index] for index in indices) for row in rows)
                    projected = relation.project(boundary)
                    assert set(projected.rows()) == set(actual)
                    if not relation.empty:
                        kernel = relation.fiber_kernel(boundary)
                        assert len(kernel) == len(relation.direction) - len(projected.direction)
                        assert set(actual.values()) == {p ** len(kernel)}
                    counts["projection_and_fiber_checks"] += 1
                    promoted = relation.promote(boundary, relation.names)
                    if not relation.empty:
                        assert promoted["remaining_fiber_exponent"] == 0
                        assert promoted["minimum_extra_field_values"] == len(relation.fiber_kernel(boundary))
                        public = tuple(promoted["relation"]["names"])
                        for row in rows:
                            values = dict(zip(relation.names, row))
                            for probe, decoder in promoted["probe_decoders"].items():
                                decoded = (decoder["constant"] + sum(
                                    coefficient * values[name]
                                    for name, coefficient in decoder["coefficients"].items())) % p
                                assert decoded == values[probe]
                        assert len(relation.project(public).rows()) == len(rows)
                    counts["probe_interface_checks"] += 1
                if not relation.empty:
                    # Exact circuit projection certificates, checked without
                    # the circuit-basis enumeration used by discover().
                    circuits = circuit_rows(relation)
                    assert len(rref(circuits, width, p)) == len(relation.equations())
                    assert relation.origin is not None
                    for circuit in circuits:
                        support = tuple(index for index, value in enumerate(circuit) if value)
                        selected = tuple(relation.names[index] for index in support)
                        local = tuple(circuit[index] for index in support)
                        constant = dot(circuit, relation.origin, p)
                        expected = AffineRelation.from_equations(p, selected, [(local, constant)])
                        assert expected.same(relation.project(selected))
                        counts["circuit_projection_checks"] += 1
    relation = native_input(SOURCE_SIX)
    found = discover(relation, [0, 1])
    assert found["circuit_count"] == 7 and found["basis_count"] == 28
    assert found["incidence_histogram"] == {9: 4, 10: 12, 11: 12}
    assert len(found["minimum_bases"]) == 4
    assert assemble(found["public_kit"], found["one_minimum_assembly"]).relation.same(relation)
    counts["source_basis_checks"] += len(found["bases"])
    promoted = relation.promote(tuple("def"), tuple("abc"))
    assert promoted["handles"] == ["a"] and promoted["remaining_fiber_exponent"] == 0
    plain = relation.promote(tuple("def"))
    assert plain["remaining_fiber_exponent"] == 1
    # Named probes remain callable after the completed assembly becomes one part.
    probe_kit = {"prime": 2, "allowed_pins": [0, 1], "free_scalar_available": True,
                 "part_types": [promoted["part_type"]]}
    probe_user = {"names": ["D", "E", "F", "A", "recovered_b"],
                  "parts": [{"type": "M", "arguments": ["D", "E", "F", "A"],
                             "probes": {"b": "recovered_b"}}],
                  "pins": [{"name": "recovered_b", "value": 1}]}
    probe_result = assemble(probe_kit, probe_user)
    expected_probe_rows = {tuple(row[relation.names.index(name)] for name in "defab")
                           for row in relation.rows() if row[relation.names.index("b")] == 1}
    assert set(probe_result.relation.rows()) == expected_probe_rows
    assert probe_result.total_count() == len(expected_probe_rows)
    counts["promoted_probe_reuse_checks"] += 1
    # A real law change creates unary and binary units and removes the phase.
    changed = AffineRelation.from_rows(2, relation.names, (row for row in relation.rows() if row[0] == 0))
    changed_found = discover(changed, [0, 1])
    assert sorted(item["arity"] for item in changed_found["circuits"]) == [1, 2, 2, 3, 3, 3, 3]
    assert changed_found["minimum_incidence"] == 8
    assert changed.promote(tuple("def"))["remaining_fiber_exponent"] == 0
    counts["native_change_checks"] += 1
    # Native re-description: row order and an arbitrary coordinate permutation.
    reordered = AffineRelation.from_rows(2, relation.names, reversed(relation.rows()))
    assert discover(reordered)["circuits"] == discover(relation)["circuits"]
    permutation = (5, 3, 1, 4, 0, 2)
    permuted = AffineRelation.from_rows(2, tuple(relation.names[i] for i in permutation),
                                       (tuple(row[i] for i in permutation) for row in relation.rows()))
    permuted_found = discover(permuted)
    assert {frozenset(item["support"]) for item in found["circuits"]} == {
        frozenset(item["support"]) for item in permuted_found["circuits"]}
    assert permuted_found["incidence_histogram"] == found["incidence_histogram"]
    counts["presentation_change_checks"] += 2
    # Native equality causes coefficient addition, rather than making copies.
    triple = next(part for part in found["public_kit"]["part_types"] if part["arity"] == 3)
    aliases = {"names": ["x", "y"], "parts": [
        {"type": triple["id"], "arguments": ["x", "x", "y"]}]}
    aliased = assemble(found["public_kit"], aliases)
    assert aliased.relation.rows() == ((0, 0), (1, 0))
    counts["alias_checks"] += 1
    quad = AffineRelation.from_rows(2, tuple("wxyz"),
                                    (row for row in product(range(2), repeat=4) if sum(row) % 2 == 0))
    assert len(circuit_rows(quad)) == 1
    for size in range(4):
        for selected in combinations(quad.names, size):
            assert len(quad.project(selected).rows()) == 2 ** size
            counts["quad_proper_projection_checks"] += 1
    split = AffineRelation.from_equations(2, tuple("wxyzh"), [((1, 1, 0, 0, 1), 0), ((0, 0, 1, 1, 1), 0)])
    assert split.project(tuple("wxyz")).same(quad)
    assert split.promote(tuple("wxyz"))["remaining_fiber_exponent"] == 0
    counts["latent_split_checks"] += 1
    assert all(tuple(1 - value for value in row) in quad.rows() for row in quad.rows())
    triple_relation = AffineRelation.from_equations(2, tuple("xyz"), [((1, 1, 1), 0)])
    assert (0, 0, 0) in triple_relation.rows() and (1, 1, 1) not in triple_relation.rows()
    counts["pin_resource_separator_checks"] += 1
    # A stock of fixed observations must not silently create a free one.
    singleton = AffineRelation.from_rows(2, ("fixed",), [(0,)])
    singleton_kit = discover(singleton)["public_kit"]
    assert not singleton_kit["free_scalar_available"]
    try:
        assemble(singleton_kit, {"names": ["new"], "parts": []})
    except NativeError:
        counts["free_resource_checks"] += 1
    else:
        raise AssertionError("A free scalar was smuggled into a singleton-source language")
    available_kit = discover(singleton, free_scalar_resource=True)["public_kit"]
    assert assemble(available_kit, {"names": ["new"], "parts": []}).relation.rows() == ((0,), (1,))
    assert found["public_kit"]["free_scalar_available"]
    counts["free_resource_checks"] += 2
    # A nonlinear source must be refused, with a missing affine-closure state.
    try:
        AffineRelation.from_rows(2, ("x", "y"), [(0, 0), (0, 1), (1, 0)])
    except NativeError:
        counts["nonaffine_rejection_checks"] += 1
    else:
        raise AssertionError("A nonaffine native table was accepted")
    return {"status": "passed", "counts": dict(counts),
            "scope": "All affine relations over F2 through four coordinates and F3 through three, plus named discovery and transfer controls; finite checks do not replace unbounded proofs"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("selftest", help="Run exhaustive finite implementation checks")
    demonstration = commands.add_parser("demo", help="Discover, author, promote and reuse parts")
    demonstration.add_argument("--out-dir", type=Path, default=Path("q189-r2-demo"))
    discovery = commands.add_parser("discover", help="Discover part types from a native table")
    discovery.add_argument("native", type=Path)
    discovery.add_argument("--out-dir", type=Path, default=Path("q189-discovered"))
    author = commands.add_parser("assemble", help="Read an independently authored assembly using a public kit")
    author.add_argument("kit", type=Path)
    author.add_argument("authored", type=Path)
    author.add_argument("--out-dir", type=Path, default=Path("q189-authored"))
    arguments = parser.parse_args()
    try:
        if arguments.command == "selftest":
            result = selftest()
        elif arguments.command == "demo":
            result = demo(arguments.out_dir)
        elif arguments.command == "discover":
            result = write_discovery(json.loads(arguments.native.read_text(encoding="utf-8")), arguments.out_dir)
        else:
            result = write_assembly(json.loads(arguments.kit.read_text(encoding="utf-8")),
                                    json.loads(arguments.authored.read_text(encoding="utf-8")), arguments.out_dir)
    except (NativeError, KeyError, TypeError, OSError, json.JSONDecodeError) as error:
        parser.exit(2, f"error: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
