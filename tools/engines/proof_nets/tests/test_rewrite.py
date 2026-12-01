import unittest

import rewrite_engine as engine
from checker_parts.rewrite import check_rewrite, rewrite_view


def system(rules, **updates):
    alphabet = set("".join(lhs + rhs for lhs, rhs in rules))
    result = {"domain": "string", "rules": [{"id": str(i), "lhs": lhs, "rhs": rhs}
                                          for i, (lhs, rhs) in enumerate(rules)],
              "termination": {"type": "positive_weights", "weights": dict.fromkeys(alphabet, 1)}}
    return dict(result, **updates)


class RewriteTests(unittest.TestCase):
    def roundtrip(self, src):
        record = engine.synthesize(src)
        self.assertEqual(check_rewrite(record)["status"], record["certificate"]["status"])
        return record

    def test_every_demo(self):
        statuses = {self.roundtrip(v)["certificate"]["status"] for v in engine.demo_inputs().values()}
        self.assertEqual(statuses, {"confluent", "nonconfluent"})

    def test_self_overlaps_and_inclusions(self):
        rec = self.roundtrip(system([("abab", "ab"), ("ba","b")]))
        peaks = rec["certificate"]["peaks"]
        self.assertTrue(any(p["outer"] == "0" and p["inner"] == "0" and p["at"] == 2 for p in peaks))
        self.assertTrue(any(p["outer"] == "0" and p["inner"] == "1" and p["at"] == 1 for p in peaks))

    def test_empty_and_no_peaks(self):
        rec = self.roundtrip(system([]))
        self.assertEqual(rewrite_view(rec, {})["peak"], -1)

    def test_forged_diamond(self):
        rec = self.roundtrip(system([("aa","a"), ("ab","a")]))
        p = next(x for x in rec["certificate"]["peaks"] if x["left_steps"])
        p["endpoint"] = "unreachable"
        with self.assertRaises(ValueError): check_rewrite(rec)

    def test_omitted_pair(self):
        rec = self.roundtrip(system([("aa","a")]))
        rec["certificate"]["peaks"].pop()
        with self.assertRaises(ValueError): check_rewrite(rec)

    def test_wrong_position(self):
        rec = self.roundtrip(system([("aa","a"), ("ab","a")]))
        p = next(x for x in rec["certificate"]["peaks"] if x["right_steps"])
        p["right_steps"][0]["position"] = 99
        with self.assertRaises(ValueError): check_rewrite(rec)

    def test_fake_normal_or_incomplete_disjointness(self):
        rec = self.roundtrip(system([("aa","b"), ("ab","b")]))
        p = rec["certificate"]["peaks"][rec["certificate"]["witness"]]
        self.assertEqual(p["outcome"], "disjoint")
        for field, fake in [("right_normal", p["source"]), ("left_states", [])]:
            old = p[field]
            p[field] = fake
            with self.assertRaises(ValueError): check_rewrite(rec)
            p[field] = old

    def test_altered_rule_and_duplicate_ids(self):
        rec = self.roundtrip(system([("aa","a"), ("ab","a")]))
        rec["input"]["rules"][1]["rhs"] = "b"
        with self.assertRaises(ValueError): check_rewrite(rec)
        rec["input"]["rules"][1]["id"] = "0"
        with self.assertRaises(ValueError): engine.synthesize(rec["input"])
        with self.assertRaises(ValueError): check_rewrite(rec)

    def test_termination(self):
        for evidence in [{"type":"trust-me"}, {"type":"positive_weights","weights":{"a": False}}]:
            with self.assertRaises(ValueError):
                engine.synthesize(system([("aa","a")], termination=evidence))
        rec = self.roundtrip(system([("aa","a")]))
        rec["input"]["rules"][0]["rhs"] = "aaa"
        with self.assertRaises(ValueError): check_rewrite(rec)

    def test_short_budget(self):
        src = system([("aa","a"), ("ab","a")], max_states=1)
        rec = self.roundtrip(src)
        self.assertEqual(rec["certificate"]["status"], "unknown")

    def test_renamed_apart(self):
        x = {"var":"x"}
        def f(name, arg): return {"fun":name, "args":[arg]}
        src = {"domain":"term","rules":[{"id":"F","lhs":f("f",f("g",x)),"rhs":x},
                                       {"id":"G","lhs":f("g",f("h",x)),"rhs":x}],
               "termination":{"type":"positive_weights","weights":{"f":1,"g":1,"h":1}}}
        rec = self.roundtrip(src)
        p = next(p for p in rec["certificate"]["peaks"] if p["outer"]=="F" and p["inner"]=="G")
        self.assertEqual(p["substitution"], {"O/x":f("h",{"var":"I/x"})})
        p["substitution"] = {"x": f("h",x)}
        with self.assertRaises(ValueError): check_rewrite(rec)

    def test_path_splice(self):
        graph = engine.word_path("taba")
        edited = engine.splice_path(graph, 1, "ab", "a")
        self.assertEqual(engine.path_word(edited), "taa")
        self.assertTrue(set([0,3]) <= set(edited["labels"]))
        self.assertEqual(engine.path_word(engine.splice_path(graph, 1, "ab", "")), "ta")
        self.assertEqual(engine.path_word(engine.splice_path(engine.word_path("a"), 0, "a", "")), "")
        with self.assertRaises(ValueError): engine.splice_path(graph, 1, "aa", "a")
        graph["wires"].pop()
        with self.assertRaises(ValueError): engine.path_word(graph)

    def test_tree_ports_context_and_nonlinear_match(self):
        def app(f,*xs): return {"fun":f,"args":list(xs)}
        x = {"var":"x"}
        k,a = app("k"),app("a")
        tree = engine.term_tree(app("outer",k,app("dup",a,a)))
        replaced = engine.splice_tree(tree,[1],app("dup",x,x),app("wrap",x))
        self.assertEqual(engine.tree_term(replaced),app("outer",k,app("wrap",a)))
        self.assertEqual(tree["wires"][(-1,0)],replaced["wires"][(-1,0)])
        self.assertEqual(tree["wires"][(0,0)],replaced["wires"][(0,0)])
        with self.assertRaises(ValueError):
            engine.splice_tree(engine.term_tree(app("dup",a,k)),[],app("dup",x,x),x)
        # The output tree builds two distinct copies of the matched subtree.
        copied = engine.splice_tree(engine.term_tree(app("w",a)),[],app("w",x),app("dup",x,x))
        self.assertEqual(engine.tree_term(copied),app("dup",a,a))
        root = copied["wires"][(-1,0)]
        self.assertNotEqual(copied["wires"][(root,0)],copied["wires"][(root,1)])
        copied["wires"][(root,1)] = copied["wires"][(root,0)]
        with self.assertRaises(ValueError): engine.tree_term(copied)

    def test_distinct_normals_do_not_imply_disjointness(self):
        src = system([("a","b"),("a","c"),("b","d"),("b","e"),("c","d"),("c","f")],
                     termination={"type":"positive_weights","weights":
                                  {"a":3,"b":2,"c":2,"d":1,"e":1,"f":1}})
        rec = self.roundtrip(src)
        p = next(p for p in rec["certificate"]["peaks"] if p["outer"]=="0" and p["inner"]=="1")
        self.assertEqual(p.pop("endpoint"), "d")
        p.update(outcome="disjoint",left_states=["b","d","e"],right_states=["c","d","f"],
                 left_normal="e",right_normal="f",
                 left_steps=[{"rule":"3","position":0,"before":"b","after":"e"}],
                 right_steps=[{"rule":"5","position":0,"before":"c","after":"f"}])
        with self.assertRaisesRegex(ValueError,"intersect"): check_rewrite(rec)

    def test_occurs_check(self):
        x = {"var":"x"}
        def f(name,*args): return {"fun":name,"args":list(args)}
        a,b = f("P",x,f("g",x)),f("P",f("g",x),x)
        src = {"domain":"term","rules":[{"id":"A","lhs":a,"rhs":x},{"id":"B","lhs":b,"rhs":x}],
               "termination":{"type":"positive_weights","weights":{"P":1,"g":1}}}
        rec = self.roundtrip(src)
        self.assertEqual([(p["outer"],p["inner"]) for p in rec["certificate"]["peaks"]],
                         [("A","A"),("B","B")])

    def test_doubled_variable_weight(self):
        x = {"var":"x"}
        src = {"domain":"term","rules":[{"id":"A","lhs":{"fun":"F","args":[x]},
                                       "rhs":{"fun":"G","args":[x,x]}}],
               "termination":{"type":"positive_weights","weights":{"F":100,"G":1}}}
        with self.assertRaises(ValueError): engine.synthesize(src)
        with self.assertRaises(ValueError): check_rewrite({"kind":"rewrite","input":src,"certificate":{}})

    def test_shortest_negative_traces(self):
        src = system([("a","b"),("a","c"),("b","d"),("b","e"),("e","d")],
                     termination={"type":"positive_weights","weights":{"a":4,"b":3,"c":1,"d":1,"e":2}})
        rec = self.roundtrip(src)
        p = next(p for p in rec["certificate"]["peaks"] if p["outer"]=="0" and p["inner"]=="1")
        p["left_steps"] = [{"rule":"3","position":0,"before":"b","after":"e"},
                           {"rule":"4","position":0,"before":"e","after":"d"}]
        with self.assertRaisesRegex(ValueError,"shortest"): check_rewrite(rec)

    def test_impossible_resource_excuse(self):
        rec = self.roundtrip(system([("aa","a")],max_states=1))
        p = rec["certificate"]["peaks"][0]
        del p["endpoint"]
        p["outcome"] = "unknown"
        with self.assertRaisesRegex(ValueError,"unknown"): check_rewrite(rec)

    def test_view_controls_are_safe_integers_before_clamping(self):
        records = [self.roundtrip(system([])), self.roundtrip(system([("aa","a"),("ab","a")]))]
        for rec in records:
            for field in ("peak","step"):
                for bad in ("1", None, True, False, 1.5, float("nan"), float("inf"),
                            -float("inf"), 2**53, -(2**53), 2.0**53):
                    with self.subTest(empty=not rec["certificate"]["peaks"],field=field,bad=bad):
                        with self.assertRaises(ValueError): rewrite_view(rec,{field:bad})
        rec = records[1]
        result = rewrite_view(rec,{"peak":2.0,"step":float(2**53-1)})
        self.assertEqual((result["peak"],result["step"]), (2,1))
        self.assertIs(type(result["peak"]),int)
        self.assertIs(type(result["step"]),int)
        self.assertEqual(rewrite_view(rec,{"peak":2**53-1})["peak"],3)
        self.assertEqual(rewrite_view(rec,{"peak":-(2**53-1)})["peak"],0)
        self.assertEqual(rewrite_view(records[0],{"step":-1.0})["peak"],-1)

    def test_positions_cannot_be_booleans(self):
        rec = self.roundtrip(system([("aa","a")]))
        rec["certificate"]["peaks"][0]["left"]["position"] = False
        with self.assertRaises(ValueError): check_rewrite(rec)


if __name__ == "__main__":
    unittest.main()
