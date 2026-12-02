"""Mathematical controls for the independent finite checker."""
import copy
from itertools import combinations, product
import unittest
from fractions import Fraction

import finite_check as fc


def singleton():
    return dict(schema="q103.finite/1", id="s", states=["x"], legal=["x"],
                observation={"x": "o"}, task={"x": "t"}, grid="1",
                viewport=["0", "1"], geometry={"x": ["1/2"]},
                design={"gestures": "fixed"})


def singleton_report():
    candidate = dict(repair={"x": "x"}, observation={"x": "0"}, views=[],
                     cue_tests={}, geometry={"x": ["1/2"]}, gestures=[], coupled=[])
    quality = dict(contract_satisfied=True, valid_retraction=True, cue_sound=True, viewport_ok=True,
                   grid_adequate=True, observation_adequate=True, laws_A=[],
                   laws_AL=[], laws_ALE=[], constraints=[], commuting_views=[],
                   E0=[], E1=[], E2=[], E3=[], capabilities=[], cue_evidence=[],
                   cue_certified=["x"], unwarranted=[], repair_fidelity=[],
                   view_size=0, observation_size=1, dimension=1, grid_margin="0",
                   task_radius="inf")
    return dict(schema="q103.finite.result/1", id="s",
                scope="exhaustive declared finite design contract", baseline=None,
                counts=dict(generated=1, admissible=1, frontier=1),
                frontier=[dict(candidate=candidate, audit=dict(failures=[],
                    hard_failures=[],quality=quality), comparison=None)],
                obstructions=[], status="synthesized")


class IndependentCheckerTests(unittest.TestCase):
    def test_exact_singleton_frontier(self):
        self.assertTrue(fc.check(singleton(), singleton_report()))

    def test_frontier_requires_exact_quality_and_completeness(self):
        for change in ("margin", "omit", "dominance"):
            report = copy.deepcopy(singleton_report())
            if change == "margin":
                report["frontier"][0]["audit"]["quality"]["grid_margin"] = "1/2"
            elif change == "omit":
                report["frontier"] = []
                report["counts"]["frontier"] = 0
            else:
                report["frontier"][0]["comparison"] = {"relation": "dominates"}
            with self.subTest(change=change), self.assertRaises(ValueError):
                fc.check(singleton(), report)

    def test_clipped_grid_boundary_and_negative_tie(self):
        self.assertEqual(fc.cell_sites(Fraction(-3, 2), Fraction(-1, 2), Fraction(1)),
                         [Fraction(-1), Fraction(-1, 2)])

    def test_view_count_and_signed_voronoi_margin(self):
        from finite_input import normalize
        spec = normalize(dict(schema="q103.finite/1", id="r", states=["v","n","u"],
            legal=["u","v"], task={"u":"a","v":"b"}, observation={"u":"x","v":"y"},
            points={"u":["0"],"v":["2"],"n":["3"]}, geometry={"u":["0"],"v":["1"]},
            viewport=["0","1"], grid="1", design={"gestures":"fixed"},
            views=[dict(id="p",projection={"u":"x","n":"x","v":"y"},enrich=True)],
            laws=[dict(id="ambient",truth=["n","u","v"]),dict(id="after",truth=["u","v"])]))
        audits = [(row, fc.evaluate(spec,row)) for row in fc.candidates(spec)]
        self.assertEqual(len(audits),3)
        for row,audit in audits:
            q = audit["quality"]
            close = row["repair"]["n"] == "v"
            self.assertEqual(q["voronoi_margin"], "1" if close else "-2")
            self.assertEqual(q["laws_AL"], ["ambient"])
            self.assertEqual(q["laws_ALE"], ["after","ambient"])
            self.assertEqual(bool(audit["hard_failures"]),close and q["view_size"]==2)

    def test_grid_extrema_affine_geometry_is_derived_from_coordinate_values(self):
        # x=-1,0,1 is nonconstant; y=5 is constant. Three ordered endpoint
        # pairs cross three constant-coordinate sites, plus the original chart.
        spec = dict(legal=["lo","mid","hi"],grid="1",viewport=["0","2"],
                    geometry={"lo":["-1","5"],"mid":["0","5"],"hi":["1","5"]},
                    design={"geometry":"affine","charts":"grid_extrema"})
        expected = {tuple((str(x),str(y)) for x in (a,(a+b)/2,b))
                    for a,b in combinations(map(Fraction,[0,1,2]),2) for y in range(3)}
        expected.add((("-1","5"),("0","5"),("1","5")))
        actual = {tuple(tuple(g[s]) for s in spec["legal"]) for g in fc.geometry_maps(spec)}
        self.assertEqual(actual,expected)

    def test_refinements_and_permitted_positive_conjunctions(self):
        from finite_input import normalize
        spec = normalize(dict(schema="q103.finite/1", id="p", states=["c","a","b"],
            legal=["c","a","b"], task={"c":"3","a":"2","b":"1"},
            observation={"c":"o","a":"o","b":"o"}, grid="1",viewport=["0","2"],
            design={"observations":"refine"}, cues=[dict(id="sense",meaning=["a","b"],
                    required_true=["a"],test=["b","a"],mode="strengthen")]))
        counts = []
        for obs in fc.observation_maps(spec):
            tests = list(fc.cue_maps(spec,obs))
            counts.append(len(tests))
            for row in tests:
                self.assertIn("a",row["sense"])
                self.assertNotIn("c",row["sense"])
        self.assertEqual(sorted(counts),[0,0,1,1,2])

    def test_exhaustive_retractions_and_least_view_partitions(self):
        from finite_input import normalize
        m, c = ["b","w","a","z"], ["a","b"]
        input_spec = dict(schema="q103.finite/1",id="r",states=m,legal=c,
                          task=dict(zip(c,c)),observation=dict(zip(c,c)),grid="1",viewport=["0","1"])
        for bits in product("01",repeat=len(m)):
            p = dict(zip(m,bits))
            spec = normalize({**input_spec, "views":[dict(id="v",projection=p,enrich=True)]})
            repairs = list(fc.repair_maps(spec))
            self.assertEqual({tuple(r[s] for s in m) for r in repairs},
                             {row for row in product(c,repeat=len(m))
                              if all(row[m.index(s)] == s for s in c)})
            for r in repairs:
                options = list(fc.view_maps(spec,r))
                factors = all(p[s] != p[t] or p[r[s]] == p[r[t]]
                              for s,t in combinations(m,2))
                self.assertEqual(len(options),1 if factors else 2)
                q, v = options[-1][0]["projection"], options[-1][0]["repair"]
                self.assertTrue(all(q[r[s]] == v[q[s]] for s in m))
                self.assertTrue(all((q[s] == q[t]) == ((p[s],p[r[s]]) == (p[t],p[r[t]]))
                                    for s,t in combinations(m,2)))

    def test_all_three_state_single_command_traces(self):
        from finite_engine import epistemic
        c = ["q","x","s"]
        for values in product(["0","1"],repeat=3):
            obs = dict(zip(c,values))
            for targets in product(c + [None,"outside"],repeat=3):
                command = dict(id="f",transition=dict(zip(c,targets)))
                rule = {s:(("refuse",s) if to is None else ("error",s) if to not in c
                           else ("ok",to)) for s,to in zip(c,targets)}
                records = {}
                for start in c:
                    state = start
                    record = [obs[start]]
                    # A pair with equal start observations either repeats a
                    # pair of hidden states or first disagrees within |C|² steps.
                    for _ in range(len(c)**2):
                        status,state = rule[state]
                        record.append((status,obs[state]))
                    records[start] = record
                expected = {pair for pair in combinations(c,2)
                            if records[pair[0]] != records[pair[1]]}
                checker_pairs = {pair for pair in combinations(c,2)
                                 if fc.trace_diff(*pair,[command],c,obs)}
                producer = epistemic({"legal":c},dict(observation=obs,gestures=[command],coupled=[]))
                self.assertEqual(expected, checker_pairs)
                self.assertEqual(expected, set(map(tuple,producer["E2"])))

    def test_all_two_state_observable_cue_repairs(self):
        from finite_engine import cue_options
        from finite_input import normalize
        c = ["b","a"]
        powerset = [frozenset(x) for i in range(3) for x in combinations(c,i)]
        base = dict(schema="q103.finite/1",id="cue",states=c,legal=c,
                    task=dict(zip(c,c)),grid="1",viewport=["0","1"])
        for same,meaning,old,req,mode,pure in product((False,True),powerset,powerset,powerset,
                                                     ("strengthen","replace","exact"),(False,True)):
            obs = dict(zip(c,["o","o" if same else "p"]))
            cue = dict(id="test",meaning=sorted(meaning),test=sorted(old),
                       required_true=sorted(req),mode=mode,task_pure=pure)
            spec = normalize({**base,"observation":obs,"cues":[cue]})
            expected = {v for v in powerset if
                        req <= v <= meaning and (not same or len(v) != 1)
                        and (mode != "exact" or v == meaning)
                        and (mode != "strengthen" or v <= old)
                        and (not pure or len(v) == 1)}
            emitted = {frozenset(x) for x in cue_options(spec,obs,cue)}
            replayed = {frozenset(x["test"]) for x in fc.cue_maps(spec,obs)}
            self.assertEqual(emitted,expected)
            self.assertEqual(replayed,expected)

    def test_objective_order_requires_coordinatewise_inclusion(self):
        self.assertEqual(fc.compare({"unwarranted":[["a","b"]]},
                                    {"unwarranted":[["a","b"],["a","c"]]})["relation"],
                         "dominates")
        self.assertEqual(fc.compare_value(["b"],["a"]),"incomparable")
        self.assertEqual(fc.compare_value(None,"0"),"incomparable")

    def test_improvement_magnitudes_and_signed_set_direction(self):
        new = dict(grid_margin="1/2",dimension=1,unwarranted=[["p","b"]],valid_retraction=True,
                   voronoi_margin="1",task_radius="inf")
        old = dict(grid_margin="1/3",dimension=2,unwarranted=[["p","a"]],valid_retraction=False,
                   voronoi_margin=None,task_radius="2")
        result = fc.compare(new,old)
        delta = {k: rec["improvement"] for k,rec in result["changes"].items()}
        self.assertEqual(delta,dict(grid_margin="1/6",dimension="1",
            unwarranted={"gained":[["p","a"]],"lost":[["p","b"]]},
            valid_retraction="1",voronoi_margin=None,task_radius="inf"))

    def test_coupled_view_impossibility_and_required_law_witnesses(self):
        from finite_input import normalize
        m,c = ["b","w","a"],["a","b"]
        spec = normalize(dict(schema="q103.finite/1",id="forcing",states=m,legal=c,
            task=dict(zip(c,c)),observation=dict(zip(c,c)),grid="1",viewport=["0","1"],
            laws=[dict(id="f",truth=["a"],required=True)],
            views=[dict(id="p",projection=dict(zip(m,["B","A","A"]))),
                   dict(id="q",projection=dict(zip(m,["Q","Q","P"])))]))
        obstructions = fc.witnesses(spec,None,2,0,False)
        self.assertIn(dict(kind="legal_law_counterexample",law="f",state="b"),obstructions)
        self.assertIn(dict(kind="coupled_view_conflict",state="w",requirements=[
            dict(view="p",value="A",targets=["a"]),dict(view="q",value="Q",targets=["b"])]),
            obstructions)

    def test_undefined_compositions_have_no_commuting_value(self):
        from finite_input import normalize
        spec = singleton()
        spec.update(baseline=dict(repair={},view_repairs={"p":{}}),
                    views=[dict(id="p",projection={"x":"v"})])
        data = normalize(spec)
        audit = fc.evaluate(data,fc.baseline_candidate(data))
        self.assertIn(dict(kind="view_commutation",id="p",state="x",left=None,right=None),
                      audit["hard_failures"])

    def test_trace_status_and_interleaved_commands(self):
        states = ["s", "t", "v", "w"]
        obs = dict.fromkeys(states, "p")
        ordinary = [{"id": "step", "transition": dict(zip(states, ["v","w","v","w"]))}]
        coupled = [{"id": "sense", "transition": dict(zip(states, ["s","t","v",None]))}]
        self.assertFalse(fc.trace_diff("s", "t", ordinary, states, obs))
        self.assertTrue(fc.trace_diff("s", "t", ordinary + coupled, states, obs))


if __name__ == "__main__":
    unittest.main()
