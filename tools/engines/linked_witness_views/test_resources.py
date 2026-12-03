"""Independent finite checks of resource encodings and their reported costs."""
import importlib.util
import itertools
import math
import unittest


def resources():
    if importlib.util.find_spec("resources") is None:
        raise AssertionError("The requested resource comparator implementation is absent")
    import resources as implementation
    return implementation


class ResourceTests(unittest.TestCase):
    def test_rank_uses_the_lexicographic_fibre_without_collisions(self):
        r = resources()
        expected = [(0, 0, 1, 1), (0, 1, 0, 1), (0, 1, 1, 0),
                    (1, 0, 0, 1), (1, 0, 1, 0), (1, 1, 0, 0)]
        for index, word in enumerate(expected):
            self.assertEqual(r.rank_binary(word), index)
            self.assertEqual(r.unrank_binary(4, 2, index), word)
        for n in range(1, 9):
            by_weight = {k: [] for k in range(n + 1)}
            for word in itertools.product((0, 1), repeat=n):
                by_weight[sum(word)].append(word)
            for k, words in by_weight.items():
                self.assertEqual(len(words), math.comb(n, k))
                for index, word in enumerate(words):
                    self.assertEqual(r.rank_binary(word), index)
                    self.assertEqual(r.unrank_binary(n, k, index), word)

    def test_rank_rejects_values_outside_the_declared_fibre(self):
        r = resources()
        for args in [(3, -1, 0), (3, 4, 0), (3, 1, -1), (3, 1, 3)]:
            with self.assertRaises(ValueError):
                r.unrank_binary(*args)
        with self.assertRaises(ValueError):
            r.rank_binary((0, 2, 1))

    def test_two_schemes_return_every_requested_bit_and_resume_exactly(self):
        r = resources()
        for scheme in ("packed", "unary"):
            for n in (3, 4, 8):
                for chosen in range(n):
                    machine = r.StarMachine(n, scheme)
                    self.assertEqual(machine.resume(), (0,) * n)
                    first = machine.insert(chosen)
                    self.assertEqual(first.target, 1)
                    self.assertEqual(first.total, first.auxiliary + 1)
                    for position in range(n):
                        value, probes = machine.read(position)
                        self.assertEqual(value, int(position == chosen))
                        self.assertLessEqual(probes, machine.b)
                    self.assertEqual(machine.resume(), tuple(int(j == chosen) for j in range(n)))
                    machine.delete(chosen)
                    self.assertEqual(machine.resume(), (0,) * n)

    def test_disabled_star_edits_do_not_modify_the_selected_state(self):
        r = resources()
        for scheme in ("packed", "unary"):
            machine = r.StarMachine(4, scheme)
            with self.assertRaises(ValueError):
                machine.delete(0)
            machine.insert(2)
            snapshot = (machine.target, tuple(machine.cells))
            for action, position in [("delete", 1), ("insert", 0)]:
                with self.assertRaises(ValueError):
                    getattr(machine, action)(position)
                self.assertEqual((machine.target, tuple(machine.cells)), snapshot)

    def test_measured_pareto_endpoints_have_the_claimed_costs(self):
        r = resources()
        for m in range(2, 7):
            n = 2 ** m
            packed = r.measure_star(n, "packed")
            unary = r.measure_star(n, "unary")
            self.assertEqual((packed["auxiliary_bits"], packed["read_probes"],
                              packed["auxiliary_changes"]), (m, m, m))
            self.assertEqual(packed["total_changes"], m + 1)
            self.assertEqual((unary["auxiliary_bits"], unary["read_probes"],
                              unary["auxiliary_changes"]), (n, 1, 1))
            self.assertEqual(unary["total_changes"], 2)

    def test_hamming_ball_bound_includes_alphabet_size_and_capacity(self):
        r = resources()
        self.assertEqual([r.hamming_ball_size(3, u) for u in range(4)], [1, 4, 7, 8])
        self.assertEqual([r.hamming_ball_size(2, u, 3) for u in range(3)], [1, 5, 9])
        self.assertEqual(r.minimum_update_bound(8, 3), 3)
        self.assertEqual(r.minimum_update_bound(7, 3), 2)
        self.assertEqual(r.minimum_update_bound(4, 3), 1)
        with self.assertRaises(ValueError):
            r.minimum_update_bound(9, 3)

    def test_hamming_ball_update_bound_is_attainable_when_reads_are_unrestricted(self):
        r = resources()
        for b in range(1, 6):
            for u in range(b + 1):
                codes = r.ball_star_codes(r.hamming_ball_size(b, u), b, u)
                self.assertEqual(len(set(codes)), len(codes))
                self.assertTrue(all(len(code) == b and sum(code) <= u for code in codes))
        codes = r.ball_star_codes(4, 3, 1)
        self.assertEqual(set(codes), {(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)})
        self.assertEqual(r.positive_certificate_size(codes, codes.index((0, 0, 0))), 3)
        with self.assertRaises(ValueError):
            r.ball_star_codes(5, 3, 1)

    def test_all_two_bit_minimal_encodings_force_two_reads_and_two_insert_changes(self):
        r = resources()
        cube = list(itertools.product((0, 1), repeat=2))
        for codes in itertools.permutations(cube):
            for chosen in range(4):
                self.assertEqual(r.positive_certificate_size(codes, chosen), 2)
            for zero_state in cube:
                self.assertEqual(max(sum(a != b for a, b in zip(zero_state, code))
                                     for code in codes), 2)

    def test_fixed_weight_position_predicates_require_distinct_one_probe_cells(self):
        r = resources()
        for n in range(3, 8):
            for k in range(1, n):
                self.assertEqual(r.fixed_weight_literal_classes(n, k), n)
        self.assertEqual(r.fixed_weight_literal_classes(2, 1), 1)


if __name__ == "__main__":
    unittest.main()
