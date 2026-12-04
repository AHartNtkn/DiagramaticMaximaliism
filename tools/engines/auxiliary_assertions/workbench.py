"""Derive reusable assertions and inspect fresh native continuations."""
import argparse
import html
import json
import sys
from pathlib import Path

import affine_check
import derive
import linear_check


def fields(record, required, optional=()):
    if not isinstance(record, dict) or not set(required) <= record.keys() <= set(required) | set(optional):
        raise ValueError(f"Expected fields {required} with optional fields {optional}")


def validate(source):
    kind = source["kind"]
    if kind == "modular":
        fields(source, ["kind", "modulus", "start", "increments"], ["target"])
        if not isinstance(source["increments"], list):
            raise ValueError("increments must be a list")
        linear_check.validate_modular_source(source["modulus"], source["start"], source["increments"])
        if "target" in source and not linear_check.integer(source["target"]):
            raise ValueError("target must be an integer")
    elif kind == "static":
        fields(source, ["kind", "source_ids", "output_ids", "matrix"], ["offset"])
        ids = source["source_ids"] + source["output_ids"]
        if not source["output_ids"] or any(type(v) is not str or not v for v in ids) or len(set(ids)) != len(ids):
            raise ValueError("Provide at least one output and distinct quantity names")
        derive.matrix(source["matrix"])
        derive.vec(source.get("offset", []))
    elif kind == "affine":
        fields(source, ["kind", "variables", "degree", "initial", "operations"], ["failed_predecessors", "goal"])
        names = source["variables"]
        if not isinstance(names, list) or not names or any(type(x) is not str or not x for x in names) or len(set(names)) != len(names):
            raise ValueError("variables must be a list of distinct nonempty names")
        if type(source["degree"]) is not int or source["degree"] < 0:
            raise ValueError("degree must be a nonnegative integer")
        for point in source["initial"] + source.get("failed_predecessors", []):
            if len(derive.vec(point)) != len(names):
                raise ValueError("Point dimension differs from the variable count")
        for op in source["operations"]:
            if "matrix" in op:
                fields(op, ["matrix"], ["offset", "name"])
            else:
                fields(op, ["numerator", "denominator"], ["offset_numerator", "name"])
            derive.normalize_operation(op, len(names))
        if "goal" in source:
            goal = source["goal"]
            fields(goal, ["kind", "direction", "bound"])
            if goal["kind"] != "linear_upper" or len(derive.vec(goal["direction"])) != len(names):
                raise ValueError("Expected a linear_upper goal with one coefficient per variable")
            derive.rat(goal["bound"])
    else:
        raise ValueError("Expected an affine, static, or modular source")


def verify(source, cert):
    validate(source)
    kind = source["kind"]
    if kind == "affine":
        result = affine_check.verify_affine(source, cert)
        basis = affine_check.m(cert["equations"])
        carried = affine_check.m(cert["selected_equations"])
        separated = []
        for p in source.get("failed_predecessors", []):
            values = affine_check.phi(affine_check.v(p), cert["features"])
            possible = any(affine_check.dp(h, values) for h in basis)
            if possible != any(affine_check.dp(h, values) for h in carried):
                raise ValueError("Carried equations omit a separable predecessor")
            separated.append(possible)
        if separated != cert["failed_predecessors_separated"] or result["feature_dimension"] != cert["feature_dimension"]:
            raise ValueError("Incorrect separator or feature count")
        return result
    checker = linear_check.verify_core_modular_certificate if kind == "modular" else linear_check.verify_core_static_certificate
    if not checker(source, cert):
        raise ValueError("The asserted register or equations failed the source check")
    return {"checked": kind}


def format_row(row, terms):
    parts = []
    for raw, term in zip(row, terms):
        c = derive.rat(raw)
        if c:
            sign = (" − " if parts else "−") if c < 0 else (" + " if parts else "")
            magnitude = str(abs(c)) if term == "1" else ("" if abs(c) == 1 else f"{abs(c)}·") + term
            parts.append(sign + magnitude)
    return "".join(parts) + " = 0"


def equations(source, cert, key="equations"):
    def atom(name):
        return name if name.isidentifier() else json.dumps(name, ensure_ascii=False)

    if source["kind"] == "static":
        terms = ["1"] + [atom(name) for name in source["output_ids"]]
    else:
        terms = ["·".join(atom(name) if e == 1 else f"{atom(name)}^{e}"
                          for name, e in zip(source["variables"], power) if e) or "1"
                 for power in cert["features"]]
    return [format_row(row, terms) for row in cert[key]]


def view(source, cert):
    escape = html.escape

    def table(headers, rows):
        return ("<table><tr>" + "".join(f"<th>{escape(h)}</th>" for h in headers) + "</tr>"
                + "".join("<tr>" + "".join(f"<td>{escape(str(x))}</td>" for x in row) + "</tr>" for row in rows) + "</table>")

    kind = source["kind"]
    if kind == "modular":
        g = cert["gcd"]
        body = (f"<h1>Reachable residues modulo {source['modulus']}</h1>"
                f"<p>Every reachable residue has remainder {cert['start_class']} on division by {g}.</p>"
                + table(["Native increment", f"Multiple of {g}"], zip(source["increments"], cert["increment_multipliers"]))
                + f"<p>The Bézout coefficients {cert['bezout']} on the modulus and listed increments produce {g}.</p>")
    else:
        body = "<h1>Universal equations on the displayed quantities</h1>"
        rows = equations(source, cert)
        if kind == "affine":
            selected = equations(source, cert, "selected_equations")
            body += table(["Equations carried through every native step"], [[x] for x in selected]) if selected else "<p>No equation selected for a particular obligation.</p>"
            body += table(["Given predecessor", "Excluded by the carried equations"], zip(source.get("failed_predecessors", []), cert["failed_predecessors_separated"]))
            if "goal" in source:
                goal = source["goal"]
                status = "proved" if cert["goal_certificate"]["proved"] else "undecided by the bound check"
                body += f"<p>Upper bound on the linear form with coefficients {escape(str(goal['direction']))} in variable order {escape(str(source['variables']))}, at most {escape(str(goal['bound']))}: {status}.</p>"
        else:
            body += table(["Output", "Coefficients on " + ", ".join(source["source_ids"]), "Offset"],
                          zip(source["output_ids"], source["matrix"], source.get("offset", [0]*len(source["output_ids"]))))
        body += table(["Basis of all equations in the supplied grammar"], [[x] for x in rows]) if rows else "<p>The supplied grammar has no nonzero equation valid for every instance.</p>"
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>Reusable assertion</title>'
            '<style>body{font:17px system-ui;margin:2rem auto;max-width:54rem}td,th{padding:.5rem;text-align:left;border-bottom:1px solid #bbb}table{border-collapse:collapse}</style><main>'
            + body + "</main></html>\n")


def read(source, cert, query):
    kind = source["kind"]
    if kind == "modular":
        fields(query, ["target"])
        if not linear_check.integer(query["target"]):
            raise ValueError("target must be an integer")
        answer = derive.modular_query(source, cert, query["target"])
        if not linear_check.verify_core_modular_query(source, cert, answer, query["target"]):
            raise ValueError("Native increment counts failed to reach the target")
        return answer
    if kind == "static":
        fields(query, ["values"])
        fields(query["values"], source["source_ids"])
        values = derive.vec([query["values"][k] for k in source["source_ids"]])
        outputs = [derive.dot(derive.vec(r), values) + derive.rat(b) for r, b in
                   zip(source["matrix"], source.get("offset", [0]*len(source["output_ids"])))]
        return {"outputs": dict(zip(source["output_ids"], outputs)),
                "equation_values": [derive.dot(derive.vec(row), [1] + outputs) for row in cert["equations"]]}
    fields(query, ["initial", "steps"])
    def index(i, seq):
        if type(i) is not int or not 0 <= i < len(seq):
            raise ValueError("Index outside the declared source")
        return seq[i]
    point = derive.vec(index(query["initial"], source["initial"]))
    states = [point]
    for step in query["steps"]:
        fields(step, ["operation"], ["parameter"])
        op = index(step["operation"], source["operations"])
        if "matrix" in op and "parameter" in step:
            raise ValueError("Constant operation has no parameter")
        point = derive.native_step(op, point, derive.rat(step.get("parameter", 0)))
        states.append(point)
    answer = {"variables": source["variables"], "states": states,
              "carried_equations": equations(source, cert, "selected_equations"),
              "final_equation_values": [derive.dot(derive.vec(row), derive.feature(point, cert["features"])) for row in cert["selected_equations"]]}
    if "goal" in source:
        goal = source["goal"]
        outside = [i for i, p in enumerate(states) if derive.dot(derive.vec(goal["direction"]), p) > derive.rat(goal["bound"])]
        answer["upper_bound"] = "counterexample on this path" if outside else ("proved for every path" if cert["goal_certificate"]["proved"] else "holds on this path only")
        answer["violating_state_indices"] = outside
    return answer


def load(path):
    return json.loads(path.read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for mode in ("build", "check", "read"):
        command = commands.add_parser(mode)
        command.add_argument("source", type=Path)
        command.add_argument("output", type=Path)
        if mode == "read":
            command.add_argument("query", type=Path)
    args = parser.parse_args()
    source = load(args.source)
    validate(source)
    dest = args.output / "assertion.json"
    if args.mode == "build":
        cert = derive.jsonable(derive.synthesize(source))
        result = verify(source, cert)
        rendered = view(source, cert)
        args.output.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(cert, indent=2) + "\n")
        (args.output / "diagram.html").write_text(rendered)
    else:
        cert = load(dest)
        result = verify(source, cert)
        if args.mode == "read":
            result = read(source, cert, load(args.query))
    print(json.dumps(derive.jsonable(result), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, IndexError, OSError, ZeroDivisionError, AssertionError) as error:
        sys.exit(f"Cannot complete request: {error}")
