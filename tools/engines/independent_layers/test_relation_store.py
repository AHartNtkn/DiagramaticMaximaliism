"""Exhaustive small-table checks for the standalone public relation codec."""

import copy
import itertools
import json
import unittest

import relation_store as rs


def matrix_from_mask(n, mask):
    return [[(mask >> (a * n + b)) & 1 for b in range(n)] for a in range(n)]


def successor(n):
    return [[int(b == a or b == a + 1) for b in range(n)] for a in range(n)]


class RelationStoreTests(unittest.TestCase):
    def assert_relation(self, code, matrix):
        rs.validate(code)
        n = len(matrix)
        self.assertEqual(code["n"], n)
        self.assertEqual(code, json.loads(json.dumps(code)))
        for a in range(1, n + 1):
            self.assertEqual(rs.neighbors(code, a),
                             [b for b in range(1, n + 1) if matrix[a - 1][b - 1]])
            for b in range(1, n + 1):
                self.assertEqual(rs.value(code, a, b), matrix[a - 1][b - 1])
        for b in range(1, n + 1):
            self.assertEqual(rs.incoming(code, b),
                             [a for a in range(1, n + 1) if matrix[a - 1][b - 1]])

    def test_all_relations_through_dimension_three_in_each_format(self):
        for n in range(1, 4):
            for mask in range(1 << (n * n)):
                matrix = matrix_from_mask(n, mask)
                for prefer in ("sparse", "dense", "auto"):
                    code = rs.compile_relation(matrix, prefer)
                    self.assert_relation(code, matrix)
                    self.assertEqual(code["construction_work"]["source_entry_reads"], n * n)
                    self.assertEqual(code["construction_work"]["source_entry_validations"], n * n)

    def test_every_small_addressed_toggle_preserves_input_and_both_indexes(self):
        for n in range(1, 4):
            for mask in range(1 << (n * n)):
                matrix = matrix_from_mask(n, mask)
                for prefer in ("sparse", "dense"):
                    original = rs.compile_relation(matrix, prefer)
                    saved = copy.deepcopy(original)
                    for a, b in itertools.product(range(1, n + 1), repeat=2):
                        changed = [row[:] for row in matrix]
                        changed[a - 1][b - 1] ^= 1
                        code, work = rs.edit(original, a, b, changed[a - 1][b - 1])
                        self.assertEqual(original, saved)
                        self.assertEqual(code["mode"], original["mode"])
                        self.assertEqual(work["source_entry_reads"], 0)
                        self.assertEqual(work["source_entry_validations"], 0)
                        self.assertEqual(work["representation_switches"], 0)
                        self.assert_relation(code, changed)

    def test_exact_storage_choice_and_paid_mode_switches(self):
        n = 8
        matrix = successor(n)
        code = rs.compile_relation(matrix)
        self.assertEqual(code["mode"], "successor_xor")
        for key in range(6):
            a, b = divmod(key, n)
            matrix[a][b] ^= 1
            code, work = rs.edit(code, a + 1, b + 1, matrix[a][b], prefer="auto")
            self.assert_relation(code, matrix)
            self.assertEqual(code["mode"], "successor_xor" if key < 5 else "dense")
        self.assertEqual(work["representation_switches"], 1)
        self.assertEqual(work["rebuild_entry_tests"], n * n)
        matrix[0][5] ^= 1
        code, work = rs.edit(code, 1, 6, matrix[0][5], prefer="auto")
        self.assertEqual(code["mode"], "successor_xor")
        self.assertEqual(work["representation_switches"], 1)
        self.assertEqual(work["rebuild_entry_tests"], n * n)
        self.assert_relation(code, matrix)

    def test_default_edit_retains_format_and_noop_counts_only_snapshot(self):
        for prefer in ("sparse", "dense"):
            code = rs.compile_relation(successor(12), prefer)
            updated, work = rs.edit(code, 1, 1, 1)
            self.assertEqual(updated["mode"], code["mode"])
            self.assertEqual(work["dense_word_writes"], 0)
            self.assertEqual(work["exception_keys_written"], 0)
            self.assertEqual(work["list_items_shifted"], 0)
            self.assertEqual(work["representation_switches"], 0)
            self.assert_relation(updated, successor(12))

    def test_local_dense_update_and_snapshot_are_separate(self):
        code = rs.compile_relation(successor(128), "dense")
        updated, work = rs.edit(code, 1, 128, 1)
        self.assertEqual(work["dense_word_writes"], 1)
        self.assertEqual(work["snapshot_words_copied"], 256)
        self.assertEqual(work["rebuild_entry_tests"], 0)
        self.assertEqual(rs.value(updated, 1, 128), 1)
        self.assertEqual(rs.value(code, 1, 128), 0)

    def test_storage_fields_and_sparse_code_has_no_matrix(self):
        n = 128
        sparse = rs.compile_relation(successor(n), "sparse")
        dense = rs.compile_relation(successor(n), "dense")
        header = 9 + (2 * n.bit_length() - 1) + (n * n).bit_length()
        self.assertEqual(sparse["storage_bits"], header)
        self.assertEqual(dense["storage_bits"], header + n * n)
        self.assertEqual(sparse["row_exceptions"], [])
        self.assertEqual(sparse["column_exceptions"], [])
        self.assertNotIn("words", sparse)
        self.assertNotIn("matrix", sparse)
        changed, _ = rs.edit(sparse, 1, n, 1)
        self.assertEqual(changed["storage_bits"], header + 2 * (n * n - 1).bit_length())
        self.assertEqual(changed["row_exceptions"], [n - 1])
        self.assertEqual(changed["column_exceptions"], [(n - 1) * n])

    def test_far_edge_creates_only_witness_and_unused_rows_still_use_same_code(self):
        code = rs.compile_relation(successor(16))
        self.assertEqual(rs.value(code, 1, 16), 0)
        changed, _ = rs.edit(code, 1, 16, 1)
        self.assertEqual(rs.value(changed, 1, 16), 1)
        self.assertEqual(rs.value(changed, 2, 16), 0)
        self.assertEqual(rs.value(changed, 15, 16), 1)
        self.assertEqual(rs.neighbors(changed, 1), [1, 2, 16])
        self.assertEqual(rs.incoming(changed, 16), [1, 15, 16])
        restored, _ = rs.edit(changed, 1, 16, 0)
        self.assert_relation(restored, successor(16))

    def test_query_counters_and_boolean_source(self):
        matrix = [[True, True], [False, True]]
        code = rs.compile_relation(matrix, "sparse")
        work = {}
        self.assertEqual(rs.value(code, 1, 2, work), 1)
        self.assertEqual(work["base_tests"], 1)
        self.assertEqual(work.get("key_comparisons", 0), 0)
        self.assertEqual(rs.neighbors(code, 1, work), [1, 2])
        self.assertEqual(work["result_names_written"], 2)
        dense = rs.compile_relation(matrix, "dense")
        work = {}
        self.assertEqual(rs.value(dense, 1, 2, work), 1)
        self.assertEqual(work, {"dense_word_reads": 1, "bit_tests": 1})

    def test_forced_conversion_without_semantic_change(self):
        matrix = matrix_from_mask(5, 0x13579)
        code = rs.compile_relation(matrix, "sparse")
        for prefer in ("dense", "sparse", "auto"):
            code, work = rs.edit(code, 1, 1, matrix[0][0], prefer=prefer)
            self.assert_relation(code, matrix)
            self.assertEqual(work["source_entry_reads"], 0)

    def test_invalid_inputs_and_malformed_codes(self):
        for matrix in ([], [[0, 1]], [[0], [1]], [[2]], [[0.0]], "0"):
            with self.assertRaises(ValueError):
                rs.compile_relation(matrix)
        with self.assertRaises(ValueError):
            rs.compile_relation([[1]], "unknown")
        code = rs.compile_relation(successor(3), "dense")
        for a, b in ((0, 1), (1, 4), (True, 1)):
            with self.assertRaises(ValueError):
                rs.value(code, a, b)
        bad = copy.deepcopy(code)
        bad["words"][0] |= 1 << 63
        with self.assertRaises(ValueError):
            rs.validate(bad)
        bad = rs.compile_relation([[0, 0], [0, 0]], "sparse")
        bad["column_exceptions"].reverse()
        with self.assertRaises(ValueError):
            rs.validate(bad)
        bad = copy.deepcopy(code)
        bad["matrix"] = successor(3)
        with self.assertRaises(ValueError):
            rs.validate(bad)


if __name__ == "__main__":
    unittest.main()
