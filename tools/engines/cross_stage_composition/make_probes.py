"""Generate finite cross-stage probes. No engine or checker is imported."""

from copy import deepcopy
from pathlib import Path
import json


def v(i=0):
    return ["v", i]


def c(value):
    return ["const", value]


def op(name, *args):
    return [name, *args]


def add(a, b):
    return op("add", a, b)


def sub(a, b):
    return op("sub", a, b)


def mul(a, b):
    return op("mul", a, b)


def eq(a, b):
    return op("eq", a, b)


def le(a, b):
    return op("le", a, b)


def indicator(predicate):
    return op("if", predicate, c(1), c(0))


def query(identifier, expression, cost=1, view="@global"):
    return {"id": identifier, "exprs": [expression], "cost": cost,
            "view": view, "source": "raw"}


def affine(dimension, scale, offset, identifier="viewport_chart"):
    return {"id": identifier,
            "matrix": [[scale if i == j else 0
                        for j in range(dimension)] for i in range(dimension)],
            "offset": [offset] * dimension}


def base(name, count, task=None):
    syntax = ["v", "arg", "const", "add", "sub", "mul", "div", "min",
              "max", "neg", "eq", "lt", "le", "and", "or", "not"]
    return {
        "version": 1, "name": name,
        "grammar": {"native_ops": syntax,
                    "construction_ops": syntax + ["if"], "max_nodes": 128},
        "subject": {
            "states": [{"id": "state_" + str(i), "values": [i]}
                       for i in range(count)],
            "task": list(range(count)) if task is None else task,
            "atoms": {a: [True] * count for a in ["premise", "goal", "law"]},
            "operations": []},
        "laws": [{"id": "legal_law", "kind": "predicate", "atom": "law"}],
        "proof": {"premises": ["premise"], "targets": ["goal"],
                  "axioms": [{"id": "ambient_implication", "body": ["premise"],
                              "head": "goal"}]},
        "reader": {"switch_cost": 0, "switches": [], "modalities": []},
        "interaction": {
            "initial": list(range(count)), "invariants": ["law"],
            "gestures": [], "coupled_gestures": [], "authorized": "state",
            "viewport": {"bins": 2, "observe": True,
                         "require_task_separation": True}},
        "requirements": {"law_tiers": {"legal_law": "A"},
                         "table_free": True, "proof": True, "interaction": True},
        "media": [], "transforms": []}


def line(identifier, count, extra=0):
    return {
        "id": identifier, "axes": [list(range(count + extra))],
        "raw": c(True), "legal": op("lt", v(), c(count)), "decode": [v()],
        "embedding_choices": [[v()]], "operations": {},
        "atoms": {"premise": c(True), "goal": c(True), "law": le(c(0), v())},
        "queries": [query("read_scalar", v())],
        "charts": [affine(1, "1/2", "1/4")],
        "retractions": [{"id": "identity", "exprs": [v()]}],
        "views": [], "cues": []}


def triangle(identifier, include_corner=False):
    face = le(add(v(0), v(1)), c(1))
    medium = {
        "id": identifier, "axes": [[0, 1], [0, 1]],
        "raw": c(True) if include_corner else deepcopy(face),
        "legal": deepcopy(face), "decode": [add(v(0), mul(c(2), v(1)))],
        "embedding_choices": [[indicator(eq(v(), c(1)))],
                              [indicator(eq(v(), c(2)))]],
        "operations": {},
        "atoms": {"premise": c(True), "goal": c(True), "law": c(True)},
        "queries": [query("read_first", v(0)), query("read_second", v(1))],
        "charts": [affine(2, "1/2", "1/4")],
        "retractions": [{"id": "erase_corner", "exprs": [
            mul(v(0), sub(c(1), v(1))), mul(v(1), sub(c(1), v(0)))]}],
        "views": [], "cues": []}
    return medium


def linked_view():
    return {"id": "linked", "base": [op("min", v(), c(1))], "visible": True,
            "enrichments": [
                {"id": "plain", "extra": [], "queries": []},
                {"id": "retain_raw_coordinate", "extra": [v()], "queries": []}]}


def good_retraction():
    return {"id": "return_zero", "exprs": [mul(v(), sub(c(2), v()))]}


def clean():
    spec = base("Clean preservation pipeline", 2)
    medium = line("line_with_pending_state", 2, 1)
    medium["retractions"] = [good_retraction()]
    medium["views"] = [linked_view()]
    medium["cues"] = [{"id": "warranted_cue", "atom": "goal", "variants": [
        {"id": "visible_truth", "expr": c(True)}]}]
    spec["interaction"]["gestures"] = [
        {"id": "request_pending", "steps": [[c(2)]], "visible": []}]
    spec["media"] = [medium]
    return spec


def carrier_repair():
    spec = base("Carrier versus viewport repair", 3)
    small = line("one_axis", 3)
    small["charts"] = [affine(1, "1/4", "1/4")]
    large = triangle("two_axes")
    spec["media"] = [small, large]
    spec["transforms"] = [
        {"id": "lift_to_triangle", "from": "one_axis", "to": "two_axes",
         "exprs": [indicator(eq(v(), c(1))), indicator(eq(v(), c(2)))]},
        {"id": "project_to_line", "from": "two_axes", "to": "one_axis",
         "exprs": [add(v(0), mul(c(2), v(1)))]}]
    return spec


def repair_proof():
    spec = clean()
    spec["name"] = "Retraction repair versus proof execution"
    spec["subject"]["atoms"]["premise"] = [True, False]
    spec["subject"]["atoms"]["goal"] = [True, False]
    spec["interaction"]["initial"] = [0]
    medium = spec["media"][0]
    medium["atoms"]["premise"] = eq(v(), c(0))
    medium["atoms"]["goal"] = eq(v(), c(0))
    medium["retractions"].append({"id": "return_one", "exprs": [op("min", v(), c(1))]})
    medium["cues"][0]["variants"][0]["expr"] = eq(v(), c(0))
    return spec


def proof_read():
    spec = base("Ambient proof versus primitive read cost", 4, [0, 1, 1, 0])
    spec["subject"]["atoms"]["bridge"] = [True] * 4
    spec["proof"]["axioms"] = [
        {"id": "first_step", "body": ["premise"], "head": "bridge"},
        {"id": "second_step", "body": ["bridge"], "head": "goal"},
        {"id": "ambient_goal", "body": [], "head": "goal"}]
    spec["interaction"]["viewport"]["bins"] = 4
    scalar = line("scalar_chain", 4, 1)
    scalar["charts"] = [affine(1, "1/4", "1/8")]
    scalar["retractions"] = [{"id": "clip_last", "exprs": [op("min", v(), c(3))]}]
    for atom in ["premise", "bridge", "goal"]:
        scalar["atoms"][atom] = op("lt", v(), c(4))
    bits = triangle("bit_square", include_corner=True)
    bits["legal"] = c(True)
    bits["embedding_choices"] = [
        [indicator(op("or", eq(v(), c(1)), eq(v(), c(3))))],
        [indicator(le(c(2), v()))]]
    bits["retractions"] = [{"id": "identity_pair", "exprs": [v(0), v(1)]}]
    bits["atoms"]["bridge"] = c(True)
    bits["charts"] = [affine(2, "1/2", "1/8")]
    spec["media"] = [scalar, bits]
    spec["transforms"] = [
        {"id": "decode_bits", "from": "bit_square", "to": "scalar_chain",
         "exprs": [add(v(0), mul(c(2), v(1)))]}]
    return spec


def joint_impossible():
    spec = base("Three-stage minimal conflict", 3)
    blocked = line("viewport_obstruction", 3)
    blocked["charts"] = [affine(1, "1/4", "1/4")]
    unproved = triangle("proof_obstruction", include_corner=True)
    face = le(add(v(0), v(1)), c(1))
    unproved["atoms"]["goal"] = deepcopy(face)
    unabsorbed = triangle("absorption_obstruction", include_corner=True)
    for atom in ["premise", "goal", "law"]:
        unabsorbed["atoms"][atom] = deepcopy(face)
    spec["media"] = [blocked, unproved, unabsorbed]
    return spec


def quotient_control():
    spec = base("Task quotient and structural transport", 4, [0, 1, 1, 0])
    spec["subject"]["operations"] = [{"id": "flip", "arity": 1, "table": [3, 2, 1, 0]}]
    spec["laws"].append({"id": "involution", "kind": "equation", "variables": 1,
                         "left": ["op", "flip", ["op", "flip", ["x", 0]]],
                         "right": ["x", 0]})
    spec["requirements"]["law_tiers"]["involution"] = "A"
    spec["interaction"]["viewport"]["bins"] = 4
    full = line("four_states", 4)
    full["operations"] = {"flip": [sub(c(3), ["arg", 0, 0])]}
    full["charts"] = [affine(1, "1/4", "1/8")]
    compact = line("two_task_classes", 2)
    quotient_map = op("div", mul(v(), sub(c(3), v())), c(2))
    compact["embedding_choices"] = [[deepcopy(quotient_map)]]
    compact["quotient"] = ["same_0", "same_1", "same_1", "same_0"]
    compact["operations"] = {"flip": [["arg", 0, 0]]}
    compact["charts"] = [affine(1, "1/2", "1/8")]
    spec["media"] = [full, compact]
    spec["transforms"] = [
        {"id": "task_quotient", "from": "four_states", "to": "two_task_classes",
         "exprs": [deepcopy(quotient_map)]},
        {"id": "nonhomomorphic_section", "from": "two_task_classes", "to": "four_states",
         "exprs": [v()]},
        {"id": "invalid_task_collapse", "from": "four_states", "to": "two_task_classes",
         "exprs": [c(0)]}]
    return spec


def external_enforcement():
    spec = clean()
    spec["name"] = "Local versus external enforcement"
    spec["requirements"]["law_tiers"]["legal_law"] = "E"
    spec["requirements"]["table_free"] = False
    medium = spec["media"][0]
    medium["atoms"]["law"] = le(v(), c(1))
    medium["retractions"] = [good_retraction(), {"id": "external_retraction", "table": [0, 1, 0]}]
    medium["views"][0]["enrichments"] = [medium["views"][0]["enrichments"][1]]
    return spec


def ambient_repair():
    spec = clean()
    spec["name"] = "Ambient relocation repairs a view but loses a free theorem"
    spec["interaction"]["gestures"] = []
    original = spec["media"][0]
    original["legal"] = op("and", le(c(0), v()), le(v(), c(1)))
    original["atoms"]["goal"] = le(c(0), v())
    repaired = deepcopy(original)
    repaired["id"] = "relocated_pending_state"
    repaired["axes"] = [[-1, 0, 1]]
    repaired["retractions"] = [{"id": "external_legal_repair", "table": [1, 1, 2]}]
    repaired["views"][0]["enrichments"] = [repaired["views"][0]["enrichments"][0]]
    spec["media"] = [original, repaired]
    relocation = sub(v(), mul(c("3/2"), mul(v(), sub(v(), c(1)))))
    spec["transforms"] = [{"id": "relocate_pending_point", "from": original["id"],
                           "to": repaired["id"], "exprs": [relocation]}]
    return spec


BUILDERS = [
    ("01_clean", clean),
    ("02_carrier_repair", carrier_repair),
    ("03_repair_proof", repair_proof),
    ("04_proof_read", proof_read),
    ("05_joint_impossible", joint_impossible),
    ("06_quotient", quotient_control),
    ("07_external_enforcement", external_enforcement),
    ("08_ambient_repair", ambient_repair)]


def all_probes():
    return {name: build() for name, build in BUILDERS}


def main():
    directory = Path(__file__).resolve().parent / "probes"
    directory.mkdir(exist_ok=True)
    for name, spec in all_probes().items():
        (directory / (name + ".json")).write_text(
            json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    print("Wrote " + str(len(BUILDERS)) + " structural probes.")


if __name__ == "__main__":
    main()
