import itertools
import json
from pathlib import Path
import unittest

import binding_rules as b
import resource_rules as r
from workbench import build


EXAMPLES = Path(__file__).parent / "examples"


class CompositionTests(unittest.TestCase):
    def test_prior_output_changes_later_branch(self):
        # A shared ticket is spent by three independently compiled pieces. Either
        # output of the prefix may be reused; the observation also names both.
        first = r.Fragment((("forward", r.Not(r.Var("local"))),),
                           (r.GuardedSpend("localTicket", r.Var("local")),))
        second = r.Fragment((("parity", r.Xor(r.Var("probe"), r.Var("control"))),),
                            (r.GuardedSpend("localTicket", r.And(r.Var("probe"), r.Var("control"))),))
        last = r.Fragment((), (r.GuardedSpend("localTicket", r.Var("guard")),))
        for cap, use_prior, use_return, merged in itertools.product(range(4), (False, True), (False, True), (False, True)):
            mid_input = r.Port("first", "forward") if use_prior else r.Source("a")
            last_input = r.Port("middle", "parity") if use_return else r.Source("b")
            leaf_ticket = "joint" if merged else "spare"
            data = [r.Step("first", r.prepare(first, cap), (("local", r.Source("a")),), (("localTicket", "joint"),)),
                    r.Step("middle", r.prepare(second, cap), (("probe", mid_input), ("control", r.Source("b"))), (("localTicket", "joint"),)),
                    r.Step("last", r.prepare(last, cap), (("guard", last_input),), (("localTicket", leaf_ticket),))]
            exports = (("forward", r.Port("first", "forward")), ("parity", r.Port("middle", "parity")))
            assembly = r.compose(data, exports)
            reconstructed = r.canonical_readback(assembly)
            any_conflict = False
            for a, bb in itertools.product((False, True), repeat=2):
                probe = not a if use_prior else a
                parity = probe != bb
                guard = parity if use_return else bb
                expected = {"joint": int(a) + int(probe and bb)}
                expected[leaf_ticket] = expected.get(leaf_ticket, 0) + int(guard)
                any_conflict |= max(expected.values()) > cap
                valuation = {"a": a, "b": bb}
                row = assembly.evaluate(valuation)
                observed = r.evaluate_native(reconstructed, valuation)
                self.assertEqual(row.values, (not a, parity))
                self.assertEqual(row.counts, tuple(min(cap + 1, expected[t]) for t in assembly.tickets))
                self.assertEqual(dict(observed.outputs), {"forward": not a, "parity": parity})
                self.assertEqual(row.counts, tuple(dict(observed.counts).get(t, 0) for t in assembly.tickets))
            self.assertEqual(r.license(assembly).licensed, not any_conflict)

    def test_nested_scope_shared_label_and_two_exterior_owners(self):
        # Which declaration is selected is observable, even though both binders and
        # the external print identically; the second use must refer to that external.
        for depth in range(1, 6):
            keys = [f"b{i}" for i in range(depth)]
            declarations = [b.Declaration(k, "z", b.BOOL) for k in keys]
            ext = b.Declaration("outside", "z", b.BOOL)
            arg = b.Declaration("slot", "z", b.BOOL)
            raw = b.If(b.Var(ext.key), b.Hole("A", b.BOOL, tuple(keys)), b.Hole("B", b.BOOL))
            for d in reversed(declarations):
                raw = b.Lam(d, raw)
            template = b.prepare(raw, (ext,))
            formal = b.prepare(b.Var(arg.key), parameters=(arg,))
            rigid = b.prepare(b.Var(ext.key), externals=(ext,))
            for i, key in enumerate(keys):
                left = b.fill(b.fill(template, "A", formal, {"slot": key}), "B", rigid)
                right = b.fill(b.fill(template, "B", rigid), "A", formal, {"slot": key})
                self.assertEqual(b.canonical(left.term), b.canonical(right.term))
                for flag, *args in itertools.product((False, True), repeat=depth + 1):
                    native = b.evaluate(left.term, {"outside": flag})
                    for x in args:
                        native = native(x)
                    self.assertEqual(native, args[i] if flag else flag)
                b.independently_validate(left)

    def test_changed_attachment_and_refusal(self):
        guarded = json.loads((EXAMPLES / "stamp.json").read_text())
        self.assertTrue(build(guarded)["licence"]["licensed"])
        guarded["steps"][1]["inputs"]["needed"] = "urgent"
        self.assertEqual(build(guarded)["licence"]["conflict"]["input"], {"signed": True, "urgent": True})
        guarded["assume"] = ["not", ["and", "signed", "urgent"]]
        self.assertTrue(build(guarded)["licence"]["licensed"])
        scoped = json.loads((EXAMPLES / "choose.json").read_text())
        self.assertEqual(build(scoped)["boundary"]["externals"][0]["key"], "fallback")
        scoped["fills"][0]["routes"]["item"] = "fallback"
        failure = build(scoped)
        self.assertFalse(failure["fills"][0]["licensed"])
        self.assertIn("not offered", failure["fills"][0]["reason"])

    def test_rigid_declaration_can_have_different_printed_names(self):
        source = json.loads((EXAMPLES / "choose.json").read_text())
        source["fragments"]["retained"]["externals"][0][1] = "origin"
        result = build(source)
        self.assertTrue(all(row["licensed"] for row in result["fills"]))
        self.assertEqual(result["boundary"]["externals"], [{"key": "fallback", "label": "choice", "type": "Bool"}])

    def test_unavailable_environment_at_future_hole(self):
        source = json.loads((EXAMPLES / "choose.json").read_text())
        source["context"]["externals"] = []
        result = build(source)
        self.assertTrue(result["fills"][0]["licensed"])
        self.assertFalse(result["fills"][1]["licensed"])
        self.assertIn("absent", result["fills"][1]["reason"])


if __name__ == "__main__":
    unittest.main()
