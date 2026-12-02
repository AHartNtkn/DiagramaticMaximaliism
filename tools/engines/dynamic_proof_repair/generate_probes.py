#!/usr/bin/env python3
"""Generate symbolic test specifications; the solver never reads probe names."""
import copy
from fractions import Fraction
import json
from pathlib import Path

T = ["var", "t"]
OUT = ["var", "out"]


def basic(domain, claim, constructors, candidate, witness=True):
    return {"schema": "q115-v1", "parameters": ["t"], "base_domain": domain,
            "axioms": {}, "claim": claim, "witness_condition": witness,
            "terminals": {}, "constructors": constructors,
            "policies": [{"id": "base", "constructors": sorted(constructors)}],
            "candidate": candidate, "hypothesis_atoms": {}, "hypotheses": [],
            "guards": {}, "limits": {"max_nodes": 1, "max_branches": 1}}


def ctor(value, args=None, requires=True):
    return {"args": args or [], "value": value, "requires": requires}


def candidate(op):
    return {"nodes": [{"op": op, "args": []}]}


def interval(lo, hi):
    return ["and", ["ge", T, lo], ["le", T, hi]]


def midpoint():
    s = basic(interval(0, 1), True, {
        "chart0": ctor(["div", T, T]),
        "chart1": ctor(["div", ["sub", 1, T], ["sub", 1, T]]),
        "total": ctor(1)}, candidate("chart0"),
        ["and", ["eq", ["mul", T, OUT], T], ["eq", OUT, 1]])
    s["policies"] = [{"id": "base", "constructors": ["chart0", "chart1"]},
                     {"id": "upgrade", "constructors": ["chart0", "chart1", "total"]}]
    s["hypothesis_atoms"] = {"nz": ["ne", T, 0]}
    s["hypotheses"] = [{"id": "nonzero", "formula": ["atom", "nz"]}]
    s["guards"] = {"zero": ["eq", T, 0]}
    s["start"] = "1/2"
    return s


def missing_hypothesis():
    square = ["mul", T, T]
    s = basic(interval(-2, 2), ["gt", ["add", T, 1], 0],
              {"square": ctor(square)}, candidate("square"), ["eq", OUT, square])
    s["hypothesis_atoms"] = {"nonnegative": ["ge", T, 0], "positive": ["gt", T, 0],
                             "at_least_one": ["ge", T, 1], "too_weak": ["ge", T, -1]}
    s["hypotheses"] = [{"id": k, "formula": ["atom", k]} for k in s["hypothesis_atoms"]]
    s["start"] = 1
    return s


def affine(spec, scale, shift, name="u"):
    """Transport t to (u-shift)/scale without introducing division syntax."""
    scale, shift = Fraction(scale), Fraction(shift)
    replacement = ["add", ["mul", str(1 / scale), ["var", name]], str(-shift / scale)]
    def rec(x):
        if x == ["var", spec["parameters"][0]]:
            return copy.deepcopy(replacement)
        if isinstance(x, list):
            return [rec(y) for y in x]
        if isinstance(x, dict):
            return {k: rec(v) for k, v in x.items()}
        return x
    out = rec(spec)
    out["parameters"] = [name]
    if "start" in spec:
        out["start"] = str(scale * Fraction(spec["start"]) + shift)
    return out


def probes():
    result = {}
    s = midpoint()
    a = copy.deepcopy(s)
    del a["constructors"]["total"]
    a["policies"] = a["policies"][:1]
    result["01a_construction_singularity"] = a
    b = copy.deepcopy(a)
    b["base_domain"] = interval(-1, 1)
    b["claim"] = ["gt", T, 0]
    result["01b_semantic_refutation"] = b
    result["02_three_way_pareto"] = s
    result["03_minimal_hypothesis"] = missing_hypothesis()
    a = missing_hypothesis()
    a["hypothesis_atoms"].update({"singleton": ["eq", T, 1],
        "finite": ["or", ["eq", T, 0], ["eq", T, 1]],
        "disguised_conclusion": ["gt", ["add", ["mul", 2, T], 2], 0]})
    a["hypotheses"].extend([
        {"id": "empty", "formula": False},
        {"id": "singleton", "formula": ["atom", "singleton"]},
        {"id": "finite", "formula": ["atom", "finite"]},
        {"id": "claim_reference", "formula": ["claim"]},
        {"id": "unapproved", "formula": ["atom", "not_declared"]},
        {"id": "semantic_leak", "formula": ["atom", "disguised_conclusion"]}])
    result["04_vacuity_and_leakage"] = a
    square = ["mul", T, T]
    a = basic(interval(-1, 1), ["gt", square, "1/4"],
              {"square": ctor(square)}, candidate("square"), ["eq", OUT, square])
    a["hypothesis_atoms"] = {"left": ["le", T, 0], "right": ["ge", T, 0]}
    a["hypotheses"] = [{"id": k, "formula": ["atom", k]} for k in a["hypothesis_atoms"]]
    a["start"] = 1
    result["05_unrepairable"] = a
    result["05_unrepairable_renamed"] = affine(a, 1, 0, "renamed")
    result["05_unrepairable_affine"] = affine(a, -2, 3, "chart")
    a = basic(interval(-1, 1), ["ge", square, 0],
              {"identity": ctor(T), "square": ctor(square)}, candidate("identity"), ["ge", OUT, 0])
    a["policies"] = [{"id": "base", "constructors": ["identity"]},
                     {"id": "upgrade", "constructors": ["identity", "square"]}]
    a["hypothesis_atoms"] = {"nonnegative": ["ge", T, 0]}
    a["hypotheses"] = [{"id": "nonnegative", "formula": ["atom", "nonnegative"]}]
    a["start"] = 1
    result["06_proof_obligation_failure"] = a
    denominator = ["sub", square, 2]
    a = basic(interval(0, 2), True, {"quotient": ctor(["div", denominator, denominator])},
              candidate("quotient"), ["eq", OUT, 1])
    a["hypothesis_atoms"] = {"regular": ["ne", denominator, 0]}
    a["hypotheses"] = [{"id": "regular", "formula": ["atom", "regular"]}]
    a["start"] = 0
    result["07_irrational_wall"] = a
    b = copy.deepcopy(a)
    b["claim"] = ["ne", denominator, 0]
    result["07b_irrational_refutation"] = b
    b = copy.deepcopy(a)
    b["base_domain"] = ["and", ["ge", T, 0], ["le", square, 2]]
    result["08_irrational_boundary"] = b
    a = basic(["and", interval(-2, 2), ["or", ["le", T, -1], ["ge", T, 1]]],
              ["lt", T, 0], {"unit": ctor(1)}, candidate("unit"), ["eq", OUT, 1])
    a["start"] = "-3/2"
    result["09_disconnected_refutation"] = a
    a = basic(interval(-1, 1), False, {"unit": ctor(1)}, candidate("unit"), True)
    result["10_everywhere_false"] = a
    d = ["sub", T, 1]
    a = basic(interval(-2, 2), ["ge", T, 0],
              {"partial": ctor(["div", d, d]), "unit": ctor(1)}, candidate("partial"), ["eq", OUT, 1])
    a["axioms"] = {"nonnegative": ["ge", T, 0], "at_least_one": ["ge", T, 1]}
    a["start"] = "3/2"
    result["11_incomparable_axiom_supports"] = a
    a = basic(interval(-1, 1), ["ge", ["pow", T, 4], 0], {
        "inverse": ctor(["div", 1, ["var", "a"]], ["a"]),
        "multiply": ctor(["mul", ["var", "a"], ["var", "b"]], ["a", "b"])},
        None, ["eq", OUT, ["pow", T, 4]])
    a["terminals"] = {"parameter": T}
    a["limits"]["max_nodes"] = 2
    result["12_dag_synthesis"] = a
    return result


def main():
    destination = Path(__file__).resolve().parent / "probes"
    destination.mkdir(exist_ok=True)
    for name, spec in probes().items():
        (destination / (name + ".json")).write_text(json.dumps(spec, indent=2) + "\n", encoding="utf8")
    print("Wrote", len(probes()), "symbolic probes.")


if __name__ == "__main__":
    main()
