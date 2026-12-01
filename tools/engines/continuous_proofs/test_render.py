"""Renderer-only regression tests; numeric samples never establish proof claims."""

import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest


HERE = pathlib.Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("q57_render", HERE / "render.py")


class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = importlib.util.module_from_spec(SPEC)
        SPEC.loader.exec_module(cls.module)

    def test_expression_grammar_and_zero_extension(self):
        m = self.module
        self.assertEqual(m.number(m.expression("1/3 + 2/3"), {}), 1)
        self.assertEqual(m.number(m.expression("xlogx(x)"), {"x": 0}), 0)
        self.assertAlmostEqual(m.number(m.expression("sqrt(x**2)"), {"x": -3}), 3)
        for bad in ("__import__('os').system('id')", "x[0]", "lambda x: x", "a if b else c"):
            with self.assertRaises(ValueError):
                m.expression(bad)

    def test_probability_zero_support(self):
        m = self.module
        p = [0.5, 0, 0, 0, 0, 0, 0, 0.5]
        result = m.information(p, [2, 2, 2])
        self.assertAlmostEqual(result["mutual"], 1)
        self.assertAlmostEqual(result["conditional"], 0)
        self.assertEqual(result["q"], p)
        p = [0.25, 0, 0, 0.25, 0, 0.25, 0.25, 0]
        result = m.information(p, [2, 2, 2])
        self.assertAlmostEqual(result["mutual"], 0)
        self.assertAlmostEqual(result["conditional"], 1)
        self.assertGreaterEqual(result["conditional"] + 1e-12, result["hellinger"])

    def test_conic_svg_marks_open_endpoints_and_binds_data(self):
        m = self.module
        spec = {"schema": "cg/1", "name": "Unnamed quadratic", "states": ["a", "b", "h"], "parameters": [], "display": {}}
        rec = {"task": 0, "variables": ["a", "b"], "height": "h", "radicand": "a*b", "target": "(a+b)/2", "reduced": "m**2-d**2", "target_reduced": "m", "comparison": "-(a-b)**2/4", "comparison_reduced": "-d**2", "equality": "-(a-b)**2/4", "pullback": {"a": "m+d", "b": "m-d"}, "domain_pullback": ["m+d>0", "m-d>0"], "symmetric": {"A": "1", "B": "-1", "parameter_boundaries": ["1", "-1", "0", "0", "-1"], "normalized": "1-t", "t_domain": ["t>=0", "t<1"]}}
        cert = {"schema": "cg-proof/1", "quadratics": [rec], "probabilities": [], "flows": [], "algebraic": []}
        with tempfile.TemporaryDirectory() as td:
            paths = m.render(spec, cert, pathlib.Path(td))
            svg = pathlib.Path(td, "quadratic-1.svg").read_text()
            page = pathlib.Path(td, "index.html").read_text()
            self.assertIn("open endpoint", svg)
            self.assertIn("certificate_sha256", svg)
            self.assertIn("data-model", page)
            self.assertIn("quadratic-1.svg", [pathlib.Path(p).name for p in paths])
            self.assertNotIn("https://", page)

    def test_no_record_reports_unsupported(self):
        m = self.module
        with tempfile.TemporaryDirectory() as td:
            m.render({"name": "Unknown"}, {"quadratics": [], "probabilities": [], "flows": []}, pathlib.Path(td))
            text = pathlib.Path(td, "index.html").read_text()
            self.assertIn("No supported geometric record", text)

    def control(self, name):
        spec = json.loads((HERE / "specs" / (name + ".json")).read_text())
        cert = json.loads((HERE / "results" / name / "certificate.json").read_text())
        return spec, cert

    def test_weighted_tangent_equality_is_not_grid_dependent(self):
        m = self.module
        spec, cert = self.control("weighted")
        spec["display"]["parameters"]["w"] = "37/100"
        model = m.build_models(spec, cert)[0]
        data = m.conic_data(model, m.env_of(model))
        self.assertEqual(data["equality_roots"], [0.0])
        svg = m.quadratic_svg(model)
        self.assertIn('data-role="equality"', svg)
        axis = model["axes"]["conic"]
        px, py = m.xy(axis, 0.0, 1.0)
        self.assertIn(f'cx="{px:.10f}" cy="{py:.10f}"', svg)

    def test_biquadratic_near_separatrix_preserves_two_intervals(self):
        m = self.module
        spec, cert = self.control("quartic")
        model = next(x for x in m.build_models(spec, cert) if x["kind"] == "mechanical")
        level = m.mechanical_level(model, -1e-12)
        self.assertEqual(len(level["intervals"]), 2)
        self.assertEqual(len(level["roots"]), 4)
        self.assertNotIn(0.0, level["roots"])
        self.assertLess(level["intervals"][0][1], 0)
        self.assertGreater(level["intervals"][1][0], 0)
        paths = m.energy_paths(model["axes"]["phase"], model["potential_tree"], model["q"], m.env_of(model), -1e-12, level=level)
        self.assertEqual(paths.count("M"), 4)
        self.assertEqual(len(m.mechanical_level(model, 0)["intervals"]), 1)
        self.assertEqual(m.mechanical_level(model, -.250000000001)["intervals"], [])
        minimum = m.mechanical_level(model, -.25)
        self.assertEqual(minimum["intervals"], [[-1.0, -1.0], [1.0, 1.0]])

    def test_conic_preserves_metric_and_included_real_boundary(self):
        m = self.module
        spec, cert = self.control("quadratic")
        model = m.build_models(spec, cert)[0]
        m.quadratic_svg(model)
        a = model["axes"]["conic"]
        self.assertAlmostEqual(a["w"] / (a["xr"][1]-a["xr"][0]), a["h"] / (a["yr"][1]-a["yr"][0]))
        spec["display"]["parameters"] = {"alpha": "1/8", "beta": "-3/4"}
        model = m.build_models(spec, cert)[0]
        svg = m.quadratic_svg(model)
        self.assertEqual(svg.count('data-role="included radicand-zero"'), 2)

    def test_one_dimensional_ast_shape_has_two_linked_graphs(self):
        # A renderer shape unit, not a fourth continuous-system development
        # fixture: no raw specification, domains, or task grammar are supplied.
        m = self.module
        rec = {"states": ["x"], "field": "formal", "scalar": "x", "vector": ["1"], "equilibria": []}
        model = m.build_models({}, {"flows": [rec]})[0]
        self.assertEqual(model["kind"], "univariate")
        svg = m.make_svg(model)
        self.assertIn('data-axis="derivative"', svg)
        self.assertIn('data-axis="scalar"', svg)
        self.assertEqual(model["axes"]["derivative"]["xr"], model["axes"]["scalar"]["xr"])

    def test_certified_basin_enclosure_is_separate_from_old_level(self):
        m = self.module
        spec, cert = self.control("quartic")
        model = next(x for x in m.build_models(spec, cert) if x["kind"] == "mechanical")
        if not any(r["mechanical"].get("basin_tube") for r in model["records"]):
            self.skipTest("No basin certificate supplied")
        self.assertEqual(m.basin_geometry(model, 0), "")
        index = next(i for i, r in enumerate(model["records"]) if r["mechanical"].get("basin_tube"))
        markup = m.basin_geometry(model, index)
        self.assertEqual(markup.count('data-role="certified stable-branch enclosure"'), 2)
        self.assertEqual(markup.count('data-role="certified sublevel basin subset"'), 2)
        self.assertIn('data-role="exact stable tangent"', markup)

    @unittest.skipUnless(shutil.which("node"), "Node is optional for client-script regression checks")
    def test_client_script_and_python_geometry_agree(self):
        m = self.module
        harness = r'''
const assert=require('node:assert/strict');
class E {constructor(){this.innerHTML='';this.textContent='';this.classList={toggle(){},add(){}};}setAttribute(){}addEventListener(){}}
class Card extends E {constructor(id){super();this.id=id;this.layers=new Map();}querySelector(q){if(q==='svg'||q==='.legal'||q.includes('data-layer')||q.includes('data-axis')||q.includes('data-readout')||q.includes('clipPath')){if(!this.layers.has(q))this.layers.set(q,new E());return this.layers.get(q);}return null;}querySelectorAll(){return[];}}
const elements=new Map(DATA.map(m=>[m.id,new Card(m.id)]));
global.window=global;global.document={getElementById(id){return id==='q57-data'?{textContent:JSON.stringify(DATA)}:elements.get(id);}};
'''
        for name in ("weighted", "probability", "quartic"):
            spec, cert = self.control(name)
            with tempfile.TemporaryDirectory() as td:
                m.render(spec, cert, pathlib.Path(td))
                page = pathlib.Path(td, "index.html").read_text()
                data = re.search(r'<script id="q57-data" type="application/json">(.*?)</script>', page, re.S).group(1)
                checks = r'''
Q57.refresh();
for(let i=0;i<Q57.models.length;i++){
 const m=Q57.models[i],s=Q57.states[i];
 if(m.kind==='quadratic'&&m.mode==='variance'){
  m.parameters.find(p=>p.name==='w').value=.37;Q57.refresh();
  assert.deepEqual(Q57.quadRoots(m.equality_coefficients,{w:.37,s:1}).roots,[0]);
  assert.match(elements.get(m.id).querySelector('[data-layer="geometry-conic"]').innerHTML,/data-role="equality"/);
 }
 if(m.kind==='mechanical'){
  const e=Object.fromEntries(m.parameters.map(p=>[p.name,p.value])),g=Q57.levelGeometry(m,e,-1e-12);
  assert.equal(g.intervals.length,2);assert.equal(g.roots.length,4);assert(!g.roots.includes(0));
  s.energy=-1e-12;s.field=Math.min(1,m.records.length-1);Q57.refresh();
  assert.match(elements.get(m.id).querySelector('[data-layer="topology"]').innerHTML,/2 level components/);
 }
 if(m.kind==='probability'){
  const f=Q57.information([.25,0,0,.25,0,.25,.25,0],[2,2,2]);
  assert.equal(f.mutual,0);assert.equal(f.conditional,1);
 }
}
'''
                result = subprocess.run([shutil.which("node"), "-"], input="const DATA="+data+";\n"+harness+m.SCRIPT+checks, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, msg=f"{name}: {result.stderr}")


if __name__ == "__main__":
    unittest.main()
