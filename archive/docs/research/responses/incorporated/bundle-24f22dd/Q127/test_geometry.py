import unittest
from dataclasses import replace
from unittest.mock import patch

from geometry import Compiler
from native_oracle import native_key


SIG = {"h": (["A"], "B"), "k": (["A"], "B"), "g": (["B"], "C"), "p": (["B","B"], "C")}

def term(ops, outs, ins=("A",)):
    return {"inputs": list(ins), "bindings": ops, "outputs": outs}

def app(f, *args):
    return [f, list(args)]

ONE = term([app("h",0)], [1,1])
TWO = term([app("h",0), app("h",0)], [1,2])

def law(a,b):
    return {"left":a, "right":b}

def compiler(*eqs):
    return Compiler({"signature":SIG, "equations":list(eqs)})


class GeometryTests(unittest.TestCase):
    def test_discover_from_projection_and_soundly_reject_opaque_context(self):
        l = term([app("h",0),app("h",0),app("k",0)], [3,1,2])
        r = term([app("k",0),app("h",0)], [1,2,2])
        c = compiler(law(l,r))
        self.assertEqual(c.mergeable, {"h"})
        self.assertEqual(c.certificates["h"]["slots"], (1,2))
        wrapped = law(term(TWO["bindings"]+[app("p",1,2)],[3]), term(ONE["bindings"]+[app("p",1,1)],[2]))
        with self.assertRaises(ValueError):
            compiler(wrapped)

    def test_input_routing_and_diagonal_only_law(self):
        weak_one = term([app("h", 0)], [2, 2], ["A", "A"])
        weak_two = term([app("h", 0), app("h", 0)], [2, 3], ["A", "A"])
        c = compiler(law(weak_one, weak_two))
        self.assertEqual(c.mergeable, {"h"})
        self.assertEqual(c.certificates["h"]["input_routing"], (0, 0))
        diagonal_one = term([app("p", 0, 0)], [1, 1], ["B"])
        diagonal_two = term([app("p", 0, 0), app("p", 0, 0)], [1, 2], ["B"])
        with self.assertRaises(ValueError):
            compiler(law(diagonal_one, diagonal_two))

    def test_schedule_and_sharing_and_cut(self):
        ident, project = term([], [0,1],["B","B"]), term([], [0],["B","B"])
        for c in [compiler(), compiler(law(ONE,TWO))]:
            key = lambda p:c.key(c.depict(p))
            self.assertEqual(key(ONE)==key(TWO), "h" in c.mergeable)
            self.assertEqual(key(TWO), key(term(TWO["bindings"],[2,1])))
            for post, same in [(ident,"h" in c.mergeable),(project, True)]:
                ds = [c.compose(c.depict(pre), c.depict(post)) for pre in (ONE,TWO)]
                self.assertEqual(c.key(ds[0])==c.key(ds[1]), same)
            hk = term([app("h",0),app("k",0)], [1,2])
            kh = term([app("k",0),app("h",0)], [2,1])
            self.assertEqual(key(hk),key(kh))
            self.assertNotEqual(key(hk),key(term(kh["bindings"],[1,2])))

    def test_renumbering_and_validation(self):
        c=compiler(law(ONE,TWO))
        d=c.depict(term([app("h",0),app("g",1)], [2]))
        reverse=replace(d, operations=(("h",(0,)),("g",(1,))), outputs=(2,))
        self.assertNotEqual(d,reverse)
        self.assertEqual(c.key(d),c.key(reverse))
        self.assertEqual(c.key(d),c.key(c.depict(c.decode(reverse))))
        for bad in [replace(d,outputs=()), replace(d,outputs=(99,)), 
                    replace(d,operations=(("h",(0,)),("g",(0,)))),
                    replace(d,operations=(("h",(0,)),("g",(1,1)))),
                    replace(d,operations=(("h",(0,)),("h",(0,))),outputs=(1,2))]:
            with self.assertRaises(ValueError):
                c.verify(bad)
        unary = Compiler({"signature":{"a":(["A"],"A")},"equations":[]})
        loop = unary.depict(term([app("a",0)],[1]))
        with self.assertRaises(ValueError):
            unary.verify(replace(loop,operations=(("a",(1,)),)))

    def test_merge_across_seam_and_protected_premises(self):
        c=compiler(law(ONE,TWO))
        left = c.depict(term([app("h",0)],[0,1]))
        right = c.depict(term([app("h",0)],[1,2],["A","B"]))
        self.assertEqual(c.key(c.compose(left,right)), c.key(c.depict(ONE)))
        g = law(term([app("g",0)], [1,1], ["B"]),term([app("g",0),app("g",0)],[1,2],["B"]))
        c = compiler(g)
        p = term(TWO["bindings"]+[app("g",1),app("g",2)], [3,4])
        self.assertEqual(len(c.depict(p).operations),4)
        with self.assertRaises(ValueError):
            c.compose(c.depict(ONE), c.depict(TWO))

    def test_graph_runtime_does_not_use_native_oracle(self):
        c=compiler(law(ONE,TWO))
        with patch("native_oracle.native_key",side_effect=AssertionError):
            d=c.depict(TWO)
            c.verify(d)
            self.assertEqual(c.key(c.compose(d,c.depict(term([], [0], ["B","B"])))),
                             c.key(c.depict(term([app("h",0)],[1]))))
            native = c.decode(d)
        self.assertEqual(native_key(SIG,native,{"h"}),native_key(SIG,ONE,{"h"}))


if __name__ == "__main__":
    unittest.main()
