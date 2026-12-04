"""Prepare open graphical fragments and inspect their attachments in source terms."""

import argparse
import json
from html import escape
from pathlib import Path

import binding_rules as b
import resource_rules as r


def name(value):
    r.check_name(value)
    return value


def fields(value, required, optional=()):
    if not isinstance(value, dict):
        raise ValueError("Expected an object.")
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    if missing or extra:
        raise ValueError(f"Missing fields {sorted(missing)}; unrecognized fields {sorted(extra)}.")
    return value


def sequence(value):
    if not isinstance(value, list):
        raise ValueError("Expected a list.")
    return value


def pairs(value):
    if not isinstance(value, dict):
        raise ValueError("Expected named entries.")
    return value.items()


def boolean(node):
    if type(node) is bool:
        return r.Const(node)
    if isinstance(node, str):
        return r.Var(node)
    match node:
        case ["not", x]:
            return r.Not(boolean(x))
        case [("and" | "or" | "xor") as op, x, y]:
            return {"and": r.And, "or": r.Or, "xor": r.Xor}[op](boolean(x), boolean(y))
    raise ValueError(f"Unrecognized Boolean expression {node!r}")


def port(value):
    match value:
        case [str(step), str(output)]:
            return r.Port(step, output)
    raise ValueError("Expected an output reference [step, output].")


def connection(value):
    if isinstance(value, str):
        return r.Source(value)
    if type(value) is bool:
        return r.Literal(value)
    return port(value)


def resource(source):
    fields(source, ["kind", "capacity", "fragments", "steps", "exports"], ["assume"])
    fragments, contracts = {}, {}
    k = source["capacity"]
    for key, obj in pairs(source["fragments"]):
        fields(obj, ["outputs", "spends"])
        spends = []
        for spend in sequence(obj["spends"]):
            fields(spend, ["ticket", "when"])
            spends.append(r.GuardedSpend(spend["ticket"], boolean(spend["when"])))
        outputs = tuple((n, boolean(v)) for n, v in pairs(obj["outputs"]))
        fragments[key] = r.Fragment(outputs, tuple(spends))
        contracts[key] = r.prepare(fragments[key], k)
    steps, native_steps = [], []
    for op in sequence(source["steps"]):
        fields(op, ["name", "fragment", "inputs"], ["tickets"])
        key = op["fragment"]
        bindings = tuple((n, connection(v)) for n, v in pairs(op["inputs"]))
        tickets = tuple(pairs(op.get("tickets", {})))
        steps.append(r.Step(op["name"], contracts[key], bindings, tickets))
        native_steps.append(r.NativeStep(op["name"], fragments[key], bindings, tickets))
    exports = [(n, port(v)) for n, v in pairs(source["exports"])]
    joined = r.compose(steps, exports, k)
    premise = boolean(source.get("assume", True))
    observation = r.license(joined, premise)
    readback = r.canonical_readback(joined)
    # Verify the displayed composite through two native programs: the supplied
    # execution with its actual connections, and the reconstructed calculation.
    expanded = r.compose_native(native_steps, exports)
    for values in r.valuations(joined.inputs):
        row = joined.evaluate(values)
        for program in (expanded, readback):
            native = r.evaluate_native(program, values)
            counts = dict(native.counts)
            if (tuple(v for _, v in native.outputs) != row.values or
                tuple(min(k + 1, counts.get(t, 0)) for t in joined.tickets) != row.counts):
                raise ValueError("Native execution disagrees with the composed boundary.")
    return {"kind": source["kind"], "fragments": {n: r.table_data(c) for n, c in contracts.items()},
            "steps": source["steps"], "boundary": r.table_data(joined),
            "assumption": r.boolean_text(premise), "licence": r.licence_data(observation),
            "readback": r.native_text(readback)}


def type_of(node):
    if node == "Bool":
        return b.BOOL
    match node:
        case ["arrow", domain, codomain]:
            return b.Arrow(type_of(domain), type_of(codomain))
    raise ValueError(f"Unrecognized type {node!r}.")


def declaration(node):
    match node:
        case [str(key), str(label), ty]:
            return b.Declaration(name(key), name(label), type_of(ty))
    raise ValueError("Expected [declaration key, printed name, type].")


def term(node):
    if isinstance(node, str):
        return b.Var(name(node))
    if type(node) is bool:
        return b.Literal(node)
    match node:
        case ["lam", d, t]:
            return b.Lam(declaration(d), term(t))
        case ["app", f, x]:
            return b.App(term(f), term(x))
        case ["if", c, x, y]:
            return b.If(term(c), term(x), term(y))
        case ["hole", str(key), ty, list(offers)]:
            return b.Hole(name(key), type_of(ty), tuple(name(o) for o in offers))
    raise ValueError(f"Unrecognized term {node!r}.")


def prepare_template(obj):
    fields(obj, ["term"], ["externals", "parameters"])
    return b.prepare(term(obj["term"]), [declaration(x) for x in sequence(obj.get("externals", []))],
                     [declaration(x) for x in sequence(obj.get("parameters", []))])


def signature(contract):
    def records(ds):
        return [{"key": d.key, "label": d.label, "type": b.type_text(d.type)} for d in ds]
    holes = []
    for h in contract.holes:
        offers = [{**records([o.declaration])[0], "role": o.role} for o in h.offers]
        holes.append({"key": h.key, "type": b.type_text(h.expected), "offers": offers,
                      "available_externals": records(h.external_environment)})
    return {"type": b.type_text(contract.result), "externals": records(contract.externals),
            "parameters": records(contract.parameters), "holes": holes}


def binding(source):
    fields(source, ["kind", "context", "fragments", "fills"])
    current = prepare_template(source["context"])
    fragments = {n: prepare_template(obj) for n, obj in pairs(source["fragments"])}
    result = {"kind": source["kind"], "context": signature(current.contract),
              "fragments": {n: signature(f.contract) for n, f in fragments.items()}, "fills": []}
    for spec in sequence(source["fills"]):
        fields(spec, ["hole", "fragment", "routes"])
        fragment = fragments[spec["fragment"]]
        routes = {name(p): name(d) for p, d in pairs(spec["routes"])}
        try:
            following = b.fill(current, spec["hole"], fragment, routes)
        except b.Rejected as exc:
            result["fills"].append({**spec, "licensed": False, "reason": str(exc)})
            break
        expected = b.ln_fill(b.canonical(current.term), spec["hole"], b.canonical(fragment.term), routes)
        if expected != b.canonical(following.term):
            raise ValueError("The native readback changed a declaration reference.")
        rebuilt = b.prepare(following.term, following.ambient_externals, following.ambient_parameters)
        if rebuilt.contract != following.contract:
            raise ValueError("Rechecking the native term disagrees with the composed boundary.")
        current = following
        result["fills"].append({**spec, "licensed": True, "readback": b.native_text(current)})
    result.update(boundary=signature(current.contract), readback=b.native_text(current))
    if not current.contract.holes:
        b.independently_validate(current)
    return result


def build(source):
    if isinstance(source, dict):
        if source.get("kind") == "guarded":
            return resource(source)
        if source.get("kind") == "binding":
            return binding(source)
    raise ValueError("Choose kind guarded or binding.")


def table(headings, rows):
    heads = "".join("<th>" + escape(x) + "</th>" for x in headings)
    body = "".join("<tr>" + "".join("<td>" + escape(str(v)) + "</td>" for v in row) + "</tr>" for row in rows)
    return "<table><thead><tr>" + heads + "</tr></thead><tbody>" + body + "</tbody></table>"


def assignments(mapping):
    return ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" for k, v in mapping.items()) or "∅"


def execution_table(report, valuation):
    """Recover one run from the independently prepared constituent interfaces."""
    rows = []
    values = {}
    for op in report["steps"]:
        actual = {}
        for formal, bound in op["inputs"].items():
            if isinstance(bound, list):
                actual[formal] = values[tuple(bound)]
            elif isinstance(bound, str):
                actual[formal] = valuation[bound]
            else:
                actual[formal] = bound
        fragment = report["fragments"][op["fragment"]]
        index = 0
        for formal in fragment["inputs"]:
            index = 2 * index + int(actual[formal])
        observed = fragment["rows"][index]
        values.update({(op["name"], k): v for k, v in observed["output"].items()})
        uses = [f'{op.get("tickets", {}).get(t, t)} += {c}' for t, c in observed["counts"].items()]
        rows.append((op["name"], assignments(actual), assignments(observed["output"]), ", ".join(uses) or "∅"))
    return table(["Execution", "Local guard inputs", "Returned", "Capped contributions"], rows)


def figure(report):
    parts = ['<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
             '<title>Open deductions</title><style>body{font:1rem system-ui;margin:2em auto;max-width:76ch;padding:0 1em}table{border-collapse:collapse;width:100%}th,td{border:1px solid #8998a2;padding:.4em;text-align:left}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style>']
    if report["kind"] == "guarded":
        parts.append("<h1>Connected calculations</h1>")
        parts.append(table(["Execution", "Fragment", "Boolean connections", "Ticket renamings"],
                           [(op["name"], op["fragment"], assignments(op["inputs"]), assignments(op.get("tickets", {})))
                            for op in report["steps"]]))
        parts.append("<h2>Joint boundary</h2>")
        parts.append(table(["Valuation", "Returned values", "Capped uses"],
                           [(assignments(row["input"]), assignments(row["output"]), assignments(row["counts"]))
                            for row in report["boundary"]["rows"]]))
        licence = report["licence"]
        if licence["licensed"]:
            text = f'Licensed on all {licence["checked_valuations"]} valuations satisfying the premise.'
        else:
            c = licence["conflict"]
            text = f'Refused at {assignments(c["input"])}. Capacity {report["boundary"]["capacity"]} exceeded on {", ".join(c["violated_tickets"])}.'
        parts.append("<p>Premise: " + escape(report["assumption"]) + ". " + escape(text) + "</p>")
        parts.append("<h2>Follow one run</h2>")
        for row in report["boundary"]["rows"]:
            title = "Run with " + assignments(row["input"])
            parts.append("<details><summary>" + escape(title) + "</summary>" +
                         execution_table(report, row["input"]) + "</details>")
    else:
        parts.append("<h1>Attach expressions at scoped openings</h1>")
        parts.append(table(["Opening", "Required type", "Offered routes", "Available rigid declarations"],
                           [(h["key"], h["type"], ", ".join(d["key"]+" ("+d["role"]+")" for d in h["offers"]) or "∅",
                             ", ".join(d["key"] for d in h["available_externals"]) or "∅") for h in report["context"]["holes"]]))
        parts.append(table(["Opening", "Fragment", "Parameter routes", "Native result"],
                           [(f["hole"], f["fragment"], assignments(f["routes"]), f.get("readback") or f["reason"])
                            for f in report["fills"]]))
    return "".join(parts + ["<h2>Native readback</h2><pre>", escape(report["readback"]), "</pre>"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for mode in ("build", "check"):
        cmd = sub.add_parser(mode)
        cmd.add_argument("source", type=Path)
        cmd.add_argument("output", type=Path)
        if mode == "build":
            cmd.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text(encoding="utf-8"))
        result = build(source)
        if args.action == "check":
            supplied = json.loads(args.output.read_text(encoding="utf-8"))
            if json.dumps(result, sort_keys=True) != json.dumps(supplied, sort_keys=True):
                raise ValueError("The recorded boundary, judgement or readback disagrees with the native input.")
            print("Checked the source, boundary, attachments and native readback.")
        else:
            args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            if args.html:
                args.html.write_text(figure(result), encoding="utf-8")
    except (KeyError, ValueError, TypeError, OSError, b.ValidationFailure) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
