"""Run with: python3 -m unittest discover -s agent_identity -p 'test_*.py'."""

from itertools import product
import unittest

from contextual import (
    Apply,
    FiniteAlgebra,
    Hole,
    Operation,
    clicks_example,
    delayed_example,
    derive,
)


def all_partitions(length):
    """Enumerate set partitions as restricted growth strings."""
    if length == 0:
        yield ()
        return

    def extend(prefix, maximum):
        if len(prefix) == length:
            yield tuple(prefix)
            return
        for label in range(maximum + 2):
            yield from extend(prefix + [label], max(maximum, label))

    yield from extend([0], 0)


def is_congruence(algebra, labels):
    """Independent check using every pair of full operation-input tuples."""
    for sort in algebra.observable:
        if len(set(labels[sort].values())) != len(algebra.sorts[sort]):
            return False
    for operation in algebra.operations.values():
        rows = tuple(operation.table.items())
        for (left, left_result), (right, right_result) in product(rows, repeat=2):
            if all(
                labels[sort][x] == labels[sort][y]
                for sort, x, y in zip(operation.inputs, left, right)
            ) and labels[operation.output][left_result] != labels[operation.output][right_result]:
                return False
    return True


class ContextualTests(unittest.TestCase):
    def test_delayed_distinction(self):
        quotient = delayed_example()
        self.assertEqual(quotient.strict_refinement_rounds, 3)
        self.assertEqual(len(quotient.classes("Clock")), 4)
        witness = quotient.witness("Clock", 0, 1)
        self.assertIsNotNone(witness)
        self.assertFalse(quotient.algebra.evaluate(witness, 0, "Clock"))
        self.assertTrue(quotient.algebra.evaluate(witness, 1, "Clock"))

    def test_all_rejected_identifications_have_native_witnesses(self):
        for quotient in (delayed_example(), clicks_example(), clicks_example(first=True)):
            for sort, values in quotient.algebra.sorts.items():
                for left, right in product(values, repeat=2):
                    witness = quotient.witness(sort, left, right)
                    if quotient.equivalent(sort, left, right):
                        self.assertIsNone(witness)
                    else:
                        self.assertNotEqual(
                            quotient.algebra.evaluate(witness, left, sort),
                            quotient.algebra.evaluate(witness, right, sort),
                        )

    def test_membership_fibres_for_growing_finite_sources(self):
        for size in range(4, 8):
            quotient = clicks_example(size)
            self.assertEqual(len(quotient.classes("Clicks")), size * (size - 1) // 2)
            for left, right in product(quotient.algebra.sorts["Clicks"], repeat=2):
                self.assertEqual(
                    quotient.equivalent("Clicks", left, right),
                    frozenset(left) == frozenset(right),
                )

    def test_changed_task_changes_identity(self):
        self.assertEqual(len(clicks_example(membership=False, first=True).classes("Clicks")), 4)
        self.assertEqual(len(clicks_example(membership=True, first=True).classes("Clicks")), 12)

    def test_joint_operation_refines_both_argument_slots(self):
        sorts = {"Bit": (0, 1), "Bool": (False, True)}
        equality = Operation.tabulate(
            "same", ("Bit", "Bit"), "Bool", sorts, lambda x, y: x == y
        )
        quotient = derive(FiniteAlgebra(sorts, (equality,), ("Bool",)))
        self.assertEqual(len(quotient.classes("Bit")), 2)
        self.assertIsNotNone(quotient.witness("Bit", 0, 1))
        duplicated = Apply("same", (Hole("Bit"), Hole("Bit")))
        self.assertTrue(quotient.algebra.evaluate(duplicated, 0, "Bit"))
        self.assertTrue(quotient.algebra.evaluate(duplicated, 1, "Bit"))

    def test_coarsest_by_independent_exhaustive_congruence_check(self):
        sorts = {"Hidden": (0, 1, 2, 3), "Bool": (False, True)}
        operations = (
            Operation.tabulate("parity", ("Hidden",), "Bool", sorts, lambda x: bool(x % 2)),
            Operation.tabulate("add", ("Hidden", "Hidden"), "Hidden", sorts, lambda x, y: (x + y) % 4),
        )
        algebra = FiniteAlgebra(sorts, operations, ("Bool",))
        quotient = derive(algebra)
        self.assertEqual(quotient.classes("Hidden"), ((0, 2), (1, 3)))
        self.assertTrue(is_congruence(algebra, quotient.partition))
        stable_count = 0
        for partition in all_partitions(4):
            labels = {"Hidden": dict(zip(sorts["Hidden"], partition)), "Bool": {False: 0, True: 1}}
            if is_congruence(algebra, labels):
                stable_count += 1
                for left, right in product(sorts["Hidden"], repeat=2):
                    if labels["Hidden"][left] == labels["Hidden"][right]:
                        self.assertTrue(quotient.equivalent("Hidden", left, right))
        self.assertGreater(stable_count, 0)

    def test_no_observations_yields_no_distinctions(self):
        sorts = {"S": (0, 1, 2)}
        op = Operation.tabulate("rotate", ("S",), "S", sorts, lambda x: (x + 1) % 3)
        quotient = derive(FiniteAlgebra(sorts, (op,), ()))
        self.assertEqual(quotient.classes("S"), ((0, 1, 2),))

    def test_nullary_operations_and_empty_sorts(self):
        sorts = {"S": (0, 1), "Empty": ()}
        unit = Operation.tabulate("zero", (), "S", sorts, lambda: 0)
        quotient = derive(FiniteAlgebra(sorts, (unit,), ()))
        self.assertEqual(quotient.classes("S"), ((0, 1),))
        self.assertEqual(quotient.classes("Empty"), ())
        self.assertEqual(quotient.quotient_operations()["zero"], {(): 0})

    def test_ill_typed_tables_are_rejected(self):
        with self.assertRaises(ValueError):
            FiniteAlgebra({"S": (0, 1)}, (Operation("bad", ("S",), "S", {(0,): 1}),), ())


if __name__ == "__main__":
    unittest.main()
