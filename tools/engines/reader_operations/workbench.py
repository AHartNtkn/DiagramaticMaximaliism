"""Derive a local reader from native operation tables, replay its physical actions and check the native answer."""
import argparse
from itertools import combinations, product
import json
from pathlib import Path

from mechanisms import MechanismReader, compile_mechanisms, verify_mechanisms
from quotients import (NativeAlgebra, NativeOperation, all_binary_profiles, compile_reader,
                       cycle_coordinates, group_basis_profiles, meet_atom_profiles,
                       minimum_binary_family, verify_reader)


def source(spec):
    labels = spec["labels"]
    if not isinstance(labels, list) or not labels or not all(isinstance(x, str) and x for x in labels):
        raise ValueError("Supply distinct nonempty native names")
    indices = {label: i for i,label in enumerate(labels)}
    ops = []
    for entry in spec["operations"]:
        name, arity, values = entry["name"], entry["arity"], entry["values"]
        if not isinstance(name, str) or not name or type(arity) is not int or arity < 1:
            raise ValueError("Give every operation a name and a positive arity")
        if not isinstance(values, list) or any(x not in indices for x in values):
            raise ValueError("Each table entry must be a native name")
        ops.append(NativeOperation(name, arity, tuple(indices[x] for x in values)))
    algebra = NativeAlgebra(tuple(labels), tuple(ops))
    algebra.validate()
    return algebra


def derive(spec):
    algebra = source(spec)
    mode = spec.get("construction", "binary")
    if mode == "binary":
        if algebra.size > 8:
            raise ValueError("Complete binary search supports up to eight native elements. Choose a supported structural construction.")
        candidates = all_binary_profiles(algebra)
        profiles = minimum_binary_family(candidates, algebra.size)
        if profiles is None:
            for a, b in combinations(range(algebra.size), 2):
                if all(p.values[a] == p.values[b] for p in candidates):
                    return {"status": "inseparable", "pair": [algebra.labels[a], algebra.labels[b]]}
            raise AssertionError("A failed binary cover must leave a pair")
        provenance = {"construction": mode}
    elif mode == "orbit":
        op = spec["generator"]
        profiles = [cycle_coordinates(algebra, op, spec.get("anchor"))]
        provenance = {"construction": mode, "generator": op}
    elif mode in ("atoms", "basis"):
        make = meet_atom_profiles if mode == "atoms" else group_basis_profiles
        profiles, provenance = make(algebra, spec["generator"])
    else:
        raise ValueError("Choose binary, orbit, atoms or basis")
    reader = compile_reader(algebra, profiles, provenance)
    return {"status": "derived", "reader": reader, "machine": compile_mechanisms({"reader": reader})}


def check(spec, report):
    algebra = source(spec)
    status = report["status"]
    if status == "inseparable":
        if spec.get("construction", "binary") != "binary" or algebra.size > 8:
            raise ValueError("Inseparability refers to the exhaustive binary search")
        x, y = [algebra.labels.index(name) for name in report["pair"]]
        if x == y:
            raise ValueError("Need distinct native names")
        for labels in product((0, 1), repeat=algebra.size-1):
            coloring = (0,) + labels
            if coloring[x] == coloring[y]:
                continue
            compatible = True
            for op in algebra.operations:
                answers = {}
                for args in product(range(algebra.size), repeat=op.arity):
                    local = tuple(coloring[i] for i in args)
                    ans = coloring[op.at(args, algebra.size)]
                    if answers.setdefault(local, ans) != ans:
                        compatible = False
                        break
                if not compatible:
                    break
            if compatible:
                raise ValueError("A compatible binary mark separates the reported pair")
        return
    if status != "derived":
        raise ValueError("Unknown result")
    reader = report["reader"]
    if set(reader["codes"]) != set(algebra.labels):
        raise ValueError("Incorrect native dictionary")
    if {op.name: op.arity for op in algebra.operations} != {name: o["arity"] for name, o in reader["operations"].items()}:
        raise ValueError("Incorrect task signature")
    sizes = reader["coordinate_sizes"]
    codes = reader["codes"]
    for j, size in enumerate(sizes):
        if type(size) is not int or size < 1 or {c[j] for c in codes.values()} != set(range(size)):
            raise ValueError("A coordinate alphabet must be exactly the attained states")
    mode = spec.get("construction","binary")
    if mode == "binary":
        if algebra.size > 8 or any(s != 2 for s in sizes):
            raise ValueError("Binary construction requires binary marks within its search bound")
        best = minimum_binary_family(all_binary_profiles(algebra), algebra.size)
        if best is None or len(sizes) != len(best):
            raise ValueError("Cell count does not attain the binary optimum")
    elif mode == "orbit":
        expected = cycle_coordinates(algebra, spec["generator"], spec.get("anchor"))
        if sizes != [algebra.size] or any(codes[x] != [expected.values[i]] for i, x in enumerate(algebra.labels)):
            raise ValueError("Positions do not follow the native orbit")
    elif mode in ("atoms", "basis"):
        if any(s != 2 for s in sizes) or 2**len(sizes) != algebra.size:
            raise ValueError("The structural construction requires a fully used binary encoding")
    else:
        raise ValueError("Unknown construction")
    verify_reader(algebra, reader)
    verify_mechanisms({"reader": reader}, report["machine"])


def drawing(report):
    template = Path(__file__).with_name("reader.html").read_text()
    return template.replace("__DESIGN__", json.dumps(report).replace("<", r"\u003c"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for kind in ("build", "check"):
        cmd = sub.add_parser(kind)
        cmd.add_argument("source", type=Path)
        cmd.add_argument("result", type=Path)
        if kind == "build":
            cmd.add_argument("--html", type=Path)
    read = sub.add_parser("read")
    read.add_argument("result", type=Path)
    read.add_argument("operation")
    read.add_argument("operands", nargs="+")
    args = parser.parse_args()
    try:
        if args.action == "read":
            report = json.loads(args.result.read_text())
            trace = MechanismReader(report["machine"], "reader").trace(args.operation, args.operands)
            print(json.dumps(trace, ensure_ascii=False, indent=2))
            return
        spec = json.loads(args.source.read_text())
        report = derive(spec) if args.action == "build" else json.loads(args.result.read_text())
        check(spec, report)
        if args.action == "build":
            args.result.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
            if args.html:
                args.html.write_text(drawing(report))
        print("Checked", report["status"])
    except (AssertionError, KeyError, ValueError, TypeError, IndexError, OSError) as err:
        parser.exit(1, f"{err}\n")


if __name__ == "__main__":
    main()
