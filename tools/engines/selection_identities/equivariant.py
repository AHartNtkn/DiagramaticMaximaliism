"""Exact equivariant native-name and representative decisions for finite actions.

The common group is supplied by permutations of a finite base set.  Each action
is a finite native value set and a function describing the action of those
permutations.  Every group/action law is checked.  There is no search over new
mathematical kinds: the domain and allowed native name set are explicit.

``equivariant_injection`` returns either an actual injective equivariant map or
a Hall-deficient family of domain orbits and all their compatible target orbits.
``equivariant_section`` returns either a section of a supplied quotient map or a
fibre with an explicit moving stabilizer element for each possible representative.

Only Python's standard library is required.  The algorithms enumerate finite
groups and action tables; no polynomial bound in a generator description is
claimed.  All choices in the returned tables use temporary input order, not a
claim that the selected code itself was uniquely forced by the task.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from types import MappingProxyType
from typing import Callable, Hashable, Iterable, Mapping, Sequence


Value = Hashable
Permutation = tuple[int, ...]


def compose(left: Permutation, right: Permutation) -> Permutation:
    """Compose permutations: first ``right``, then ``left``."""
    if len(left) != len(right):
        raise ValueError("Permutations have different degrees")
    return tuple(left[right[i]] for i in range(len(left)))


def _permutation(degree: int, values: Sequence[int]) -> Permutation:
    result = tuple(values)
    if (
        len(result) != degree
        or any(type(x) is not int for x in result)
        or set(result) != set(range(degree))
    ):
        raise ValueError("A permutation must list each base index exactly once")
    return result


@dataclass(frozen=True)
class FiniteGroup:
    degree: int
    elements: tuple[Permutation, ...]

    def __post_init__(self) -> None:
        if type(self.degree) is not int or self.degree < 0:
            raise ValueError("The base-set degree must be a nonnegative integer")
        elements = tuple(_permutation(self.degree, g) for g in self.elements)
        if len(set(elements)) != len(elements):
            raise ValueError("Group elements must be distinct")
        element_set = set(elements)
        if self.identity not in element_set:
            raise ValueError("The identity permutation is missing")
        if any(compose(g, h) not in element_set for g in elements for h in elements):
            raise ValueError("The supplied permutations are not a group")
        object.__setattr__(self, "elements", tuple(sorted(elements)))

    @property
    def identity(self) -> Permutation:
        return tuple(range(self.degree))

    @classmethod
    def from_generators(
        cls, degree: int, generators: Iterable[Sequence[int]]
    ) -> FiniteGroup:
        if type(degree) is not int or degree < 0:
            raise ValueError("The base-set degree must be a nonnegative integer")
        generators = tuple(_permutation(degree, g) for g in generators)
        identity = tuple(range(degree))
        seen = {identity}
        queue = deque([identity])
        while queue:
            value = queue.popleft()
            for generator in generators:
                result = compose(generator, value)
                if result not in seen:
                    seen.add(result)
                    queue.append(result)
        # A finite submonoid of a permutation group is a group.
        return cls(degree, tuple(seen))


@dataclass(frozen=True, init=False)
class FiniteAction:
    group: FiniteGroup
    values: tuple[Value, ...]
    _index: Mapping[Value, int]
    _table: Mapping[Permutation, tuple[int, ...]]

    def __init__(
        self,
        group: FiniteGroup,
        values: Iterable[Value],
        action: Callable[[Permutation, Value], Value],
    ) -> None:
        values = tuple(values)
        index = {value: i for i, value in enumerate(values)}
        if len(index) != len(values):
            raise ValueError("An action's native values must be distinct")
        table: dict[Permutation, tuple[int, ...]] = {}
        for g in group.elements:
            images = tuple(action(g, value) for value in values)
            if any(image not in index for image in images):
                raise ValueError("An action leaves its declared native value set")
            row = tuple(index[image] for image in images)
            if len(set(row)) != len(values):
                raise ValueError("A group element does not act bijectively")
            table[g] = row
        if table[group.identity] != tuple(range(len(values))):
            raise ValueError("The identity does not act as the identity")
        for g in group.elements:
            for h in group.elements:
                expected = tuple(table[g][table[h][i]] for i in range(len(values)))
                if table[compose(g, h)] != expected:
                    raise ValueError("The supplied action fails the group law")
        object.__setattr__(self, "group", group)
        object.__setattr__(self, "values", values)
        object.__setattr__(self, "_index", MappingProxyType(index))
        object.__setattr__(self, "_table", MappingProxyType(table))

    def image(self, element: Permutation, value: Value) -> Value:
        return self.values[self._table[element][self._index[value]]]

    def stabilizer(self, value: Value) -> frozenset[Permutation]:
        index = self._index[value]
        return frozenset(g for g in self.group.elements if self._table[g][index] == index)

    def orbits(self) -> tuple[tuple[Value, ...], ...]:
        unseen = set(self.values)
        result: list[tuple[Value, ...]] = []
        for value in self.values:
            if value not in unseen:
                continue
            orbit = {self.image(g, value) for g in self.group.elements}
            result.append(tuple(x for x in self.values if x in orbit))
            unseen.difference_update(orbit)
        return tuple(result)


@dataclass(frozen=True)
class HallObstruction:
    """Every compatible codomain orbit is listed; there are too few of them."""

    domain_orbits: tuple[tuple[Value, ...], ...]
    compatible_codomain_orbits: tuple[tuple[Value, ...], ...]


@dataclass(frozen=True)
class InjectionDecision:
    mapping: Mapping[Value, Value] | None
    obstruction: HallObstruction | None


@dataclass(frozen=True)
class SectionObstruction:
    quotient_value: Value
    stabilizer: tuple[Permutation, ...]
    fibre: tuple[Value, ...]
    # Each pair (record, g) certifies g in the stabilizer and g(record) != record.
    movers: tuple[tuple[Value, Permutation], ...]


@dataclass(frozen=True)
class SectionDecision:
    mapping: Mapping[Value, Value] | None
    obstruction: SectionObstruction | None


def _same_group(source: FiniteAction, target: FiniteAction) -> None:
    if source.group != target.group:
        raise ValueError("Both actions must use the same explicit group")


def is_equivariant_injection(
    source: FiniteAction, target: FiniteAction, mapping: Mapping[Value, Value]
) -> bool:
    """Check every value and every commuting action equation."""
    _same_group(source, target)
    if set(mapping) != set(source.values):
        return False
    images = tuple(mapping[x] for x in source.values)
    if any(y not in target._index for y in images) or len(set(images)) != len(images):
        return False
    return all(
        mapping[source.image(g, x)] == target.image(g, mapping[x])
        for g in source.group.elements
        for x in source.values
    )


def _compatibility(
    source: FiniteAction, target: FiniteAction
) -> tuple[
    tuple[tuple[Value, ...], ...],
    tuple[tuple[Value, ...], ...],
    tuple[tuple[int, ...], ...],
    dict[tuple[int, int], Value],
]:
    left = source.orbits()
    right = target.orbits()
    target_stabilizers = {y: target.stabilizer(y) for y in target.values}
    candidates: dict[tuple[int, int], Value] = {}
    adjacency: list[tuple[int, ...]] = []
    for i, orbit in enumerate(left):
        stabilizer = source.stabilizer(orbit[0])
        neighbors: list[int] = []
        for j, target_orbit in enumerate(right):
            for y in target_orbit:
                if target_stabilizers[y] == stabilizer:
                    candidates[i, j] = y
                    neighbors.append(j)
                    break
        adjacency.append(tuple(neighbors))
    return left, right, tuple(adjacency), candidates


def _maximum_matching(
    adjacency: tuple[tuple[int, ...], ...]
) -> tuple[dict[int, int], dict[int, int]]:
    """Finite augmenting-path matching, with no recursion-depth restriction."""
    left_match: dict[int, int] = {}
    right_match: dict[int, int] = {}
    for start in range(len(adjacency)):
        queue = deque([start])
        seen_left = {start}
        parent_right: dict[int, int] = {}
        free_right: int | None = None
        while queue and free_right is None:
            i = queue.popleft()
            for j in adjacency[i]:
                if j in parent_right:
                    continue
                parent_right[j] = i
                if j not in right_match:
                    free_right = j
                    break
                owner = right_match[j]
                if owner not in seen_left:
                    seen_left.add(owner)
                    queue.append(owner)
        if free_right is None:
            continue
        j = free_right
        while True:
            i = parent_right[j]
            previous = left_match.get(i)
            left_match[i] = j
            right_match[j] = i
            if previous is None:
                break
            j = previous
    return left_match, right_match


def equivariant_injection(
    source: FiniteAction, target: FiniteAction
) -> InjectionDecision:
    """Decide whether the given native target admits an equivariant unique code."""
    _same_group(source, target)
    left, right, adjacency, candidates = _compatibility(source, target)
    left_match, right_match = _maximum_matching(adjacency)
    if len(left_match) != len(left):
        reached_left = {i for i in range(len(left)) if i not in left_match}
        reached_right: set[int] = set()
        queue = deque(sorted(reached_left))
        while queue:
            i = queue.popleft()
            for j in adjacency[i]:
                reached_right.add(j)
                if j not in right_match:
                    raise AssertionError("An augmenting path was left unmatched")
                owner = right_match[j]
                if owner not in reached_left:
                    reached_left.add(owner)
                    queue.append(owner)
        if len(reached_right) >= len(reached_left):
            raise AssertionError("The failed matching has no Hall deficiency")
        obstruction = HallObstruction(
            tuple(left[i] for i in sorted(reached_left)),
            tuple(right[j] for j in sorted(reached_right)),
        )
        return InjectionDecision(None, obstruction)

    mapping: dict[Value, Value] = {}
    for i, orbit in enumerate(left):
        x = orbit[0]
        y = candidates[i, left_match[i]]
        for g in source.group.elements:
            gx, gy = source.image(g, x), target.image(g, y)
            if gx in mapping and mapping[gx] != gy:
                raise AssertionError("Equal stabilizers did not define a function")
            mapping[gx] = gy
    if not is_equivariant_injection(source, target, mapping):
        raise AssertionError("Constructed map failed its commuting equations")
    return InjectionDecision(MappingProxyType(mapping), None)


def verify_hall_obstruction(
    source: FiniteAction, target: FiniteAction, obstruction: HallObstruction
) -> bool:
    """Check orbit membership, the complete neighbor family, and its deficiency."""
    _same_group(source, target)
    left, right, adjacency, _ = _compatibility(source, target)
    selected = {frozenset(orbit) for orbit in obstruction.domain_orbits}
    if not selected or len(selected) != len(obstruction.domain_orbits):
        return False
    if not selected <= {frozenset(orbit) for orbit in left}:
        return False
    neighbors = {
        j
        for i, orbit in enumerate(left)
        if frozenset(orbit) in selected
        for j in adjacency[i]
    }
    supplied = {frozenset(orbit) for orbit in obstruction.compatible_codomain_orbits}
    if len(supplied) != len(obstruction.compatible_codomain_orbits):
        return False
    expected = {frozenset(right[j]) for j in neighbors}
    return supplied == expected and len(supplied) < len(selected)


def equivariant_section(
    records: FiniteAction,
    quotient: FiniteAction,
    projection: Mapping[Value, Value],
) -> SectionDecision:
    """Decide whether a specified equivariant surjection has an equivariant section."""
    _same_group(records, quotient)
    if set(projection) != set(records.values):
        raise ValueError("The projection must give exactly one value per record")
    if set(projection.values()) != set(quotient.values):
        raise ValueError("The projection must be onto exactly the quotient values")
    if any(
        projection[records.image(g, r)] != quotient.image(g, projection[r])
        for g in records.group.elements
        for r in records.values
    ):
        raise ValueError("The projection is not equivariant")

    section: dict[Value, Value] = {}
    for orbit in quotient.orbits():
        q = orbit[0]
        stabilizer = tuple(g for g in quotient.group.elements if quotient.image(g, q) == q)
        fibre = tuple(r for r in records.values if projection[r] == q)
        fixed = [r for r in fibre if all(records.image(g, r) == r for g in stabilizer)]
        if not fixed:
            movers = tuple(
                (r, next(g for g in stabilizer if records.image(g, r) != r))
                for r in fibre
            )
            return SectionDecision(None, SectionObstruction(q, stabilizer, fibre, movers))
        r = fixed[0]
        for g in quotient.group.elements:
            gq, gr = quotient.image(g, q), records.image(g, r)
            if gq in section and section[gq] != gr:
                raise AssertionError("The stabilizer-fixed record did not define a section")
            section[gq] = gr
    if not is_equivariant_injection(quotient, records, section) or any(
        projection[section[q]] != q for q in quotient.values
    ):
        raise AssertionError("The constructed section failed its equations")
    return SectionDecision(MappingProxyType(section), None)


def verify_section_obstruction(
    records: FiniteAction,
    quotient: FiniteAction,
    projection: Mapping[Value, Value],
    obstruction: SectionObstruction,
) -> bool:
    """Check a rejected fibre against the supplied quotient map and group action."""
    _same_group(records, quotient)
    if set(projection) != set(records.values):
        return False
    if set(projection.values()) != set(quotient.values):
        return False
    if any(
        projection[records.image(g, r)] != quotient.image(g, projection[r])
        for g in records.group.elements
        for r in records.values
    ):
        return False
    q = obstruction.quotient_value
    if q not in quotient._index:
        return False
    stabilizer = quotient.stabilizer(q)
    if set(obstruction.stabilizer) != stabilizer:
        return False
    fibre = {r for r in records.values if projection[r] == q}
    if set(obstruction.fibre) != fibre or len(obstruction.fibre) != len(fibre):
        return False
    if len(obstruction.movers) != len(fibre):
        return False
    movers = dict(obstruction.movers)
    if set(movers) != fibre:
        return False
    return all(g in stabilizer and records.image(g, r) != r for r, g in movers.items())
