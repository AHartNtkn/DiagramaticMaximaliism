import copy
from fractions import Fraction
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests import test_pipeline as pipeline


class SemanticsTests(unittest.TestCase):
    modules = pipeline.PipelineTests.modules
    build = pipeline.PipelineTests.build
    def test_circle_gets_generated_branch_charts_and_rotation(self):
        request = {"format": "root-proof/1", "name": "unit circle", "variables": ["x", "y"],
                   "units": {"x": "1", "y": "1"}, "window": {"x": ["-2", "2"], "y": ["-2", "2"]},
                   "model": {"=": "x*x+y*y-1"}, "task": {"kind": "prove", "claim": {">=": "1-x*x"}},
                   "edits": [{"id": "rotate", "kind": "map", "updates": {"x": "-y", "y": "x"}}],
                   "initial": {"x": "3/5", "y": "4/5"}}
        _, atlas, program, runtime = self.build(request)
        self.assertEqual(atlas["verdict"]["status"], "PROVED")
        self.assertTrue(any(len(c["parameters"]) == 0 for c in atlas["charts"]))
        self.assertTrue(any(len(c["parameters"]) == 1 for c in atlas["charts"]))
        session = runtime.Session(request, program)
        session.set_state(request["initial"])
        result = session.edit("rotate")
        self.assertEqual(result["after"]["source"], {"x": "-4/5", "y": "3/5"})
        self.assertTrue(result["commutes"])

    def test_loss_only_equal_states_have_unequal_edited_losses(self):
        request, _, program, runtime = self.build()
        session = runtime.Session(request, program)
        a = session.set_state({"x": "3/4", "y": "33/16"})
        out_a = session.edit("increment")["after"]
        b = session.set_state({"x": "5/4", "y": "33/16"})
        out_b = session.edit("increment")["after"]
        self.assertEqual(a["source"]["y"], b["source"]["y"])
        self.assertEqual(out_a["source"]["y"], "2")
        self.assertEqual(out_b["source"]["y"], "9/4")
        self.assertNotEqual(a["location"], b["location"])

    def test_task_value_uses_actual_state_not_cell_sample(self):
        request = {"format": "root-proof/1", "name": "square value", "variables": ["x", "y"],
                   "units": {"x": "1", "y": "1"}, "window": {"x": ["0", "1"], "y": ["0", "1"]},
                   "model": {"=": "y-x*x"}, "task": {"kind": "value", "expression": "y"}, "edits": []}
        _, _, program, runtime = self.build(request)
        session = runtime.Session(request, program)
        first = session.set_state({"x": "1/4", "y": "1/16"})
        second = session.set_state({"x": "1/2", "y": "1/4"})
        self.assertEqual(first["chart_id"], second["chart_id"])
        self.assertEqual(first["value"], "1/16")
        self.assertEqual(second["value"], "1/4")
        self.assertNotEqual(first["location"]["parameters"], second["location"]["parameters"])

    def test_changed_compiled_map_is_rejected(self):
        request, _, program, _ = self.build()
        import checker
        bad = copy.deepcopy(program)
        bad["edits"][0]["display_updates"]["normalized"][0] = [["0", 0, 0]]
        with self.assertRaises(ValueError):
            checker.check_program(request, bad)

    def test_changed_sturm_coverage_is_rejected(self):
        request, atlas, _, _ = self.build()
        import checker
        bad = copy.deepcopy(atlas)
        bad["cad"]["cells"][0]["stack_certificate"]["isolators"].pop()
        with self.assertRaises(ValueError):
            checker.check_atlas(request, bad)

    def test_local_strict_proofs_cannot_omit_the_counterexample_chart(self):
        request, atlas, _, _ = self.build(pipeline.parabola({">": "y-2"}))
        import checker
        bad = copy.deepcopy(atlas)
        omitted = {r["chart_id"] for r in bad["inference"] if r["hypotheses"] and not r["claim"]}
        self.assertTrue(omitted)
        bad["charts"] = [c for c in bad["charts"] if c["id"] not in omitted]
        bad["inference"] = [r for r in bad["inference"] if r["chart_id"] not in omitted]
        self.assertTrue(all(r["claim"] for r in bad["inference"]))
        bad["verdict"] = {"status": "PROVED", "nonvacuous": True, "counterexample": None}
        with self.assertRaises(ValueError):
            checker.check_atlas(request, bad)

    def test_dropping_a_free_chart_parameter_is_rejected(self):
        request, atlas, _, _ = self.build()
        import checker
        bad = copy.deepcopy(atlas)
        chart = next(c for c in bad["charts"] if c["parameters"])
        chart["parameters"].pop()
        with self.assertRaises(ValueError):
            checker.check_atlas(request, bad)

    def test_incomplete_state_does_not_silently_pick_a_branch(self):
        request, _, program, runtime = self.build()
        with self.assertRaises(ValueError):
            runtime.Session(request, program).set_state({"y": "33/16"})

    def test_map_leaving_source_is_exactly_disabled(self):
        request, _, program, runtime = self.build()
        session = runtime.Session(request, program)
        session.set_state({"x": "2", "y": "3"})
        result = session.edit("increment")
        self.assertEqual(result["status"], "OUTSIDE_EDIT_DOMAIN")
        self.assertEqual(session.snapshot()["source"], {"x": "2", "y": "3"})

    def test_root_parity_counts_roots_outside_the_visible_window(self):
        self.modules()
        from contract import parse_poly, pjson
        from geometry import root_evidence
        e = root_evidence(pjson(parse_poly("(x-10)*(x+2)**2", ["x"])), ["x"], [Fraction(0)])
        self.assertEqual(e["sign"], -1)
        self.assertEqual(e["odd_crossings"], 1)
        self.assertEqual(sorted(r["multiplicity"] for r in e["roots"]), [1, 2])
        self.assertEqual(e["sturm_variations"][0]-e["sturm_variations"][1], 2)

    def test_zero_polynomial_uses_its_separate_rule(self):
        self.modules()
        from geometry import root_evidence
        e = root_evidence([], ["x"], [Fraction(0)])
        self.assertTrue(e["zero_polynomial"])
        self.assertEqual(e["sign"], 0)

    def test_drawing_approximation_does_not_overflow_exact_rationals(self):
        self.modules()
        import math
        from geometry import approximation
        self.assertTrue(math.isfinite(approximation(Fraction(10**1000))))
        self.assertTrue(math.isfinite(approximation(Fraction(-10**1000))))

    def test_valid_changed_producer_view_is_actually_consumed(self):
        request, atlas, _, _ = self.build()
        import compiler, runtime, checker
        # A semantically valid new producer view must change consumer coordinates.
        changed = copy.deepcopy(atlas)
        axis = next(a for a in changed["views"]["normalized"]["axes"] if a["source"] == "x")
        axis.update(scale="3", offset="5", image_window=["5", "11"])
        checker.check_atlas(request, changed)
        program = compiler.compile_program(request, changed)
        session = runtime.Session(request, program)
        snap = session.set_state({"x": "3/4", "y": "33/16"})
        self.assertEqual(snap["view_coordinates"]["z_x"], "29/4")
        result = session.edit("increment")
        self.assertEqual(result["after"]["view_coordinates"]["z_x"], "8")
        self.assertTrue(result["commutes"])

    def test_session_owns_the_checked_program_snapshot(self):
        request, _, program, runtime = self.build()
        session = runtime.Session(request, program)
        session.set_state({"x": "3/4", "y": "33/16"})
        # Mutating the caller's dictionaries after validation must not change the session's contract.
        program["edits"][0]["images"][0] = [["2", 0, 0]]
        request["window"]["x"] = ["0", "100"]
        result = session.edit("increment")
        self.assertEqual(result["status"], "APPLIED")
        self.assertEqual(result["after"]["source"], {"x": "1", "y": "2"})

    def test_default_cli_does_not_add_unlisted_state_edits(self):
        request, _, program, runtime = self.build()
        from interact import execute
        session = runtime.Session(request, program)
        execute(session, {"op": "state", "values": {"x": "3/4", "y": "33/16"}})
        with self.assertRaises(ValueError):
            execute(session, {"op": "state", "values": {"x": "1", "y": "2"}})
        result = execute(session, {"op": "state", "values": {"x": "1", "y": "2"}}, inspect=True)
        self.assertEqual(result["source"], {"x": "1", "y": "2"})

    def test_mutating_a_fibre_observation_cannot_change_later_counts(self):
        request = {"format": "root-proof/1", "variables": ["x", "y"],
                   "units": {"x": "1", "y": "1"},
                   "window": {"x": ["0", "1"], "y": ["-1", "1"]},
                   "model": {"=": "y*y-1"},
                   "task": {"kind": "fiber_count", "parameter": "x",
                            "classifiers": {"all": {"true": True}}}, "edits": []}
        _, _, program, runtime = self.build(request)
        session = runtime.Session(request, program)
        observation = session.fiber_at("1/2")
        self.assertEqual(observation["class_counts"], {"all": 2})
        observation["class_counts"]["all"] = 999
        self.assertEqual(session.fiber_at("1/2")["class_counts"], {"all": 2})

    def test_mutating_ambiguous_candidates_cannot_change_the_checked_completions(self):
        request = {"format": "root-proof/1", "variables": ["x", "y"],
                   "units": {"x": "1", "y": "1"},
                   "window": {"x": ["0", "1"], "y": ["-2", "2"]},
                   "model": {"or": [{"=": "y"}, {"=": "y*y-2"}]},
                   "task": {"kind": "prove", "claim": {">=": "4-y*y"}},
                   "edits": [{"id": "select_x", "kind": "assign", "values": {"x": "1/2"}}]}
        _, _, program, runtime = self.build(request)
        session = runtime.Session(request, program)
        session.set_state({"x": "0", "y": "0"})
        observation = session.edit("select_x")
        self.assertEqual(observation["status"], "AMBIGUOUS")
        original = copy.deepcopy(observation["candidates"])
        candidate = next(c for c in observation["candidates"] if isinstance(c["source"]["y"], dict))
        candidate["source"]["y"]["defining_polynomial"] = ["0", "1"]
        self.assertEqual(session.edit("select_x")["candidates"], original)

    def test_algebraic_chart_roots_preserve_the_full_input_field(self):
        request = {"format": "root-proof/1", "variables": ["x", "y"],
                   "units": {"x": "1", "y": "1"},
                   "window": {"x": ["-3", "3"], "y": ["-3", "3"]},
                   "model": {"true": True},
                   "task": {"kind": "prove", "claim": {"or": [{"=": "y-x"}, {">=": "y*y-3"}]}},
                   "edits": [{"id": "swap", "kind": "map", "updates": {"x": "y", "y": "x"}}]}
        _, _, program, runtime = self.build(request)
        def root(n):
            return {"type": "real_algebraic", "defining_polynomial": [str(-n), "0", "1"],
                    "isolating_interval": ["1", "3"], "expression": ["0", "1"], "squarefree": True}
        session = runtime.Session(request, program)
        before = session.set_state({"x": root(2), "y": root(5)})
        self.assertTrue(before["current_claim"])
        result = session.edit("swap")
        self.assertEqual(result["status"], "APPLIED")
        self.assertTrue(result["commutes"])
        self.assertFalse(result["after"]["current_claim"])


if __name__ == "__main__":
    unittest.main()
