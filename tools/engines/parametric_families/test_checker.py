"""Independent fixtures for the proof verifier; no synthesis dependency."""
import copy
import unittest

try:
    import checker
except ModuleNotFoundError:
    checker = None


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(checker, "the independent checker must be implemented")

    def test_removable_hole_survives_reciprocal(self):
        claim = {"id":"hole", "kind":"relation", "lhs":"1/(1/(n-3))", "rhs":"n-3", "op":"eq"}
        spec = {"version":1, "start":1, "claims":[claim], "comparisons":[]}
        intervals = [{"lo":1,"hi":2,"value":True},{"lo":3,"hi":3,"value":None},
                     {"lo":4,"hi":None,"value":True}]
        result = {"status":"undefined","least_failure":3,"intervals":intervals,
                  "eventual_from":4,"eventual_value":True}
        proof = {"cutoff":5,"signs":[0,0,None,0],"tail_sign":0}
        cert = {"version":1,"start":1,"claims":[{"id":"hole","kind":"relation",
                "result":result,"proof":proof}],"comparisons":[]}
        self.assertTrue(checker.verify(spec,cert))
        wrong = copy.deepcopy(cert)
        wrong["claims"][0]["proof"]["signs"][2] = 0
        with self.assertRaises(ValueError):
            checker.verify(spec,wrong)

    def test_tail_must_extend_beyond_future_change(self):
        spec = {"version":1,"start":1,"claims":[{"id":"x","kind":"relation",
                "lhs":"(n-97)*(n-113)","rhs":"0","op":"gt"}],"comparisons":[]}
        cert = {"version":1,"start":1,"claims":[{"id":"x","kind":"relation",
                "result":{"status":"proved","least_failure":None,"intervals":[{"lo":1,
                "hi":None,"value":True}],"eventual_from":1,"eventual_value":True},
                "proof":{"cutoff":1,"signs":[],"tail_sign":1}}],"comparisons":[]}
        with self.assertRaises(ValueError):
            checker.verify(spec,cert)

    def test_false_inverse_gives_witness_without_refuting_injectivity(self):
        spec = {"version":1,"start":1,"claims":[{"id":"i","kind":"left_inverse",
                "forward":["x0"],"inverse":["y0+n-1"]}],"comparisons":[]}
        proof = {"residuals":[[{"coefficient":"-1","powers":{}},
                              {"coefficient":"1","powers":{"n":1}}]]}
        result = {"status":"refuted","faithful":None,"least_failure":2,
                  "witness":{"n":2,"x":[0],"coordinate":0,"residual":"1"}}
        cert = {"version":1,"start":1,"claims":[{"id":"i","kind":"left_inverse",
                "result":result,"proof":proof}],"comparisons":[]}
        self.assertTrue(checker.verify(spec,cert))
        result["faithful"] = False
        with self.assertRaises(ValueError):
            checker.verify(spec,cert)

    def test_binary_involution_requires_coordinate_induction(self):
        claim = {"id":"a","kind":"local_algebra","alphabet":2,"operations":{
                 "flip":{"arity":1,"expr":"1-x0"}},"laws":[{"id":"invol",
                 "variables":["x"],"lhs":"flip(flip(x))","rhs":"x"}]}
        result = {"status":"proved","closed":True,"laws":[{"id":"invol",
                  "holds":True,"witness":None}],"induction":{"base_dimension":0,
                  "step":"append_coordinate","all_dimensions":True}}
        proof = {"operation_values":{"flip":["1","0"]},"law_values":{"invol":["0","0"]}}
        spec = {"version":1,"start":1,"claims":[claim],"comparisons":[]}
        cert = {"version":1,"start":1,"claims":[{"id":"a","kind":"local_algebra",
                "result":result,"proof":proof}],"comparisons":[]}
        self.assertTrue(checker.verify(spec, cert))
        proof["operation_values"]["flip"][0]="0"
        with self.assertRaises(ValueError):
            checker.verify(spec,cert)

    def test_recurrence_reports_failed_step_at_successor(self):
        claim = {"id":"r","kind":"recurrence","closed":"n","initial":"1",
                 "multiplier":"1","increment":"2"}
        step = {"status":"refuted","least_failure":1,"intervals":[{"lo":1,
                "hi":None,"value":False}],"eventual_from":1,"eventual_value":False}
        result = {"status":"refuted","least_failure":2,"base_value":"1",
                  "base_expected":"1","step":step}
        proof = {"step":{"cutoff":1,"signs":[],"tail_sign":-1}}
        spec = {"version":1,"start":1,"claims":[claim],"comparisons":[]}
        cert = {"version":1,"start":1,"claims":[dict(id="r",kind="recurrence",
                result=result,proof=proof)],"comparisons":[]}
        self.assertTrue(checker.verify(spec, cert))
        result["least_failure"]=1
        with self.assertRaises(ValueError):
            checker.verify(spec, cert)

    def test_nonintegral_count_is_outside_integer_family(self):
        spec = {"version":1,"start":1,"claims":[{"id":"k","kind":"zoom",
                "count":"(n+1)/2","branching":2,"leaf_capacity":1}],"comparisons":[]}
        record = {"id":"k","kind":"zoom","result":{"status":"unsupported",
                  "reason":"count is nonintegral"},"proof":{}}
        cert = {"version":1,"start":1,"claims":[record],"comparisons":[]}
        self.assertTrue(checker.verify(spec,cert))
        spec["claims"][0]["count"]="n"
        with self.assertRaises(ValueError):
            checker.verify(spec,cert)

    def test_pareto_frontier_retains_exact_tie_in_middle(self):
        a,b = checker.N,checker.rat(2)
        registry = {"p":{"status":"proved","task":{"kind":"pair_equality",
                    "left":a,"right":a,"parallel":2},"profile":{"d":a*a}},
                    "s":{"status":"proved","task":{"kind":"pair_equality",
                    "left":a,"right":a,"parallel":2},"profile":{"d":a*b}}}
        comp = {"id":"f","schemes":["p","s"],"metrics":{"d":"min"}}
        out = {"intervals":[{"lo":1,"hi":1,"frontier":["p"]},
               {"lo":2,"hi":2,"frontier":["p","s"]},{"lo":3,"hi":None,
               "frontier":["s"]}],"eventual_from":3,"eventual_frontier":["s"],
               "crossover":None}
        cert = {"id":"f","result":out,"proof":{"cutoff":5}}
        self.assertTrue(hasattr(checker,"check_comparison"),"Pareto verifier must exist")
        checker.check_comparison(comp,cert,registry,1)
        out["intervals"][1]["frontier"]=["p"]
        with self.assertRaises(ValueError):
            checker.check_comparison(comp,cert,registry,1)

    def test_default_start_is_one(self):
        claim = dict(id="base",kind="relation",lhs="n",op="gt",rhs="0")
        spec = {"version":1,"claims":[claim]}
        proof = dict(cutoff=1,signs=[],tail_sign=1)
        result = {"status":"proved","least_failure":None,"eventual_from":1,"eventual_value":True,
                  "intervals":[{"lo":1,"hi":None,"value":True}]}
        record = dict(id="base",kind="relation",proof=proof,result=result)
        certificate = {"version":1,"start":1,"claims":[record],"comparisons":[]}
        self.assertTrue(checker.verify(spec,certificate))

    def test_word_comparison_is_outside_supported_comparison_class(self):
        names = ["long","short"]
        schemes = [dict(id=name,kind="word",length={"exp":base},alphabet=2,parallel=1)
                   for name,base in zip(names,[3,2])]
        comp = dict(id="pareto",schemes=names,metrics={"d":"min"})
        records = []
        for scheme in schemes:
            length = scheme["length"]
            rounds = {"ceil_div":[length,1]}
            eg = {"kind":"exp","base":length["exp"]}
            cg = {"kind":"power","degree":0}
            result = {"status":"proved","faithful":True,"law_status":"not_requested",
                      "absorbed_laws":[],"rejected_laws":[],"lower_bounds":{"dimension":length,"rounds":rounds},
                      "profile":{"d":length,"cost":length,"B":"0","C_P":rounds,
                                 "margin":"1/2","viewport_min":"1"},
                      "growth":{"d":eg,"cost":eg,"B":{"kind":"zero"},"C_P":eg,
                                "margin":cg,"viewport_min":cg}}
            proof = {"rule":"alphabet_capacity","admission":{"length":eg},
                     "induction":"append_coordinate","algebra":None}
            records.append(dict(id=scheme["id"],kind="word",proof=proof,result=result))
        spec = dict(version=1,claims=schemes,comparisons=[comp])
        out = dict(id="pareto",result={"status":"unsupported","reason":"non-product schemes"},proof={})
        cert = dict(version=1,start=1,claims=records,comparisons=[out])
        self.assertTrue(checker.verify(spec,cert))

    def test_comparison_with_unknown_metric_is_outside_class(self):
        r = {"status":"proved","task":{"kind":"pair_equality","left":checker.N,
              "right":checker.N,"parallel":2},"profile":{"d":checker.N}}
        registry = {"p":r,"q":r}
        comp = {"id":"f","schemes":["p","q"],"metrics":{"missing":"min"}}
        cert = {"id":"f","result":{"status":"unsupported","reason":"absent metric"},"proof":{}}
        checker.check_comparison(comp,cert,registry,1)
        comp["metrics"]={"d":"min"}
        with self.assertRaises(ValueError):
            checker.check_comparison(comp,cert,registry,1)

    def test_residue_nominal_growth_after_loss_of_faithfulness(self):
        c = dict(id="slots",kind="residue_code",count="n",slots=3)
        for count,scope in [("n","nominal_formulas_only"),("2","eventually_faithful_scheme")]:
            c["count"]=count
            self.assertEqual(checker.construction(c,1,None,{}).get("growth_scope"),scope)

    def test_rejected_word_law_fails_at_start_with_constant_letters(self):
        claim = {"kind":"word","length":"n","parallel":2,"alphabet":2,"algebra":"a"}
        a = {"kind":"local_algebra","alphabet":2,"operations":{"flip":{"arity":1,"expr":"1-x0"}},
             "laws":[{"id":"freeze","variables":["u"],"lhs":"flip(u)","rhs":"u"}]}
        proof = {"operation_values":{"flip":["1","0"]},"law_values":{"freeze":["1","-1"]}}
        algebra = checker.algebra_result(a,3,proof)
        out = checker.construction(claim,3,None,{"a":(2,algebra)})
        self.assertEqual(out.get("rejected_laws"),
                         [{"id":"freeze","least_failure":3,"constant_letters":{"u":0}}])
