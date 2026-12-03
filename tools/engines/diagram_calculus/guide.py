"""Derive a graphical calculus from finite scalar tables and check open matrix equalities."""
import argparse
import json
from pathlib import Path
import sys
import unittest

import gates
import proof


def same(left, right):
    """Strict equality of JSON data, including the distinction between booleans and integers."""
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(right, sort_keys=True, allow_nan=False)


def read(path):
    def fields(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON field")
        return result

    def bad_number(value):
        raise ValueError(f"expected exact JSON data, found {value}")

    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=fields,
                      parse_float=bad_number, parse_constant=bad_number)


def subject(data):
    if type(data) is not dict:
        raise ValueError("expected scalar tables or a comparison of two open diagrams")
    if "tables" in data:
        if set(data) not in ({"tables", "left", "right"}, {"tables", "left", "right", "context"}):
            raise ValueError("a comparison requires tables, left, right and an optional one-hole context")
        return gates.compile_tables(data["tables"]), [gates.Graph.from_data(data[key]) for key in ("left", "right")]
    return gates.compile_tables(data), []


def proof_language(ring):
    names = ring.elements
    def named(table):
        return [[names[value] for value in row] for row in table]
    return proof.compile_tables({"name": "scalar tables", "elements": list(names),
                                "zero": names[ring.zero], "one": names[ring.one],
                                "add": named(ring.add), "mul": named(ring.mul)})


def weighted(calculus, diagram):
    """Each gate output is one vertex summing its incident weighted inputs."""
    calculus.validate_graph(diagram)
    names = calculus.semiring.elements
    inputs = tuple(range(diagram.m))
    outputs = tuple(range(diagram.m, diagram.m + diagram.n))
    next_vertex = diagram.m + diagram.n
    values = {(-1, i): v for i, v in enumerate(inputs)}
    source = {(t, j): (s, i) for s, i, t, j in diagram.edges}
    edges = []

    def connect(v, w, weight):
        edges.append(proof.Edge(len(edges), v, w, names[weight]))

    for i, label in enumerate(diagram.nodes):
        gate = calculus.gate_named(label)
        for j, row in enumerate(gate.matrix.rows):
            v = next_vertex
            next_vertex += 1
            values[i, j] = v
            for k, weight in enumerate(row):
                connect(values[source[i, k]], v, weight)
    for j, output in enumerate(outputs):
        connect(values[source[len(diagram.nodes), j]], output, calculus.semiring.one)
    return proof.Graph(inputs, outputs, tuple(range(diagram.m + diagram.n, next_vertex)), tuple(edges))


def conclusion(calculus, diagrams, forms):
    left, right = forms
    if (left["inputs"], left["outputs"]) != (right["inputs"], right["outputs"]):
        raise ValueError("equality requires the same ordered input and output widths")
    verdict = {"equal": left == right, "one_bounded_rule": calculus.local_rule(*diagrams)}
    if left != right:
        entries = [{(i, j): a for i, j, a in form["entries"]} for form in forms]
        zero = calculus.semiring.elements[calculus.semiring.zero]
        for pos in sorted(set(entries[0]) | set(entries[1])):
            a, b = (data.get(pos, zero) for data in entries)
            if a != b:
                verdict["distinguishing_input"] = {"unit_input_at": pos[1], "observed_output": pos[0],
                                                   "left": a, "right": b}
                break
    return verdict


def analyze(spec, checked=None):
    calculus, diagrams = subject(spec)
    context = None
    local = None
    if "context" in spec:
        context = gates.Graph.from_data(spec["context"])
        left, right = diagrams
        if (left.m, left.n) != (right.m, right.n):
            raise ValueError("patches must have the same ordered boundary")
        local = {"equal": calculus.evaluate(left) == calculus.evaluate(right),
                 "one_bounded_rule": calculus.local_rule(left, right)}
        diagrams = [gates.splice(calculus, context, diagram) for diagram in diagrams]
    if checked is not None:
        fields = {"source", "calculus"} | ({"normalizations", "judgment"} if diagrams else set())
        if context is not None:
            fields.add("patch_judgment")
        proof.keys(checked, fields, "result")
        proof.require(same(checked["source"], spec), "result uses a different original source")
        proof.require(same(checked["calculus"], calculus.to_data()), "derived signature or policy differs")
    result = {"source": spec, "calculus": calculus.to_data()}
    if local is not None:
        result["patch_judgment"] = local
        if checked is not None:
            proof.require(same(checked["patch_judgment"], local), "subpatch judgment differs")
    if diagrams:
        language = proof_language(calculus.semiring)
        traces = []
        if checked is not None:
            proof.require(type(checked["normalizations"]) is list and len(checked["normalizations"]) == 2,
                          "both source diagrams require a normalization")
        for idx, diagram in enumerate(diagrams):
            graph = weighted(calculus, diagram)
            if checked is None:
                derivation = proof.normalize(language, graph)
                form = proof.canonical_form(language.semiring, derivation.result)
                traces.append({"steps": derivation.steps, "normal_form": form})
            else:
                trace = checked["normalizations"][idx]
                proof.keys(trace, ("steps", "normal_form"), "normalization")
                reached = proof.replay(language, graph, trace["steps"])
                form = proof.canonical_form(language.semiring, reached)
                proof.require(same(form, trace["normal_form"]), "incorrect claimed normal form")
                matrix = calculus.evaluate(diagram)
                expected = [[j, i, calculus.semiring.elements[a]] for j, row in enumerate(matrix.rows)
                            for i, a in enumerate(row) if a != calculus.semiring.zero]
                proof.require(same(form, {"inputs": matrix.m, "outputs": matrix.n, "entries": expected}),
                              "normal form disagrees with the open port graph")
                traces.append(trace)
        result["normalizations"] = traces
        result["judgment"] = conclusion(calculus, diagrams, [trace["normal_form"] for trace in traces])
        if checked is not None:
            proof.require(same(result["judgment"], checked["judgment"]), "incorrect judgment or distinguishing input")
    return result


def load_source(args):
    spec = read(args.source)
    if (args.left is None) != (args.right is None):
        raise ValueError("provide both --left and --right")
    if args.left is not None:
        return {"tables": spec, "left": read(args.left), "right": read(args.right)}
    return spec


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("run", "check"):
        sub = commands.add_parser(action)
        sub.add_argument("source", type=Path, help="scalar tables or a tables/left/right comparison")
        sub.add_argument("--left", type=Path, help="first port graph for separate scalar tables")
        sub.add_argument("--right", type=Path, help="second port graph for separate scalar tables")
        if action == "run":
            sub.add_argument("--out", type=Path)
        else:
            sub.add_argument("result", type=Path)
    commands.add_parser("test")
    args = parser.parse_args()
    if args.action == "test":
        suite = unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parent), pattern="test_calculus.py")
        return 0 if unittest.TextTestRunner().run(suite).wasSuccessful() else 1
    try:
        source = load_source(args)
        if args.action == "check":
            existing = read(args.result)
            proof.require(type(existing) is dict, "expected a result")
            result = analyze(source, existing)
            print(json.dumps({"verified": True, "generators": result["calculus"]["generator_count"],
                              **result.get("judgment", {})}, ensure_ascii=False))
        else:
            result = analyze(source)
            output = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
            if args.out:
                args.out.write_text(output, encoding="utf-8")
            else:
                sys.stdout.write(output)
    except (ValueError, OSError) as error:
        parser.exit(2, str(error) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
