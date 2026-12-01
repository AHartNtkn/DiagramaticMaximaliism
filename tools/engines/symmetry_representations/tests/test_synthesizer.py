"""Behavioral tests at the JSON command-line boundary."""
import copy
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PROGRAM = Path(__file__).resolve().parents[1] / "synthesizer.py"


def spec(roots=(), invariants=()):
    return dict(schema="q85-input-v1", roots=list(roots), invariants=list(invariants))


def root(cartan, weights=(), tensors=()):
    return dict(id="renamed", cartan=cartan,
                weights=[dict(id=name, highest=highest) for name, highest in weights],
                tensors=[dict(id=name, left=left, right=right) for name, left, right in tensors])


def poly(*terms, name=None):
    out = {"terms": [dict(e=list(t[:-1]), c=t[-1]) for t in terms]}
    if name is not None:
        out["name"] = name
    return out


def rotations(quarter=False):
    if quarter:
        return dict(id="rotated", generators=[[[0,-1],[1,0]]], free=False,
                    polynomials=[poly((2,0,1),(0,2,1),name="a"),
                                 poly((4,0,1),(0,4,1),name="b"),
                                 poly((3,1,1),(1,3,-1),name="c")],
                    relations=[poly((4,0,0,1),(2,1,0,-3),(0,2,0,2),(0,0,2,2))],
                    parity_matrix=[[1,0],[0,-1]])
    return dict(id="rotated", generators=[[[-1,0],[0,-1]]], free=False,
                polynomials=[poly((2,0,1),name="u"),poly((0,2,1),name="w"),poly((1,1,1),name="v")],
                relations=[poly((1,1,0,-1),(0,0,2,1))], parity_matrix=[[1,0],[0,-1]])


class SynthesisTests(unittest.TestCase):
    def invoke(self, data, valid=True, raw=False):
        with tempfile.TemporaryDirectory() as directory:
            inp, out = (Path(directory)/name for name in ("spec.json", "cert.json"))
            inp.write_text(data if raw else json.dumps(data))
            run = subprocess.run([sys.executable, "-I", str(PROGRAM), str(inp), str(out)],
                                 capture_output=True, text=True, timeout=30)
            if valid:
                self.assertEqual(run.returncode, 0, run.stderr)
                result = json.loads(out.read_text())
                self.assertEqual(result["schema"], "q85-certificate-v1")
                digest = sha256(json.dumps(data, sort_keys=True, separators=(",",":")).encode()).hexdigest()
                self.assertEqual(result["input_sha256"], digest)
                return result
            self.assertNotEqual(run.returncode, 0)
            self.assertTrue(PROGRAM.is_file(), "missing synthesizer cannot reject a forgery")
            self.assertFalse(out.exists())

    def test_chambers_boundary_folds_and_orbits(self):
        systems = [([[2,-1],[-1,2]], 6, [6]), ([[2,-1],[-2,2]], 8, [4,4]),
                   ([[2,-1],[-3,2]], 12, [6,6])]
        for cartan, order, orbit_sizes in systems:
            r = self.invoke(spec([root(cartan)]))["roots"][0]
            self.assertEqual(len(r["group"]), order)
            self.assertEqual(r["coxeter"], [[1,order//2],[order//2,1]])
            self.assertEqual(sorted(len(o["roots"]) for o in r["root_orbits"]), orbit_sizes)
            self.assertEqual(len({tuple(g["signs"]) for g in r["group"]}), order)
            for g in r["group"]:
                self.assertEqual(g["signs"].count(-1), len(g["word"]))
                self.assertEqual(g["length"], len(g["word"]))
            self.assertEqual(sum(all(q == 0 for q in f["point"]) for f in r["folds"]), 1)
            for f in r["folds"]:
                p = list(map(Fraction, f["point"]))
                for i in reversed(f["word"]):
                    p = [sum(a*b for a,b in zip(row,p)) for row in r["reflections"][i]]
                self.assertEqual(p, list(map(Fraction, f["folded"])))
                self.assertGreaterEqual(min(p), 0)

    def test_adjoint_tensor_multiplicity_two_and_exhaustion(self):
        r = root([[2,-1],[-1,2]], [("X",[1,1])], [("square","X","X")])
        data = self.invoke(spec([r]))["roots"][0]
        w = data["weights"][0]
        self.assertEqual(w["dimension"], 8)
        self.assertEqual(len(w["orbit"]), 6)
        self.assertEqual(dict((tuple(x["weight"]),x["mult"]) for x in w["character"])[(0,0)], 2)
        self.assertEqual(len(w["shells"]), 2)
        self.assertEqual(w["polytope"]["vertices"], w["orbit"])
        facets = w["polytope"]["inequalities"]
        self.assertEqual(len(facets), 6)
        for h in facets:
            values = [sum(Fraction(a)*b for a,b in zip(h["normal"], v)) for v in w["orbit"]]
            self.assertEqual(max(values), Fraction(h["bound"]))
        t = data["tensors"][0]
        self.assertEqual(t["dimension"], 64)
        self.assertEqual({tuple(s["highest"]):s["multiplicity"] for s in t["summands"]},
                         {(2,2):1,(3,0):1,(0,3):1,(1,1):2,(0,0):1})
        self.assertEqual(t["peel"][-1]["remaining"], [])

    def test_spinor_square(self):
        r = root([[2,-1],[-2,2]], [("S",[0,1])], [("square","S","S")])
        t = self.invoke(spec([r]))["roots"][0]["tensors"][0]
        self.assertEqual(sorted((s["dimension"],s["multiplicity"]) for s in t["summands"]),
                         [(1,1),(5,1),(10,1)])

    def test_reflection_jacobian_and_hilbert_series(self):
        inv = dict(id="plane", generators=[[[1,0],[0,-1]],[[0,1],[1,0]]],
                   polynomials=[poly((2,0,1),(0,2,1),name="q"),poly((2,2,1),name="r")],
                   relations=[], free=True)
        i = self.invoke(spec(invariants=[inv]))["invariants"][0]
        self.assertEqual(i["jacobian"], poly((1,3,-4),(3,1,4)))
        self.assertEqual(i["reflection_count"], 4)
        self.assertEqual(i["hilbert"], i["molien"])
        self.assertEqual(i["molien"], dict(numerator=[1], denominator=[1,0,-1,0,-1,0,1]))

    def test_rotations_series_and_relations(self):
        for quarter, degrees, numerator, denominator in [
            (False, [2,2,2], [1,0,1], [1,0,-2,0,1]),
            (True, [2,4,4], [1,0,0,0,1], [1,0,-1,0,-1,0,1])]:
            i = self.invoke(spec(invariants=[rotations(quarter)]))["invariants"][0]
            self.assertEqual(i["degrees"], degrees)
            self.assertEqual(i["reflection_count"], 0)
            self.assertEqual(i["relation_degrees"], [2*degrees[-1]])
            self.assertEqual(i["hilbert"], dict(numerator=numerator, denominator=denominator))
            self.assertEqual(i["hilbert"], i["molien"])

    def test_rational_change_of_basis(self):
        inv = dict(id="rescaled", generators=[[[1,0],[0,-1]],[[0,"1/3"],[3,0]]],
                   polynomials=[poly((2,0,9),(0,2,1),name="q"),poly((2,2,9),name="r")],
                   relations=[], free=True)
        i = self.invoke(spec(invariants=[inv]))["invariants"][0]
        self.assertEqual(i["jacobian"], poly((1,3,-36),(3,1,324)))
        self.assertEqual(i["reflection_count"], 4)
        self.assertEqual(len(i["group"]), 8)

    def test_booleans_are_not_integral_weights_and_names_are_required(self):
        r = root([[2,-1],[-1,2]], [("x",[1,0]),("y",[True,0])])
        self.invoke(spec([r]), valid=False)
        for invalid_name in [None, 5]:
            i = rotations()
            if invalid_name is None:
                del i["polynomials"][1]["name"]
            else:
                i["polynomials"][1]["name"] = invalid_name
            self.invoke(spec(invariants=[i]), valid=False)

    def test_reject_unknown_fields_at_every_input_record(self):
        subject = spec([root([[2,-1],[-1,2]], [("f",[1,0])], [("t","f","f")])],
                       [rotations()])
        for path in [(), ("roots",0), ("roots",0,"weights",0), ("roots",0,"tensors",0),
                     ("invariants",0), ("invariants",0,"polynomials",0),
                     ("invariants",0,"relations",0), ("invariants",0,"polynomials",0,"terms",0)]:
            with self.subTest(path=path):
                altered = copy.deepcopy(subject)
                record = altered
                for key in path:
                    record = record[key]
                record["unexpected"] = 1
                self.invoke(altered, valid=False)

    def test_reject_zero_and_duplicate_monomials_and_display_names(self):
        for variant in ("review_example","zero_only","duplicate_nonzero","duplicate_name","not_array"):
            with self.subTest(variant=variant):
                inv = rotations()
                terms = inv["polynomials"][0]["terms"]
                if variant == "review_example":
                    terms.append({"e":[2,0],"c":0})
                elif variant == "zero_only":
                    terms.append({"e":[0,2],"c":0})
                elif variant == "duplicate_nonzero":
                    terms[:] = [{"e":[2,0],"c":2},{"e":[2,0],"c":-1}]
                elif variant == "duplicate_name":
                    inv["polynomials"][1]["name"] = inv["polynomials"][0]["name"]
                else:
                    inv = dict(id="plane", generators=[[[1,0],[0,-1]],[[0,1],[1,0]]],
                               polynomials=[poly((2,0,1),(0,2,1),name="q"),poly((2,2,1),name="r")],
                               relations={}, free=True)
                self.invoke(spec(invariants=[inv]), valid=False)

    def test_reject_duplicate_json_keys_at_any_depth(self):
        self.invoke('{"schema":"old","schema":"q85-input-v1","roots":[],"invariants":[]}',
                    valid=False, raw=True)
        payload = json.dumps(spec(invariants=[rotations()])).replace('"c": 1', '"c": 3, "c": 1', 1)
        self.invoke(payload, valid=False, raw=True)

    def test_reject_nonfree_label_on_redundant_quadratic_presentation(self):
        # A2 in the baseline fundamental coordinates. Write a redundant quadratic
        # presentation by using q, c^2, c for its basic quadratic and cubic q,c.
        inv = dict(id="regrouped", generators=[[[-1,0],[1,1]],[[1,1],[0,-1]]],
                   free=False, parity_matrix=[[-1,0],[0,-1]],
                   polynomials=[poly((2,0,1),(1,1,1),(0,2,1),name="q"),
                                poly((6,0,4),(5,1,12),(4,2,-3),(3,3,-26),
                                     (2,4,-3),(1,5,12),(0,6,4),name="c2"),
                                poly((3,0,2),(2,1,3),(1,2,-3),(0,3,-2),name="c")],
                   relations=[poly((0,1,0,-1),(0,0,2,1))])
        self.invoke(spec(invariants=[inv]), valid=False)

    def test_false_presentation_and_nonfinite_inputs(self):
        for quarter in [False, True]:
            fake = rotations(quarter)
            fake.update(polynomials=fake["polynomials"][:2], free=True, relations=[])
            self.invoke(spec(invariants=[fake]), valid=False)
        incorrect = rotations(True)
        incorrect["relations"][0]["terms"][-1]["c"] = 4
        self.invoke(spec(invariants=[incorrect]), valid=False)
        bad_parity = copy.deepcopy(rotations())
        bad_parity["parity_matrix"] = [[1,0],[0,1]]
        self.invoke(spec(invariants=[bad_parity]), valid=False)
        infinite = rotations()
        infinite["generators"] = [[[1,1],[0,1]]]
        self.invoke(spec(invariants=[infinite]), valid=False)
        self.invoke(spec([root([[2,-2],[-2,2]])]), valid=False)
        self.invoke(spec([root([[2,-1],[-1,2]], [("X",[-1,1])])]), valid=False)


if __name__ == "__main__":
    unittest.main()
