"""Offline compiler and real JavaScript runtime integration tests.

Hand-calculated fixtures catch incorrect modular reduction, affine mixtures,
native fiber calculation, adjunction inequalities, and broken UI event wiring.
The full project additionally runs node_chases.js on isolated-checker oracles.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def group(n):
    return {"kind": "abelian", "labels": [str(i) for i in range(n)], "zero": 0,
            "moduli": [n], "add": [[(i+j) % n for j in range(n)] for i in range(n)]}


def cert_base(spec, objects, arrows):
    return {"schema": "Q77/certificate/1", "id": spec["id"], "status": "realized",
            "input_sha256": hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest(),
            "objects": objects, "arrows": arrows, "equations": [], "exact_sequences": [],
            "adjunctions": [], "pullbacks": [], "dimensions": []}


def fixtures():
    s = {"schema": "Q77/1", "id": "test-extension", "title": "C4 extension", "objects": {"K": group(2), "G": group(4), "Q": group(2)},
         "arrows": {"i": {"source": "K", "target": "G", "map": [0, 2]}, "p": {"source": "G", "target": "Q", "map": [0, 1, 0, 1]}, "z": {"source": "K", "target": "Q", "map": [0, 0]}},
         "equations": [{"id": "zero", "source": "K", "left": ["i", "p"], "right": ["z"]}],
         "exact_sequences": [{"id": "extension", "kernel": "K", "middle": "G", "quotient": "Q", "inclusion": "i", "projection": "p"}]}
    objects = {k: {"kind": "abelian", "dimension": 1, "moduli": v["moduli"], "points": [[i] for i in range(len(v["labels"]))]} for k, v in s["objects"].items()}
    arrows = {k: {"source": v["source"], "target": v["target"], "kind": "modular", "matrix": [[{"i": 2, "p": 1, "z": 0}[k]]], "offset": [0]} for k, v in s["arrows"].items()}
    c = cert_base(s, objects, arrows)
    c["exact_sequences"] = [{"id": "extension", "valid": True, "injective": True, "surjective": True, "image": [0, 2], "kernel": [0, 2], "fibers": [[0, 2], [1, 3]], "split": False, "section": None, "transversal": [0, 1], "cocycle": [[0, 0], [0, 1]], "twist_verified": True}]
    c["equations"] = [{"id": "zero", "valid": True, "scope": "full_native_domain", "witness": None}]
    o = {"id": s["id"], "status": c["status"], "paths": [{"id": "zero", "source": "K", "left": ["i", "p"], "right": ["z"], "results": [{"index": i, "left": [0], "right": [0], "equal": True} for i in range(2)]}], "exact_sequences": c["exact_sequences"], "adjunctions": []}
    yield s, c, o

    def chain(n):
        return {"kind": "poset", "labels": [str(i) for i in range(n)], "leq": [[i <= j for j in range(n)] for i in range(n)]}
    s = {"schema": "Q77/1", "id": "test-adjunction", "title": "Threshold adjunction", "objects": {"P": chain(3), "Q": chain(2)}, "arrows": {"L": {"source": "P", "target": "Q", "map": [0, 1, 1]}, "R": {"source": "Q", "target": "P", "map": [0, 2]}}, "equations": [{"id": "LRL", "source": "P", "left": ["L", "R", "L"], "right": ["L"]}], "adjunctions": [{"id": "gc", "left": "L", "right": "R"}]}
    s["dimension_claims"] = [{"id": "collision", "kind": "affine_collision", "arrow": "L"}]
    c = cert_base(s, {"P": {"kind": "poset", "dimension": 2, "points": [[0, 0], [0, 1], [1, 1]], "upsets": [[2], [1, 2]]}, "Q": {"kind": "poset", "dimension": 1, "points": [[0], [1]], "upsets": [[1]]}}, {"L": {"source": "P", "target": "Q", "kind": "order", "matrix": [[0, 1]], "offset": [0]}, "R": {"source": "Q", "target": "P", "kind": "order", "matrix": [[1], [1]], "offset": [0, 0]}})
    c["equations"] = [{"id": "LRL", "valid": True, "scope": "order_envelope", "witness": None}]
    c["adjunctions"] = [{"id": "gc", "valid": True, "witness": None, "closure": [0, 2, 2], "interior": [0, 1], "fixed_source": [0, 2], "fixed_target": [0, 1], "image_right": [0, 2], "image_left": [0, 1]}]
    c["dimensions"] = [{"id": "collision", "kind": "affine_collision", "lower": 2, "upper": 2, "optimal": True, "individual_max": 1, "arrow": "L"}]
    o = {"id": s["id"], "status": c["status"], "paths": [{"id": "LRL", "source": "P", "left": ["L", "R", "L"], "right": ["L"], "results": [{"index": i, "left": [int(i > 0)], "right": [int(i > 0)], "equal": True} for i in range(3)]}], "exact_sequences": [], "adjunctions": c["adjunctions"]}
    yield s, c, o

    s = {"schema": "Q77/1", "id": "test-affine", "title": "Triangle __Q77_RUNTIME__ __Q77_DATA__ </script><script>alert(1)</script>", "objects": {"T": {"kind": "polytope", "vertices": [[0, 0], [1, 0], [0, 1]]}, "I": {"kind": "polytope", "vertices": [[0], [1]]}}, "arrows": {"p": {"source": "T", "target": "I", "images": [[0], [1], [0]]}, "r": {"source": "T", "target": "I", "images": [[0], [0], [1]]}, "identity": {"source": "I", "target": "I", "images": [[0], [1]]}}, "equations": [{"id": "commutes", "source": "T", "left": ["p", "identity"], "right": ["p"]}, {"id": "negative", "source": "T", "left": ["p"], "right": ["r"]}]}
    c = cert_base(s, {k: {"kind": "polytope", "dimension": len(v["vertices"][0]), "points": v["vertices"]} for k, v in s["objects"].items()}, {"p": {"source": "T", "target": "I", "kind": "affine", "matrix": [[1, 0]], "offset": [0]}, "r": {"source": "T", "target": "I", "kind": "affine", "matrix": [[0, 1]], "offset": [0]}, "identity": {"source": "I", "target": "I", "kind": "affine", "matrix": [[1]], "offset": [0]}})
    c["status"] = "obstructed"
    c["equations"] = [{"id": "commutes", "valid": True, "scope": "full_native_domain", "witness": None}, {"id": "negative", "valid": False, "scope": "full_native_domain", "witness": {"index": 1, "left": [1], "right": [0]}}]
    o = {"id": s["id"], "status": c["status"], "paths": [{"id": e["id"], "source": "T", "left": e["left"], "right": e["right"], "results": [{"index": i, "left": [left], "right": [right], "equal": left == right} for i, (left, right) in enumerate(zip([0, 1, 0], [0, 1, 0] if e["id"] == "commutes" else [0, 0, 1]))]} for e in s["equations"]], "exact_sequences": [], "adjunctions": []}
    yield s, c, o

    # Changing to this smaller adjunction must reset all selections before the
    # first render; the previous adjunction leaves x=2 and y=1 selected.
    s = {"schema": "Q77/1", "id": "test-trivial-adjunction", "title": "Zero-dimensional adjunction", "objects": {"constructor": chain(1), "__proto__": chain(1)}, "arrows": {"L": {"source": "constructor", "target": "__proto__", "map": [0]}, "R": {"source": "__proto__", "target": "constructor", "map": [0]}}, "adjunctions": [{"id": "trivial", "left": "L", "right": "R"}]}
    c = cert_base(s, {k: {"kind": "poset", "dimension": 0, "points": [[]], "upsets": []} for k in ("constructor", "__proto__")}, {k: {"source": v["source"], "target": v["target"], "kind": "order", "matrix": [], "offset": []} for k, v in s["arrows"].items()})
    c["adjunctions"] = [{"id": "trivial", "valid": True, "witness": None, "closure": [0], "interior": [0], "fixed_source": [0], "fixed_target": [0], "image_right": [0], "image_left": [0]}]
    o = {"id": s["id"], "status": "realized", "paths": [], "exact_sequences": [], "adjunctions": c["adjunctions"]}
    yield s, c, o


class ExplorerIntegration(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)
        self.args, self.obs = [], []
        for i, (s, c, o) in enumerate(fixtures()):
            for name, value in (("input", s), ("certificate", c), ("observation", o)):
                p = self.dir / f"{i}-{name}.json"
                p.write_text(json.dumps(value), encoding="utf8")
                (self.obs if name == "observation" else self.args).append(str(p))
        self.output = self.dir / "explorer.html"

    def compile(self, args=None):
        return subprocess.run([sys.executable, str(ROOT / "compile_explorer.py"), "--output", str(self.output), *(self.args if args is None else args)], text=True, capture_output=True)

    def test_offline_runtime_matches_hand_calculated_oracles(self):
        result = self.compile()
        self.assertEqual(result.returncode, 0, result.stderr)
        result = subprocess.run(["node", str(ROOT / "tests" / "node_chases.js"), str(self.output), *self.obs], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["path_cases"], 11)
        self.assertEqual(report["fiber_cases"], 2)
        self.assertEqual(report["adjunction_pairs"], 7)
        self.assertGreater(report["dom_events"], 40)

    def test_wrong_input_binding_rejected(self):
        path = Path(self.args[0])
        value = json.loads(path.read_text())
        value["title"] = "Changed after certification"
        path.write_text(json.dumps(value))
        result = self.compile()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("hash", result.stderr.lower())

    def test_oversized_integer_survives_compilation_and_affine_chase(self):
        source, certificate = Path(self.args[4]), Path(self.args[5])
        spec, cert = json.loads(source.read_text()), json.loads(certificate.read_text())
        large = 9007199254740993
        spec["objects"]["T"]["vertices"][1][0] = large
        cert["objects"]["T"]["points"][1][0] = large
        cert["arrows"]["p"]["matrix"][0][0] = f"1/{large}"
        cert["input_sha256"] = hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
        source.write_text(json.dumps(spec))
        certificate.write_text(json.dumps(cert))
        result = self.compile()
        self.assertEqual(result.returncode, 0, result.stderr)
        result = subprocess.run(["node", str(ROOT / "tests" / "node_chases.js"), str(self.output), *self.obs], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_unpaired_input_rejected(self):
        result = self.compile(self.args[:-1])
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
