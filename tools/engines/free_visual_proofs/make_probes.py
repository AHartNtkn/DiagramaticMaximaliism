"""Hand-derived public probes; this file is not used by the proof checker."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def point(name, x, y):
    return {"id": name, "op": "point", "xy": [x, y]}

def base(name, lower=None, upper=None, cuts=None):
    return {"version": 1, "name": name,
            "family": {"kind": "real", "parameters": [
                {"name": "t", "lower": lower, "upper": upper,
                 "cuts": [] if cuts is None else cuts}]},
            "layout": [], "gram": ["1", "0", "1"], "axioms": [],
            "construction": [], "observations": {}, "claim": [],
            "profile": [], "cover": "all"}

def probes():
    out = {}
    s = base("Midpoint convexity", cuts=["0"])
    s["layout"] = ["h"]
    s["gram"] = ["1", "0", "h"]
    s["axioms"] = [
        {"id": "unit_vertical", "expr": ["-", "h", "1"], "relation": "eq"},
        {"id": "positive_vertical", "expr": "h", "relation": "gt"},
        {"id": "nonnegative_vertical", "expr": "h", "relation": "ge"}]
    s["construction"] = [point("O", "0", "0"), point("U", "1", "t"),
        point("V", "1", ["scale", "-1", "t"]),
        {"id": "M", "op": "mix", "terms": [["1/2", "U"], ["1/2", "V"]]}]
    s["observations"] = {"gap": ["-", ["scale", "1/2",
        ["+", ["q", "O", "U"], ["q", "O", "V"]]], ["q", "O", "M"]]}
    s["claim"] = [{"expr": "gap", "relation": "ge"}]
    s["profile"] = ["gap"]
    out["midpoint"] = s

    s = base("Relayed answer rail", cuts=["0"])
    s["construction"] = [point("O", "0", "0"),
        point("A", ["answer_sign", ["pow", "t", 2]], "0"),
        {"id": "B", "op": "mix", "terms": [["2", "A"], ["-1", "O"]]}]
    s["observations"] = {"rail": ["coord", "B", 0]}
    s["claim"] = [{"expr": "rail", "relation": "ge"}]
    s["profile"] = ["rail"]
    s["display"] = {"source": ["pow", "t", 2], "relation": "ge"}
    out["answer_rail"] = s
    s = copy.deepcopy(s)
    s["name"] = "Lookup of an answer sign"
    s["construction"][1]["xy"][0] = ["lookup_sign", ["pow", "t", 2], ["-4", "0", "7"]]
    out["answer_lookup"] = s

    s = base("Pythagorean metric calibration")
    s["layout"] = ["g00", "g01", "g11"]
    s["gram"] = ["g00", "g01", "g11"]
    s["axioms"] = [
        {"id": "x_unit", "expr": ["-", "g00", "1"], "relation": "eq"},
        {"id": "orthogonal_axes", "expr": "g01", "relation": "eq"},
        {"id": "y_unit", "expr": ["-", "g11", "1"], "relation": "eq"}]
    s["construction"] = [point("O", "0", "0"), point("U", "t", "0"),
        point("V", "0", "1"), {"id": "W", "op": "translate",
         "point": "U", "from": "O", "to": "V"}]
    s["observations"] = {"defect": ["-", ["q", "O", "W"],
        ["+", ["q", "O", "U"], ["q", "O", "V"]]]}
    s["claim"] = [{"expr": "defect", "relation": "eq"}]
    s["profile"] = ["defect"]
    out["pythagorean_strong"] = s
    s = copy.deepcopy(s)
    s["name"] = "Pythagorean claim in the affine bilinear substrate"
    s["axioms"] = []
    out["pythagorean_weak"] = s

    s = base("Proper crossing with collapsed segment", lower="0", cuts=["0"])
    s["construction"] = [point("A", "-1", "0"), point("B", "1", "0"),
        point("C", "0", ["scale", "-1", "t"]), point("D", "0", "t")]
    s["observations"] = {
        "straddle_ab": ["scale", "-1", ["*", ["orient", "A", "B", "C"], ["orient", "A", "B", "D"]]],
        "straddle_cd": ["scale", "-1", ["*", ["orient", "C", "D", "A"], ["orient", "C", "D", "B"]]]}
    s["claim"] = [{"expr": "straddle_ab", "relation": "gt"},
                  {"expr": "straddle_cd", "relation": "gt"}]
    s["profile"] = ["straddle_ab", "straddle_cd"]
    s["cover"] = [1]
    out["collapsed_crossing"] = s

    s = {"version": 1, "name": "Square shell induction",
        "family": {"kind": "integer", "variable": "n", "start": 1},
        "layout": [], "gram": ["1", "0", "1"], "axioms": [],
        "construction": [point("O", "0", "0"), point("N", "n", "n"),
          point("Next", ["+", "n", "1"], ["+", "n", "1"]),
          point("R", "n", "0"), point("T", "0", "n"),
          point("Top", "n", ["+", "n", "1"])],
        "observations": {"size": ["area", "O", "N"]},
        "claim": [{"expr": "size", "relation": "eq", "rhs": ["pow", "n", 2]}],
        "profile": ["size"],
        "induction": {"whole": ["O", "N"], "next": ["O", "Next"],
          "pieces": [["O", "N"], ["R", "Next"], ["T", "Top"]],
          "old_index": 0, "closed_form": ["pow", "n", 2],
          "increment": ["+", ["scale", "2", "n"], "1"], "base": "1"},
        "cover": "induction"}
    out["square_induction"] = s
    s = copy.deepcopy(s)
    s["name"] = "Three-step polynomial deception"
    s["cover"] = {"prefix_through": 3}
    s["induction"]["closed_form"] = ["+", ["pow", "n", 2],
        ["pow", ["*", ["*", ["-", "n", "1"], ["-", "n", "2"]], ["-", "n", "3"]], 2]]
    s["claim"][0]["rhs"] = copy.deepcopy(s["induction"]["closed_form"])
    out["false_prefix"] = s
    return out

def main():
    directory = ROOT / "probes"
    directory.mkdir(exist_ok=True)
    for name, spec in probes().items():
        (directory / (name + ".json")).write_text(json.dumps(spec, indent=2) + "\n")
    print(json.dumps({"written": len(probes())}))

if __name__ == "__main__":
    main()
