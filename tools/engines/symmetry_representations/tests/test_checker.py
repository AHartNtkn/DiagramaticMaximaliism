"""Independent positive fixtures and certificate forgery controls."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PACKAGE = Path(__file__).resolve().parents[1]
MOD = importlib.util.spec_from_file_location("isolated_q85_checker", PACKAGE / "checker.py")
checker = importlib.util.module_from_spec(MOD)
MOD.loader.exec_module(checker)


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def terms(*pairs):
    return {"terms": [{"e": list(e), "c": c} for e, c in pairs]}


def fixture():
    char = [{"weight": [-1], "mult": 1}, {"weight": [1], "mult": 1}]
    root = {"id": "one", "cartan": [[2]], "weights": [{"id": "v", "highest": [1]}], "tensors": []}
    inv = {"id": "mirror", "generators": [[[-1]]], "polynomials": [{"name": "square", **terms(((2,), 1))}],
           "relations": [], "free": True}
    spec = {"schema": "q85-input-v1", "roots": [root], "invariants": [inv]}
    cert_root = {"id": "one", "cartan": [[2]], "symmetrizer": [1], "gram": [["1/2"]], "reflections": [[[-1]]],
                 "coxeter": [[1]], "group": [{"matrix": [[1]], "word": [], "length": 0, "signs": [1]},
                                              {"matrix": [[-1]], "word": [0], "length": 1, "signs": [-1]}],
                 "positive_roots": [{"root": [1], "weight": [2], "wall": [1], "norm2": 2}],
                 "root_orbits": [{"norm2": 2, "roots": [[-2], [2]]}],
                 "folds": [{"point": ["-1/2"], "folded": ["1/2"], "word": [0]},
                           {"point": [0], "folded": [0], "word": []},
                           {"point": ["1/2"], "folded": ["1/2"], "word": []}],
                 "weights": [{"id": "v", "highest": [1], "dimension": 2, "character": char, "dominant": char[1:],
                              "orbit": [[-1], [1]], "polytope": {"vertices": [[-1], [1]], "inequalities": [
                                  {"normal": ["-1/2"], "bound": "1/2"}, {"normal": ["1/2"], "bound": "1/2"}]},
                              "shells": [{"norm2": "1/2", "weights": [[-1], [1]]}]}], "tensors": []}
    series = {"numerator": [1], "denominator": [1, 0, -1]}
    cert_inv = {"id": "mirror", "group": [[[1]], [[-1]]], "degrees": [2], "relation_degrees": [], "free": True,
                "jacobian": terms(((1,), 2)), "molien": series, "hilbert": series, "relations": [], "reflection_count": 1}
    return spec, {"schema": "q85-certificate-v1", "input_sha256": digest(spec), "roots": [cert_root], "invariants": [cert_inv]}


class IndependentTests(unittest.TestCase):
    def test_small_complete_certificate(self):
        spec, cert = fixture()
        self.assertTrue(checker.verify(spec, cert)["valid"])

    def test_each_forgery_is_rejected(self):
        edits = [
            lambda c: c["roots"].clear(),
            lambda c: c["roots"][0]["group"].pop(),
            lambda c: c["roots"][0]["group"][0].update(length=False),
            lambda c: c["roots"][0]["group"][1].update(signs=[1]),
            lambda c: c["roots"][0].update(coxeter=[[2]]),
            lambda c: c["roots"][0]["folds"].pop(),
            lambda c: c["roots"][0]["folds"][0].update(word=[]),
            lambda c: c["roots"][0]["weights"][0]["character"][0].update(mult=2),
            lambda c: c["roots"][0]["weights"][0].update(orbit=[[1]]),
            lambda c: c["roots"][0]["positive_roots"][0].update(wall=[-1]),
            lambda c: c["invariants"][0]["group"].append([[1]]),
            lambda c: c["invariants"][0].update(jacobian=terms(((1,), -2))),
            lambda c: c["invariants"][0].update(molien={"numerator": [2], "denominator": [2, 0, -2]}),
            lambda c: c["invariants"][0].update(reflection_count=True),
            lambda c: c.update(input_sha256="0"*64),
        ]
        for index, edit in enumerate(edits):
            with self.subTest(edit=index):
                spec, cert = fixture()
                edit(cert)
                with self.assertRaises(ValueError):
                    checker.verify(spec, cert)

    def test_fold_word_with_cancelling_steps(self):
        spec, cert = fixture()
        cert["roots"][0]["folds"][0]["word"] = [0, 0, 0]
        with self.assertRaisesRegex(ValueError, "negative simple coordinate"):
            checker.verify(spec, cert)

    def test_characteristic_determinants_at_rational_points(self):
        # Exercise dimensions independently of the supplied finite-group fixtures.
        from fractions import Fraction
        for n in range(1, 6):
            matrix = tuple(tuple(Fraction((i+2*j)%5-2, i+j+1) for j in range(n)) for i in range(n))
            coeff = checker.characteristic_denominator(matrix)
            for t in range(n+1):
                expected = checker.det(tuple(tuple(int(i == j)-t*matrix[i][j] for j in range(n)) for i in range(n)))
                self.assertEqual(sum(c*t**i for i, c in enumerate(coeff)), expected)

    def test_isolated_optimized_cli(self):
        spec, cert = fixture()
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "i", Path(tmp) / "c"
            a.write_text(json.dumps(spec))
            b.write_text(json.dumps(cert))
            command = [sys.executable, "-I", "-O", str(PACKAGE / "checker.py"), str(a), str(b)]
            p = subprocess.run(command, capture_output=True, text=True, cwd=tmp)
            self.assertEqual((p.returncode, json.loads(p.stdout)["valid"]), (0, True), p.stderr)
            b.write_text(b.read_text().replace('"length": 0', '"length": 0, "length": 0', 1))
            p = subprocess.run(command, capture_output=True, text=True, cwd=tmp)
            self.assertEqual((p.returncode, json.loads(p.stdout)["valid"]), (1, False), p.stderr)



class BaselineForgeryTests(unittest.TestCase):
    """Generate once in a separate process, then mutate only JSON data."""

    @classmethod
    def setUpClass(cls):
        fixture_path = PACKAGE / "fixtures" / "baseline.json"
        cls.input_json = fixture_path.read_text()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "certificate.json"
            subprocess.run([sys.executable, "-I", str(PACKAGE / "synthesizer.py"), str(fixture_path), str(path)],
                           check=True, capture_output=True, cwd=tmp)
            cls.cert_json = path.read_text()

    def setUp(self):
        self.spec, self.cert = json.loads(self.input_json), json.loads(self.cert_json)

    def bad(self, message):
        self.cert["input_sha256"] = digest(self.spec)
        with self.assertRaisesRegex(ValueError, message):
            checker.verify(self.spec, self.cert)

    @staticmethod
    def named(records, name):
        return next(r for r in records if r["id"] == name)

    def test_baseline(self):
        self.assertTrue(checker.verify(self.spec, self.cert)["valid"])

    def test_wrong_coxeter_multiple_even_though_power_is_identity(self):
        g2 = self.named(self.cert["roots"], "G2")
        g2["coxeter"][0][1] *= 2
        self.bad("exact Coxeter orders")

    def test_missing_zero_weight(self):
        a2 = self.named(self.cert["roots"], "A2")
        adj = self.named(a2["weights"], "8")
        adj["character"] = [c for c in adj["character"] if c["weight"] != [0, 0]]
        adj["dimension"] = 6
        self.bad("alternant")

    def test_balanced_forgery_preserves_total_dimension(self):
        a2 = self.named(self.cert["roots"], "A2")
        adj = self.named(a2["weights"], "8")
        next(t for t in adj["character"] if t["weight"] == [0, 0])["mult"] -= 1
        adj["character"].append({"weight": [1, 0], "mult": 1})
        adj["character"].sort(key=lambda t: t["weight"])
        self.bad("alternant")

    def test_forged_convolution(self):
        b2 = self.named(self.cert["roots"], "B2")
        tensor = self.named(b2["tensors"], "4x4")
        tensor["character"][0]["mult"] += 1
        self.bad("tensor character convolution")

    def test_wrong_summand_and_intermediate_residual(self):
        a2 = self.named(self.cert["roots"], "A2")
        tensor = self.named(a2["tensors"], "8x8")
        original = tensor["peel"][0]["remaining"][0]["mult"]
        tensor["peel"][0]["remaining"][0]["mult"] = original+1
        self.bad("peel residual")
        tensor["peel"][0]["remaining"][0]["mult"] = original
        self.named_by_highest(tensor["summands"], [1, 1])["multiplicity"] = 1
        self.bad("peel multiplicity")

    @staticmethod
    def named_by_highest(records, highest):
        return next(r for r in records if r["highest"] == highest)

    def test_extremal_vertex_and_facet_bound(self):
        a2 = self.named(self.cert["roots"], "A2")
        hull = self.named(a2["weights"], "3")["polytope"]
        hull["inequalities"][0]["bound"] = 17
        self.bad("polytope inequalities")
        hull["vertices"].pop()
        self.bad("vertex mismatch")

    def test_duplicate_polynomial_display_name(self):
        spec = self.named(self.spec["invariants"], "B2_cartesian")
        spec["polynomials"][1]["name"] = spec["polynomials"][0]["name"]
        self.bad("duplicate name")

    def test_fake_free_pairs(self):
        for name in ("C2", "C4"):
            with self.subTest(group=name):
                self.setUp()
                spec = self.named(self.spec["invariants"], name)
                claim = self.named(self.cert["invariants"], name)
                for r in (spec, claim):
                    r.update(free=True, relations=[])
                spec.pop("parity_matrix")
                spec["polynomials"].pop()
                claim.update(degrees=claim["degrees"][:-1], relation_degrees=[])
                self.bad("reflection generation")

    def test_coefficient_four_in_requested_syzygy(self):
        c4 = self.named(self.spec["invariants"], "C4")
        claim = self.named(self.cert["invariants"], "C4")
        for r in (c4, claim):
            next(t for t in r["relations"][0]["terms"] if t["e"] == [0, 0, 2])["c"] = 4
        self.bad("syzygy does not vanish")

    def test_parity_must_really_negate(self):
        self.named(self.spec["invariants"], "C2")["parity_matrix"] = [[1, 0], [0, 1]]
        self.bad("parity witness")

    def test_reject_relation_with_nonconstant_leading_coefficient(self):
        c2 = self.named(self.spec["invariants"], "C2")
        claim = self.named(self.cert["invariants"], "C2")
        for r in (c2, claim):
            for t in r["relations"][0]["terms"]:
                t["e"][0] += 1
        claim["relation_degrees"] = [6]
        self.bad("scalar-monic")

    def test_extra_jacobian_zero_locus(self):
        spec = self.named(self.spec["invariants"], "B2_cartesian")
        claim = self.named(self.cert["invariants"], "B2_cartesian")
        spec["polynomials"][1]["terms"][0]["e"] = [4, 4]
        claim["degrees"] = [2, 8]
        # The exact determinant for (s,p^2) is 2p times the determinant for (s,p).
        for t in claim["jacobian"]["terms"]:
            t["c"] *= 2
            t["e"] = [x+2 for x in t["e"]]
        self.bad("product of distinct mirror")

    def test_rational_molien_is_checked_separately_from_presentation(self):
        c4 = self.named(self.cert["invariants"], "C4")
        c4["molien"]["numerator"][0] += 1
        self.bad("Molien")

    def test_cartan_errors_with_hash_rebound(self):
        for matrix, message in (([[2, -1], [0, 2]], "off-diagonal"),
                                ([[2, -3], [-3, 2]], "positive definite"),
                                ([[2, -2], [-2, 2]], "singular"),
                                ([[True, -1], [-1, 2]], "expected integer")):
            with self.subTest(matrix=matrix):
                self.setUp()
                a2 = self.named(self.spec["roots"], "A2")
                claim = self.named(self.cert["roots"], "A2")
                a2["cartan"] = claim["cartan"] = matrix
                self.bad(message)


if __name__ == "__main__":
    unittest.main()
