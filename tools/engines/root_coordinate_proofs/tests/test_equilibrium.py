"""Exact equilibrium counts, threshold cases and edit outcomes for a cubic relation."""
import copy
from fractions import Fraction
from functools import cmp_to_key, lru_cache
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "tests" / "data"
sys.path.insert(0, str(ROOT))

import exact
import engine


def read_json(path):
    return json.loads(path.read_text())


EXPECTED = read_json(DATA / "equilibrium_cases.json")
CASES = {case["id"]: case for case in EXPECTED["required_cases"]}
REQUEST = read_json(ROOT / "examples" / "reactor.json")


def scalar_descriptor(expected):
    """Translate an independent exact number into the public scalar format."""
    if expected["type"] == "rational":
        return expected["value"]
    poly = expected["defining_polynomial"]["coefficients_descending"]
    interval = expected["isolating_interval"]
    return {
        "type": "real_algebraic",
        "defining_polynomial": list(reversed(poly)),
        "isolating_interval": [interval["lower"], interval["upper"]],
        "expression": ["0", "1"],
        "squarefree": True,
    }


def polynomial_at(coefficients_descending, value):
    result = Fraction(0)
    for coefficient in coefficients_descending:
        result = result * value + Fraction(coefficient)
    return result


def decode_record(record):
    q, c = exact.deserialize_sample([record["q"], record["c"]])
    return q, c


def compare_serialized(first, second):
    """Compare exact denotations after joining their ordered extensions."""
    a, b = exact.deserialize_sample([first, second])
    return exact.ra_sgn(a - b)


def discriminant(q):
    return 4 - 27 * (q - 6) ** 2


@lru_cache(maxsize=1)
def build_atlas():
    return engine.synthesize(copy.deepcopy(REQUEST))


class ExactAssertions:
    def assert_exact_scalar(self, actual, expected):
        if expected["type"] == "rational":
            self.assertEqual(exact.ra_sgn(actual - Fraction(expected["value"])), 0)
            return
        polynomial = expected["defining_polynomial"]["coefficients_descending"]
        self.assertEqual(exact.ra_sgn(polynomial_at(polynomial, actual)), 0)
        interval = expected["isolating_interval"]
        self.assertGreater(exact.ra_sgn(actual - Fraction(interval["lower"])), 0)
        self.assertLess(exact.ra_sgn(actual - Fraction(interval["upper"])), 0)

    def assert_records_equal(self, first, second):
        values = exact.deserialize_sample([
            first["q"], first["c"], second["q"], second["c"]
        ])
        self.assertEqual(exact.ra_sgn(values[0] - values[2]), 0)
        self.assertEqual(exact.ra_sgn(values[1] - values[3]), 0)

    def assert_admitted(self, record):
        q, c = decode_record(record)
        self.assertGreaterEqual(exact.ra_sgn(q), 0)
        self.assertLessEqual(exact.ra_sgn(q - 12), 0)
        self.assertGreaterEqual(exact.ra_sgn(c), 0)
        self.assertLessEqual(exact.ra_sgn(c - 4), 0)
        self.assertEqual(exact.ra_sgn(q + 6 * c ** 2 - 11 * c - c ** 3), 0)
        return q, c

    def assert_state_matches(self, state, case, expected_root):
        q, c = self.assert_admitted(state["source"])
        self.assert_exact_scalar(q, case["q"])
        self.assert_exact_scalar(c, expected_root["c"])
        g = 11 - 12 * c + 3 * c ** 2
        sign = exact.ra_sgn(g)
        classes = {"attracting": sign > 0, "repelling": sign < 0,
                   "inconclusive": sign == 0}
        self.assertEqual(state["classifications"], classes)
        self.assertTrue(classes[expected_root["linear_classification"]])
        if "G_exact" in expected_root:
            self.assertEqual(exact.ra_sgn(g - Fraction(expected_root["G_exact"])), 0)
        # Independent multiplicity computation from the stipulated cubic.
        multiplicity = (1 if sign else
                        2 if exact.ra_sgn(12 - 6 * c) else 3)
        self.assertEqual(multiplicity, expected_root["multiplicity"])

    def assert_fiber_matches(self, result, case):
        counts = case["expected_counts"]
        self.assertEqual(result["total"], counts["distinct_equilibria"])
        self.assertEqual(result["class_counts"], {
            "attracting": counts["attracting"],
            "repelling": counts["repelling"],
            "inconclusive": counts["linear_test_inconclusive"],
        })
        self.assertIs(result["selected"], case["expected_region_membership"])
        actual_q = exact.deserialize_sample([result["parameter"]])[0]
        self.assert_exact_scalar(actual_q, case["q"])
        self.assertEqual(exact.ra_sgn(discriminant(actual_q) -
                                    Fraction(case["expected_discriminant"])), 0)
        states = list(result["section_states"])
        states.sort(key=cmp_to_key(lambda first, second:
                    compare_serialized(first["source"]["c"], second["source"]["c"])))
        roots = case["equilibria_in_increasing_c_order"]
        self.assertEqual(len(states), len(roots))
        for state, expected_root in zip(states, roots):
            self.assert_state_matches(state, case, expected_root)


class EquilibriumTests(ExactAssertions, unittest.TestCase):
    def test_endpoint_descriptors_use_primitive_polynomial_and_disjoint_isolators(self):
        lower = scalar_descriptor(CASES["q_lower_endpoint"]["q"])
        upper = scalar_descriptor(CASES["q_upper_endpoint"]["q"])
        for descriptor in (lower, upper):
            self.assertEqual(descriptor["defining_polynomial"], ["968", "-324", "27"])
        self.assertEqual(lower["isolating_interval"], ["5", "6"])
        self.assertEqual(upper["isolating_interval"], ["6", "7"])
        q_minus, q_plus = exact.deserialize_sample([lower, upper])
        self.assertEqual(exact.ra_sgn(discriminant(q_minus)), 0)
        self.assertEqual(exact.ra_sgn(discriminant(q_plus)), 0)
        self.assertLess(exact.ra_sgn(q_minus - 6), 0)
        self.assertGreater(exact.ra_sgn(q_plus - 6), 0)

    def test_empty_assignment_is_rejected(self):
        request = copy.deepcopy(REQUEST)
        request["edits"].append({"id": "empty_assignment", "kind": "assign", "values": {}})
        with self.assertRaisesRegex(ValueError, "nonempty"):
            engine.synthesize(request)


class IndependentSynthesisTests(ExactAssertions, unittest.TestCase):
    def test_complete_generated_parameter_partition_matches_exact_region(self):
        """All discriminant zeros are partition boundaries, so cellwise signs
        establish equality on the whole window, including both endpoints.
        The full atlas certificate is also checked by the compilation tests.
        """
        atlas = build_atlas()
        self.assertEqual(atlas["verdict"]["status"], "FIBER_COUNTS")
        self.assertEqual(atlas["problem"]["variables"], ["q", "c"])
        self.assertTrue(atlas["charts"])
        cells = {cell["id"]: cell for cell in atlas["cad"]["cells"]}
        rows = atlas["fiber_rows"]
        expected_base_ids = set()
        for base in cells.values():
            if base["level"] == 1:
                q = exact.deserialize_sample(base["sample"])[0]
                if exact.ra_sgn(q) >= 0 and exact.ra_sgn(q - 12) <= 0:
                    expected_base_ids.add(base["id"])
        self.assertEqual({row["parameter_cell"] for row in rows}, expected_base_ids)
        self.assertEqual(len(rows), len(expected_base_ids))
        zeros, boundaries = [], set()
        for row in rows:
            q = exact.deserialize_sample([row["sample"]])[0]
            sign = exact.ra_sgn(discriminant(q))
            counts = ({"attracting": 2, "repelling": 1, "inconclusive": 0} if sign > 0
                      else {"attracting": 1, "repelling": 0, "inconclusive": 1} if sign == 0
                      else {"attracting": 1, "repelling": 0, "inconclusive": 0})
            self.assertEqual(row["class_counts"], counts)
            self.assertEqual(row["total"], sum(counts.values()))
            self.assertIs(row["selected"], sign > 0)
            if sign == 0:
                self.assertEqual(cells[row["parameter_cell"]]["kind"], "section")
                zeros.append(q)
            for bound in (0, 12):
                if exact.ra_sgn(q - bound) == 0:
                    self.assertEqual(cells[row["parameter_cell"]]["kind"], "section")
                    boundaries.add(bound)
        self.assertEqual(boundaries, {0, 12})
        self.assertEqual(len(zeros), 2)
        zeros.sort(key=cmp_to_key(lambda a, b:
                   compare_serialized(exact.ra_serialize(a), exact.ra_serialize(b))))
        self.assert_exact_scalar(zeros[0], CASES["q_lower_endpoint"]["q"])
        self.assert_exact_scalar(zeros[1], CASES["q_upper_endpoint"]["q"])


class IndependentRuntimeTests(ExactAssertions, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from compiler import compile_program
        from runtime import Session
        cls.atlas = build_atlas()
        cls.program = compile_program(copy.deepcopy(REQUEST), cls.atlas)
        cls.session = Session(copy.deepcopy(REQUEST), cls.program)

    def reset(self):
        return self.session.set_state(REQUEST["initial"])

    def test_required_rational_fibers_match_expected_counts(self):
        for case in EXPECTED["required_cases"]:
            if case["q"]["type"] == "rational":
                with self.subTest(case=case["id"]):
                    result = self.session.fiber_at(scalar_descriptor(case["q"]))
                    self.assert_fiber_matches(result, case)

    def test_exact_algebraic_endpoint_fibers_exclude_both_endpoints(self):
        for name in ("q_lower_endpoint", "q_upper_endpoint"):
            with self.subTest(case=name):
                case = CASES[name]
                self.assert_fiber_matches(self.session.fiber_at(scalar_descriptor(case["q"])), case)

    def test_endpoint_equilibrium_evidence_reports_exact_multiplicities(self):
        from geometry import root_evidence
        problem = self.atlas["problem"]
        model_index = problem["source"]["args"][0]["poly"]
        model = problem["polynomials"][model_index]
        for name in ("q_lower_endpoint", "q_upper_endpoint"):
            case = CASES[name]
            result = self.session.fiber_at(scalar_descriptor(case["q"]))
            state = result["section_states"][0]["source"]
            q, c = decode_record(state)
            evidence = root_evidence(model, ["q", "c"], [q, c])
            self.assertEqual([root["multiplicity"] for root in evidence["roots"]],
                             [root["multiplicity"] for root in case["equilibria_in_increasing_c_order"]])
            self.assertEqual(evidence["sign"], 0)

    def test_partial_edits_start_from_initial_and_report_every_completion(self):
        compiled = {edit["id"]: edit for edit in self.program["edits"]}
        for expected_edit in EXPECTED["required_edit_results"]:
            with self.subTest(edit=expected_edit["id"]):
                before = self.reset()
                count = expected_edit["completion_count"]
                self.assertEqual(compiled[expected_edit["id"]]["completion"]["cardinality"], count)
                result = self.session.edit(expected_edit["id"])
                self.assert_records_equal(result["before"]["source"], REQUEST["initial"])
                if count == 0:
                    self.assertEqual(result["status"], "OUTSIDE_EDIT_DOMAIN")
                    self.assertEqual(result["candidates"], [])
                    self.assert_records_equal(self.session.snapshot()["source"], before["source"])
                elif count > 1:
                    self.assertEqual(result["status"], "AMBIGUOUS")
                    self.assertEqual(result["cardinality"], count)
                    self.assertEqual(len(result["candidates"]), count)
                    self.assert_records_equal(self.session.snapshot()["source"], before["source"])
                    for candidate, root in zip(result["candidates"], CASES["q_25_over_4"]["equilibria_in_increasing_c_order"]):
                        q, c = self.assert_admitted(candidate["source"])
                        self.assertEqual(exact.ra_sgn(q - Fraction(25, 4)), 0)
                        self.assert_exact_scalar(c, root["c"])
                else:
                    self.assertEqual(result["status"], "APPLIED")
                    self.assertTrue(result["commutes"])
                    self.assertTrue(result["relation_deterministic"])
                    source = result["after"]["source"]
                    self.assert_admitted(source)
                    if "exact_completion" in expected_edit:
                        self.assert_records_equal(source, expected_edit["exact_completion"])
                    else:
                        case = CASES[expected_edit["expected_case_ref"]]
                        self.assert_state_matches({"source": source, "classifications": result["after"]["classification"]},
                                                  case, case["equilibria_in_increasing_c_order"][0])

    def test_each_explicit_choice_is_carried_through_the_actual_chart(self):
        self.reset()
        ambiguous = self.session.edit("feed_within_coexistence")
        self.assertEqual(ambiguous["status"], "AMBIGUOUS")
        for index, candidate in enumerate(ambiguous["candidates"]):
            with self.subTest(choice=index):
                self.reset()
                result = self.session.edit("feed_within_coexistence", choice=index)
                self.assertEqual(result["status"], "APPLIED")
                self.assertFalse(result["relation_deterministic"])
                self.assertTrue(result["commutes"])
                self.assert_records_equal(result["after"]["source"], candidate["source"])
                self.assert_records_equal(result["paths"]["selected_target_witness"], candidate["source"])
                restored = self.session.set_chart(result["after"]["location"])
                self.assert_records_equal(restored["source"], candidate["source"])

    def test_explicit_witness_is_carried_and_invalid_witness_is_rejected(self):
        self.reset()
        ambiguous = self.session.edit("feed_within_coexistence")
        chosen = ambiguous["candidates"][2]["source"]
        self.reset()
        applied = self.session.edit("feed_within_coexistence", witness=chosen)
        self.assertEqual(applied["status"], "APPLIED")
        self.assert_records_equal(applied["after"]["source"], chosen)
        self.reset()
        with self.assertRaisesRegex(ValueError, "target assignment"):
            self.session.edit("feed_within_coexistence", witness=REQUEST["initial"])
        self.assert_records_equal(self.session.snapshot()["source"], REQUEST["initial"])


if __name__ == "__main__":
    unittest.main()
