"""Find a shortest cover route in a lattice using events derived from its operation tables."""
import argparse
import json
from pathlib import Path
import sys

from paths import Source
from workbench import check, solve

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "view_dictionaries"))
from lattices import solve as discover_lattice_readings


def trace(raw, start, goal, via=None):
    labels = raw["labels"]
    n = len(labels)
    if not labels or any(type(s) is not str or not s for s in labels) or len(set(labels)) != n:
        raise ValueError("Give one distinct nonempty label per lattice state")
    for table in (raw["meet"], raw["join"]):
        if len(table) != n or any(len(row) != n for row in table):
            raise ValueError("Give square tables in label order")
        if any(type(i) is not int or not 0 <= i < n for row in table for i in row):
            raise ValueError("Tables must index native states")
    if any(x not in labels for x in (start, goal)) or (via is not None and via not in labels):
        raise ValueError("Each selection must name a native lattice element")
    meet = raw["meet"]
    bottoms = [x for x in range(n) if all(y == x for y in meet[x])]
    tops = [x for x in range(n) if meet[x] == list(range(n))]
    if len(bottoms) != 1 or len(tops) != 1:
        raise ValueError("The meet table needs a unique bottom and top")
    lattice = {"elements": labels, "bottom": labels[bottoms[0]], "top": labels[tops[0]],
               **{op: [[labels[x] for x in row] for row in raw[op]] for op in ("meet", "join")}}
    # With no external records the useful output is the native lattice analysis.
    analysis = discover_lattice_readings({"lattice": lattice, "records": []})
    if "derivation" not in analysis:
        raise ValueError(f"Invalid lattice: {analysis.get('native_law_counterexample')}")
    roles = analysis["derivation"]
    events = roles["nonzero_join_irreducibles"]
    indices = [labels.index(name) for name in events]
    requires = [[labels[a], labels[b]] for a in indices for b in indices if a != b and meet[a][b] == a]
    source = {"events": events, "requires": requires, "forbidden": []}
    model = Source(source)
    bits = {name: "".join("1" if meet[j][i] == j else "0" for j in indices)
            for i, name in enumerate(labels)}
    native = {code: name for name, code in bits.items()}
    if not roles["lattice_distributive"]:
        for name, code in bits.items():
            for neighbor in model.neighbors(model.parse(code)):
                proposed = model.bits(neighbor)
                if proposed not in native:
                    return {"status": "prerequisite space admits a false position", "source": source,
                            "from": name, "proposed": proposed,
                            "completed": [e for e, flag in zip(events, proposed) if flag == "1"],
                            "distributivity_failure": roles["distributivity_counterexample"]}
        raise ValueError("Expected a missing ideal for a nondistributive finite lattice")
    request = {"start": bits[start], "goal": bits[goal], "via": bits.get(via)}
    cert = solve(source, request["start"], request["goal"], request["via"])
    check(source, cert, request)
    route = [native[code] for code in cert["route"]]
    for first, second in zip(route, route[1:]):
        x, y = labels.index(first), labels.index(second)
        if meet[x][y] != x:
            x, y = y, x
        if meet[x][y] != x or any(meet[x][z] == x and meet[z][y] == z
                                   for z in range(n) if z not in (x, y)):
            raise ValueError("Decoded move is not a native lattice cover")
    return {"status": "native cover route", "source": source, "coordinates": bits,
            "native_route": route, "distance": cert["answer"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("start")
    parser.add_argument("goal")
    parser.add_argument("--via")
    args = parser.parse_args()
    try:
        print(json.dumps(trace(json.loads(args.source.read_text()), args.start, args.goal, args.via), indent=2))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
