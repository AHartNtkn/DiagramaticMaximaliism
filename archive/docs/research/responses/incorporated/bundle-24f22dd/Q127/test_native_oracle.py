"""Run: python -m unittest test_native_oracle -v (from this directory)."""
import unittest
from native_oracle import check, compose, native_key


SIG = {"h": (["A"], "B"), "k": (["A"], "B"), "f": (["B"], "C"),
       "join": (["B", "B"], "C"), "unit": ([], "A")}


def prog(inputs, bindings, outputs):
    return dict(inputs=inputs, bindings=bindings, outputs=outputs)


ONCE = prog(["A"], [("h", [0])], [1, 1])
TWICE = prog(["A"], [("h", [0]), ("h", [0])], [1, 2])
ID = prog(["B", "B"], [], [0, 1])
FST = prog(["B", "B"], [], [0])


class NativeOracleTests(unittest.TestCase):
    def test_sharing_and_contexts(self):
        key = lambda d, policy=(): native_key(SIG, d, policy)
        self.assertNotEqual(key(ONCE), key(TWICE))
        self.assertEqual(key(ONCE, {"h"}), key(TWICE, {"h"}))
        self.assertNotEqual(key(compose(SIG, ONCE, ID)), key(compose(SIG, TWICE, ID)))
        self.assertEqual(key(compose(SIG, ONCE, FST)), key(compose(SIG, TWICE, FST)))
        self.assertEqual(check(SIG, ONCE), ("B", "B"))

    def test_schedule_and_ordered_return_and_dead_work(self):
        hk = prog(["A"], [("h", [0]), ("k", [0])], [1, 2])
        kh = prog(["A"], [("k", [0]), ("h", [0])], [2, 1])
        swapped = prog(["A"], kh["bindings"], [1, 2])
        dead = prog(["A"], [("h", [0]), ("unit", []), ("k", [2]), ("k", [0])], [1, 4])
        for policy in [(), {"k"}, set(SIG)]:
            keys = [native_key(SIG, p, policy) for p in (hk, kh, swapped, dead)]
            self.assertEqual(keys[0], keys[1])
            self.assertEqual(keys[0], keys[3])
            self.assertNotEqual(keys[0], keys[2])

    def test_selective_merge_and_cascading_merge(self):
        a = prog(["A"], [("h", [0]), ("f", [1])], [2, 2])
        b = prog(["A"], [("h", [0]), ("h", [0]), ("f", [1]), ("f", [2])], [3, 4])
        for modes in [set(), {"h"}, {"f"}, {"h", "f"}]:
            self.assertEqual(native_key(SIG, a, modes) == native_key(SIG, b, modes),
                             modes == {"h", "f"})

    def test_outputs_inputs_and_nullary_rules(self):
        empty = prog([], [], [])
        dead = prog([], [("unit", [])], [])
        self.assertEqual(native_key(SIG, empty), native_key(SIG, dead))
        self.assertNotEqual(native_key(SIG, prog(["A","A"], [], [0])),
                            native_key(SIG, prog(["A","A"], [], [1])))
        self.assertNotEqual(native_key(SIG, empty), native_key(SIG, prog(["A"], [], [])))

    def test_invalid_refs_rules_types_boundaries(self):
        for d in [prog([], [("h", [0])], []), prog(["A"], [("f", [0])], []),
                  prog(["A"], [("h", [])], []), prog([], [], [-1]),
                  prog([], [("?", [])], []), prog(["A"], [], [True])]:
            with self.assertRaises(ValueError):
                check(SIG, d)
        with self.assertRaises(ValueError):
            compose(SIG, ONCE, prog(["B"], [], []))
        with self.assertRaises(ValueError):
            native_key(SIG, ONCE, {"absent"})

    def test_gluing_ports_not_replaying_bindings(self):
        right = prog(["B", "B"], [("join", [1, 0]), ("f", [0])], [2, 3, 1])
        self.assertEqual(compose(SIG, TWICE, right), prog(["A"], [
            ["h", [0]], ["h", [0]], ["join", [2, 1]], ["f", [1]]], [3, 4, 2]))


if __name__ == "__main__":
    unittest.main()
