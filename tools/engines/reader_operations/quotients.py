#!/usr/bin/env python3
"""Derive finite local reader rules from native operation tables.

The synthesis routines enumerate partitions/predicates, not named gates.  A
candidate is retained exactly when every operation descends to its classes.
The compiled reader uses only code dictionaries and induced local tables.
Python 3.10 or later; standard library only.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from typing import Iterable, Sequence


def tuples(size: int, arity: int) -> Iterable[tuple[int, ...]]:
    return itertools.product(range(size), repeat=arity)


def address(values: Sequence[int], radix: int) -> int:
    result = 0
    for value in values:
        result = result * radix + value
    return result


@dataclass(frozen=True)
class NativeOperation:
    name: str
    arity: int
    table: tuple[int, ...]

    def at(self, operands: Sequence[int], size: int) -> int:
        if len(operands) != self.arity:
            raise ValueError("Wrong native arity")
        return self.table[address(operands, size)]


@dataclass(frozen=True)
class NativeAlgebra:
    labels: tuple[str, ...]
    operations: tuple[NativeOperation, ...]

    @property
    def size(self) -> int:
        return len(self.labels)

    def operation(self, name: str) -> NativeOperation:
        for operation in self.operations:
            if operation.name == name:
                return operation
        raise KeyError(name)

    def validate(self) -> None:
        if not self.labels or len(set(self.labels)) != self.size:
            raise ValueError("Native labels must be distinct and nonempty")
        if len({op.name for op in self.operations}) != len(self.operations):
            raise ValueError("Native operation names must be distinct")
        for operation in self.operations:
            if operation.arity < 1:
                raise ValueError("This executable supports positive arities")
            if len(operation.table) != self.size ** operation.arity:
                raise ValueError("Wrong native table length")
            if any(value < 0 or value >= self.size for value in operation.table):
                raise ValueError("Native output is not an element index")


@dataclass(frozen=True)
class Profile:
    values: tuple[int, ...]
    states: int
    rules: tuple[tuple[str, tuple[int, ...]], ...]

    def rule(self, name: str) -> tuple[int, ...]:
        return dict(self.rules)[name]


def infer_profile(algebra: NativeAlgebra, values: Sequence[int]) -> Profile | None:
    """Infer ALL local tables; reject if any table entry is contradictory."""
    values = tuple(values)
    if len(values) != algebra.size or not values:
        raise ValueError("A predicate needs one value per native element")
    states = max(values) + 1
    if set(values) != set(range(states)):
        raise ValueError("Local states must be consecutive and surjective")
    rules = []
    for operation in algebra.operations:
        local: list[int | None] = [None] * (states ** operation.arity)
        for inputs in tuples(algebra.size, operation.arity):
            slot = address(tuple(values[x] for x in inputs), states)
            result = values[operation.at(inputs, algebra.size)]
            if local[slot] is not None and local[slot] != result:
                return None
            local[slot] = result
        if any(value is None for value in local):
            raise AssertionError("Surjectivity should visit every local input")
        rules.append((operation.name, tuple(int(value) for value in local)))
    return Profile(values, states, tuple(rules))


def all_binary_profiles(algebra: NativeAlgebra) -> list[Profile]:
    """Enumerate every nonconstant binary map up to output complement."""
    result = []
    for mask in range(1, 1 << (algebra.size - 1)):
        values = (0,) + tuple((mask >> i) & 1 for i in range(algebra.size - 1))
        profile = infer_profile(algebra, values)
        if profile is not None:
            result.append(profile)
    return result


def separation_mask(profile: Profile) -> int:
    result = 0
    bit = 1
    for left in range(len(profile.values)):
        for right in range(left):
            if profile.values[left] != profile.values[right]:
                result |= bit
            bit <<= 1
    return result


def minimum_binary_family(profiles: Sequence[Profile], size: int) -> list[Profile] | None:
    """Exact minimum coordinate count; all candidates are supplied explicitly."""
    if size == 1:
        return []
    if any(profile.states != 2 for profile in profiles):
        raise ValueError("The binary optimizer accepts two-state profiles only")
    target = (1 << (size * (size - 1) // 2)) - 1
    masks = [separation_mask(profile) for profile in profiles]
    suffix = [0] * (len(masks) + 1)
    for index in range(len(masks) - 1, -1, -1):
        suffix[index] = suffix[index + 1] | masks[index]
    if suffix[0] != target:
        return None

    def choose(start: int, remaining: int, covered: int, selected: tuple[int, ...]):
        if covered == target:
            return selected
        if remaining == 0 or len(masks) - start < remaining:
            return None
        if covered | suffix[start] != target:
            return None
        missing = target ^ covered
        best_gain = max((mask & missing).bit_count() for mask in masks[start:])
        if best_gain * remaining < missing.bit_count():
            return None
        for index in range(start, len(masks) - remaining + 1):
            new_covered = covered | masks[index]
            if new_covered == covered:
                continue
            found = choose(index + 1, remaining - 1, new_covered, selected + (index,))
            if found is not None:
                return found
        return None

    lower = (size - 1).bit_length()
    for count in range(lower, len(profiles) + 1):
        found = choose(0, count, 0, ())
        if found is not None:
            return [profiles[index] for index in found]
    raise AssertionError("The union of separating predicates must separate")


def compile_reader(algebra: NativeAlgebra, profiles: Sequence[Profile], provenance: dict) -> dict:
    codes = {
        label: [profile.values[index] for profile in profiles]
        for index, label in enumerate(algebra.labels)
    }
    if len({tuple(code) for code in codes.values()}) != algebra.size:
        raise ValueError("The selected profiles do not separate native elements")
    return {
        "format": "local-reader/1",
        "coordinate_sizes": [profile.states for profile in profiles],
        "codes": codes,
        "operations": {
            operation.name: {
                "arity": operation.arity,
                "local_tables": [list(profile.rule(operation.name)) for profile in profiles],
            }
            for operation in algebra.operations
        },
        "provenance": provenance,
    }


class Reader:
    """A compiled reader.  No NativeAlgebra or native operation is retained."""

    def __init__(self, certificate: dict):
        if certificate.get("format") != "local-reader/1":
            raise ValueError("Unknown certificate format")
        self.coordinate_sizes = tuple(certificate["coordinate_sizes"])
        self.codes = {label: tuple(code) for label, code in certificate["codes"].items()}
        self.names = {code: label for label, code in self.codes.items()}
        if len(self.codes) != len(self.names):
            raise ValueError("The code dictionary is not injective")
        self.operations = certificate["operations"]
        for code in self.codes.values():
            if len(code) != len(self.coordinate_sizes):
                raise ValueError("Wrong code width")
            if any(value < 0 or value >= size for value, size in zip(code, self.coordinate_sizes)):
                raise ValueError("Invalid coordinate state")
        for operation in self.operations.values():
            if len(operation["local_tables"]) != len(self.coordinate_sizes):
                raise ValueError("Wrong number of local tables")
            for size, table in zip(self.coordinate_sizes, operation["local_tables"]):
                if len(table) != size ** operation["arity"]:
                    raise ValueError("Wrong local table length")
                if any(value < 0 or value >= size for value in table):
                    raise ValueError("Invalid local output")

    def apply_code(self, operation_name: str, operand_codes: Sequence[Sequence[int]]) -> tuple[int, ...]:
        operation = self.operations[operation_name]
        if len(operand_codes) != operation["arity"]:
            raise ValueError("Wrong reader arity")
        result = []
        for coordinate, (size, table) in enumerate(
            zip(self.coordinate_sizes, operation["local_tables"])
        ):
            local_inputs = tuple(code[coordinate] for code in operand_codes)
            result.append(table[address(local_inputs, size)])
        return tuple(result)

    def apply(self, operation_name: str, operands: Sequence[str]) -> str:
        result = self.apply_code(operation_name, [self.codes[label] for label in operands])
        if result not in self.names:
            raise ValueError("The local result has no native name")
        return self.names[result]


def verify_reader(algebra: NativeAlgebra, certificate: dict) -> dict:
    reader = Reader(certificate)
    checked = {}
    for operation in algebra.operations:
        count = 0
        for inputs in tuples(algebra.size, operation.arity):
            expected = algebra.labels[operation.at(inputs, algebra.size)]
            actual = reader.apply(operation.name, [algebra.labels[index] for index in inputs])
            if actual != expected:
                raise AssertionError((operation.name, inputs, expected, actual))
            count += 1
        checked[operation.name] = count
    return {"native_elements": algebra.size, "coordinates": len(reader.coordinate_sizes), "checked": checked}


def find_identity(algebra: NativeAlgebra, operation_name: str) -> int:
    operation = algebra.operation(operation_name)
    if operation.arity != 2:
        raise ValueError("Identity search needs a binary operation")
    for candidate in range(algebra.size):
        if all(
            operation.at((candidate, x), algebra.size) == x
            and operation.at((x, candidate), algebra.size) == x
            for x in range(algebra.size)
        ):
            return candidate
    raise ValueError("There is no two-sided identity")


def meet_atom_profiles(algebra: NativeAlgebra, operation_name: str) -> tuple[list[Profile], dict]:
    """Recover an order and its atoms from the promised Boolean meet table."""
    operation = algebra.operation(operation_name)
    if operation.arity != 2:
        raise ValueError("The native meet must be binary")
    size = algebra.size
    below = [[operation.at((left, right), size) == left for right in range(size)] for left in range(size)]
    bottoms = [x for x in range(size) if all(below[x])]
    if len(bottoms) != 1:
        raise ValueError("The recovered order has no unique bottom")
    bottom = bottoms[0]
    atoms = [
        x for x in range(size) if x != bottom
        and all(z == bottom or z == x or not below[z][x] for z in range(size))
    ]
    if size != 1 << len(atoms):
        raise ValueError("The source does not have the promised Boolean size")
    profiles = []
    for atom in atoms:
        profile = infer_profile(algebra, tuple(int(below[atom][x]) for x in range(size)))
        if profile is None:
            raise ValueError("An atom test does not descend for the entire task signature")
        profiles.append(profile)
    if len({tuple(profile.values[x] for profile in profiles) for x in range(size)}) != size:
        raise ValueError("Atom tests do not separate this native algebra")
    return profiles, {"method": "order_and_atoms_from_native_table", "bottom": algebra.labels[bottom], "atoms": [algebra.labels[x] for x in atoms]}


def group_basis_profiles(algebra: NativeAlgebra, operation_name: str) -> tuple[list[Profile], dict]:
    """Build a basis by doubling generated subgroups; infer rules afterwards."""
    operation = algebra.operation(operation_name)
    identity = find_identity(algebra, operation_name)
    codes = {identity: 0}
    generators = []
    while len(codes) < algebra.size:
        generator = next(x for x in range(algebra.size) if x not in codes)
        bit = 1 << len(generators)
        additions = {}
        for x, code in list(codes.items()):
            value = operation.at((x, generator), algebra.size)
            if value in codes or value in additions:
                raise ValueError("The source fails subgroup doubling")
            additions[value] = code | bit
        codes.update(additions)
        generators.append(generator)
    if algebra.size != 1 << len(generators):
        raise ValueError("The source does not have elementary-abelian size")
    profiles = []
    for bit in range(len(generators)):
        profile = infer_profile(algebra, tuple((codes[x] >> bit) & 1 for x in range(algebra.size)))
        if profile is None:
            raise ValueError("A basis coordinate does not descend for the entire signature")
        profiles.append(profile)
    return profiles, {"method": "basis_from_native_table", "identity": algebra.labels[identity], "generators": [algebra.labels[x] for x in generators]}

def cycle_coordinates(algebra: NativeAlgebra, operation_name: str, anchor: str | None = None) -> Profile:
    """Number the single orbit from native successor; no quotient rule is supplied."""
    operation = algebra.operation(operation_name)
    if operation.arity != 1:
        raise ValueError("Orbit numbering requires a unary operation")
    start = 0 if anchor is None else algebra.labels.index(anchor)
    values = [-1] * algebra.size
    current = start
    for rank in range(algebra.size):
        if values[current] != -1:
            raise ValueError("The source is not a single full orbit")
        values[current] = rank
        current = operation.at((current,), algebra.size)
    if current != start:
        raise ValueError("The source does not close after its stated size")
    profile = infer_profile(algebra, values)
    if profile is None:
        raise AssertionError("Orbit numbering must induce a local table")
    return profile
