import importlib.util
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def parabola(claim=None):
    return {
        "format": "root-proof/1", "name": "shifted parabola",
        "variables": ["x", "y"], "units": {"x": "1", "y": "1"},
        "window": {"x": ["0", "2"], "y": ["0", "5"]},
        "model": {"=": "y-(x-1)**2-2"},
        "hypotheses": {"true": True},
        "task": {"kind": "prove", "claim": claim or {">=": "y-2"}},
        "edits": [{"id": "increment", "kind": "map", "updates": {
            "x": "x+1/4", "y": "(x+1/4-1)**2+2"}}],
        "initial": {"x": "3/4", "y": "33/16"}
    }


class PipelineTests(unittest.TestCase):
    def modules(self):
        for name in ["contract", "engine", "checker", "compiler", "runtime"]:
            self.assertIsNotNone(importlib.util.find_spec(name), name + " is not implemented")
        import engine, checker, compiler, runtime
        return engine, checker, compiler, runtime

    def build(self, request=None):
        e, c, compiler, r = self.modules()
        request = request or parabola()
        atlas = e.synthesize(request)
        self.assertTrue(c.check_atlas(request, atlas)["valid"])
        program = compiler.compile_program(request, atlas)
        self.assertTrue(c.check_program(request, program)["valid"])
        return request, atlas, program, r

    def test_uniform_claim_and_exact_edit_consume_the_atlas(self):
        request, atlas, program, runtime = self.build()
        self.assertEqual(atlas["verdict"]["status"], "PROVED")
        session = runtime.Session(request, program)
        before = session.set_state({"x": "3/4", "y": "33/16"})
        result = session.edit("increment")
        self.assertEqual(result["status"], "APPLIED")
        self.assertEqual(result["after"]["source"], {"x": "1", "y": "2"})
        self.assertTrue(result["commutes"])
        self.assertTrue(before["evidence"])

    def test_invalid_uniform_claim_has_exact_counterexample(self):
        _, atlas, _, _ = self.build(parabola({">": "y-2"}))
        self.assertEqual(atlas["verdict"]["status"], "DISPROVED")
        self.assertIsNotNone(atlas["verdict"]["counterexample"])

    def test_coverage_mutation_rejected(self):
        request, atlas, _, _ = self.build()
        import checker
        bad = json.loads(json.dumps(atlas))
        bad["charts"].pop()
        with self.assertRaises(ValueError):
            checker.check_atlas(request, bad)

    def test_lost_witness_rejected(self):
        request, atlas, _, _ = self.build()
        import checker
        bad = json.loads(json.dumps(atlas))
        bad["views"]["normalized"]["axes"].pop()
        with self.assertRaises(ValueError):
            checker.check_atlas(request, bad)

    def test_changed_source_domain_rejected(self):
        request, atlas, _, _ = self.build()
        import checker
        request["window"]["x"][1] = "3"
        with self.assertRaises(ValueError):
            checker.check_atlas(request, atlas)

    def test_reflection_has_the_actual_reversed_rescaled_window(self):
        request, atlas, program, runtime = self.build()
        axes = atlas["views"]["reverse_double"]["axes"]
        xaxis = next(a for a in axes if a["source"] == "x")
        self.assertEqual(xaxis["image_window"], ["-4", "0"])
        session = runtime.Session(request, program, view="reverse_double")
        snap = session.set_state({"x": "3/4", "y": "33/16"})
        self.assertEqual(snap["view_coordinates"]["z_x"], "-3/2")
        result = session.edit("increment")
        self.assertEqual(result["after"]["view_coordinates"]["z_x"], "-2")
        self.assertTrue(result["commutes"])

    def test_legal_edit_can_leave_hypotheses(self):
        req = parabola()
        req.update(name="two branches", window={"x": ["-2", "2"], "y": ["-3", "3"]},
                   model={"=": "y**2-(x**2-1)**2"},
                   hypotheses={">=": "y"},
                   task={"kind": "prove", "claim": {">=": "y-x**2+1"}},
                   edits=[{"id": "flip", "kind": "map", "updates": {"x": "x", "y": "-y"}}],
                   initial={"x": "2", "y": "3"})
        _, atlas, program, runtime = self.build(req)
        self.assertEqual(atlas["verdict"]["status"], "PROVED")
        session = runtime.Session(req, program)
        session.set_state(req["initial"])
        result = session.edit("flip")
        self.assertFalse(result["after"]["current_hypotheses"])
        self.assertFalse(result["after"]["current_claim"])
        self.assertEqual(result["after"]["theorem_status"], "PROVED")

    def test_unsafe_polynomial_expression_rejected(self):
        self.modules()
        import engine
        req = parabola()
        req["model"] = {"=": "__import__('os').system('false')"}
        with self.assertRaises(ValueError):
            engine.synthesize(req)


if __name__ == "__main__":
    unittest.main()
