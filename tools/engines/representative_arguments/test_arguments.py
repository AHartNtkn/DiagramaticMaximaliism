"""Exercise changed mathematical sources and native readings."""
import copy
from fractions import Fraction
import itertools
import json
from pathlib import Path
import unittest

import affine
import cone
import engine
import network
import panels


EXAMPLES = Path(__file__).parent / "examples"


def sample(name):
    return json.loads((EXAMPLES / name).read_text())


class RepresentativeArguments(unittest.TestCase):
    def test_whole_walk_tuple_survives_vertex_identifications(self):
        source = sample("shared.json")
        proof = network.produce(source)
        network.check_proof(source, proof)
        for images in itertools.product(["east", "west", "north"], repeat=3):
            remap = dict(zip(source["premise"]["vertices"], images))
            edges = [dict(e, src=remap[e["src"]], dst=remap[e["dst"]]) for e in source["premise"]["edges"]]
            instance = {"graph": {"vertices": sorted(set(images)), "edges": edges},
                        "premise_match": {"vertices": remap, "edges": {e["id"]: e["id"] for e in edges}}}
            actual = network.read_native(source, proof, instance)
            self.assertEqual(actual["walks"], [["ea", "ed"], ["eb", "ed"]])
            network.check_native(source, instance, actual)

        changed = copy.deepcopy(source)
        changed["premise"]["vertices"].append("other")
        changed["premise"]["edges"][1]["dst"] = "other"
        changed["premise"]["edges"].append({"id": "separate", "src": "other", "dst": "y", "label": "d"})
        refutation = network.produce(changed)
        self.assertEqual(network.check_proof(changed, refutation)["checked"], "FALSE")
        changed["goal"]["walks"][1]["edge_slots"][-1] = "independent"
        self.assertEqual(network.produce(changed)["status"], "VALID")

    def test_regex_reader_returns_an_actual_join_under_folding(self):
        source = sample("regular.json")
        proof = panels.Engine(source).produce()
        self.assertEqual(panels.check_certificate(source, proof)["checked"], "VALID")
        graph = {"vertices": ["a", "b"], "edges": [
            {"id": a+b, "src": a, "dst": b, "label": "step"} for a,b in itertools.product("ab", repeat=2)]}
        for length in range(1,5):
            for vertices in itertools.product("ab", repeat=length+1):
                walk = [a+b for a,b in zip(vertices, vertices[1:])]
                match = {"vertices": {"s": vertices[0], "t": vertices[-1]}, "walks": [walk]}
                actual = panels.readback(source, graph, match)
                self.assertEqual(actual["walks"], [[walk[0]], walk[1:]])
                self.assertEqual(actual["vertices"]["mid"], vertices[1])
                panels.check_readback(source, graph, match, actual)
        self.assertEqual(panels.Engine(source).produce(1)["status"], "UNKNOWN")

    def test_the_law_changes_the_support_of_the_same_reading(self):
        full = sample("box.json")
        linear = copy.deepcopy(full)
        linear["monomials"].pop()
        for source in (full, linear):
            data, cert, _ = affine.design(source)
            for i,j in itertools.product(range(5),repeat=2):
                x,y = [i,2], [2+j,2]
                # Here (x,y) is in [0,2] x [1,3].
                c = [1,1,0,2] if source is full else [1,1,0]
                r = engine.local_evaluation(source,data,cert,{"coefficients":c,"point":[x,y]})
                px,py = Fraction(*x), Fraction(*y)
                expected = 1 + px + (2*px*py if source is full else 0)
                self.assertEqual(Fraction(*r["value"]), expected)
                if source is full:
                    self.assertEqual(len(r["support"]), (1 + int(0<i<4))*(1 + int(0<j<4)))
                elif (i,j)==(2,2):
                    self.assertEqual(len(r["support"]), 2)

    def test_three_measurements_cover_a_triangle_inside_the_box(self):
        source = {"name":"three measurements", "box":[[0,2],[0,2]], "monomials":[[0,0],[1,0],[0,1]],
                  "observations":[{"name":s,"point":p} for s,p in
                                  [("origin",[0,0]),("east",[2,0]),("north",[0,2])]]}
        compiled, cert, _ = affine.design(source)
        for i,j in itertools.product(range(9),repeat=2):
            point=[[i,4],[j,4]]
            r=engine.local_evaluation(source,compiled,cert,{"point":point,"coefficients":[2,-1,-1]})
            self.assertEqual(Fraction(*r["value"]), 2-Fraction(i+j,4))
            if i+j > 8:
                self.assertEqual(r["status"], "COUNTEREXAMPLE")
            else:
                self.assertEqual(list(map(lambda v: Fraction(*v), r["weights"])),
                                 [1-Fraction(i+j,8), Fraction(i,8), Fraction(j,8)])

    def test_point_refutes_the_claim_only_with_native_counterexample(self):
        source = {"name":"quadratics","box":[[0,1]],"monomials":[[0],[1],[2]],
                  "observations":[{"name":"left","point":[0]},{"name":"right","point":[1]}]}
        compiled, cert, _ = affine.design(source)
        self.assertEqual(cert["status"], "GUARDED_ATLAS")
        for c, status in [([[1,2],-4,4],"COUNTEREXAMPLE"), ([1,0,0],"NO_POSITIVE_IDENTITY_AT_POINT")]:
            r = engine.local_evaluation(source, compiled, cert, {"point":[[1,2]],"coefficients":c})
            self.assertEqual(r["status"], status)
        source["nonpositive_coefficients"]=[[2]]
        compiled, cert, _ = affine.design(source)
        r = engine.local_evaluation(source,compiled,cert,{"point":[[1,2]],"coefficients":[1,1,-1]})
        self.assertEqual(r["value"], [5,4])
        self.assertEqual(len(r["terms"]),3)


if __name__ == "__main__":
    unittest.main()
