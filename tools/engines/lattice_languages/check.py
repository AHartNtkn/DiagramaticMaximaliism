"""Check a generated language against its input orders, function and named term."""

import argparse
import json
from pathlib import Path

from verify import Order, index, require, verify_artifact, verify_map


def bind(source, model):
    order = model["source"]
    require(order["leq"] == source["leq"] and
            all(type(entry) is bool for row in source["leq"] for entry in row),
            "source order differs")
    labels = source.get("labels", [str(i) for i in range(len(source["leq"]))])
    require(order["labels"] == labels, "labels differ")
    # The verifier independently tests distributivity. If it holds, it also
    # checks the entire one-round basis as a list of unary implications.
    return verify_artifact(model, exhaustive=model["distributive"] is not True)


def evaluate_term(order, query, bindings):
    require(all(index(v, len(order.leq)) for v in bindings.values()), "invalid source valuation")
    stack = [(query["term"], False)]
    values = []
    while stack:
        term, after_children = stack.pop()
        require(isinstance(term, list) and len(term) > 0, "empty or invalid term")
        op = term[0]
        if after_children:
            right, left = values.pop(), values.pop()
            table = order.meet if op == "meet" else order.join
            values.append(table[left][right])
        elif op == "var" and len(term) == 2:
            values.append(bindings[term[1]])
        elif op == "zero" and len(term) == 1:
            values.append(order.bottom)
        elif op == "one" and len(term) == 1:
            values.append(order.top)
        else:
            require(op in ("meet", "join") and len(term) == 3, "term outside the lattice language")
            stack.extend([(term, True), (term[2], False), (term[1], False)])
    return values[0]


def check(spec, result):
    has_map = "domain" in spec
    has_reading = "read" in spec
    sections = {"domain"}
    if has_map:
        sections.update(("codomain", "arrow"))
    else:
        require("function" not in spec and "codomain" not in spec, "incomplete map input")
    if has_reading:
        sections.add("reading")
    require(set(result) == sections, "result does not cover the requested model and map")
    domain = result["domain"]
    checked = {"domain": bind(spec["domain"] if has_map else spec, domain)}
    if has_map:
        codomain, arrow = result["codomain"], result["arrow"]
        checked["codomain"] = bind(spec["codomain"], codomain)
        require(all(type(y) is int for y in spec["function"])
                and arrow["function"] == spec["function"], "source function differs")
        checked["arrow"] = verify_map(domain, codomain, arrow)
    if has_reading:
        query, reading = spec["read"], result["reading"]
        require(set(reading) == ({"domain", "codomain"} if has_map else {"domain"}),
                "missing or unexpected term reading")
        for name, record in reading.items():
            vals = query["valuation"]
            if name == "codomain":
                vals = {k: spec["function"][v] for k, v in vals.items()}
            model = result[name]
            value = evaluate_term(Order.parse(model["source"]), query, vals)
            require(type(record["element"]) is int and record["element"] == value
                    and type(record["mask"]) is int and record["mask"] == model["codes"][value],
                    "incorrect reading of the supplied term")
        checked["reading"] = reading
    return checked


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(json.loads(args.source.read_text()), json.loads(args.result.read_text()))))
