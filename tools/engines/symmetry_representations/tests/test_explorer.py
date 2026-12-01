"""Compiler binding and exact JavaScript semantic regressions."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

builder = module("q85_builder_tests", ROOT / "build_explorer.py")
synth = module("q85_synth_for_ui", ROOT / "synthesizer.py")

class ExplorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads((ROOT / "fixtures/baseline.json").read_text())
        cls.cert = synth.synthesize(cls.spec)

    def compile(self, folder, spec, cert):
        folder = Path(folder)
        i, c, h = folder / "spec.json", folder / "cert.json", folder / "explorer.html"
        i.write_text(json.dumps(spec))
        c.write_text(json.dumps(cert))
        builder.compile_explorer([(i, c)], h)
        return h

    def js(self, file, expression):
        program = r"""
const fs=require('fs'),vm=require('vm');
const html=fs.readFileSync(process.argv[1],'utf8');
const data=JSON.parse(html.match(/<script id="q85-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const code=html.match(/<script id="q85-code">([\s\S]*?)<\/script>/)[1];
const ctx={};vm.createContext(ctx);vm.runInContext(code,ctx);const E=ctx.Q85;
console.log(JSON.stringify(EXPRESSION));
""".replace("EXPRESSION", expression)
        p = subprocess.run(["node", "-e", program, str(file)], text=True, capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def test_compiler_rejects_stale_source(self):
        spec = copy.deepcopy(self.spec)
        spec["invariants"][1]["polynomials"][2]["terms"][0]["c"] = 2
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                self.compile(tmp, spec, self.cert)

    def test_large_integer_coefficient_survives_json(self):
        inv = copy.deepcopy(self.spec["invariants"][1])
        scale = 2**53 + 1
        inv["polynomials"][2]["terms"][0]["c"] = scale
        inv["relations"][0]["terms"][0]["c"] = scale**2
        spec = {"schema": "q85-input-v1", "roots": [], "invariants": [inv]}
        cert = synth.synthesize(spec)
        with tempfile.TemporaryDirectory() as tmp:
            path = self.compile(tmp, spec, cert)
            state = self.js(path, "E.invariantState(data.invariants[0],[1,1])")
            self.assertEqual(state["values"], ["1", "1", str(scale)])
            self.assertEqual(state["relations"], ["0"])

    def test_large_multiplicity_sum_is_exact(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.compile(tmp, self.spec, self.cert)
            state = self.js(path, "E.weightState({character:[{weight:[0],mult:'9007199254740993'},{weight:[1],mult:1}],orbit:[]})")
            self.assertEqual(state["dimension"], "9007199254740994")

    def test_very_large_exact_coefficients_suppress_numeric_mesh(self):
        inv = copy.deepcopy(self.spec["invariants"][1])
        scale = 10**2000 + 1
        inv["polynomials"][2]["terms"][0]["c"] = scale
        inv["relations"][0]["terms"][0]["c"] = scale**2
        spec = {"schema": "q85-input-v1", "roots": self.spec["roots"], "invariants": [inv]}
        cert = synth.synthesize(spec)
        with tempfile.TemporaryDirectory() as tmp:
            path = self.compile(tmp, spec, cert)
            state = self.js(path, "E.invariantState(data.invariants[0],[1,1])")
            self.assertEqual(state["values"][-1], str(scale))
            self.assertEqual(state["relations"], ["0"])
            p = subprocess.run(["node", str(ROOT / "tests/node_tests.js"), str(path)], text=True, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)

    def test_metadata_cannot_end_the_data_script(self):
        spec = copy.deepcopy(self.spec)
        name = '</script><img src=x onerror=alert(1)>@@Q85_CODE@@'
        spec["roots"][0]["id"] = name
        cert = synth.synthesize(spec)
        with tempfile.TemporaryDirectory() as tmp:
            path = self.compile(tmp, spec, cert)
            self.assertEqual(path.read_text().count("</script>"), 2)
            self.assertEqual(self.js(path, "data.roots[0].id"), name)

    def test_rank_one_events_and_geometry(self):
        fixture = module("q85_independent_fixture", ROOT / "tests/test_checker.py")
        spec, cert = fixture.fixture()
        with tempfile.TemporaryDirectory() as tmp:
            path = self.compile(tmp, spec, cert)
            p = subprocess.run(["node", str(ROOT / "tests/node_tests.js"), str(path)], text=True, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)

if __name__ == "__main__":
    unittest.main()

