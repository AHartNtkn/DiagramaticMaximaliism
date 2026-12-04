"""Independent small-action checks and the requested native-name controls."""

from __future__ import annotations

from dataclasses import replace
from itertools import combinations, permutations, product
import unittest

from equivariant import (
    FiniteAction,
    FiniteGroup,
    HallObstruction,
    compose,
    equivariant_injection,
    equivariant_section,
    is_equivariant_injection,
    verify_hall_obstruction,
    verify_section_obstruction,
)


def symmetric_group(n: int) -> FiniteGroup:
    generators = []
    for i in range(n - 1):
        generator = list(range(n))
        generator[i], generator[i + 1] = generator[i + 1], generator[i]
        generators.append(tuple(generator))
    return FiniteGroup.from_generators(n, generators)


def atoms(group: FiniteGroup) -> FiniteAction:
    return FiniteAction(group, range(group.degree), lambda g, x: g[x])


def pairs(group: FiniteGroup) -> FiniteAction:
    values = tuple(frozenset(pair) for pair in combinations(range(group.degree), 2))
    return FiniteAction(group, values, lambda g, pair: frozenset(g[x] for x in pair))


def clicks(group: FiniteGroup) -> FiniteAction:
    values = tuple(permutations(range(group.degree), 2))
    return FiniteAction(group, values, lambda g, pair: tuple(g[x] for x in pair))


def brute_injection(source: FiniteAction, target: FiniteAction) -> bool:
    """Enumerate injective tables, without using orbits or stabilizers."""
    for images in permutations(target.values, len(source.values)):
        table = dict(zip(source.values, images))
        if all(
            table[source.image(g, x)] == target.image(g, table[x])
            for g in source.group.elements
            for x in source.values
        ):
            return True
    return False


class EquivariantTests(unittest.TestCase):
    def assertInjection(self, source, target, decision):
        self.assertIsNone(decision.obstruction)
        self.assertIsNotNone(decision.mapping)
        self.assertTrue(is_equivariant_injection(source, target, decision.mapping))

    def assertObstruction(self, source, target, decision):
        self.assertIsNone(decision.mapping)
        self.assertIsNotNone(decision.obstruction)
        self.assertTrue(verify_hall_obstruction(source, target, decision.obstruction))

    def test_group_closure_from_native_generators(self):
        group = symmetric_group(4)
        self.assertEqual(len(group.elements), 24)
        self.assertEqual(set(group.elements), set(permutations(range(4))))
        self.assertEqual(compose((1, 0, 2), (0, 2, 1)), (1, 2, 0))

    def test_four_atom_pairs_have_no_single_atom_code(self):
        group = symmetric_group(4)
        source, target = pairs(group), atoms(group)
        decision = equivariant_injection(source, target)
        self.assertObstruction(source, target, decision)
        self.assertEqual(len(decision.obstruction.compatible_codomain_orbits), 0)

    def test_four_atom_pairs_have_no_ordered_tuple_code_despite_capacity(self):
        group = symmetric_group(4)
        source = pairs(group)
        target = FiniteAction(
            group,
            product(range(4), repeat=2),
            lambda g, pair: (g[pair[0]], g[pair[1]]),
        )
        self.assertGreater(len(target.values), len(source.values))
        decision = equivariant_injection(source, target)
        self.assertObstruction(source, target, decision)
        self.assertEqual(len(decision.obstruction.compatible_codomain_orbits), 0)

    def test_unordered_native_names_succeed(self):
        group = symmetric_group(4)
        source, target = pairs(group), pairs(group)
        self.assertInjection(source, target, equivariant_injection(source, target))

    def test_three_atom_complement_is_the_native_code(self):
        group = symmetric_group(3)
        source, target = pairs(group), atoms(group)
        decision = equivariant_injection(source, target)
        self.assertInjection(source, target, decision)
        for pair, name in decision.mapping.items():
            self.assertEqual({name}, set(range(3)) - set(pair))

    def test_first_click_classes_admit_native_atom_names(self):
        group = symmetric_group(4)
        values = tuple(
            frozenset((a, b) for b in range(4) if b != a)
            for a in range(4)
        )
        source = FiniteAction(
            group, values, lambda g, fibre: frozenset((g[a], g[b]) for a, b in fibre)
        )
        target = atoms(group)
        decision = equivariant_injection(source, target)
        self.assertInjection(source, target, decision)
        for fibre, name in decision.mapping.items():
            self.assertEqual({a for a, _ in fibre}, {name})

    def test_two_atom_singleton_pair_uses_empty_tuple(self):
        group = symmetric_group(2)
        source = pairs(group)
        target = FiniteAction(group, [()], lambda g, value: value)
        decision = equivariant_injection(source, target)
        self.assertInjection(source, target, decision)
        self.assertEqual(set(decision.mapping.values()), {()})

    def test_empty_tuple_cannot_distinguish_four_atom_pairs(self):
        group = symmetric_group(4)
        source = pairs(group)
        target = FiniteAction(group, [()], lambda g, value: value)
        self.assertObstruction(source, target, equivariant_injection(source, target))

    def test_multiple_orbits_compete_for_one_compatible_orbit(self):
        group = symmetric_group(2)
        source = FiniteAction(
            group,
            product(("left", "right"), range(2)),
            lambda g, x: (x[0], g[x[1]]),
        )
        target_values = tuple(("moving", i) for i in range(2)) + tuple(
            ("fixed", i) for i in range(3)
        )
        target = FiniteAction(
            group,
            target_values,
            lambda g, x: (x[0], g[x[1]]) if x[0] == "moving" else x,
        )
        self.assertGreater(len(target.values), len(source.values))
        decision = equivariant_injection(source, target)
        self.assertObstruction(source, target, decision)
        self.assertEqual(len(decision.obstruction.domain_orbits), 2)
        self.assertEqual(len(decision.obstruction.compatible_codomain_orbits), 1)
        self.assertFalse(brute_injection(source, target))

    def test_multi_orbit_matching_constructs_a_complete_code(self):
        group = symmetric_group(2)
        source = FiniteAction(
            group,
            product(("left", "right"), range(2)),
            lambda g, x: (x[0], g[x[1]]),
        )
        target = FiniteAction(
            group,
            product(("a", "b", "c"), range(2)),
            lambda g, x: (x[0], g[x[1]]),
        )
        self.assertInjection(source, target, equivariant_injection(source, target))

    def test_small_involutions_against_all_injective_tables(self):
        group = symmetric_group(2)
        swap = (1, 0)
        actions = []
        for size in range(4):
            for involution in permutations(range(size)):
                if all(involution[involution[i]] == i for i in range(size)):
                    actions.append(
                        FiniteAction(
                            group,
                            range(size),
                            lambda g, x, p=involution: p[x] if g == swap else x,
                        )
                    )
        self.assertEqual(len(actions), 8)
        trials = 0
        for source in actions:
            for target in actions:
                with self.subTest(source=source.values, target=target.values, trial=trials):
                    decision = equivariant_injection(source, target)
                    expected = brute_injection(source, target)
                    self.assertEqual(decision.mapping is not None, expected)
                    if expected:
                        self.assertInjection(source, target, decision)
                    else:
                        self.assertObstruction(source, target, decision)
                trials += 1
        self.assertEqual(trials, 64)

    def test_canonical_native_code_does_not_supply_producer_section(self):
        group = symmetric_group(3)
        records, quotient = clicks(group), pairs(group)
        projection = {record: frozenset(record) for record in records.values}
        self.assertInjection(
            quotient, atoms(group), equivariant_injection(quotient, atoms(group))
        )
        decision = equivariant_section(records, quotient, projection)
        self.assertIsNone(decision.mapping)
        self.assertIsNotNone(decision.obstruction)
        self.assertTrue(
            verify_section_obstruction(records, quotient, projection, decision.obstruction)
        )
        self.assertEqual(len(decision.obstruction.fibre), 2)

    def test_authorized_total_order_allows_a_section(self):
        group = FiniteGroup.from_generators(4, [])
        records, quotient = clicks(group), pairs(group)
        projection = {record: frozenset(record) for record in records.values}
        decision = equivariant_section(records, quotient, projection)
        self.assertIsNone(decision.obstruction)
        self.assertIsNotNone(decision.mapping)
        self.assertTrue(is_equivariant_injection(quotient, records, decision.mapping))
        for q, record in decision.mapping.items():
            self.assertEqual(projection[record], q)

    def test_empty_domain_and_empty_section(self):
        group = symmetric_group(2)
        empty = FiniteAction(group, [], lambda g, x: x)
        self.assertInjection(empty, empty, equivariant_injection(empty, empty))
        decision = equivariant_section(empty, empty, {})
        self.assertEqual(dict(decision.mapping), {})
        self.assertIsNone(decision.obstruction)

    def test_fabricated_hall_certificate_is_rejected(self):
        group = symmetric_group(3)
        source, target = pairs(group), atoms(group)
        false_obstruction = HallObstruction(source.orbits(), ())
        self.assertFalse(verify_hall_obstruction(source, target, false_obstruction))

    def test_fabricated_section_movers_are_rejected(self):
        group = symmetric_group(3)
        records, quotient = clicks(group), pairs(group)
        projection = {record: frozenset(record) for record in records.values}
        decision = equivariant_section(records, quotient, projection)
        bad = replace(
            decision.obstruction,
            movers=tuple((r, group.identity) for r in decision.obstruction.fibre),
        )
        self.assertFalse(verify_section_obstruction(records, quotient, projection, bad))

    def test_invalid_groups_and_actions_are_rejected(self):
        with self.assertRaises(ValueError):
            FiniteGroup.from_generators(2, [(0, 0)])
        with self.assertRaises(ValueError):
            FiniteGroup(3, ((0, 1, 2), (1, 2, 0)))
        group = FiniteGroup.from_generators(3, [(1, 2, 0)])
        with self.assertRaises(ValueError):
            FiniteAction(group, [0, 1], lambda g, x: x if g == group.identity else 1 - x)
        with self.assertRaises(ValueError):
            FiniteAction(group, [0, 0], lambda g, x: x)

    def test_invalid_projection_is_rejected(self):
        group = symmetric_group(3)
        records, quotient = clicks(group), pairs(group)
        wrong = {record: quotient.values[0] for record in records.values}
        with self.assertRaises(ValueError):
            equivariant_section(records, quotient, wrong)


if __name__ == "__main__":
    unittest.main(verbosity=2)
