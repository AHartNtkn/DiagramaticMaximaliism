#!/usr/bin/env python3
"""Derive a minimum finite faithful strand action from a finite group table.

Only the Python standard library is required.

  python3 faithful_action.py selftest --out-dir action-tests
  python3 faithful_action.py discover group.json --out-file action.json

Input: {"multiplication_table": [[...], ...], "labels": [...]}
Labels are optional. Table entries are integer indices 0,...,q-1; the table is
validated rather than trusted. Product table[g][h] means first apply h, then g.

The search permits several orbits. A transitive-only search is incomplete:
the elementary abelian group of order eight needs eight points transitively,
but has a faithful six-point action.

The output strand labels are cosets of subgroups of the derived group. They
are display coordinates, not native points in a torsor and not constructors
of native point constants. Drawing a group element illustrates a supplied
valuation; it does not grant a nullary constructor for that element.
"""

from __future__ import annotations

import argparse
from collections import deque
from functools import lru_cache
from itertools import combinations, permutations
import json
from pathlib import Path
from typing import Iterable


class GroupError(ValueError):
    pass


class FiniteGroup:
    def __init__(self, multiplication_table: Iterable[Iterable[int]]):
        self.table = tuple(tuple(row) for row in multiplication_table)
        self.order = len(self.table)
        if not self.order or any(len(row) != self.order for row in self.table):
            raise GroupError("The multiplication table must be nonempty and square")
        if any(type(x) is not int or not 0 <= x < self.order
               for row in self.table for x in row):
            raise GroupError("Every group entry must be an integer element index")
        domain = range(self.order)
        identities = [e for e in domain if all(
            self.table[e][x] == self.table[x][e] == x for x in domain)]
        if len(identities) != 1:
            raise GroupError("The table must have a unique two-sided identity")
        self.identity = identities[0]
        inverses = []
        for x in domain:
            candidates = [y for y in domain
                          if self.table[x][y] == self.table[y][x] == self.identity]
            if len(candidates) != 1:
                raise GroupError("Every element must have a unique two-sided inverse")
            inverses.append(candidates[0])
        self.inverses = tuple(inverses)
        for x in domain:
            for y in domain:
                for z in domain:
                    if self.table[self.table[x][y]][z] != self.table[x][self.table[y][z]]:
                        raise GroupError(f"Associativity fails at {(x, y, z)}")

    def mul(self, x: int, y: int) -> int:
        return self.table[x][y]

    def subgroup(self, generators: Iterable[int]) -> frozenset[int]:
        current = frozenset((self.identity, *tuple(generators)))
        while True:
            enlarged = current | {self.inverses[x] for x in current}
            enlarged |= {self.mul(x, y) for x in current for y in current}
            if enlarged == current:
                return frozenset(current)
            current = frozenset(enlarged)

    def all_subgroups(self) -> tuple[frozenset[int], ...]:
        unit = frozenset((self.identity,))
        found = {unit}
        pending = [unit]
        while pending:
            subgroup = pending.pop()
            for element in range(self.order):
                if element in subgroup:
                    continue
                larger = self.subgroup((*subgroup, element))
                if larger not in found:
                    found.add(larger)
                    pending.append(larger)
        return tuple(sorted(found, key=lambda s: (len(s), tuple(sorted(s)))))

    def core(self, subgroup: frozenset[int]) -> frozenset[int]:
        result = set(subgroup)
        for g in range(self.order):
            result.intersection_update(
                self.mul(self.mul(g, h), self.inverses[g]) for h in subgroup)
        return frozenset(result)

    def left_cosets(self, subgroup: frozenset[int]) -> tuple[tuple[int, ...], ...]:
        return tuple(sorted({
            tuple(sorted(self.mul(g, h) for h in subgroup))
            for g in range(self.order)}))


def mask(elements: Iterable[int]) -> int:
    return sum(1 << x for x in set(elements))


def generator_certificates(group: FiniteGroup) -> dict:
    """Find minimal generator sets and shortest signed words for one of them."""
    candidates = [x for x in range(group.order) if x != group.identity]
    all_elements = frozenset(range(group.order))
    examined = 0
    minimum_sets = []
    for count in range(len(candidates) + 1):
        for selected in combinations(candidates, count):
            examined += 1
            if group.subgroup(selected) == all_elements:
                minimum_sets.append(selected)
        if minimum_sets:
            break
    generators = minimum_sets[0]
    letters = []
    letter_values = set()
    for index, generator in enumerate(generators):
        for sign, element in ((1, generator), (-1, group.inverses[generator])):
            if element not in letter_values:
                letters.append((index, sign, element))
                letter_values.add(element)
    words = {group.identity: []}
    pending = deque((group.identity,))
    while pending:
        current = pending.popleft()
        for index, sign, element in letters:
            following = group.mul(element, current)
            if following not in words:
                words[following] = [*words[current],
                                    {"generator_index": index, "exponent": sign}]
                pending.append(following)
    if set(words) != set(range(group.order)):
        raise AssertionError("The selected generator list does not generate the group")
    for target, word in words.items():
        current = group.identity
        for letter in word:
            element = generators[letter["generator_index"]]
            if letter["exponent"] == -1:
                element = group.inverses[element]
            current = group.mul(element, current)
        assert current == target
    return {
        "minimum_generator_count": len(generators),
        "all_minimum_generator_sets": [list(selected) for selected in minimum_sets],
        "displayed_generators": list(generators),
        "shortest_signed_words": [words[element] for element in range(group.order)],
        "word_order": "Apply listed bundles from left to right; a later bundle acts after an earlier one",
        "generator_subsets_examined": examined,
        "membership_rule": "A marked transport must equal one listed group permutation, or carry a word in these generator bundles",
        "constant_policy": "Generator drawings certify group membership of valuations; they are not added native constant constructors",
    }


def action_for_family(group: FiniteGroup,
                      subgroups: tuple[frozenset[int], ...],
                      family: tuple[int, ...]) -> dict:
    orbits = []
    offsets = []
    degree = 0
    for index in family:
        cosets = group.left_cosets(subgroups[index])
        offsets.append(degree)
        orbits.append({"subgroup_id": f"H{index}",
                       "offset": degree,
                       "cosets": [list(coset) for coset in cosets]})
        degree += len(cosets)
    actions = [[] for _ in range(group.order)]
    for orbit, offset in zip(orbits, offsets):
        cosets = [tuple(coset) for coset in orbit["cosets"]]
        inverse_index = {coset: i for i, coset in enumerate(cosets)}
        for g in range(group.order):
            actions[g].extend(
                offset + inverse_index[tuple(sorted(group.mul(g, x) for x in coset))]
                for coset in cosets)
    identity = list(range(degree))
    if actions[group.identity] != identity:
        raise AssertionError("Coset action does not preserve the identity")
    for action in actions:
        if sorted(action) != identity:
            raise AssertionError("A derived strand map is not a permutation")
    for g in range(group.order):
        for h in range(group.order):
            composed = [actions[g][actions[h][i]] for i in range(degree)]
            if actions[group.mul(g, h)] != composed:
                raise AssertionError("Derived action is not a homomorphism")
    if len({tuple(action) for action in actions}) != group.order:
        raise AssertionError("The selected action is not faithful")
    return {"subgroup_ids": [f"H{i}" for i in family],
            "degree": degree, "orbits": orbits, "permutations": actions}


def discover(multiplication_table: Iterable[Iterable[int]],
             labels: Iterable[str] | None = None) -> dict:
    group = FiniteGroup(multiplication_table)
    labels = list(range(group.order)) if labels is None else list(labels)
    if len(labels) != group.order:
        raise GroupError("Labels must have one entry for every group element")
    subgroups = group.all_subgroups()
    cores = tuple(group.core(subgroup) for subgroup in subgroups)
    core_masks = tuple(mask(core) for core in cores)
    costs = tuple(group.order // len(subgroup) for subgroup in subgroups)
    target = 1 << group.identity
    start = (1 << group.order) - 1

    @lru_cache(maxsize=None)
    def minimum(kernel_mask: int) -> int:
        if kernel_mask == target:
            return 0
        return min(cost + minimum(kernel_mask & core_mask)
                   for cost, core_mask in zip(costs, core_masks)
                   if kernel_mask & core_mask != kernel_mask)

    @lru_cache(maxsize=None)
    def optimal_families(kernel_mask: int) -> frozenset[tuple[int, ...]]:
        if kernel_mask == target:
            return frozenset(((),))
        answer = set()
        for index, (cost, core_mask) in enumerate(zip(costs, core_masks)):
            smaller = kernel_mask & core_mask
            if smaller == kernel_mask or cost + minimum(smaller) != minimum(kernel_mask):
                continue
            for suffix in optimal_families(smaller):
                family = tuple(sorted((index, *suffix)))
                if len(set(family)) != len(family):
                    raise AssertionError("A minimum family has a repeated orbit")
                answer.add(family)
        return frozenset(answer)

    families = sorted(optimal_families(start))
    actions = [action_for_family(group, subgroups, family) for family in families]
    assert all(action["degree"] == minimum(start) for action in actions)
    minimum_transitive = min(cost for cost, core_mask in zip(costs, core_masks)
                             if core_mask == target)
    return {
        "group_order": group.order,
        "identity": group.identity,
        "group_labels": labels,
        "minimum_degree": minimum(start),
        "minimum_transitive_degree": minimum_transitive,
        "optimal_family_count": len(actions),
        "subgroups": [
            {"id": f"H{i}", "elements": sorted(subgroup), "index": costs[i],
             "core": sorted(cores[i])}
            for i, subgroup in enumerate(subgroups)],
        "optimal_actions": actions,
        "membership_certificates": generator_certificates(group),
        "search": {
            "subgroups_enumerated": len(subgroups),
            "kernel_states_evaluated": minimum.cache_info().currsize,
            "optimal_families_enumerated": len(actions),
            "scope": "All finite faithful permutation actions, allowing several orbits",
            "trivial_group_convention": "The empty strand set is allowed; degree zero"},
        "public_meaning": {
            "strand": "An explicitly listed coset in one chosen display orbit",
            "element": "Its listed permutation of the display strand set",
            "product": "First follow h, then g; the resulting bundle is table[g][h]",
            "native_point_resource": False,
            "constant_policy": "An illustrated group value does not by itself grant a public constant constructor"},
    }


def symmetric_three_table():
    elements = tuple(permutations(range(3)))
    index = {permutation: i for i, permutation in enumerate(elements)}
    return [[index[tuple(g[h[i]] for i in range(3))] for h in elements]
            for g in elements]


def elementary_abelian_eight_table():
    return [[x ^ y for y in range(8)] for x in range(8)]


def selftest(out_dir: Path | None = None) -> dict:
    examples = {
        "symmetric-three": discover(symmetric_three_table()),
        "elementary-abelian-eight": discover(elementary_abelian_eight_table()),
        "trivial": discover([[0]]),
    }
    symmetric = examples["symmetric-three"]
    elementary = examples["elementary-abelian-eight"]
    assert symmetric["minimum_degree"] == 3
    assert symmetric["minimum_transitive_degree"] == 3
    assert symmetric["optimal_family_count"] == 3
    assert elementary["minimum_degree"] == 6
    assert elementary["minimum_transitive_degree"] == 8
    assert elementary["optimal_family_count"] == 56
    assert symmetric["membership_certificates"]["minimum_generator_count"] == 2
    assert elementary["membership_certificates"]["minimum_generator_count"] == 3
    assert examples["trivial"]["minimum_degree"] == 0
    rejected = False
    try:
        discover([[0, 0], [0, 1]])
    except GroupError:
        rejected = True
    assert rejected
    result = {"status": "passed", "examples": {
        name: {key: example[key] for key in
               ("group_order", "minimum_degree", "minimum_transitive_degree",
                "optimal_family_count")}
        for name, example in examples.items()},
        "all_returned_actions_checked_for": [
            "permutation legality", "multiplication preservation", "injectivity"],
        "invalid_group_rejected": rejected}
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        for name, example in examples.items():
            (out_dir / f"{name}.json").write_text(json.dumps(example, indent=2) + "\n")
        (out_dir / "faithful-action-tests.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    test = commands.add_parser("selftest")
    test.add_argument("--out-dir", type=Path)
    search = commands.add_parser("discover")
    search.add_argument("source", type=Path)
    search.add_argument("--out-file", type=Path)
    args = parser.parse_args()
    if args.command == "selftest":
        output = selftest(args.out_dir)
    else:
        source = json.loads(args.source.read_text(encoding="utf-8"))
        output = discover(source["multiplication_table"], source.get("labels"))
        if args.out_file is not None:
            args.out_file.parent.mkdir(parents=True, exist_ok=True)
            args.out_file.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
