#!/usr/bin/env python3
"""Independent positive, adversarial, isolation, and manifest tests for checker.py.

Run with ``python3 -m unittest discover -s Q82 -p test_checker.py -v``.
The small exact certificates below are written by hand; corpus tests replay every
JSON certificate present, including certificates added after the code freeze.
"""

import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("q82_independent_checker", HERE / "checker.py")
CHECKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKER)


def base_input(facets):
    return {"schema": "q82-input-v1", "id": "hand-written-example", "title": "Exact small verifier example",
            "facets": facets, "queries": [], "cover": None, "family": None,
            "filtrations": [{"name": name, "default_by_dimension": ["0", "1", "2"], "values": []}
                            for name in ("f", "g")]}


def empty_certificate():
    return {"schema": "q82-certificate-v1", "input": base_input([]),
            "complex": {"vertices": [], "edges": [], "faces": [], "simplices": [], "positions": {}},
            "boundaries": {"d1": [], "d2": []},
            "snf": {"U": [], "V": [], "Uinv": [], "Vinv": [], "D": [], "rank": 0, "torsion": []},
            "homology": {"rank_d1": 0, "rank_d2_Q": 0, "rank_d2_F2": 0,
                         "betti_Q": [0, 0, 0], "betti_F2": [0, 0, 0], "free_rank": 0, "torsion": []},
            "queries": [], "mv": None, "family": None,
            "persistence": [{"name": name, "values": [], "order": [], "R": [], "V": [], "intervals": []}
                            for name in ("f", "g")],
            "matchings": [{"left": "f", "right": "g", "epsilon": "0", "distance": "0", "permutation": [], "strict_hall": None}]}


def isolated_vertices_certificate(count=1):
    cert = empty_certificate()
    vertices = [7 + 3 * i for i in range(count)]
    cert["input"]["facets"] = [[v] for v in vertices]
    cert["input"]["filtrations"][1]["default_by_dimension"] = ["1", "2", "3"]
    cert["complex"] = {"vertices": vertices, "edges": [], "faces": [], "simplices": [[v] for v in vertices],
                       "positions": {str(v): [i, 0] for i, v in enumerate(vertices)}}
    cert["boundaries"]["d1"] = [[] for _ in vertices]
    cert["homology"]["betti_Q"] = [count, 0, 0]
    cert["homology"]["betti_F2"] = [count, 0, 0]
    for p, birth in zip(cert["persistence"], ("0", "1")):
        p.update(values=[birth] * count, order=list(range(count)), R=[[] for _ in vertices],
                 V=[[i] for i in range(count)],
                 intervals=[{"dim": 0, "birth": birth, "death": None, "birth_index": i,
                             "death_index": None, "cycle": [i], "killer": None, "zero": False} for i in range(count)])
    cert["matchings"][0].update(epsilon="1", distance="1", permutation=list(range(2 * count)),
                                strict_hall={"left": list(range(count)), "neighbors": []})
    return cert


def disk_persistence(name, death="2"):
    return {"name": name, "values": ["0", "0", "0", "1", "1", "1", death], "order": list(range(7)),
            "R": [[], [], [], [0, 1], [0, 2], [], [3, 4, 5]],
            "V": [[0], [1], [2], [3], [4], [3, 4, 5], [6]],
            "intervals": [
                {"dim": 0, "birth": "0", "death": None, "birth_index": 0, "death_index": None,
                 "cycle": [0], "killer": None, "zero": False},
                {"dim": 0, "birth": "0", "death": "1", "birth_index": 1, "death_index": 3,
                 "cycle": [0, 1], "killer": [3], "zero": False},
                {"dim": 0, "birth": "0", "death": "1", "birth_index": 2, "death_index": 4,
                 "cycle": [0, 2], "killer": [4], "zero": False},
                {"dim": 1, "birth": "1", "death": death, "birth_index": 5, "death_index": 6,
                 "cycle": [3, 4, 5], "killer": [6], "zero": death == "1"}]}


def disk_certificate(zero=False, family=False):
    death = "1" if zero else "2"
    inp = base_input([[0, 1, 2]])
    inp["queries"] = [{"name": "oriented-boundary", "chain": [[[0, 1], 1], [[1, 2], 1], [[2, 0], 1]]}]
    for filtration in inp["filtrations"]:
        filtration["default_by_dimension"][2] = death
    cert = {"schema": "q82-certificate-v1", "input": inp,
            "complex": {"vertices": [0, 1, 2], "edges": [[0, 1], [0, 2], [1, 2]], "faces": [[0, 1, 2]],
                        "simplices": [[0], [1], [2], [0, 1], [0, 2], [1, 2], [0, 1, 2]],
                        "positions": {"0": [0, 0], "1": [1, 0], "2": [0, 1]}},
            "boundaries": {"d1": [[-1, -1, 0], [1, 0, -1], [0, 1, 1]], "d2": [[1], [-1], [1]]},
            "snf": {"U": [[1, 0, 0], [1, 1, 0], [-1, 0, 1]], "Uinv": [[1, 0, 0], [-1, 1, 0], [1, 0, 1]],
                    "V": [[1]], "Vinv": [[1]], "D": [[1], [0], [0]], "rank": 1, "torsion": []},
            "homology": {"rank_d1": 2, "rank_d2_Q": 1, "rank_d2_F2": 1,
                         "betti_Q": [1, 0, 0], "betti_F2": [1, 0, 0], "free_rank": 0, "torsion": []},
            "queries": [{"name": "oriented-boundary", "z": [1, -1, 1],
                         "F2": {"kind": "bound", "chain": [1]}, "Q": {"kind": "bound", "chain": ["1"]},
                         "Z": {"kind": "bound", "chain": [1]}}],
            "mv": None, "family": None, "persistence": [disk_persistence(name, death) for name in ("f", "g")],
            "matchings": [{"left": "f", "right": "g", "epsilon": "0", "distance": "0",
                           "permutation": list(range(6 if zero else 8)), "strict_hall": None}]}
    if family:
        inp["family"] = {"range": ["-1", "1"], "default_by_dimension": [["0", "0"], ["1", "0"], ["2", "1"]], "affine": []}
        cert["family"] = {"range": ["-1", "1"], "affine": [["0", "0"]] * 3 + [["1", "0"]] * 3 + [["2", "1"]],
                          "walls": ["-1"], "samples": [{"t": t, "name": "family:" + t} for t in ("-1", "0", "1")]}
        cert["persistence"].extend(disk_persistence("family:" + t, d) for t, d in (("-1", "1"), ("0", "2"), ("1", "3")))
    return cert


def disk_field_certificate():
    cert = disk_certificate()
    cert["input"]["field_queries"] = [
        {"name": "binary-cycle", "ring": "F2", "chain": [[[0, 1], 1], [[0, 2], 1], [[1, 2], 1]]},
        {"name": "fractional-cycle", "ring": "Q", "chain": [[[0, 1], "1/2"], [[0, 2], "-1/2"], [[1, 2], "1/2"]]}]
    cert["field_queries"] = [
        {"name": "binary-cycle", "ring": "F2", "z": [1, 1, 1], "witness": {"kind": "bound", "chain": [1]}},
        {"name": "fractional-cycle", "ring": "Q", "z": ["1/2", "-1/2", "1/2"],
         "witness": {"kind": "bound", "chain": ["1/2"]}}]
    return cert


class RejectionCase(unittest.TestCase):
    def reject(self, cert, message=None):
        with self.assertRaisesRegex(CHECKER.ValidationError, message or ".+"):
            CHECKER.verify_certificate(cert)


class ExactSmallExamples(RejectionCase):
    def test_empty_complex_and_zero_row_matrices(self):
        report = CHECKER.verify_certificate(empty_certificate())
        self.assertEqual(report["simplex_counts"], [0, 0, 0])

    def test_one_isolated_vertex_and_essential_distance(self):
        report = CHECKER.verify_certificate(isolated_vertices_certificate())
        self.assertEqual(report["betti_Q"], [1, 0, 0])

    def test_disconnected_vertices_and_hall_subset(self):
        report = CHECKER.verify_certificate(isolated_vertices_certificate(3))
        self.assertEqual(report["betti_F2"], [3, 0, 0])

    def test_exact_oriented_triangle_and_all_witness_rings(self):
        report = CHECKER.verify_certificate(disk_certificate())
        self.assertEqual(report["betti_Q"], [1, 0, 0])

    def test_zero_length_interval_is_checked_and_excluded_from_matching(self):
        CHECKER.verify_certificate(disk_certificate(zero=True))

    def test_affine_family_endpoint_wall_and_chamber(self):
        report = CHECKER.verify_certificate(disk_certificate(family=True))
        self.assertEqual(report["filtrations"], 5)

    def test_single_filtration_requires_no_matching(self):
        cert = disk_certificate()
        cert["input"]["filtrations"].pop()
        cert["persistence"].pop()
        cert["matchings"] = []
        CHECKER.verify_certificate(cert)

    def test_input_optional_fields_can_be_absent(self):
        cert = empty_certificate()
        for key in ("queries", "cover", "family"):
            del cert["input"][key]
        CHECKER.verify_certificate(cert)


class StructuralForgeries(RejectionCase):
    def test_missing_certificate_section(self):
        cert = disk_certificate()
        del cert["snf"]
        self.reject(cert, "missing keys")

    def test_unknown_unchecked_certificate_claim(self):
        cert = disk_certificate()
        cert["unsupported_proof"] = True
        self.reject(cert, "unexpected keys")

    def test_noncanonical_complex_order(self):
        cert = disk_certificate()
        cert["complex"]["edges"][0], cert["complex"]["edges"][1] = cert["complex"]["edges"][1], cert["complex"]["edges"][0]
        self.reject(cert, "canonical input closure")

    def test_facet_vertex_omitted_from_certificate(self):
        cert = disk_certificate()
        cert["input"]["facets"].append([19])
        self.reject(cert, "length")

    def test_duplicate_facet_even_with_reversed_vertices(self):
        cert = disk_certificate()
        cert["input"]["facets"].append([2, 1, 0])
        self.reject(cert, "repeated facet")

    def test_repeated_vertex_in_facet(self):
        cert = disk_certificate()
        cert["input"]["facets"][0] = [0, 0, 1]
        self.reject(cert, "repeated vertex")

    def test_boolean_is_not_a_vertex_integer(self):
        cert = disk_certificate()
        cert["complex"]["vertices"][1] = True
        self.reject(cert, "not a boolean")

    def test_matrix_wrong_row_count(self):
        cert = disk_certificate()
        cert["boundaries"]["d2"].pop()
        self.reject(cert, "length")

    def test_matrix_ragged_row(self):
        cert = disk_certificate()
        cert["boundaries"]["d1"][0].pop()
        self.reject(cert, "length")

    def test_matrix_float_is_not_an_integer(self):
        cert = disk_certificate()
        cert["boundaries"]["d2"][0][0] = 1.0
        self.reject(cert, "floating number")

    def test_matrix_boolean_is_not_an_integer(self):
        cert = disk_certificate()
        cert["snf"]["V"][0][0] = True
        self.reject(cert, "not a boolean")

    def test_zero_column_matrix_keeps_its_row_count(self):
        cert = isolated_vertices_certificate()
        cert["boundaries"]["d1"] = []
        self.reject(cert, "length")

    def test_signed_incidence_cannot_be_replaced_by_mod_two_incidence(self):
        cert = disk_certificate()
        cert["boundaries"]["d2"][1][0] = 1
        self.reject(cert, "signed simplex incidence")

    def test_ignored_rational_override_is_detected(self):
        cert = disk_certificate()
        cert["input"]["filtrations"][0]["values"] = [[[0, 1, 2], "5/2"]]
        self.reject(cert, "filtration values differ")

    def test_override_for_nonexistent_simplex_is_rejected(self):
        cert = disk_certificate()
        cert["input"]["filtrations"][0]["values"] = [[[0, 9], "1"]]
        self.reject(cert, "not a simplex")

    def test_repeated_simplex_override_is_rejected(self):
        cert = disk_certificate()
        cert["input"]["filtrations"][0]["values"] = [[[0, 1], "1"], [[1, 0], "1"]]
        self.reject(cert, "repeated simplex override")

    def test_float_filtration_value_is_rejected(self):
        cert = disk_certificate()
        cert["input"]["filtrations"][0]["default_by_dimension"][1] = 1.0
        self.reject(cert, "canonical string")

    def test_noncanonical_rational_is_rejected(self):
        for value in ("2/2", "01", "-0", "1/0", "1.0", "1/01", "+1"):
            with self.subTest(value=value):
                cert = disk_certificate()
                cert["input"]["filtrations"][0]["default_by_dimension"][1] = value
                self.reject(cert, "rational")

    def test_non_monotone_input_is_rejected_before_reduction(self):
        cert = disk_certificate()
        cert["input"]["filtrations"][0]["default_by_dimension"][1] = "3"
        self.reject(cert, "non-monotone")

    def test_input_coordinates_must_be_preserved(self):
        cert = disk_certificate()
        cert["input"]["positions"] = copy.deepcopy(cert["complex"]["positions"])
        cert["complex"]["positions"]["0"] = [99, 99]
        self.reject(cert, "coordinates were changed")

    def test_nonfinite_coordinate_is_rejected(self):
        cert = disk_certificate()
        cert["complex"]["positions"]["0"][0] = float("nan")
        self.reject(cert, "nonfinite coordinate")


class HomologyForgeries(RejectionCase):
    def test_noncycle_claimed_as_cycle(self):
        cert = disk_certificate()
        cert["queries"][0]["z"] = [1, 0, 0]
        self.reject(cert, "not a cycle")

    def test_noncycle_in_input_is_rejected(self):
        cert = disk_certificate()
        cert["input"]["queries"][0]["chain"] = [[[0, 1], 1]]
        self.reject(cert, "not an integral cycle")

    def test_non_cocycle_fake_F2_hole_witness(self):
        cert = disk_certificate()
        cert["queries"][0]["F2"] = {"kind": "separate", "alpha": [1, 0, 0], "pairing": 1}
        self.reject(cert, "not a cocycle")

    def test_non_cocycle_fake_rational_hole_witness(self):
        cert = disk_certificate()
        cert["queries"][0]["Q"] = {"kind": "separate", "alpha": ["1", "0", "0"], "pairing": "1"}
        self.reject(cert, "not a cocycle")

    def test_false_bounding_chain_each_ring(self):
        for ring, scalar in (("F2", 0), ("Q", "0"), ("Z", 0)):
            with self.subTest(ring=ring):
                cert = disk_certificate()
                cert["queries"][0][ring]["chain"] = [scalar]
                self.reject(cert, "wrong boundary")

    def test_F2_coefficients_must_be_canonical_bits(self):
        cert = disk_certificate()
        cert["queries"][0]["F2"]["chain"] = [3]
        self.reject(cert, "upper bound")

    def test_explicit_input_query_must_not_be_omitted(self):
        cert = disk_certificate()
        cert["queries"] = []
        self.reject(cert, "missing explicit input query")

    def test_query_name_cannot_silently_change(self):
        cert = disk_certificate()
        cert["queries"][0]["name"] = "replacement"
        self.reject(cert, "missing explicit input query")

    def test_query_chain_cannot_silently_change_even_with_valid_witnesses(self):
        cert = disk_certificate()
        cert["queries"][0]["z"] = [2, -2, 2]
        cert["queries"][0]["F2"]["chain"] = [0]
        cert["queries"][0]["Q"]["chain"] = ["2"]
        cert["queries"][0]["Z"]["chain"] = [2]
        self.reject(cert, "input chain changed")

    def test_extra_automatic_queries_are_not_trusted(self):
        cert = disk_certificate()
        forged = copy.deepcopy(cert["queries"][0])
        forged["name"] = "__automatic-forgery"
        forged["z"] = [1, 0, 0]
        cert["queries"].append(forged)
        self.reject(cert, "not a cycle")

    def test_nonunimodular_SNF_multiplier(self):
        cert = disk_certificate()
        cert["snf"]["U"][0] = [2, 0, 0]
        cert["snf"]["D"][0][0] = 2
        self.reject(cert, "two-sided integer inverses")

    def test_nonintegral_inverse_cannot_fake_unimodularity(self):
        cert = disk_certificate()
        cert["snf"]["U"][0] = [2, 0, 0]
        cert["snf"]["Uinv"][0][0] = "1/2"
        self.reject(cert, "expected an integer")

    def test_changed_V_inverse(self):
        cert = disk_certificate()
        cert["snf"]["Vinv"][0][0] = -1
        self.reject(cert, "two-sided integer inverses")

    def test_forged_Smith_diagonal_identity(self):
        cert = disk_certificate()
        cert["snf"]["D"][0][0] = 2
        self.reject(cert, "differs from D")

    def test_negative_Smith_factor_rejected_despite_correct_matrix_identities(self):
        cert = disk_certificate()
        smith = cert["snf"]
        smith["U"][0] = [-x for x in smith["U"][0]]
        for row in smith["Uinv"]:
            row[0] = -row[0]
        smith["D"][0][0] = -1
        self.reject(cert, "diagonal must be positive")

    def test_nondiagonal_Smith_form_rejected_despite_correct_matrix_identities(self):
        cert = disk_certificate()
        smith = cert["snf"]
        smith["U"][1] = [a + b for a, b in zip(smith["U"][1], smith["U"][0])]
        for row in smith["Uinv"]:
            row[0] -= row[1]
        smith["D"][1][0] = 1
        self.reject(cert, "off-diagonal or trailing entry")

    def test_false_homology_rank(self):
        cert = disk_certificate()
        cert["homology"]["betti_Q"][1] = 1
        self.reject(cert, "incorrect Betti")


class ArbitraryFieldQueryTests(RejectionCase):
    def test_F2_cycle_need_not_be_integral_cycle(self):
        cert = disk_field_certificate()
        self.assertNotEqual(CHECKER.apply_matrix(cert["boundaries"]["d1"], cert["field_queries"][0]["z"]), [0, 0, 0])
        self.assertEqual(CHECKER.verify_certificate(cert)["field_queries"], 2)

    def test_fractional_Q_cycle_has_exact_fractional_bounding_chain(self):
        cert = disk_field_certificate()
        cert["input"]["field_queries"] = cert["input"]["field_queries"][1:]
        cert["field_queries"] = cert["field_queries"][1:]
        CHECKER.verify_certificate(cert)

    def test_arbitrary_F2_integer_coefficients_reduce_modulo_two(self):
        cert = disk_field_certificate()
        cert["input"]["field_queries"][0]["chain"] = [[[0, 1], 3], [[2, 0], -5], [[1, 2], -1]]
        CHECKER.verify_certificate(cert)

    def test_fractional_terms_add_with_orientation_sign(self):
        cert = disk_field_certificate()
        cert["input"]["field_queries"][1]["chain"] = [[[0, 1], "1/4"], [[0, 1], "1/4"],
                                                        [[2, 0], "1/2"], [[1, 2], "1/2"]]
        CHECKER.verify_certificate(cert)

    def test_field_queries_have_a_separate_name_namespace(self):
        cert = disk_field_certificate()
        cert["input"]["field_queries"][0]["name"] = "oriented-boundary"
        cert["field_queries"][0]["name"] = "oriented-boundary"
        CHECKER.verify_certificate(cert)

    def test_noncycle_F2_input_is_rejected(self):
        cert = disk_field_certificate()
        cert["input"]["field_queries"][0]["chain"] = [[[0, 1], 1]]
        self.reject(cert, "not an F2 cycle")

    def test_noncycle_Q_input_is_rejected(self):
        cert = disk_field_certificate()
        cert["input"]["field_queries"][1]["chain"] = [[[0, 1], "1/2"]]
        self.reject(cert, "not a Q cycle")

    def test_noncycle_F2_certificate_is_rejected(self):
        cert = disk_field_certificate()
        cert["field_queries"][0]["z"] = [1, 0, 0]
        self.reject(cert, "not an F2 cycle")

    def test_noncycle_Q_certificate_is_rejected(self):
        cert = disk_field_certificate()
        cert["field_queries"][1]["z"] = ["1/2", "0", "0"]
        self.reject(cert, "not a Q cycle")

    def test_field_query_certificate_cannot_be_omitted(self):
        cert = disk_field_certificate()
        del cert["field_queries"]
        self.reject(cert, "missing explicit input field query")

    def test_field_query_cannot_be_omitted_from_array(self):
        cert = disk_field_certificate()
        cert["field_queries"].pop()
        self.reject(cert, "missing explicit input field query")

    def test_valid_field_cycle_cannot_replace_requested_cycle(self):
        cert = disk_field_certificate()
        cert["field_queries"][1]["z"] = ["0", "0", "0"]
        cert["field_queries"][1]["witness"]["chain"] = ["0"]
        self.reject(cert, "field or chain changed")

    def test_field_cannot_change_with_otherwise_valid_witness(self):
        cert = disk_field_certificate()
        cert["field_queries"][0].update(ring="Q", z=["1", "-1", "1"], witness={"kind": "bound", "chain": ["1"]})
        self.reject(cert, "field or chain changed")

    def test_F2_field_query_z_uses_canonical_bits(self):
        cert = disk_field_certificate()
        cert["field_queries"][0]["z"] = [3, 3, 3]
        self.reject(cert, "upper bound")

    def test_Q_field_query_z_uses_canonical_rational_strings(self):
        cert = disk_field_certificate()
        cert["field_queries"][1]["z"][0] = 0.5
        self.reject(cert, "canonical string")

    def test_ring_must_be_one_of_the_two_fields(self):
        cert = disk_field_certificate()
        cert["input"]["field_queries"][0]["ring"] = "Z"
        self.reject(cert, "field must be F2 or Q")

    def test_unknown_field_query_key_is_rejected(self):
        cert = disk_field_certificate()
        cert["input"]["field_queries"][0]["ignored"] = True
        self.reject(cert, "unexpected keys")

    def test_non_cocycle_field_separator_is_rejected(self):
        cert = disk_field_certificate()
        cert["field_queries"][0]["witness"] = {"kind": "separate", "alpha": [1, 0, 0], "pairing": 1}
        self.reject(cert, "not a cocycle")

    def test_false_fractional_bounding_chain_is_rejected(self):
        cert = disk_field_certificate()
        cert["field_queries"][1]["witness"]["chain"] = ["1"]
        self.reject(cert, "wrong boundary")

    def test_input_reserved_query_prefix_is_rejected(self):
        cert = disk_certificate()
        cert["input"]["queries"][0]["name"] = "__boundary"
        self.reject(cert, "reserved query name")

    def test_input_reserved_field_query_prefix_is_rejected(self):
        cert = disk_field_certificate()
        cert["input"]["field_queries"][0]["name"] = "__field"
        self.reject(cert, "reserved field-query name")

    def test_input_reserved_filtration_prefix_is_rejected(self):
        cert = disk_certificate()
        cert["input"]["filtrations"][0]["name"] = "family:0"
        self.reject(cert, "reserved fixed-filtration name")


class PersistenceForgeries(RejectionCase):
    def test_omitted_requested_filtration(self):
        cert = disk_certificate()
        cert["persistence"].pop()
        self.reject(cert, "length")

    def test_changed_tie_order(self):
        cert = disk_certificate()
        cert["persistence"][0]["order"][0:2] = [1, 0]
        self.reject(cert, "fixed filtration order")

    def test_sparse_column_with_duplicate_index(self):
        cert = disk_certificate()
        cert["persistence"][0]["R"][3] = [0, 0, 1]
        self.reject(cert, "strictly increasing")

    def test_sparse_column_with_boolean_index(self):
        cert = disk_certificate()
        cert["persistence"][0]["V"][0] = [False]
        self.reject(cert, "not a boolean")

    def test_V_must_be_unitriangular(self):
        cert = disk_certificate()
        cert["persistence"][0]["V"][5] = [3, 4]
        self.reject(cert, "unitriangular")

    def test_V_must_be_homogeneous_even_if_boundary_identity_holds(self):
        cert = disk_certificate()
        cert["persistence"][0]["V"][3] = [0, 3]
        self.reject(cert, "homogeneous")

    def test_boundary_change_of_basis_identity(self):
        cert = disk_certificate()
        cert["persistence"][0]["R"][3] = [0, 2]
        self.reject(cert, "boundary\\*V")

    def test_valid_reduced_RV_must_still_follow_fixed_algorithm(self):
        cert = disk_certificate()
        cert["persistence"][0]["V"][4] = [3, 4]
        cert["persistence"][0]["R"][4] = [1, 2]
        self.reject(cert, "fixed left-to-right reduction")

    def test_fabricated_interval_is_rejected(self):
        cert = disk_certificate()
        cert["persistence"][0]["intervals"].append(copy.deepcopy(cert["persistence"][0]["intervals"][0]))
        self.reject(cert, "length")

    def test_omitted_interval_is_rejected(self):
        cert = disk_certificate()
        cert["persistence"][0]["intervals"].pop()
        self.reject(cert, "length")

    def test_fabricated_birth(self):
        cert = disk_certificate()
        cert["persistence"][0]["intervals"][3]["birth"] = "0"
        self.reject(cert, "incorrect birth")

    def test_fabricated_death(self):
        cert = disk_certificate()
        cert["persistence"][0]["intervals"][3]["death"] = "3"
        self.reject(cert, "incorrect death")

    def test_false_cycle_representative(self):
        cert = disk_certificate()
        cert["persistence"][0]["intervals"][3]["cycle"] = [3, 4]
        self.reject(cert, "cycle representative")

    def test_false_killing_chain(self):
        cert = disk_certificate()
        cert["persistence"][0]["intervals"][3]["killer"] = [3]
        self.reject(cert, "killer differs")

    def test_infinite_interval_cannot_have_a_killer(self):
        cert = disk_certificate()
        cert["persistence"][0]["intervals"][0]["killer"] = []
        self.reject(cert, "essential interval")

    def test_zero_length_flag_is_not_advisory(self):
        cert = disk_certificate(zero=True)
        cert["persistence"][0]["intervals"][3]["zero"] = False
        self.reject(cert, "zero-length")

    def test_homological_dimension_is_checked(self):
        cert = disk_certificate()
        cert["persistence"][0]["intervals"][3]["dim"] = 0
        self.reject(cert, "homological dimension")


class FamilyAndMatchingForgeries(RejectionCase):
    def test_missing_family_certificate(self):
        cert = disk_certificate(family=True)
        cert["family"] = None
        self.reject(cert, "expected a JSON object")

    def test_missing_exact_wall(self):
        cert = disk_certificate(family=True)
        cert["family"]["walls"] = []
        self.reject(cert, "length")

    def test_fabricated_wall(self):
        cert = disk_certificate(family=True)
        cert["family"]["walls"] = ["0"]
        self.reject(cert, "swap walls")

    def test_missing_chamber_sample(self):
        cert = disk_certificate(family=True)
        del cert["family"]["samples"][1]
        self.reject(cert, "length")

    def test_sample_parameter_cannot_change(self):
        cert = disk_certificate(family=True)
        cert["family"]["samples"][1]["t"] = "1/2"
        self.reject(cert, "event/chamber sample")

    def test_affine_input_cannot_be_ignored(self):
        cert = disk_certificate(family=True)
        cert["input"]["family"]["default_by_dimension"][2] = ["3", "1"]
        self.reject(cert, "affine data differs")

    def test_family_monotonicity_is_checked_at_both_endpoints(self):
        cert = disk_certificate(family=True)
        cert["input"]["family"]["default_by_dimension"][2] = ["1", "1"]
        self.reject(cert, "non-monotone")

    def test_missing_requested_matching(self):
        cert = disk_certificate()
        cert["matchings"] = []
        self.reject(cert, "length")

    def test_forged_perturbation_epsilon(self):
        cert = disk_certificate()
        cert["matchings"][0]["epsilon"] = "100"
        self.reject(cert, "sup-norm")

    def test_matching_exceeds_actual_stability_bound(self):
        cert = disk_certificate()
        # Match one finite H0 interval to the diagonal and a diagonal copy to it.
        cert["matchings"][0].update(distance="1/2", permutation=[0, 4, 2, 3, 1, 5, 6, 7],
                                    strict_hall={"left": [1], "neighbors": []})
        self.reject(cert, "exceeds the stability bound")

    def test_matching_distance_must_equal_actual_edge_cost(self):
        cert = isolated_vertices_certificate()
        cert["matchings"][0]["distance"] = "0"
        cert["matchings"][0]["strict_hall"] = None
        self.reject(cert, "actual matching cost")

    def test_matching_must_be_bijective(self):
        cert = disk_certificate()
        cert["matchings"][0]["permutation"][1] = 0
        self.reject(cert, "perfect augmented matching")

    def test_infinite_interval_cannot_match_to_diagonal(self):
        cert = isolated_vertices_certificate()
        cert["matchings"][0]["permutation"] = [1, 0]
        self.reject(cert, "essential-to-diagonal")

    def test_positive_optimum_requires_Hall_lower_bound(self):
        cert = isolated_vertices_certificate()
        cert["matchings"][0]["strict_hall"] = None
        self.reject(cert, "expected a JSON object")

    def test_Hall_neighborhood_must_be_exact(self):
        cert = isolated_vertices_certificate()
        cert["matchings"][0]["strict_hall"]["neighbors"] = [0]
        self.reject(cert, "neighborhood is not exact")

    def test_Hall_set_must_actually_be_deficient(self):
        cert = isolated_vertices_certificate()
        cert["matchings"][0]["strict_hall"] = {"left": [1], "neighbors": [1]}
        self.reject(cert, "no strict Hall deficiency")

    def test_zero_optimum_has_no_fabricated_Hall_certificate(self):
        cert = disk_certificate()
        cert["matchings"][0]["strict_hall"] = {"left": [0], "neighbors": []}
        self.reject(cert, "null strict Hall")


class CorpusAndTorsionForgeries(RejectionCase):
    @classmethod
    def setUpClass(cls):
        cls.paths = sorted((HERE / "certificates").glob("*.json"))
        if not cls.paths:
            raise unittest.SkipTest("producer certificates are not yet available")
        cls.certificates = {path.stem: CHECKER.load_json(path) for path in cls.paths}

    def fixture(self, name):
        self.assertIn(name, self.certificates, "required training certificate missing")
        return copy.deepcopy(self.certificates[name])

    def test_every_present_certificate_is_independently_verified(self):
        for path in self.paths:
            with self.subTest(path=path.name):
                CHECKER.verify_certificate(self.certificates[path.stem], path)

    def test_RP2_ring_separation_and_exact_torsion(self):
        cert = self.fixture("rp2")
        CHECKER.verify_certificate(cert)
        self.assertEqual(cert["homology"]["betti_Q"], [1, 0, 0])
        self.assertEqual(cert["homology"]["betti_F2"], [1, 1, 1])
        self.assertEqual(cert["homology"]["torsion"], [2])

    def test_missing_torsion_witness_is_rejected(self):
        cert = self.fixture("rp2")
        cert["snf"]["torsion"] = []
        self.reject(cert, "length")

    def test_Smith_divisibility_rejected_despite_correct_inverse_and_product_identities(self):
        cert = self.fixture("rp2")
        smith = cert["snf"]
        a, b = 0, smith["torsion"][0]["index"]
        smith["U"][a], smith["U"][b] = smith["U"][b], smith["U"][a]
        for row in smith["Uinv"]:
            row[a], row[b] = row[b], row[a]
        for row in smith["V"]:
            row[a], row[b] = row[b], row[a]
        smith["Vinv"][a], smith["Vinv"][b] = smith["Vinv"][b], smith["Vinv"][a]
        smith["D"][a][a], smith["D"][b][b] = smith["D"][b][b], smith["D"][a][a]
        self.reject(cert, "do not divide their successors")

    def test_forged_torsion_order_is_rejected(self):
        cert = self.fixture("rp2")
        cert["snf"]["torsion"][0]["order"] = 4
        self.reject(cert, "exact torsion order")

    def test_forged_torsion_cycle_is_rejected(self):
        cert = self.fixture("rp2")
        cert["snf"]["torsion"][0]["cycle"] = [2 * x for x in cert["snf"]["torsion"][0]["cycle"]]
        self.reject(cert, "specified Uinv column")

    def test_forged_modular_detector_is_rejected(self):
        cert = self.fixture("rp2")
        witness = next(q["Z"] for q in cert["queries"] if q["Z"]["kind"] == "obstruct" and q["Z"]["modulus"] > 0)
        witness["detector"] = [0] * len(witness["detector"])
        self.reject(cert, "specified Smith row")

    def test_modulus_one_cannot_claim_an_obstruction(self):
        cert = self.fixture("rp2")
        witness = next(q["Z"] for q in cert["queries"] if q["Z"]["kind"] == "obstruct" and q["Z"]["modulus"] > 0)
        witness["modulus"] = 1
        self.reject(cert, "modulus one")

    def test_wrong_modular_pairing_is_rejected(self):
        cert = self.fixture("rp2")
        witness = next(q["Z"] for q in cert["queries"] if q["Z"]["kind"] == "obstruct" and q["Z"]["modulus"] > 0)
        witness["pairing"] += 1
        self.reject(cert, "incorrect integral pairing")

    def test_free_cocycle_zero_pairing_is_rejected(self):
        cert = self.fixture("annulus")
        witness = next(q["Q"] for q in cert["queries"] if q["Q"]["kind"] == "separate")
        witness["pairing"] = "0"
        self.reject(cert, "zero cycle/cocycle pairing")

    def test_F2_torsion_separator_zero_pairing_is_rejected(self):
        cert = self.fixture("rp2")
        witness = next(q["F2"] for q in cert["queries"] if q["F2"]["kind"] == "separate")
        witness["pairing"] = 0
        self.reject(cert, "zero cycle/cocycle pairing")

    def test_missing_mayer_vietoris_certificate(self):
        cert = self.fixture("annulus")
        cert["mv"] = None
        self.reject(cert, "expected a JSON object")

    def test_mayer_vietoris_cover_cannot_be_changed(self):
        cert = self.fixture("annulus")
        cert["mv"]["A"]["faces"].pop()
        self.reject(cert, "input subcomplex")

    def test_mayer_vietoris_split_sign_is_checked(self):
        cert = self.fixture("annulus")
        cert["mv"]["a"] = [-x for x in cert["mv"]["a"]]
        self.reject(cert, "a-b differs")

    def test_mayer_vietoris_common_boundary_is_checked(self):
        cert = self.fixture("annulus")
        cert["mv"]["p"][0] += 1
        self.reject(cert, "common boundary")

    def test_mayer_vietoris_component_partition_is_recomputed(self):
        cert = self.fixture("annulus")
        cert["mv"]["components"] = [sum(cert["mv"]["components"], [])]
        self.reject(cert, "length")

    def test_mayer_vietoris_component_sums_are_checked(self):
        cert = self.fixture("annulus")
        cert["mv"]["component_sums"][0] += 1
        self.reject(cert, "connecting-class coordinates")

    def test_mayer_vietoris_piece_homology_is_recomputed(self):
        cert = self.fixture("annulus")
        cert["mv"]["betti_A_Q"][1] += 1
        self.reject(cert, "rational homology")


class IsolatedProcessAndManifestTests(unittest.TestCase):
    def run_copied_checker(self, cert, optimize=False, raw=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(HERE / "checker.py", root / "checker.py")
            path = root / "certificate.json"
            path.write_text(json.dumps(cert) if raw is None else raw, encoding="utf-8")
            command = [sys.executable, "-I"] + (["-O"] if optimize else []) + ["checker.py", "certificate.json"]
            environment = dict(os.environ)
            environment["PYTHONPATH"] = str(HERE)
            return subprocess.run(command, cwd=root, env=environment, capture_output=True, text=True, timeout=30)

    def test_checker_copied_alone_and_run_under_I(self):
        process = self.run_copied_checker(disk_certificate(family=True))
        self.assertEqual(process.returncode, 0, process.stderr)
        report = json.loads(process.stdout)
        self.assertEqual(report["status"], "VERIFIED")
        self.assertTrue(report["isolated"])
        self.assertTrue(report["no_sibling_imports"])

    def test_optimized_checker_accepts_valid_certificate(self):
        process = self.run_copied_checker(disk_certificate(), optimize=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertTrue(json.loads(process.stdout)["optimized"])

    def test_optimized_checker_still_rejects_noncycle(self):
        cert = disk_certificate()
        cert["queries"][0]["z"] = [1, 0, 0]
        process = self.run_copied_checker(cert, optimize=True)
        self.assertNotEqual(process.returncode, 0)
        self.assertEqual(json.loads(process.stderr)["status"], "REJECTED")
        self.assertNotIn("Traceback", process.stderr)

    def test_duplicate_JSON_keys_are_rejected(self):
        process = self.run_copied_checker(None, raw='{"schema":"wrong","schema":"q82-certificate-v1"}')
        self.assertNotEqual(process.returncode, 0)
        self.assertIn("duplicate dictionary key", json.loads(process.stderr)["error"])

    def test_nonfinite_JSON_constant_is_rejected(self):
        process = self.run_copied_checker(None, raw='{"coordinate":NaN}')
        self.assertNotEqual(process.returncode, 0)
        self.assertIn("nonfinite number", json.loads(process.stderr)["error"])

    def test_checker_imports_only_stdlib_and_has_no_assert_validation(self):
        tree = ast.parse((HERE / "checker.py").read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            self.assertNotIsInstance(node, ast.Assert)
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name.split(".")[0], sys.stdlib_module_names)
            if isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0)
                self.assertIn(node.module.split(".")[0], sys.stdlib_module_names)

    def test_clean_room_replays_all_present_certificates(self):
        paths = sorted((HERE / "certificates").glob("*.json"))
        if not paths:
            self.skipTest("producer certificates are not yet available")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(HERE / "checker.py", root / "checker.py")
            command = [sys.executable, "-I", "checker.py"] + [str(path) for path in paths]
            process = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=60)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual(len(json.loads(process.stdout)["certificates"]), len(paths))

    def manifest_case(self, root):
        (root / "frozen.txt").write_text("frozen algorithm bytes\n", encoding="utf-8")
        manifest = {"schema": "q82-freeze-v1", "files": {"frozen.txt": hashlib.sha256((root / "frozen.txt").read_bytes()).hexdigest()}}
        path = root / "freeze-manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        return path, manifest

    def test_manifest_hashes_are_resolved_relative_to_manifest_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            path, _ = self.manifest_case(Path(directory))
            self.assertEqual(CHECKER.verify_manifest(path)["files_verified"], 1)

    def test_changed_frozen_bytes_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path, _ = self.manifest_case(root)
            (root / "frozen.txt").write_text("changed algorithm bytes\n", encoding="utf-8")
            with self.assertRaisesRegex(CHECKER.ValidationError, "SHA-256 mismatch"):
                CHECKER.verify_manifest(path)

    def test_manifest_missing_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path, _ = self.manifest_case(root)
            (root / "frozen.txt").unlink()
            with self.assertRaisesRegex(CHECKER.ValidationError, "missing regular file"):
                CHECKER.verify_manifest(path)

    def test_manifest_path_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path, manifest = self.manifest_case(root)
            digest = manifest["files"].pop("frozen.txt")
            manifest["files"]["../frozen.txt"] = digest
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(CHECKER.ValidationError, "normalized relative path"):
                CHECKER.verify_manifest(path)

    def test_manifest_symlink_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            external = Path(outside) / "outside.txt"
            external.write_text("outside", encoding="utf-8")
            (root / "link.txt").symlink_to(external)
            path = root / "freeze-manifest.json"
            path.write_text(json.dumps({"schema": "q82-freeze-v1", "files": {"link.txt": hashlib.sha256(external.read_bytes()).hexdigest()}}), encoding="utf-8")
            with self.assertRaisesRegex(CHECKER.ValidationError, "escapes the manifest directory"):
                CHECKER.verify_manifest(path)

    def test_manifest_CLI_without_certificate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path, _ = self.manifest_case(root)
            shutil.copyfile(HERE / "checker.py", root / "checker.py")
            process = subprocess.run([sys.executable, "-I", "checker.py", "--manifest", str(path)], cwd=root,
                                     capture_output=True, text=True, timeout=30)
            self.assertEqual(process.returncode, 0, process.stderr)
            report = json.loads(process.stdout)
            self.assertEqual(report["manifest"]["files_verified"], 1)
            self.assertEqual(report["certificates"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
