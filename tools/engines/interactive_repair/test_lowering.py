import copy
from fractions import Fraction
from itertools import product
import unittest

from finite_engine import baseline_candidate
from finite_input import normalize
from lower_q100 import coordinate_encoding, lower


def evaluate(expr, env):
    if type(expr) is bool:
        return expr
    if isinstance(expr, str):
        return Fraction(expr)
    op = expr[0]
    if op in ("x", "v"):
        return env[op][expr[1]]
    if op != "lookup":
        raise AssertionError("unrecognized lowering expression: " + op)
    key = tuple(evaluate(e, env) for e in expr[1])
    for row, value in expr[2]:
        if tuple(map(Fraction, row)) == key:
            return evaluate(value, {})
    return evaluate(expr[3], {})


def vec(rows, **env):
    return tuple(evaluate(row, env) for row in rows)


def fixture():
    return {
        "schema": "q103.finite/1", "id": "adapter", "states": ["a", "b", "u"],
        "legal": ["a", "b"], "task": {"a": "no", "b": "yes"},
        "observation": {"a": "same", "b": "same"}, "grid": "1", "viewport": ["-1", "2"],
        "points": {"a": ["0", "0"], "b": ["2", "1"], "u": ["0", "1"]},
        "geometry": {"a": ["-1/2"], "b": ["3/2"]},
        "cues": [{"id": "on", "test": ["a", "b"], "meaning": ["b"]}],
        "views": [{"id": "p", "projection": {"a": "i", "b": "j", "u": "i"}}],
        "gestures": [{"id": "next", "transition": {"a": "b", "b": None}},
                     {"id": "err", "transition": {"a": "u", "b": "a"}}],
        "laws": [{"id": "leg", "truth": ["a", "b"]}],
        "local_repair": {"a": "a", "b": "b", "u": "a"},
        "baseline": {"repair": {"a": "a", "b": "b", "u": "b"},
                     "view_repairs": {"p": {"i": "outside", "j": "j"}}},
        "design": {"gestures": "fixed"}
    }


class LoweringTests(unittest.TestCase):
    def test_expression_meanings_on_every_ambient_state(self):
        s = fixture()
        c = baseline_candidate(normalize(s))
        q = lower(s, c)
        self.assertEqual(q["schema"], "q100.candidate/1")
        self.assertEqual(set(q), set("schema id contract space universe semantic task laws local "
                                     "repair observation geometry base grid viewport modalities cues "
                                     "gestures views coupled symmetries".split()))
        coords = {x: tuple(map(Fraction, row)) for x, row in s["points"].items()}
        axes = [list(map(Fraction, row)) for row in q["space"]["axes"]]
        ambient = {z for z in product(*axes) if evaluate(q["space"]["ambient"], {"x": z})}
        self.assertEqual(ambient, set(coords.values()))
        leg = set(s["legal"])
        view = q["views"][0]
        for x, pos in coords.items():
            env = {"x": pos}
            self.assertEqual(evaluate(q["space"]["legal"], env), x in leg)
            self.assertEqual(evaluate(q["laws"][0]["test"], env), x in leg)
            self.assertEqual(vec(q["repair"], **env), coords[c["repair"][x]])
            self.assertEqual(vec(q["local"], **env), coords[s["local_repair"][x]])
            p = vec(view["project"], **env)
            expected = 1 if x == "b" else 0
            self.assertEqual(p, (expected,))
            # Out-of-view output differs from every attained view value.
            self.assertEqual(vec(view["repair"], v=p), (1 if expected else 2,))
            if x not in leg:
                continue
            self.assertEqual(vec(q["geometry"], **env), tuple(map(Fraction, c["geometry"][x])))
            self.assertEqual(vec(q["observation"], **env), (0,))
            self.assertEqual(vec(q["task"], **env), (int(x == "b"),))
            sem = vec(q["semantic"], **env)
            self.assertIn({"semantic": list(map(str, sem)), "task": [str(int(x == "b"))]}, q["universe"])
            self.assertEqual(evaluate(q["cues"][0]["test"], env), True)
            self.assertEqual(evaluate(q["cues"][0]["meaning"], env), x == "b")
            for raw, lowered in zip(c["gestures"], q["gestures"]):
                target = raw["transition"][x]
                self.assertEqual(evaluate(lowered["guard"], env), target is not None)
                if target is not None:
                    self.assertEqual(vec(lowered["next"], **env), coords[target])
        self.assertEqual(coordinate_encoding(s)["mode"], "declared_points")

    def test_sparse_or_absent_coordinates(self):
        s = fixture()
        for mode in ("absent", "coincident"):
            with self.subTest(mode=mode):
                t = copy.deepcopy(s)
                if mode == "absent":
                    del t["points"]
                else:
                    t["points"]["u"] = t["points"]["b"]
                meta = coordinate_encoding(t)
                self.assertEqual(meta["mode"], "state_indices")
                self.assertEqual(meta["state_coordinates"], {"a": ["0"], "b": ["1"], "u": ["2"]})
                q = lower(t, baseline_candidate(normalize(t)))
                self.assertIs(q["space"]["ambient"], True)
                self.assertEqual(vec(q["repair"], x=(Fraction(2),)), (1,))

    def test_unsupported_edit_and_partial_map_fail(self):
        s = fixture()
        c = baseline_candidate(normalize(s))
        c["coupled"] = [{"id": "edit", "transition": {"a": "b", "b": None}}]
        with self.assertRaisesRegex(ValueError, "coupled edits"):
            lower(s, c)
        c["coupled"] = []
        c["repair"]["u"] = None
        with self.assertRaisesRegex(ValueError, "total global repair"):
            lower(s, c)
        c = baseline_candidate(normalize(s))
        del c["views"][0]["repair"]["i"]
        with self.assertRaisesRegex(ValueError, "total view repair"):
            lower(s, c)


if __name__ == "__main__":
    unittest.main()
