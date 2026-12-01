"""Independent fixtures exercise certificate acceptance and hostile mutations."""
import copy
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import re
import sys
import unittest

import sympy as S

CHECKER_PATH = Path(__file__).resolve().parents[1] / "checker.py"


def certificate(spec, **sections):
    result = {"schema": "cg-proof/1", "spec_sha256": hashlib.sha256(
        json.dumps(spec, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "quadratics": [], "probabilities": [], "flows": [], "algebraic": [],
        "stage_trace": {"pullback": [], "critical": [], "levels": []}}
    result.update(sections)
    return result


def quadratic_fixture():
    spec = {"schema": "cg/1", "name": "exchange test", "states": ["a", "b", "h"],
        "parameters": [], "domain": ["a > 0", "b > 0", "h >= 0"],
        "equations": ["h**2-a*b"], "functionals": {}, "fields": {},
        "tasks": [{"kind": "inequality", "lhs": "h", "rhs": "(a+b)/2",
                   "relation": "<=", "variables": ["a", "b"]}]}
    record = {"task": 0, "variables": ["a", "b"], "height": "h", "radicand": "a*b",
        "target": "(a+b)/2", "exchange_residual": "0", "homogeneity_residual": "0",
        "matrix": [["0", "1/2"], ["1/2", "0"]],
        "exchange_matrix": [["0", "1"], ["1", "0"]],
        "exchange_eigenvectors": [["1", "1"], ["1", "-1"]],
        "pullback": {"a": "m+d", "b": "m-d"}, "reduced": "m**2-d**2",
        "level_equation": "h**2-m**2+d**2",
        "target_reduced": "m", "coefficients": ["1", "0", "-1"],
        "domain_pullback": ["m+d > 0", "m-d > 0", "h >= 0"],
        "comparison": "-(a-b)**2/4", "comparison_reduced": "-d**2",
        "equality": "-(a-b)**2/4", "boundary": ["a", "b", "a*b", "-(a-b)**2/4"],
        "symmetric": {"A": "1", "B": "-1", "normalized": "1-t",
            "t_domain": ["t >= 0", "t < 1"],
            "parameter_boundaries": ["1", "-1", "0", "0", "-1"],
            "equality_polynomial": "-t", "global_real_conditions": ["1 >= 0", "0 >= 0"],
            "global_upper_conditions": ["1 <= 1", "0 <= 1"],
            "global_lower_conditions": ["1 >= 1", "0 >= 1"]}}
    return spec, certificate(spec, quadratics=[record])


def probability_fixture():
    axes = ["X", "Y", "Z"]
    outcomes = list(itertools.product(range(2), repeat=3))
    coords = ["p" + "".join(map(str, o)) for o in outcomes]
    p = S.symbols(" ".join(coords))
    subsets = [s for size in (1, 2, 3) for s in itertools.combinations(range(3), size)]
    groups = {",".join(axes[i] for i in sub): [
        [j for j, o in enumerate(outcomes) if tuple(o[i] for i in sub) == out]
        for out in itertools.product(range(2), repeat=len(sub))] for sub in subsets}
    sums = {key: [sum(p[i] for i in g) for g in gs] for key, gs in groups.items()}
    incidence = S.Matrix([[int(bool(set(a) & set(b))) for b in subsets] for a in subsets])
    inverse = incidence.inv()
    values = {"xor": [S.Rational(1, 4) if z == (x ^ y) else 0 for x, y, z in outcomes],
              "copy": [S.Rational(1, 2) if x == y == z else 0 for x, y, z in outcomes]}
    points = [{"name": name, "values": dict(zip(coords, map(str, vals)))}
              for name, vals in values.items()]
    spec = {"schema": "cg/1", "name": "entropy test", "states": coords,
        "parameters": [], "domain": [c + " >= 0" for c in coords] + ["+".join(coords) + " == 1"],
        "equations": [], "functionals": {
            "conditional": "H(X,Z)+H(Y,Z)-H(Z)-H(X,Y,Z)",
            "interaction": "H(X)+H(Y)+H(Z)-H(X,Y)-H(X,Z)-H(Y,Z)+H(X,Y,Z)"},
        "fields": {}, "probability": {"axes": axes, "shape": [2, 2, 2], "coordinates": coords},
        "points": points, "slices": [{"name": "segment", "parameters": ["theta"],
                                     "vertices": ["xor", "copy"]}],
        "tasks": [{"kind": "obstruction", "substrate": "nonnegative_union_measure", "axes": axes},
                  {"kind": "inequality", "lhs": "0", "rhs": "conditional", "relation": "<="}]}
    minors = [p[z] * p[6 + z] - p[2 + z] * p[4 + z] for z in range(2)]
    nums = [sums["X,Z"][x * 2 + z] * sums["Y,Z"][y * 2 + z] for x, y, z in outcomes]
    dens = [sums["Z"][z] for x, y, z in outcomes]
    witnesses = []
    for name, vals in values.items():
        hs = []
        for gs in groups.values():
            masses = [sum(vals[i] for i in g) for g in gs]
            hs.append(S.simplify(-sum(v * S.log(v) / S.log(2) for v in masses if v)))
        atoms = list(inverse * S.Matrix(hs))
        mutual = hs[0] + hs[1] - hs[3]
        conditional = hs[4] + hs[5] - hs[2] - hs[6]
        witnesses.append({"name": name, "probabilities": list(map(str, vals)),
            "entropies": list(map(str, hs)), "venn_atoms": list(map(str, atoms)),
            "mutual": str(mutual), "conditional": str(conditional), "interaction": str(mutual - conditional)})
    theta = S.Symbol("theta")
    interp = {v: (1 - theta) * values["xor"][i] + theta * values["copy"][i] for i, v in enumerate(p)}
    args = {key: [str(S.expand(v.subs(interp))) for v in vs] for key, vs in sums.items()}
    xl = S.Function("xlogx")
    hs = {key: -sum(xl(S.sympify(v)) for v in vs) / S.log(2) for key, vs in args.items()}
    interaction = hs["X"] + hs["Y"] + hs["Z"] - hs["X,Y"] - hs["X,Z"] - hs["Y,Z"] + hs["X,Y,Z"]
    rec = {"axes": axes, "coordinates": coords, "marginals": groups,
        "entropy_incidence": incidence.tolist(), "atom_inverse": inverse.tolist(),
        "interaction_coefficients": [1, 1, 1, -1, -1, -1, 1],
        "conditional_minors": list(map(str, minors)),
        "independence_equations": [str(p[i] * dens[i] - nums[i]) for i in range(8)],
        "q_numerators": list(map(str, nums)), "q_denominators": list(map(str, dens)),
        "unconditional_q": [str(x * y) for x in sums["X"] for y in sums["Y"]],
        "witnesses": witnesses,
        "slices": [{"name": "segment", "parameters": ["theta"],
            "map": {str(k): str(S.expand(v)) for k, v in interp.items()},
            "conditional_minors": [str(S.expand(v.subs(interp))) for v in minors],
            "pair_minor": str(S.expand((sums["X,Y"][0] * sums["X,Y"][3] -
                                        sums["X,Y"][1] * sums["X,Y"][2]).subs(interp))),
            "entropy_arguments": args, "interaction": str(S.expand(interaction))}],
        "geometry": {"coordinates": ["I(X;Y)", "I(X;Y|Z)"], "zero_polynomial": "u-v",
            "sqrt_map": "componentwise sqrt", "distance_factor": "1/log(2)"}}
    rec["entropy_incidence"] = [[int(v) for v in row] for row in rec["entropy_incidence"]]
    rec["atom_inverse"] = [[str(v) for v in row] for row in rec["atom_inverse"]]
    return spec, certificate(spec, probabilities=[rec])


def flow_fixture():
    spec = {"schema": "cg/1", "name": "flow test", "states": ["q", "p"], "parameters": [],
        "domain": [], "equations": [], "functionals": {"energy": "(p**2+q**2)/2"},
        "fields": {"field": {"q": "p", "p": "-q"}},
        "tasks": [{"kind": "decompose", "functionals": ["energy"], "fields": ["field"]}]}
    rec = {"functional": "energy", "field": "field", "states": ["q", "p"],
        "scalar": "(p**2+q**2)/2", "vector": ["p", "-q"],
        "gradient": ["q", "p"], "hessian": [["1", "0"], ["0", "1"]],
        "lie": "0", "divergence": "0", "jacobian": [["0", "1"], ["-1", "0"]],
        "equilibria": [{"point": ["0", "0"], "energy": "0", "jacobian": [["0", "1"], ["-1", "0"]],
            "trace": "0", "determinant": "1", "discriminant": "-4", "characteristic": "lambda**2+1"}],
        "equilibrium_eliminant": ["p", "-q"],
        "mechanical": {"q": "q", "p": "p", "potential": "q**2/2", "damping": "0",
            "potential_derivative": "q", "critical_points": ["0"], "critical_values": ["0"],
            "level_equation": "p**2-2*(E-q**2/2)", "turning_equation": "q**2/2-E",
            "coercive_degree": 2, "coercive_leading": "1/2"}}
    return spec, certificate(spec, flows=[rec])


class CheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.checker = None
        if CHECKER_PATH.exists():
            spec = importlib.util.spec_from_file_location("q57_standalone_checker", CHECKER_PATH)
            cls.checker = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = cls.checker
            spec.loader.exec_module(cls.checker)

    def accepts(self, pair):
        self.assertIsNotNone(self.checker, "standalone checker implementation is absent")
        result = self.checker.check(*pair)
        self.assertTrue(result["accepted"])
        self.assertTrue(result["obligations"])

    def rejects(self, pair):
        self.assertIsNotNone(self.checker, "standalone checker implementation is absent")
        with self.assertRaises(self.checker.CheckError):
            self.checker.check(*pair)

    def test_valid_quadratic(self):
        self.accepts(quadratic_fixture())

    def test_valid_probability_including_zero_support(self):
        self.accepts(probability_fixture())

    def test_valid_mechanical_flow(self):
        self.accepts(flow_fixture())

    def test_wrong_spec_hash(self):
        s, c = quadratic_fixture(); c["spec_sha256"] = "0" * 64
        self.rejects((s, c))

    def test_empty_tasks_and_proofs_rejected(self):
        s, _ = quadratic_fixture(); s["tasks"] = []
        self.rejects((s, certificate(s)))

    def test_missing_pullback_rejected(self):
        s, c = quadratic_fixture(); del c["quadratics"][0]["pullback"]
        self.rejects((s, c))

    def test_wrong_polynomial_rejected(self):
        s, c = quadratic_fixture(); c["quadratics"][0]["radicand"] = "a*b+1"
        self.rejects((s, c))

    def test_invalid_probability_spec_rejected(self):
        s, c = probability_fixture(); s["domain"] = s["domain"][1:]
        c["spec_sha256"] = certificate(s)["spec_sha256"]
        self.rejects((s, c))

    def test_negative_probability_witness_rejected(self):
        s, c = probability_fixture(); c["probabilities"][0]["witnesses"][0]["probabilities"][0] = "-1/4"
        self.rejects((s, c))

    def test_corrupt_venn_inverse_rejected(self):
        s, c = probability_fixture(); c["probabilities"][0]["atom_inverse"][0][0] = "7"
        self.rejects((s, c))

    def test_missing_information_inequality_rank_proof_rejected(self):
        s, c = probability_fixture(); del c["probabilities"][0]["conditional_minors"]
        self.rejects((s, c))

    def test_missing_equilibrium_rejected(self):
        s, c = flow_fixture(); c["flows"][0]["equilibria"] = []
        self.rejects((s, c))

    def test_invalid_equilibrium_root_rejected(self):
        s, c = flow_fixture(); c["flows"][0]["equilibria"][0]["point"] = ["1", "0"]
        self.rejects((s, c))

    def test_unsafe_expression_rejected(self):
        s, c = quadratic_fixture(); c["quadratics"][0]["radicand"] = "__import__('os').system('true')"
        self.rejects((s, c))

    def test_uncovered_task_rejected(self):
        s, c = flow_fixture(); s["tasks"].append({"kind": "inequality", "lhs": "0", "rhs": "q", "relation": "<="})
        c["spec_sha256"] = certificate(s)["spec_sha256"]
        self.rejects((s, c))

    def test_wrong_raw_entropy_functional_rejected(self):
        s, c = probability_fixture(); s["functionals"]["conditional"] = "H(X)+H(Y)-H(Z)"
        c["spec_sha256"] = certificate(s)["spec_sha256"]
        self.rejects((s, c))

    def test_probability_slice_must_respect_raw_domain(self):
        s, c = probability_fixture()
        s["domain"].append("(p000-1/4)*(p000-1/2) == 0")
        # Both named vertices satisfy this relation, but their interpolation does not.
        c["spec_sha256"] = certificate(s)["spec_sha256"]
        self.rejects((s, c))

    def test_unknown_certificate_claim_rejected(self):
        s, c = quadratic_fixture(); c["quadratics"][0]["verdict"] = "true"
        self.rejects((s, c))

    def test_raw_state_constraint_must_not_be_dropped_in_quadratic_pullback(self):
        s, c = quadratic_fixture(); s["domain"].append("a > 2")
        c["spec_sha256"] = certificate(s)["spec_sha256"]
        self.rejects((s, c))

    def test_quadratic_cannot_discard_parameter_only_raw_equation(self):
        base=CHECKER_PATH.parent
        s=json.loads((base/"specs/quadratic.json").read_text())
        c=json.loads((base/"results/quadratic/certificate.json").read_text())
        s["equations"].append("alpha-1")
        c["spec_sha256"]=certificate(s)["spec_sha256"]
        self.rejects((s,c))

    def test_wrong_characteristic_polynomial_rejected(self):
        s, c = flow_fixture(); c["flows"][0]["equilibria"][0]["characteristic"] = "lambda**2-1"
        self.rejects((s, c))

    def test_canceled_raw_denominator_still_requires_domain(self):
        s, c = flow_fixture(); s["functionals"]["energy"] += "+q/q-1"
        c["spec_sha256"] = certificate(s)["spec_sha256"]
        self.rejects((s, c))

    def test_canceled_certificate_denominator_still_requires_domain(self):
        s, c = flow_fixture(); c["flows"][0]["lie"] = "q/q-1"
        self.rejects((s, c))

    def test_optional_singular_elimination_is_verified(self):
        s, c = flow_fixture()
        c["flows"][0]["singular"] = {"equations": ["p", "-q", "1"], "elimination": [
            {"solved": "p", "remaining": "q", "coefficient": "1", "root": "0",
             "polynomial": "-q", "resultant": "-1"}]}
        self.accepts((s, c))
        c["flows"][0]["singular"]["elimination"][0]["resultant"] = "0"
        self.rejects((s, c))

    def test_analytic_rejects_canceled_foreign_denominator(self):
        base = CHECKER_PATH.parent
        s = json.loads((base / "specs/probability.json").read_text())
        c = json.loads((base / "results/probability/certificate.json").read_text())
        chart = c["probabilities"][0]["slices"][0]["analytic"]["directions"][0]["positive_chart"]
        chart["polynomial"] += "+p000/p000-1"
        self.rejects((s, c))

    def test_flow_cannot_discard_raw_state_equation(self):
        s, c = flow_fixture(); s["equations"] = ["q-2"]
        c["spec_sha256"] = certificate(s)["spec_sha256"]
        self.rejects((s, c))

    def test_flow_cannot_discard_inconsistent_raw_equation(self):
        s, c = flow_fixture(); s["equations"] = ["1"]
        c["spec_sha256"] = certificate(s)["spec_sha256"]
        self.rejects((s, c))

    def test_equilibrium_condition_positive_scaling_and_implied_redundancy(self):
        s, _ = flow_fixture(); s["parameters"] = ["mu"]
        self.assertIsNotNone(self.checker)
        proof = self.checker.Proof(s, certificate(s))
        self.assertTrue(hasattr(proof, "branch_conditions"), "conditional real-root branch checker is absent")
        mu = proof.r.symbols["mu"]
        proof.branch_conditions(["mu >= 0"], [(">=", 4*mu, S.Integer(0))])
        with self.assertRaises(self.checker.CheckError):
            proof.branch_conditions(["mu <= 0"], [(">=", 4*mu, S.Integer(0))])
        s["domain"] = ["mu > 0"]
        proof = self.checker.Proof(s, certificate(s))
        proof.branch_conditions(["mu >= 0", "mu != 0"], [])

    def test_canceled_certificate_real_domain_guards_are_not_lost(self):
        for expression in ["sqrt(q)**2-q", "log(q)-log(q)", "xlogx(q)-xlogx(q)"]:
            s, c = flow_fixture(); c["flows"][0]["lie"] = expression
            with self.subTest(expression=expression):self.rejects((s, c))

    def test_mechanical_state_cannot_collide_with_energy_coordinate(self):
        s, c = flow_fixture()
        def rename(value):
            if isinstance(value,str):return re.sub(r"\bq\b","E",value)
            if isinstance(value,list):return [rename(v) for v in value]
            if isinstance(value,dict):return {rename(k):rename(v) for k,v in value.items()}
            return value
        s,c=rename(s),rename(c);c["spec_sha256"]=certificate(s)["spec_sha256"]
        c["flows"][0]["mechanical"]["q"]=c["flows"][0]["mechanical"].pop("E")
        self.rejects((s,c))

    def test_probability_axes_rename_preserves_tensor_positions(self):
        s,c=probability_fixture();r=c["probabilities"][0]
        ren={"X":"C","Y":"B","Z":"A"}
        def text_rename(value):return re.sub(r"\b[XYZ]\b",lambda m:ren[m.group()],value)
        original_keys=list(r["marginals"])
        reordered=sorted(range(7),key=lambda i:(len(original_keys[i].split(",")),tuple(sorted(ren[n] for n in original_keys[i].split(",")))))
        def rename_marginals(mapping):
            result={}
            for oldkey,cells in mapping.items():
                oldnames=[ren[n] for n in oldkey.split(",")];newnames=sorted(oldnames)
                indices=[]
                for cell in itertools.product(range(2),repeat=len(newnames)):
                    oldcell=[cell[newnames.index(n)] for n in oldnames]
                    indices.append(sum(b*2**(len(oldcell)-1-j) for j,b in enumerate(oldcell)))
                result[",".join(newnames)]=[cells[i] for i in indices]
            return result
        r["axes"]=[ren[n] for n in r["axes"]]
        r["marginals"]=rename_marginals(r["marginals"])
        for key in ["entropy_incidence","atom_inverse"]:
            old=r[key];r[key]=[[old[i][j] for j in reordered] for i in reordered]
        for w in r["witnesses"]:
            for key in ["entropies","venn_atoms"]:w[key]=[w[key][i] for i in reordered]
        for sl in r["slices"]:sl["entropy_arguments"]=rename_marginals(sl["entropy_arguments"])
        r["geometry"]["coordinates"]=[text_rename(v) for v in r["geometry"]["coordinates"]]
        s["probability"]["axes"]=r["axes"]
        s["tasks"][0]["axes"]=r["axes"]
        s["functionals"]={k:text_rename(v) for k,v in s["functionals"].items()}
        c["spec_sha256"]=certificate(s)["spec_sha256"]
        self.accepts((s,c))

    def test_quartic_topology_and_basin_enclosure(self):
        base=CHECKER_PATH.parent
        s=json.loads((base/"specs/quartic.json").read_text())
        c=json.loads((base/"results/quartic/certificate.json").read_text())
        self.accepts((s,c))
        changed=copy.deepcopy(c)
        changed["flows"][0]["mechanical"]["topology"]["strata"][2]["regular_turns"]=2
        self.rejects((s,changed))
        changed=copy.deepcopy(c)
        tube=next(r["mechanical"]["basin_tube"] for r in changed["flows"] if "basin_tube" in r["mechanical"])
        tube["radius_squared"]="2"
        self.rejects((s,changed))
        changed=copy.deepcopy(c)
        tube=next(r["mechanical"]["basin_tube"] for r in changed["flows"] if "basin_tube" in r["mechanical"])
        tube["cubic_coefficient"]="-1"
        self.rejects((s,changed))

    def test_probability_decomposition_requires_every_analytic_slice(self):
        base=CHECKER_PATH.parent
        s=json.loads((base/"specs/probability.json").read_text())
        c=json.loads((base/"results/probability/certificate.json").read_text())
        s["tasks"].append({"kind":"decompose","functionals":["interaction"],"fields":[]})
        c["spec_sha256"]=certificate(s)["spec_sha256"]
        self.accepts((s,c))
        del c["probabilities"][0]["slices"][0]["analytic"]
        self.rejects((s,c))


if __name__ == "__main__":
    unittest.main()
