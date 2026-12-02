"""Regression tests for the exact universal affine certificate."""
import copy
import importlib.util
import itertools
import json
import pathlib
import unittest
import sys
import math

sys.dont_write_bytecode = True
from fractions import Fraction

PATH = pathlib.Path(__file__).with_name("checker.py")


def spec(n, operations=(), relations=()):
    return {"elements": [str(i) for i in range(n)], "operations": [
        {"symbol": name, "arity": k, "table": [f(*row)
         for row in itertools.product(range(n), repeat=k)]}
        for name, k, f in operations], "relations": [
        {"symbol": name, "arity": k, "table": table}
        for name, k, table in relations], "equations": []}


class AffineTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(PATH.is_file(), "the universal quotient and its verifier are missing")
        ref = importlib.util.spec_from_file_location("affine_core", PATH)
        self.core = importlib.util.module_from_spec(ref)
        ref.loader.exec_module(self.core)

    def run_case(self, source):
        cert = self.core.universal_affine(source)
        self.assertIs(self.core.verify_affine(source, json.loads(json.dumps(cert))), True)
        return cert

    def test_identity_universal_dimension_exceeds_faithful_line(self):
        src = spec(3, [("x", 1, lambda i: i)])
        self.assertEqual(self.run_case(src)["universal_dimension"], 2)
        self.assertEqual(src["operations"][0]["table"], [0, 1, 2])

    def test_three_state_reflection_has_a_faithful_line_quotient(self):
        src = spec(3, [("r", 1, lambda i: 2-i)])
        cert = self.run_case(src)
        pts = [[Fraction(*c) for c in v] for v in cert["coordinates"]]
        self.assertEqual([p[0] + 2*p[1] - 1 for p in pts], [-1,0,1])
        self.assertEqual([-(i-1) for i in range(3)], [j-1 for j in src["operations"][0]["table"]])

    def test_nonmedial_operation_has_faithful_two_dimensional_quotient(self):
        src = spec(4, [("o", 2, lambda x, y: 2*(x%2)+y//2)])
        cert = self.run_case(src)
        self.assertEqual((cert["universal_dimension"], cert["collapse_pairs"]), (2, []))

    def test_nand_collapses(self):
        cert = self.run_case(spec(2, [("g",2, lambda a,b:1-min(a,b))]))
        self.assertEqual((cert["universal_dimension"], cert["collapse_pairs"]), (0, [[0,1]]))

    def test_closure_requires_input_slice_stability(self):
        cert = self.run_case(spec(3, [("f",2,lambda i,j:int(i==j==1)),
                                      ("s",1,lambda i:(0,2,1)[i])]))
        self.assertEqual(cert["closure_ranks"], [1,2])

    def test_relation_midpoint_is_convex_forced(self):
        src = spec(6, [("f",2,lambda i,j:i//3+j//3)], [("q",1,[1,0,1,0,0,0])])
        cert = self.run_case(src)
        rr = cert["relation_forcing"][0]
        self.assertEqual(rr["affine_status"], "obstructed")
        self.assertEqual(rr["convex_status"], "obstructed")
        self.assertEqual(rr["false_tests"][0]["convex"],
                         {"kind":"combination","weights":[[1,2],[1,2]]})
        tamper = copy.deepcopy(cert)
        tamper["relation_forcing"][0]["false_tests"][0]["convex"]["weights"][0] = [2,2]
        with self.assertRaises(ValueError):
            self.core.verify_affine(src, tamper)

    def test_square_relation_has_convex_but_no_affine_definition(self):
        src = spec(4,[("o",2,lambda x,y:2*(x%2)+y//2)],[("r",1,[1,1,1,0])])
        rr = self.run_case(src)["relation_forcing"][0]
        self.assertEqual((rr["affine_status"], rr["convex_status"]), ("obstructed","feasible"))
        self.assertEqual(rr["false_tests"][0]["convex"]["kind"], "separator")

    def test_nullary_empty_and_full_relations(self):
        src = spec(1,[("k",0,lambda:0)],[("r",0,[0]),("s",0,[1]),("t",1,[0])])
        cert = self.run_case(src)
        self.assertEqual(cert["universal_dimension"], 0)
        for rr in cert["relation_forcing"]:
            self.assertEqual((rr["affine_status"],rr["convex_status"]),("feasible","feasible"))

    def test_strict_types_and_incomplete_proofs(self):
        src = spec(2,[("a",1,lambda i:i)],[("r",1,[0,1])])
        cert = self.run_case(src)
        for path, value in [(["universal_dimension"], True),(["coordinates",0,0],[False,1]),
                            (["relation_forcing",0,"false_tests"],[]),(["closure_ranks"],[0,0]),
                            (["native_operations",0,"matrices"],[])]:
            bad = copy.deepcopy(cert)
            node = bad
            for key in path[:-1]:
                node = node[key]
            node[path[-1]] = value
            with self.assertRaises(ValueError):
                self.core.verify_affine(src,bad)
        src["relations"][0]["table"] = [False,True]
        with self.assertRaises(ValueError):
            self.core.universal_affine(src)




class GeometryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ref=importlib.util.spec_from_file_location("q101_checker",PATH)
        cls.core=importlib.util.module_from_spec(ref)
        ref.loader.exec_module(cls.core)

    def test_opaque_labels_are_unicode_scalar_strings(self):
        source={"schema":"q101.spec/1","elements":["λ","漢"],"operations":[],"relations":[],"equations":[]}
        self.assertEqual(self.core.validate_source(source),2)
        source['elements'][0]=chr(0xD800)
        with self.assertRaises(ValueError):
            self.core.validate_source(source)
        source['elements'][0]='ok'
        source['operations']=[{'symbol':chr(0xDFFF),'arity':1,'table':[0,1]}]
        with self.assertRaises(ValueError):
            self.core.validate_source(source)

    def test_rational_gram_rank_is_not_rational_coordinate_dimension(self):
        self.assertEqual(self.core.rank([[2]]),1)
        self.assertNotEqual(math.isqrt(2)**2,2)
        self.assertEqual(sum(x*x for x in [1,1]),2)
        self.assertEqual(self.core.rank([[2,1],[1,2]]),2)
        self.assertNotEqual(math.isqrt(3)**2,3)
        factors=[[1,1,0],[1,0,1]]
        self.assertEqual([[sum(x*y for x,y in zip(a,b)) for b in factors] for a in factors],[[2,1],[1,2]])

    def test_rational_householder_product_has_order_three(self):
        normals=[[1,-1,0],[0,1,-1],[1,0,-1]]
        def h(v):
            q=sum(x*x for x in v)
            return [[Fraction(int(i==j))-Fraction(2*v[i]*v[j],q) for j in range(3)] for i in range(3)]
        def mul(a,b):
            return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        identity=[[Fraction(int(i==j)) for j in range(3)] for i in range(3)]
        rotation=mul(h(normals[0]),h(normals[1]))
        self.assertNotEqual(rotation,identity)
        self.assertEqual(mul(mul(rotation,rotation),rotation),identity)
        for normal in normals:
            self.assertEqual(mul(h(normal),h(normal)),identity)

    def test_ambient_quandle_laws_and_nonmediality(self):
        eq=self.core.polynomial_line_equation
        ops={"k7":{"kind":"reflect"}}
        x,y,z,w=(["v",i] for i in range(4))
        def q(a,b):
            return ["op","k7",a,b]
        self.assertTrue(eq(3,ops,q(x,x),x,1))
        self.assertTrue(eq(3,ops,q(x,q(x,y)),y,2))
        self.assertTrue(eq(3,ops,q(x,q(y,z)),q(q(x,y),q(x,z)),3))
        self.assertFalse(eq(3,ops,q(x,y),q(y,x),2))
        self.assertFalse(eq(3,ops,q(q(x,y),q(z,w)),q(q(x,z),q(y,w)),4))

    def test_deeper_mixed_circuit_defeats_compression_alone(self):
        table=[[0,0,2,3],[0,1,1,3],[2,1,2,3],[3,3,3,3]]
        def bits(a,b):
            return ((a>>0)&1,(a>>1)&1,(b>>0)&1,(b>>1)&1)
        def circuit(a,b,output_bit):
            values=bits(a,b)
            clauses=[]
            for u,v in itertools.product(range(4),repeat=2):
                if (table[u][v]>>output_bit)&1:
                    expected=bits(u,v)
                    clauses.append(min(x if wanted else 1-x for x,wanted in zip(values,expected)))
            return max(clauses,default=0)
        for a,b in itertools.product(range(4),repeat=2):
            self.assertEqual(table[a][b],table[b][a])
            self.assertEqual(table[a][b],circuit(a,b,0)+2*circuit(a,b,1))
        for a in range(4):
            self.assertEqual(table[a][a],a)
        self.assertNotEqual(table[table[0][1]][2],table[0][table[1][2]])
        self.assertFalse(self.core.indicator_bank([(0,0),(0,1),(1,0)]))

    def test_minimal_uniform_selector_obstruction(self):
        for output in (0,1):
            tab=[0,output,output,1]
            def f(a,b):
                return tab[2*a+b]
            for a,b,c in itertools.product(range(2),repeat=3):
                self.assertEqual(f(f(a,b),c),f(a,f(b,c)))
        hard=[[0,0,2],[0,1,1],[2,1,2]]
        self.assertNotEqual(hard[hard[0][1]][2],hard[0][hard[1][2]])

    def test_box_pool_dependency_filter_preserves_essential_positions(self):
        d={"arity":3,"table":[int((a+b+c)%2==0) for a,b,c in itertools.product(range(2),repeat=3)]}
        self.assertEqual(self.core.essential_positions(d,2),(0,1,2))
        for p in self.core.profiles():
            if p['family'] in ('affine','euclidean','order','mixed'):
                for descriptor,table in self.core.relation_programs(p['key'],3,(0,1,2)):
                    self.assertNotEqual(descriptor['kind'],'linear')

if __name__ == "__main__":
    unittest.main()
