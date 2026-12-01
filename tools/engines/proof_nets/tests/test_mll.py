import copy
import itertools
import unittest

import mll_engine as producer
from checker_parts.mll import check_mll, mll_view


class MLLTests(unittest.TestCase):
    def record(self, name):
        return producer.synthesize(producer.demo_inputs()[name])

    def reject(self, record):
        with self.assertRaises(ValueError):
            check_mll(record)

    def test_all_demos_replay(self):
        for name, data in producer.demo_inputs().items():
            with self.subTest(name=name):
                r = producer.synthesize(data)
                self.assertEqual(check_mll(r)["status"], r["certificate"]["status"])
                self.assertEqual(data, r["certificate"]["states"][0])

    def test_connected_cycle_only(self):
        r = self.record("mll_connected_cycle")
        w = r["certificate"]["witness"]
        self.assertEqual((w["kind"], len(w["edges"])), ("cycle", 3))
        self.assertTrue(mll_view(r, {})["diagnostic"]["connected"])

    def test_two_parallel_edges_are_cycle(self):
        d = self.record("mll_connected_cycle")["input"]
        del d["nodes"]["T"]
        d.update(cuts={"K": ["a", "an"]}, conclusions=[])
        r = producer.synthesize(d)
        self.assertEqual(set(r["certificate"]["witness"]["edges"]), {"ax:A", "cut:K"})
        check_mll(r)

    def test_separated_forest_minimality(self):
        r = self.record("mll_separated")
        d = r["input"]
        d["nodes"]["T"] = {"op": "tensor", "left": "b", "right": "c"}
        for k, pol in [("c", "+"), ("cn", "-")]:
            d["nodes"][k] = {"op": "atom", "name": "C", "pol": pol}
        d["axioms"]["C"] = ["c", "cn"]
        d["conclusions"] = ["a", "an", "T", "bn", "cn"]
        r = producer.synthesize(d)
        self.assertEqual(r["certificate"]["witness"]["vertices"], ["a", "an"])
        self.assertTrue(mll_view(r, {})["diagnostic"]["acyclic"])
        r["certificate"]["witness"].update(vertices=["T","b","bn","c","cn"],
                                              edges=["ax:B","ax:C","prem:T:L","prem:T:R"])
        self.reject(r)

    def test_subtle_switching(self):
        r = self.record("mll_subtle")
        self.assertEqual(r["certificate"]["checks"], [{"switchings": 2, "trees": 1}])
        self.assertIsNone(mll_view(r,{})["highlight"])
        self.assertTrue(mll_view(r,{"switching":{"P":"L"}})["diagnostic"]["acyclic"])
        self.assertFalse(mll_view(r,{"switching":{"P":"R"}})["diagnostic"]["acyclic"])
        for change in ({"switching":{"P":"L"}}, {"switching":{}}, {"edges":[]},
                       {"vertices":["P","T","a","a"]}):
            fake = copy.deepcopy(r)
            fake["certificate"]["witness"].update(change)
            self.reject(fake)

    def test_global_shortest_cycle(self):
        d = self.record("mll_subtle")["input"]
        d["nodes"].update(x={"op":"atom","name":"X","pol":"+"},
                          y={"op":"atom","name":"X","pol":"-"})
        d["axioms"]["X"] = ["x","y"]
        d["cuts"]["K"] = ["x","y"]
        r = producer.synthesize(d)
        self.assertEqual(len(r["certificate"]["witness"]["edges"]), 2)
        r["certificate"]["witness"] = self.record("mll_subtle")["certificate"]["witness"]
        self.reject(r)

    def test_principal_trace(self):
        r = self.record("mll_principal")
        c = r["certificate"]
        self.assertEqual([s["rule"] for s in c["steps"]], ["principal","axiom","axiom"])
        self.assertEqual(c["states"][-1]["cuts"], {})
        self.assertTrue(all(s["trees"] == s["switchings"] for s in c["checks"]))
        check_mll(r)
        for mutate in (lambda c:c["steps"].pop(), lambda c:c["checks"].pop(),
                       lambda c:c["states"][-1]["conclusions"].reverse(),
                       lambda c:c["steps"][0].update(cut="fake")):
            fake = copy.deepcopy(r)
            mutate(fake["certificate"])
            self.reject(fake)

    def test_axiom_interface(self):
        r = self.record("mll_axiom_cut")
        c = r["certificate"]
        self.assertNotEqual(c["states"][0]["conclusions"],c["states"][-1]["conclusions"])
        self.assertEqual(len(c["states"][-1]["axioms"]), 1)
        check_mll(r)

    def test_malformed_structures(self):
        base = self.record("mll_principal")
        for mutate in (lambda d:d["nodes"]["a"].update(op="unit"),
                       lambda d:d["nodes"]["a"].update(pol="-"),
                       lambda d:d["nodes"]["T"].update(right="a"),
                       lambda d:d["cuts"]["K"].reverse() or d["cuts"]["K"].__setitem__(1,"a"),
                       lambda d:d["conclusions"].append("T"),
                       lambda d:d["nodes"]["T"].update(left="T")):
            r = copy.deepcopy(base)
            mutate(r["input"])
            with self.assertRaises(ValueError):
                producer.synthesize(r["input"])
            self.reject(r)

    def test_multiple_cuts(self):
        r = self.record("mll_independent")
        self.assertEqual(len(r["certificate"]["steps"]), 2)
        check_mll(r)

    def test_forged_summary_and_missing_evidence(self):
        r = self.record("mll_axiom_cut")
        for key in r["certificate"]:
            f = copy.deepcopy(r)
            del f["certificate"][key]
            self.reject(f)
        r["certificate"]["checks"][0]["trees"] = True
        self.reject(r)

    def test_disjoint_axiom_steps_commute(self):
        d = producer.demo_inputs()["mll_independent"]
        two_orders = [("J","K"),("K","J")]
        histories,ends = [],[]
        for order in two_orders:
            mid,first = producer._reduce(d,order[0])
            end,second = producer._reduce(mid,order[1])
            histories.append([first,second])
            ends.append(end)
            for state in [mid,end]:
                rec = producer.synthesize(state)
                self.assertEqual(check_mll(rec)["status"],"valid")
        self.assertNotEqual(*histories)
        self.assertEqual(*ends)

    def test_ax_cut_redirects_cut_and_parent_ports(self):
        d = producer.demo_inputs()["mll_axiom_cut"]
        d["nodes"].update(x={"op":"atom","name":"A","pol":"+"},
                          xn={"op":"atom","name":"A","pol":"-"})
        d["axioms"]["X"]=["x","xn"]
        d["cuts"]["Z"]=["an","x"]
        d["conclusions"]=["xn","aa"]
        r = producer.synthesize(d)
        self.assertEqual(r["certificate"]["states"][1]["cuts"]["Z"],["aan","x"])
        check_mll(r)
        d = producer.demo_inputs()["mll_principal"]
        d["cuts"]["K"].reverse()
        r = producer.synthesize(d)
        check_mll(r)
        d = producer.demo_inputs()["mll_independent"]
        d["cuts"]["K"].reverse()
        r = producer.synthesize(d)
        self.assertEqual(r["certificate"]["states"][-1]["nodes"]["T"]["left"],"a")
        check_mll(r)

    def test_principal_fresh_ids_skip_existing_cut(self):
        d = producer.demo_inputs()["mll_principal"]
        d["cuts"]["r0"] = d["cuts"].pop("K")
        r = producer.synthesize(d)
        self.assertEqual(list(r["certificate"]["steps"][0]["new_cuts"]),["r1","r2"])
        check_mll(r)

    def test_rejects_noncanonical_equal_length_witness(self):
        r = self.record("mll_connected_cycle")
        w = r["certificate"]["witness"]
        for key in ("vertices","edges"):
            w[key] = w[key][1:]+w[key][:1]
        self.reject(r)

    def test_small_exhaustive_oracle(self):
        # All 144 ordered choices of premises for two links with given creation
        # order, using four leaves. Check both switchings by direct path searches.
        base = producer.demo_inputs()["mll_separated"]
        tested = 0
        for ops in [("tensor","par"),("par","tensor")]:
            leaves = sorted(base["nodes"])
            for l,r in itertools.permutations(leaves,2):
                left = [x for x in leaves if x not in (l,r)] + ["C"]
                for u,v in itertools.permutations(left,2):
                    d = copy.deepcopy(base)
                    d["nodes"]["C"] = dict(op=ops[0],left=l,right=r)
                    d["nodes"]["D"] = dict(op=ops[1],left=u,right=v)
                    d["conclusions"] = sorted(set(left)-{u,v})+["D"]
                    rec = producer.synthesize(d)
                    check_mll(rec)
                    lengths,small_sides,tree_count = [],[],0
                    for side in ("left","right"):
                        es=list(map(tuple,d["axioms"].values()))
                        for name in ("C","D"):
                            f = d["nodes"][name]
                            for slot in (("left","right") if f["op"]=="tensor" else (side,)):
                                es.append((name,f[slot]))
                        # Count connected classes by enumerating exactly the
                        # subsets with no edge leaving. A graph with k classes
                        # has 2**k such subsets, including empty and full.
                        ns = sorted(d["nodes"])
                        closed=[]
                        for k in range(len(ns)+1):
                            for subset in itertools.combinations(ns,k):
                                if all((a in subset)==(b in subset) for a,b in es):
                                    closed.append(subset)
                                    if 0 < k < len(ns):
                                        small_sides.append(k)
                        if len(closed)==2 and len(es)==len(ns)-1:
                            tree_count+=1
                        for a,b in es:
                            rem = es.copy()
                            rem.remove((a,b))
                            walk=[(a,[a])]
                            while walk:
                                x,path=walk.pop()
                                for src,dst in rem:
                                    if x not in (src,dst):
                                        continue
                                    y = dst if x==src else src
                                    if y==b:
                                        lengths.append(len(path)+1)
                                    elif y not in path:
                                        walk.append((y,path+[y]))
                    self.assertEqual(rec["certificate"]["checks"][0]["trees"],tree_count)
                    w = rec["certificate"]["witness"]
                    if lengths:
                        self.assertEqual((w["kind"],len(w["edges"])),("cycle",min(lengths)))
                    elif small_sides:
                        self.assertEqual((w["kind"],len(w["vertices"])),("separation",min(small_sides)))
                    else:
                        self.assertIsNone(w)
                    tested+=1
        self.assertEqual(tested,144)

    def test_nonplanar_net_minor_and_all_switchings(self):
        r = self.record("mll_nonplanar")
        d = r["input"]
        self.assertEqual(r["certificate"]["checks"],[dict(switchings=256,trees=256)])
        check_mll(r)
        def subtree(root):
            seen, stack = set(),[root]
            while stack:
                v=stack.pop()
                seen.add(v)
                f=d["nodes"][v]
                if f["op"]!="atom":
                    stack.extend([f["left"],f["right"]])
            return seen
        rows = [subtree(f"R{i}") for i in range(3)]
        cols = [subtree(f"C{i}") for i in range(3)]
        for a,b in itertools.combinations(rows+cols,2):
            self.assertFalse(a & b)
        for row,col in itertools.product(rows,cols):
            self.assertEqual(sum(p in row and n in col for p,n in d["axioms"].values()),1)
