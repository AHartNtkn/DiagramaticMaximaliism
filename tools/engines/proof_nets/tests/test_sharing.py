import copy
import unittest

import sharing_engine as engine
from checker_parts.sharing import check_sharing, sharing_view


def node(op, *ports, **fields):
    return {"op": op, "ports": list(ports), **fields}


def rename(graph, names):
    nodes = {}
    for key, old in graph["nodes"].items():
        new = dict(old, ports=[names[k] for k in old["ports"]])
        if "binder" in new:
            new["binder"] = names[new["binder"]]
        nodes[names[key]] = new
    return {"root": names[graph["root"]], "nodes": nodes}


class SharingSemantics(unittest.TestCase):
    def setUp(self):
        self.inputs = engine.demo_inputs()

    def run_demo(self, name):
        r = engine.synthesize(self.inputs["sharing-" + name])
        check_sharing(r)
        return r

    def bad_graph(self, graph, signature):
        spec = {"signature": signature, "graph": graph, "actions": []}
        record = {"kind": "sharing", "input": spec, "certificate": {
            "states": [{"graph": graph, "tree": []}], "steps": []}}
        with self.assertRaises(ValueError):
            engine.synthesize(spec)
        with self.assertRaises(ValueError):
            check_sharing(record)

    def test_distinct_graphs_same_unfolding_and_same_normal_form(self):
        a = self.run_demo("shared")
        b = self.run_demo("copied")
        left, right = (r["certificate"]["states"] for r in [a, b])
        self.assertNotEqual(len(left[0]["graph"]["nodes"]), len(right[0]["graph"]["nodes"]))
        self.assertEqual(left[0]["tree"], right[0]["tree"])
        self.assertEqual(left[-1]["tree"], right[-1]["tree"])
        self.assertEqual(a["certificate"]["steps"][0]["sites"], 2)
        self.assertTrue(check_sharing(a)["final_normal"])
        self.assertTrue(check_sharing(b)["final_normal"])

    def test_copy_first_order(self):
        r = self.run_demo("first-order")
        a, b = r["certificate"]["states"]
        self.assertEqual(a["tree"], b["tree"])
        self.assertGreater(len(b["graph"]["nodes"]), len(a["graph"]["nodes"]))
        self.assertEqual(r["certificate"]["steps"][0]["move"]["op"], "copy")

    def test_no_capture_even_with_same_parameter_types(self):
        r = self.run_demo("capture")
        self.assertEqual(r["certificate"]["states"][-1]["tree"],
                         ["lam", "o", ["lam", "o", ["var", 1]]])
        altered = copy.deepcopy(r)
        last = altered["certificate"]["states"][-1]
        inner = last["graph"]["nodes"][last["graph"]["root"]]["ports"][0]
        bound = last["graph"]["nodes"][inner]["ports"][0]
        last["graph"]["nodes"][bound]["binder"] = inner
        last["tree"][-1][-1][-1] = 0
        with self.assertRaises(ValueError):
            check_sharing(altered)

    def test_renaming_graph_ids(self):
        inp = self.inputs["sharing-capture"]
        r = self.run_demo("capture")
        names = {k: "renamed" + str(i) for i, k in enumerate(inp["graph"]["nodes"])}
        new_input = copy.deepcopy(inp)
        new_input["graph"] = rename(inp["graph"], names)
        new_input["actions"][0]["at"] = names[inp["actions"][0]["at"]]
        renamed = engine.synthesize(new_input)
        check_sharing(renamed)
        self.assertEqual([s["tree"] for s in r["certificate"]["states"]],
                         [s["tree"] for s in renamed["certificate"]["states"]])

    def test_safe_copy_of_shared_lambda_with_ambient_variable(self):
        nn = {"outer": node("lam", "pair", param="o"),
              "pair": node("ctor", "fun", "fun", name="p"),
              "fun": node("lam", "body", param="o"),
              "body": node("ctor", "x", "y", name="q"),
              "x": node("var", binder="outer"), "y": node("var", binder="fun")}
        sig = {"p": {"args": [["o","o"],["o","o"]], "result":"o"},
               "q": {"args": ["o","o"], "result":"o"}}
        inp = {"graph":{"root":"outer","nodes":nn}, "signature":sig,
               "actions":[{"op":"copy","at":"pair","port":1}]}
        r = engine.synthesize(inp)
        check_sharing(r)
        s = r["certificate"]["steps"][0]["clones"]
        final = r["certificate"]["states"][1]["graph"]["nodes"]
        self.assertEqual(final[s["y"]]["binder"], s["fun"])
        self.assertEqual(final[s["x"]]["binder"], "outer")

    def test_variable_shared_across_distinct_binder_depths(self):
        nn = {"outer":node("lam","p",param="o"),
              "p":node("ctor","v","l",name="p"),
              "l":node("lam","v",param="o"), "v":node("var",binder="outer")}
        sig = {"p":{"args":["o",["o","o"]],"result":"o"}}
        r = engine.synthesize({"graph":{"root":"outer","nodes":nn},"signature":sig,"actions":[]})
        check_sharing(r)
        self.assertEqual(r["certificate"]["states"][0]["tree"][-1][-1],
                         [["var",0],["lam","o",["var",1]]])

    def test_wrong_scope_on_one_of_two_paths(self):
        sig = {"p": {"args":[["o","o"],"o"],"result":"o"}}
        self.bad_graph({"root":"p", "nodes":{"p":node("ctor","l","v",name="p"),
            "l":node("lam","v",param="o"),"v":node("var",binder="l")}}, sig)

    def test_invalid_graphs(self):
        inp = self.inputs["sharing-capture"]
        for error in ["binder", "cycle", "garbage", "type"]:
            with self.subTest(error=error):
                g = copy.deepcopy(inp["graph"])
                nodes = g["nodes"]
                if error == "binder":
                    next(n for n in nodes.values() if n["op"] == "var")["binder"] = "missing"
                if error == "cycle":
                    nodes[g["root"]]["ports"][0] = g["root"]
                if error == "garbage":
                    nodes["unused"] = node("lam", g["root"], param="o")
                if error == "type":
                    app = next(n for n in nodes.values() if n["op"] == "app")
                    app["ports"].reverse()
                self.bad_graph(g, inp["signature"])

    def test_false_evidence(self):
        for fault in ["tree", "sites", "move", "state", "clones", "dropped", "bool"]:
            with self.subTest(fault=fault):
                r = copy.deepcopy(self.run_demo("shared"))
                cert = r["certificate"]
                if fault == "tree":
                    cert["states"][-1]["tree"] = cert["states"][0]["tree"]
                if fault == "sites":
                    cert["steps"][0]["sites"] = 1
                if fault == "move":
                    cert["steps"][0]["move"]["at"] = "missing"
                if fault == "state":
                    cert["states"][-1] = cert["states"][0]
                if fault == "clones":
                    cert["steps"][0]["clones"]["fake"] = "no"
                if fault == "dropped":
                    cert["steps"].pop()
                if fault == "bool":
                    cert["steps"][0]["sites"] = True
                with self.assertRaises(ValueError):
                    check_sharing(r)

    def test_beta_preserves_shared_argument_and_other_calls(self):
        sig = {"p":{"args":["o","o"],"result":"o"},"a":{"args":[],"result":"o"}}
        ns = {"pair":node("ctor","left","right",name="p"),
              "left":node("app","f","a"),"right":node("app","f","a"),
              "f":node("lam","body",param="o"),"body":node("ctor","x","x",name="p"),
              "x":node("var",binder="f"),"a":node("ctor",name="a")}
        rec = engine.synthesize({"graph":{"root":"pair","nodes":ns},"signature":sig,
                                 "actions":[{"op":"beta","at":"left"}]})
        self.assertFalse(check_sharing(rec)["final_normal"])
        state = rec["certificate"]["states"][1]["graph"]["nodes"]
        copied_body = rec["certificate"]["steps"][0]["clones"]["body"]
        self.assertEqual(state[copied_body]["ports"],["a","a"])
        self.assertEqual(state["body"]["ports"],["x","x"])
        self.assertEqual(state["right"]["ports"],["f","a"])

    def test_beta_lifts_only_free_indices_of_argument(self):
        ns = {"z":node("lam","redex",param="o"),"redex":node("app","f","arg"),
              "f":node("lam","y",param=["o","o"]), "y":node("lam","x",param="o"),
              "x":node("var",binder="f"),"arg":node("lam","body",param="o"),
              "body":node("ctor","vz","vw",name="p"),
              "vz":node("var",binder="z"),"vw":node("var",binder="arg")}
        inp = {"graph":{"root":"z","nodes":ns},
               "signature":{"p":{"args":["o","o"],"result":"o"}},
               "actions":[{"op":"beta","at":"redex"}]}
        rec = engine.synthesize(inp)
        check_sharing(rec)
        result = ["ctor","p",[["var",2],["var",0]]]
        for _ in range(3):
            result = ["lam","o",result]
        self.assertEqual(rec["certificate"]["states"][1]["tree"],result)

    def test_copy_beta_trace_final_sharing_distinction(self):
        rec = self.run_demo("copy-beta")
        steps = rec["certificate"]["steps"]
        self.assertEqual([s["move"]["op"] for s in steps],["copy","beta","beta"])
        self.assertIn("id",steps[0]["clones"])
        self.assertIn("x",steps[0]["clones"])
        last = rec["certificate"]["states"][-1]
        direct = self.run_demo("shared")["certificate"]["states"][-1]
        self.assertEqual(last["tree"],direct["tree"])
        self.assertNotEqual(len(last["graph"]["nodes"]),len(direct["graph"]["nodes"]))

    def test_resource_limit_and_illegal_unsharing(self):
        sig = {"a":{"args":[],"result":"o"},"p":{"args":["o","o"],"result":"o"}}
        ns = {"a":node("ctor",name="a")}
        old = "a"
        for i in range(13):
            new = "P" + str(i)
            ns[new] = node("ctor",old,old,name="p")
            old = new
        self.bad_graph({"root":old,"nodes":ns},sig)
        inp = self.inputs["sharing-capture"]
        inp["actions"] = [{"op":"copy","at":inp["graph"]["root"],"port":0}]
        with self.assertRaises(ValueError):
            engine.synthesize(inp)

    def test_forged_debruijn_index_and_bad_fresh_id(self):
        rec = self.run_demo("capture")
        rec["certificate"]["states"][-1]["tree"][-1][-1][-1] = True
        with self.assertRaises(ValueError):
            check_sharing(rec)
        rec = self.run_demo("copy-beta")
        rec["certificate"]["steps"][0]["clones"]["id"] = "id"
        with self.assertRaises(ValueError):
            check_sharing(rec)

    def test_view(self):
        r = self.run_demo("shared")
        for i, state in enumerate(r["certificate"]["states"]):
            view = sharing_view(r, {"step": i})
            self.assertEqual(view["root"], state["graph"]["root"])
            self.assertEqual(view["nodes"], state["graph"]["nodes"])
            self.assertEqual(view["tree"], state["tree"])
            self.assertEqual(view["next"], r["certificate"]["steps"][i] if
                             i < len(r["certificate"]["steps"]) else None)
            self.assertEqual(view["step"], i)


if __name__ == "__main__":
    unittest.main()
