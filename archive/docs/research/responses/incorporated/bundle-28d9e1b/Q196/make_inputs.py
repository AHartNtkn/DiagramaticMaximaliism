#!/usr/bin/env python3
"""Construct exact native descriptions and controlled changes for Q196."""
import itertools as it
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "inputs"


def save(name, data):
    (ROOT / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n")


def knowledge():
    wa = list(it.product(range(2), repeat=3))
    wb = list(it.product(range(2), repeat=2))
    return {
        "title": "Independent facts and linear readings",
        "goal": "Compare whether collecting an additional exact readout can still improve prediction after earlier readouts. Native readout names have no cross-account meaning.",
        "left": {"kind": "measurements", "worlds": wa,
                 "readouts": {name: [x[i] for x in wa] for i, name in enumerate(["a", "b", "c"])},
                 "source_note": "Propositional account: all eight assignments satisfying True over variables a,b,c. Available readings evaluate one variable. Readings are exact and nondisturbing."},
        "right": {"kind": "measurements", "worlds": wb,
                  "readouts": {"row_10": [x[0] for x in wb], "row_01": [x[1] for x in wb],
                               "row_11": [x[0] ^ x[1] for x in wb]},
                  "source_note": "Linear account: vectors (u,v) in F2^2. Available readings are multiplication by rows (1,0), (0,1), (1,1). Arithmetic is modulo two; readings are exact and nondisturbing."}}


def groups():
    native = [(sign, axis) for axis in range(4) for sign in (1, -1)]
    names = ["1", "minus_1", "i", "minus_i", "j", "minus_j", "k", "minus_k"]

    def multiply(x, y):
        s, a = x
        t, b = y
        if a == 0:
            return s*t, b
        if b == 0:
            return s*t, a
        if a == b:
            return -s*t, 0
        orientation = 1 if (a, b) in ((1, 2), (2, 3), (3, 1)) else -1
        return s*t*orientation, 6-a-b

    qa = {name: [native.index(multiply(x, g)) for x in native]
          for name, g in zip(names[1:], native[1:])}
    da = {}
    for reflected in (0, 1):
        for turn in range(4):
            if not (turn or reflected):
                continue
            name = (f"r{turn}" if turn else "") + ("s" if reflected else "")
            da[name] = [(turn + (-1)**reflected * v) % 4 for v in range(4)]
    return {
        "title": "Quaternion actions and square symmetries",
        "goal": "Compare sequential effects of reversible transformations and when a continuation can be omitted. No matching action names, center, quotient, or square probe is supplied to the engine.",
        "left": {"kind": "actions", "states": names, "primitives": qa,
                 "source_note": "States are unit quaternions ±1, ±i, ±j, ±k. Primitive named g sends x to xg. Multiplication uses i²=j²=k²=-1, ij=k, jk=i, ki=j, and a sign reversal for the opposite order. Every nonidentity element-action is available at one primitive-use cost."},
        "right": {"kind": "actions", "states": ["vertex_0", "vertex_1", "vertex_2", "vertex_3"],
                  "primitives": da,
                  "source_note": "Vertices are residue classes v modulo four in cyclic order. The independently named native action r^a s^b sends v to a+(-1)^b v modulo four. Every nonidentity square symmetry is available at one primitive-use cost. Execution of u then v means function v after function u."}}


def presentation_change(data):
    data = json.loads(json.dumps(data))
    data["title"] += " — changed native descriptions"
    left = data["left"]
    order = [7, 1, 6, 0, 4, 2, 5, 3]
    left["worlds"] = ["valuation_" + str(i) for i in order]
    old = left["readouts"]
    left["readouts"] = {"local_omega": [old["c"][i] for i in order],
                        "local_alpha": [old["a"][i] for i in order],
                        "local_mu": [old["b"][i] for i in order]}
    left["source_note"] += " World rows and readout names have been changed by explicit bijections."
    right = data["right"]
    new_worlds = list(it.product(range(2), repeat=2))
    right["worlds"] = new_worlds
    right["readouts"] = {"dual_C": [x[0] for x in new_worlds],
                         "dual_A": [x[0] ^ x[1] for x in new_worlds],
                         "dual_B": [x[1] for x in new_worlds]}
    right["source_note"] = "Coordinates changed by (p,q)=(u+v,v); inverse is (u,v)=(p+q,q). Old row_10 becomes p+q, row_01 becomes q, and row_11 becomes p. Readout names and ordering also changed."
    return data


def main():
    ROOT.mkdir(exist_ok=True)
    base = knowledge()
    save("knowledge", base)
    save("groups", groups())
    save("knowledge_represented", presentation_change(base))
    independent = json.loads(json.dumps(base))
    independent["title"] = "Three independent readings on each side"
    worlds = list(it.product(range(2), repeat=3))
    independent["right"] = {"kind": "measurements", "worlds": worlds,
                            "readouts": {"linear_" + str(i): [x[i] for x in worlds] for i in range(3)},
                            "source_note": "F2^3 with its three independent coordinate linear forms."}
    save("knowledge_dissolved", independent)
    reversed_case = json.loads(json.dumps(base))
    reversed_case["title"] = "Linear readings and independent facts — roles reversed"
    reversed_case["left"], reversed_case["right"] = reversed_case["right"], reversed_case["left"]
    save("knowledge_reversed", reversed_case)
    polarity = json.loads(json.dumps(base))
    polarity["title"] = "Even and odd parity — identical information, different calibrated values"
    polarity["left"] = json.loads(json.dumps(base["right"]))
    polarity["right"]["readouts"]["row_11"] = [1 ^ x for x in polarity["right"]["readouts"]["row_11"]]
    polarity["right"]["source_note"] = "Affine readout (u,v) -> 1+u+v, alongside u and v. Outcome labels remain 0 and 1."
    save("polarity", polarity)
    grounded = json.loads(json.dumps(base))
    grounded["title"] = "Independent facts and linear readings — one grounded primitive pair"
    grounded["grounding"] = [{"kind": "align_primitives", "left": "a", "right": "row_10"}]
    save("knowledge_anchored", grounded)
    impossible = json.loads(json.dumps(base))
    impossible["title"] = "Inconsistent supplied interpretation constraints"
    impossible["grounding"] = [
        {"kind": "align_primitives", "left": "a", "right": "row_10"},
        {"kind": "align_primitives", "left": "b", "right": "row_10"},
        {"kind": "distinguish_primitives", "side": "left", "names": ["a", "b"]}]
    save("inconsistent", impossible)
    choice = {
        "title": "A coarse no-op class with unresolved native action choice",
        "goal": "Compare whether a coarse no-op can be omitted; retain all primitive choices with that coarse effect.",
        "left": {"kind": "actions", "states": [0, 1, 2, 3],
                 "primitives": {"advance_"+str(a): [(x+a)%4 for x in range(4)] for a in range(4)},
                 "source_note": "A cyclic four-state register. Each advance a=0,1,2,3 is available as one explicit primitive request, including the request advance zero."},
        "right": {"kind": "actions", "states": [0, 1],
                  "primitives": {"toggle_"+str(a): [(x+a)%2 for x in range(2)] for a in range(2)},
                  "source_note": "A cyclic two-state register with explicit zero and one advances as primitive requests."}}
    save("lift_choices", choice)


if __name__ == "__main__":
    main()
