"""Exact arithmetic, adverse certificates, and isolated checker regression tests."""
import copy
import ast
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import analyzer


def fixture():
    return {
        "version": 1, "kind": "finite", "id": "exact-fixture", "world": "test",
        "states": ["a", "b", "c"], "initial": "a", "handles": ["h"],
        "transitions": [{"source": s, "handle": "h", "target": t}
                        for s in ["a", "b", "c"] for t in ["a", "b", "c"]],
        "layouts": [
            {"id": "good", "renders": {s: {"h": {"x": x, "y": "0", "w": "2", "h": "2", "kind": "rect", "text": s}}
                                       for s, x in [("a", "0"), ("b", "2"), ("c", "4")]}},
            {"id": "alias", "renders": {s: {"h": {"x": "0", "y": "0", "kind": "point"}}
                                        for s in ["a", "b", "c"]}},
        ],
        "reader": {"answers": {"a": False, "b": True, "c": True},
                   "sequential": [{"kind": "x", "record": "h"}], "spatial": []},
        "views": [{"id": "coarse", "values": {"a": 0, "b": 1, "c": 1}}],
        "lift_queries": [{"view": "coarse", "value": 2}],
        "law_pairs": [{"id": "bc", "left": "b", "right": "c"}],
    }


def continuous(geometry):
    return {"version": 1, "kind": "continuous", "id": "continuous-test", "world": "test",
            "candidates": [{"id": "g", "geometry": geometry}]}


def square_fixture():
    states = ["s00", "s10", "s01", "s11"]
    renders = {}
    for state in states:
        l, r = int(state[1]), int(state[2])
        renders[state] = {"L": {"x": l, "y": 0, "w": 1, "h": 1, "kind": "rect"},
                          "R": {"x": 10 + r, "y": 0, "w": 1, "h": 1, "kind": "rect"}}
    edges = [("s00", "L", "s10"), ("s00", "R", "s01"), ("s10", "R", "s11"), ("s01", "L", "s11")]
    return {"version": 1, "kind": "finite", "id": "square", "world": "test", "states": states,
            "initial": "s00", "handles": ["L", "R"],
            "transitions": [dict(zip(("source", "handle", "target"), e)) for e in edges],
            "layouts": [{"id": "local", "renders": renders}],
            "squares": [{"id": "commute", "source": "s00", "left": "s10", "right": "s01", "join": "s11",
                         "left_handle": "L", "right_handle": "R", "left_support": ["L"], "right_support": ["R"],
                         "left_region": [-1, -1, 2, 1], "right_region": [9, -1, 12, 1]}]}


def run_checker(data, report=None, args=()):
    with tempfile.TemporaryDirectory() as td:
        ip = pathlib.Path(td) / "input.json"
        ip.write_text(json.dumps(data))
        cmd = [sys.executable, "-I", str(ROOT / "checker.py")]
        if args:
            cmd.extend([args[0], str(ip), *args[1:]])
        else:
            rp = pathlib.Path(td) / "report.json"
            rp.write_text(json.dumps(report))
            cmd.extend([str(ip), str(rp)])
        return subprocess.run(cmd, capture_output=True, text=True, cwd=td)


class ExactTests(unittest.TestCase):
    def test_finite_boundaries_and_alias(self):
        r = analyzer.analyze(fixture())
        a, b = r["candidates"]
        self.assertEqual(a["delta2"], "4")
        self.assertEqual(a["margin2"], "1")
        self.assertEqual(a["contexts"][0]["boundaries"][0],
                         {"left": "a", "right": "b", "normal": ["4", "0"], "offset": "4", "distance2": "4"})
        self.assertEqual(b["delta2"], "0")
        self.assertEqual(b["contexts"][0]["reachable_targets"], ["a"])
        self.assertEqual(len(b["contexts"][0]["aliases"]), 3)

    def test_tie_is_lexical_and_frozen_context(self):
        d = fixture()
        d["states"] = ["c", "b", "a"]
        p = analyzer.pointer(d, "good", "a", "h", "1", "0")
        self.assertEqual(p["nearest"], ["a", "b"])
        self.assertEqual(p["winner"], "a")
        d["transitions"] = [t for t in d["transitions"] if not (t["source"] == "a" and t["target"] == "b")]
        self.assertEqual(analyzer.pointer(d, "good", "a", "h", "2", "0")["nearest"], ["a", "c"])

    def test_reader_and_fibres(self):
        a, b = analyzer.analyze(fixture())["candidates"]
        self.assertEqual(a["reader"]["parallel_depth"], 1)
        self.assertEqual(b["reader"]["parallel_depth"], "infinity")
        self.assertEqual(a["views"][0]["queries"][0]["lifts"], [])
        self.assertEqual(a["views"][0]["fibres"][1]["states"], ["b", "c"])

    def test_rect_union_exact_not_sum(self):
        d = fixture()
        a = analyzer.analyze(d)["candidates"][0]
        edit = next(e for e in a["edits"] if e["source"] == "a" and e["target"] == "b")
        self.assertEqual(edit["repaint_area"], "8")
        self.assertEqual(analyzer.rectangle_union_area([(0, 0, 2, 2), (1, 1, 3, 3)]), 7)

    def test_reversal_missing_edge(self):
        d = fixture()
        d["transitions"] = [t for t in d["transitions"] if not (t["source"] == "b" and t["target"] == "a")]
        e = next(e for e in analyzer.analyze(d)["candidates"][0]["reversal"] if e["source"] == "a" and e["target"] == "b")
        self.assertFalse(e["reverse_edge"])
        self.assertFalse(e["strict_return"])

    def test_empty_contexts_are_reported(self):
        d = square_fixture()
        r = analyzer.analyze(d)["candidates"][0]
        self.assertEqual(len(r["contexts"]), 8)
        self.assertEqual(sum(not c["targets"] for c in r["contexts"]), 4)
        self.assertEqual(r["objectives"]["separated_contexts"], 4)
        self.assertEqual(r["delta2"], "infinity")

    def test_locality_complement_regions_and_missing_edge(self):
        data = square_fixture()
        self.assertTrue(analyzer.analyze(data)["candidates"][0]["squares"][0]["certified"])
        self.assertEqual(run_checker(data, analyzer.analyze(data)).returncode, 0)
        for mode in ("complement", "touching", "edge", "support", "sweep"):
            d = copy.deepcopy(data)
            sq = d["squares"][0]
            if mode == "complement":
                d["layouts"][0]["renders"]["s10"]["R"]["text"] = "changed outside support"
            elif mode == "touching":
                sq["left_region"][2] = 9
            elif mode == "edge":
                d["transitions"].pop()
            elif mode == "support":
                sq["left_support"].append("R")
            else:
                sq["left_region"][2] = 1
            report = analyzer.analyze(d)
            with self.subTest(mode=mode):
                self.assertFalse(report["candidates"][0]["squares"][0]["certified"])
                self.assertEqual(run_checker(d, report).returncode, 0)
                report["candidates"][0]["squares"][0]["certified"] = True
                self.assertNotEqual(run_checker(d, report).returncode, 0)

    def test_spatial_calls_are_grounded_and_unavailable(self):
        d = fixture()
        d["layouts"] = d["layouts"][:1]
        renders = d["layouts"][0]["renders"]
        for s in d["states"]:
            renders[s].update({"p": {"x": 0, "y": 0}, "q": {"x": 1, "y": 1},
                               "r": {"x": 2, "y": 2 if s == "a" else 3},
                               "line1": {"kind": "line", "x": 0, "y": 0, "x2": 2, "y2": 2},
                               "line2": {"kind": "line", "x": 0, "y": 2, "x2": 2, "y2": 0}})
        d["reader"]["sequential"] = []
        d["reader"]["spatial"] = [{"kind": "collinear", "records": ["p", "q", "r"]},
                                      {"kind": "any_crossing", "records": ["line1", "line2"]},
                                      {"kind": "any_crossing", "records": ["p", "q"]},
                                      {"kind": "equal_x", "records": ["absent", "p"]}]
        report = analyzer.analyze(d)
        r = report["candidates"][0]["reader"]
        self.assertEqual((r["sequential_depth"], r["parallel_depth"]), ("infinity", 1))
        self.assertEqual([c["available"] for c in r["calls"]], [True, True, False, False])
        self.assertEqual(r["calls"][0]["values"], {"a": True, "b": False, "c": False})
        self.assertTrue(all(r["calls"][1]["values"].values()))
        self.assertEqual(run_checker(d, report).returncode, 0)

    def test_square_includes_stationary_handle_trajectory(self):
        d = square_fixture()
        d["handles"] = ["grabL", "grabR"]
        for t in d["transitions"]:
            t["handle"] = "grab" + t["handle"]
        for state in d["layouts"][0]["renders"].values():
            state["grabL"] = {"x": 5, "y": 0}
            state["grabR"] = {"x": 5, "y": 0}
        d["squares"][0]["left_handle"] = "grabL"
        d["squares"][0]["right_handle"] = "grabR"
        r = analyzer.analyze(d)
        self.assertFalse(r["candidates"][0]["squares"][0]["certified"])
        self.assertEqual(run_checker(d, r).returncode, 0)

    def test_bellman_requires_adaptive_depth_two(self):
        d = square_fixture()
        d["reader"] = {"answers": {"s00": False, "s10": True, "s01": True, "s11": False},
                       "sequential": [{"kind": "x", "record": "L"}, {"kind": "x", "record": "R"}], "spatial": []}
        r = analyzer.analyze(d)
        self.assertEqual(r["candidates"][0]["reader"]["parallel_depth"], 2)
        self.assertEqual(run_checker(d, r).returncode, 0)

    def test_native_boundary_matching_laws_are_separate(self):
        d = fixture()
        d["layouts"] = d["layouts"][:1]
        layout = d["layouts"][0]
        layout["native_contract"] = {"type": "boundary_matching", "lines": ["wire0", "wire1"],
                                     "left": [[0, 0], [0, 1]], "right": [[10, 0], [10, 1]]}
        for state, records in layout["renders"].items():
            records["wire0"] = {"kind": "line", "x": 0, "y": 0, "x2": 10, "y2": 1 if state == "b" else 0}
            records["wire1"] = {"kind": "line", "x": 0, "y": 1, "x2": 10, "y2": 0 if state == "b" else 1}
        report = analyzer.analyze(d)
        native = report["candidates"][0]["native"]
        self.assertEqual(native["status"], "verified")
        self.assertEqual(native["states"][1]["bijection"], [1, 0])
        self.assertEqual(report["candidates"][0]["objectives"]["ambient_laws"], 4)
        self.assertEqual(report["candidates"][0]["objectives"]["absorbed_equations"], 0)
        self.assertEqual(run_checker(d, report).returncode, 0)
        forged = copy.deepcopy(report)
        forged["candidates"][0]["native"]["states"][1]["bijection"] = [0, 1]
        self.assertNotEqual(run_checker(d, forged).returncode, 0)
        layout["renders"]["c"]["wire1"]["y2"] = 0
        report = analyzer.analyze(d)
        self.assertEqual(report["candidates"][0]["native"]["status"], "failed")
        self.assertEqual(report["candidates"][0]["objectives"]["ambient_laws"], 0)
        self.assertEqual(run_checker(d, report).returncode, 0)
        layout["native_contract"]["right"][1] = [10, 0]
        with self.assertRaises(ValueError):
            analyzer.analyze(d)

    def test_pareto_preserves_incomparable_observed_law_sets(self):
        d = fixture()
        d.pop("reader")
        d["law_pairs"] = [{"id": "ab", "left": "a", "right": "b"}, {"id": "bc", "left": "b", "right": "c"}]
        d["layouts"] = [
            {"id": "A", "renders": {s: {"h": {"x": x, "y": 0, "w": 2, "h": 2}} for s, x in [("a", 0), ("b", 0), ("c", 4)]}},
            {"id": "B", "renders": {s: {"h": {"x": x, "y": 0}} for s, x in [("a", 1), ("b", 0), ("c", 0)]}},
        ]
        r = analyzer.analyze(d)
        self.assertEqual(r["pareto"], ["A", "B"])
        self.assertEqual(r["candidates"][0]["objectives"]["observed_laws"], ["ab"])
        self.assertEqual(r["candidates"][1]["objectives"]["observed_laws"], ["bc"])
        self.assertEqual(run_checker(d, r).returncode, 0)

    def test_reject_noncanonical_rational_and_float(self):
        for bad in [0.1, "2/4", "1/0", True, "nan", "01", "-0"]:
            d = fixture()
            d["layouts"][0]["renders"]["a"]["h"]["x"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                analyzer.analyze(d)

    def test_reject_omitted_handle(self):
        d = fixture()
        del d["layouts"][0]["renders"]["c"]["h"]
        with self.assertRaises(ValueError):
            analyzer.analyze(d)

    def test_reject_nonconvex_polygon(self):
        for points in [[[0, 0], [0, 1], [1, 0]], [[0, 0], [2, 0], [1, 1], [2, 2], [0, 2]], [[0, 0], [1, 0], [2, 0]]]:
            with self.subTest(points=points), self.assertRaises(ValueError):
                analyzer.analyze(continuous({"type": "polygon", "vertices": points}))

    def test_continuous_reach_and_medial(self):
        for g, reach in [({"type": "segment", "a": [0, 0], "b": [1, 0]}, "infinity"),
                         ({"type": "circle", "center": [0, 0], "radius": "3/2", "cover": 2}, "3/2"),
                         ({"type": "parabola"}, "1/2"), ({"type": "v"}, "0"),
                         ({"type": "parallel_lines", "gap": 3}, "3/2")]:
            with self.subTest(g=g):
                self.assertEqual(analyzer.analyze(continuous(g))["candidates"][0]["reach"], reach)

    def test_parabola_symmetry_and_focal_endpoint(self):
        d = continuous({"type": "parabola"})
        self.assertEqual(analyzer.project(d, "g", 0, "1/2")["multiplicity"], 1)
        p = analyzer.project(d, "g", 0, 1)
        self.assertEqual(p["multiplicity"], 2)
        self.assertEqual(p["nearest"][0]["distance2"], "3/4")
        p = analyzer.project(d, "g", "1/3", 2)
        self.assertEqual(p["multiplicity"], 1)
        self.assertEqual(p["nearest"][0]["parameter"]["polynomial"], ["-1/3", "-3", "0", "2"])

    def test_continuous_ties_and_cover(self):
        d = continuous({"type": "circle", "center": [0, 0], "radius": 2, "cover": 3})
        self.assertEqual(analyzer.project(d, "g", 0, 0)["multiplicity"], "infinity")
        self.assertEqual(analyzer.project(d, "g", 0, 3)["parameter_fibre"], 3)
        self.assertEqual(analyzer.project(continuous({"type": "v"}), "g", 2, 2)["multiplicity"], 2)
        self.assertEqual(analyzer.project(continuous({"type": "parallel_lines", "gap": 2}), "g", 3, 0)["multiplicity"], 2)

    def test_parabola_cubic_interval_isolates_sign_root(self):
        from fractions import Fraction
        d = continuous({"type": "parabola"})
        for x, y in [("1/3", 2), ("-2/7", 10), ("1/100000000000000000000", 0)]:
            p = analyzer.project(d, "g", x, y)["nearest"][0]["parameter"]
            self.assertIsInstance(p, dict)
            lo, hi = map(Fraction, p["interval"])
            a, b, c, e = map(Fraction, p["polynomial"])
            f = lambda z: a + b * z + c * z * z + e * z * z * z
            self.assertLess(f(lo) * f(hi), 0)
            self.assertTrue(lo >= 0 if Fraction(x) > 0 else hi <= 0)

    def test_exact_large_coordinate_pointer(self):
        d = fixture()
        for s, z in [("a", 0), ("b", 1), ("c", 2)]:
            d["layouts"][0]["renders"][s]["h"]["x"] = str(10**30 + z)
        expected = analyzer.pointer(d, "good", "a", "h", str(10**30 + 1), 0)
        self.assertEqual(expected["nearest"], ["b"])
        r = run_checker(d, args=("--pointer", "good", "a", "h", str(10**30 + 1), "0"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), expected)

    def test_checker_imports_only_standard_library(self):
        syntax = ast.parse((ROOT / "checker.py").read_text())
        imported = set()
        for node in ast.walk(syntax):
            if isinstance(node, ast.Import):
                imported.update(name.name for name in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.add(node.module)
        self.assertLessEqual(imported, {"json", "sys", "fractions", "hashlib", "math"})

    def test_duplicate_json_keys_rejected_by_both_clis(self):
        with tempfile.TemporaryDirectory() as td:
            ip, rp = pathlib.Path(td) / "input.json", pathlib.Path(td) / "report.json"
            text = json.dumps(fixture()).replace('"version": 1,', '"version": 1, "version": 1,', 1)
            ip.write_text(text)
            produced = subprocess.run([sys.executable, str(ROOT / "synthesize.py"), str(ip), "--output", str(rp)], capture_output=True, text=True)
            self.assertNotEqual(produced.returncode, 0)
            rp.write_text(json.dumps(analyzer.analyze(fixture())))
            checked = subprocess.run([sys.executable, "-I", str(ROOT / "checker.py"), str(ip), str(rp)], capture_output=True, text=True)
            self.assertNotEqual(checked.returncode, 0)

    def test_checker_isolated_and_mutation_rejection(self):
        d = fixture()
        r = analyzer.analyze(d)
        result = run_checker(d, r)
        self.assertEqual(result.returncode, 0, result.stderr)
        for path, value in [(("input_sha256",), "0" * 64), (("candidates", 0, "delta2"), "5"),
                            (("candidates", 1, "contexts", 0, "aliases"), []), (("pareto",), []),
                            (("candidates", 0, "contexts", 0, "targets"), ["a", "b"]),
                            (("candidates", 0, "reader", "parallel_depth"), 0),
                            (("candidates", 0, "edits", 1, "repaint_area"), "0")]:
            forged = copy.deepcopy(r)
            cursor = forged
            for key in path[:-1]:
                cursor = cursor[key]
            cursor[path[-1]] = value
            with self.subTest(path=path):
                self.assertNotEqual(run_checker(d, forged).returncode, 0)

    def test_checker_rejects_missing_or_extra_fields(self):
        d = fixture()
        for mode in ("missing", "extra"):
            r = analyzer.analyze(d)
            if mode == "missing":
                del r["candidates"][0]["margin2"]
            else:
                r["trusted"] = True
            self.assertNotEqual(run_checker(d, r).returncode, 0)

    def test_checker_continuous_and_project(self):
        for g in [{"type": "parabola"}, {"type": "v"}, {"type": "parallel_lines", "gap": "1/3"},
                  {"type": "circle", "center": ["1/2", 0], "radius": 1, "cover": 2},
                  {"type": "polygon", "vertices": [[0, 0], [2, 0], [2, 2], [0, 2]]}]:
            d = continuous(g)
            d["queries"] = [[0, 1], ["1/3", 2]]
            r = analyzer.analyze(d)
            result = run_checker(d, r)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = run_checker(d, args=("--project", "g", "1/3", "2"))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), analyzer.project(d, "g", "1/3", 2))

    def test_cut_locus_and_cover_forgery(self):
        for geometry, key, fake in [({"type": "v"}, "reach", "1"),
                                    ({"type": "parabola"}, "medial", {"kind": "empty"}),
                                    ({"type": "circle", "center": [0, 0], "radius": 1, "cover": 2}, "parameter_fibre", 1)]:
            d = continuous(geometry)
            r = analyzer.analyze(d)
            r["candidates"][0][key] = fake
            self.assertNotEqual(run_checker(d, r).returncode, 0)


if __name__ == "__main__":
    unittest.main()
