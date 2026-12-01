#!/usr/bin/env python3
"""Emit the binary cubic declaration. Uses only public JSON expressions."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SUBJECT_ID = "world4_binary_cubics"
A = ["var", "a"]
B = ["var", "b"]


def plus(*terms):
    """Addition in F_2."""
    return ["mod", ["add", *terms], 2]


def vector(*coefficients):
    return ["list", *coefficients]


def scalar(entity, attr, site=None):
    probe = dict(id=entity + "_" + attr, op="attr", entity=entity, attr=attr)
    if site is not None:
        probe["site"] = site
    return probe


def attrs(x, y, hue, number=None, shape=0):
    return dict(x=x, y=y, hue=hue, number=number, shape=shape)


def chain(order, sites):
    return dict(root=order[0], nodes=[
        dict(id=name, children=order[i + 1:i + 2]) for i, name in enumerate(order)
    ], entity_sites=sites)


def layout(paired):
    coefficient_ids = ["quadratic", "linear"]
    if paired:
        order = ["polynomial", "field", "coefficients", "quadratic", "linear"]
        sites = dict(polynomial="polynomial", quadratic="quadratic", linear="linear")
        colors = [["if", ["eq", x, 0], "red", "green"] for x in (A, B)]
        attributes = dict(polynomial=attrs(2, 0, "blue"),
                          quadratic=attrs(0, 2, colors[0]), linear=attrs(4, 2, colors[1]))
        visual = [dict(id="same_coefficient_hue", op="same_hue", entities=coefficient_ids),
                  scalar("quadratic", "hue"), *(scalar(e, "shape") for e in coefficient_ids)]
        return dict(id="coefficient_pair", label="Paired coefficient hues",
                    attrs=attributes, visual=visual,
                    sequential=[scalar(e, "hue", sites[e]) for e in coefficient_ids],
                    access=chain(order, sites), epsilon=1,
                    redundancy=[dict(id=e + "_shape", entity=e, expr=x)
                                for e, x in zip(coefficient_ids, (A, B))],
                    claims=[dict(id="equal_hues_give_a_factor", probe="same_coefficient_hue",
                                 task="reducible", answer=True)])
    order = ["quadratic", "linear", "polynomial"]
    sites = {e: e for e in order}
    return dict(id="coefficient_register", label="Coefficient register",
                attrs=dict(polynomial=attrs(0, 2, "blue"), quadratic=attrs(0, 0, "blue", A),
                           linear=attrs(0, 1, "blue", B)),
                visual=[scalar(e, "number") for e in coefficient_ids],
                sequential=[scalar(e, "number", sites[e]) for e in coefficient_ids],
                access=chain(order, sites), epsilon=1, redundancy=[], claims=[])


def declaration():
    cubic = vector(1, A, B, 1)
    reciprocal = vector(1, B, A, 1)
    remainder = plus(A, B)
    quotient_x = plus(A, 1)
    quotient_const = plus(A, B, 1)
    quotient = vector(1, quotient_x, quotient_const)
    reducible = ["eq", remainder, 0]
    order = ["if", reducible, ["if", ["eq", A, 0], 1, 3], 0]
    linear_factor = vector(1, 1)
    factors = ["if", reducible,
               ["if", ["eq", A, 0], vector(linear_factor, vector(1, 1, 1)),
                vector(linear_factor, linear_factor, linear_factor)], vector()]
    shift = vector(1, plus(A, 1), plus(B, 1), remainder)
    closed_under_shift = ["eq", remainder, 1]
    entity_ids = ["polynomial", "quadratic", "linear"]
    return dict(
        schema="q88-subject-1", id=SUBJECT_ID,
        title="Binary cubics and the factor x + 1",
        description="Classify monic constant-one cubics over F₂ and determine the multiplicity of their root 1.",
        variables=[dict(name=name, domain=[0, 1]) for name in ("a", "b")], constraint=True,
        entities=[
            dict(id="polynomial", label="Cubic f", kind="token", value=cubic,
                 incidence=["quadratic", "linear"]),
            dict(id="quadratic", label="Coefficient of x²", kind="point", value=A, incidence=[]),
            dict(id="linear", label="Coefficient of x", kind="point", value=B, incidence=[])],
        witnesses=[
            dict(id="division", label="Quotient and remainder at x + 1", kind="euclidean_division",
                 when=True, value=vector(quotient, remainder), incidence=entity_ids),
            dict(id="factorization", label="Irreducible factors of a reducible cubic", kind="factor_list",
                 when=reducible, value=factors, incidence=["polynomial"]),
            dict(id="root_order", label="Multiplicity at 1", kind="multiplicity",
                 when=True, value=order, incidence=["polynomial"]),
            dict(id="reverse", label="Reciprocal coefficient vector", kind="reciprocity",
                 when=True, value=reciprocal, incidence=entity_ids),
            dict(id="translation", label="Coefficient vector after x ↦ x + 1", kind="substitution",
                 when=closed_under_shift, value=shift, incidence=entity_ids)],
        actions=[
            dict(id="add_square", label="Add x²", guard=True, updates={"a": plus(A, 1)},
                 witnesses=["division"]),
            dict(id="add_linear", label="Add x", guard=True, updates={"b": plus(B, 1)},
                 witnesses=["division"]),
            dict(id="reciprocate", label="Take reciprocal", guard=True, updates={"a": B, "b": A},
                 witnesses=["reverse"]),
            dict(id="translate", label="Substitute x + 1", guard=closed_under_shift,
                 updates={"a": plus(A, 1), "b": plus(B, 1)}, witnesses=["translation"])],
        tasks=[dict(id="reducible", label="Does f admit a proper factor?", expr=reducible),
               dict(id="multiplicity", label="What is the multiplicity of 1?", expr=order)],
        laws=[
            dict(id="division_reconstructs", expr=["eq", cubic, vector(
                1, plus(quotient_x, 1), plus(quotient_const, quotient_x),
                plus(quotient_const, remainder))]),
            dict(id="root_test", expr=["eq", reducible, ["eq", A, B]]),
            dict(id="positive_order_iff_factor", expr=["eq", ["lt", 0, order], reducible]),
            dict(id="reciprocal_preserves_root", expr=["eq", plus(B, A), remainder]),
            dict(id="translation_is_legal_iff_nonroot", expr=[
                "eq", closed_under_shift, ["not", reducible]])],
        layouts=[layout(True), layout(False)],
        summary=[["if", reducible, "Reducible cubic", "Irreducible cubic"]])


if __name__ == "__main__":
    output = ROOT / "worlds" / (SUBJECT_ID + ".json")
    output.write_text(json.dumps(declaration(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
