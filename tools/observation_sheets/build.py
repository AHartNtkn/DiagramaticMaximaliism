"""Build an offline working sheet from exact finite operations and a list of initially inspected inputs."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def make_sheet(source):
    labels = source["elements"]
    if not isinstance(labels, list) or not labels or not all(isinstance(v, str) and v for v in labels):
        raise ValueError("Supply a nonempty list of native names.")
    if len(set(labels)) != len(labels):
        raise ValueError("Each native name must be distinct.")
    operations = source["operations"]
    if not isinstance(operations, dict) or not operations:
        raise ValueError("Supply named operations with arity and table.")
    kinds = {}
    for name, op in operations.items():
        arity, table = op["arity"], op["table"]
        if type(arity) is not int or arity not in (1, 2) or not isinstance(table, list) or len(table) != len(labels):
            raise ValueError(f"Invalid table for {name!r}.")
        rows = [table] if arity == 1 else table
        if any(not isinstance(r, list) or len(r) != len(labels) or any(v not in labels for v in r) for r in rows):
            raise ValueError(f"Unexpected entries in {name!r}.")
        kinds[name] = {"arity": arity}
    laws = source.get("laws", [])
    if not isinstance(laws, list) or not all(isinstance(s, str) for s in laws):
        raise ValueError("Laws must be a list of strings.")
    records = []
    seen = set()
    for q in source.get("initial", []):
        name, *args = q
        op = operations[name]
        if len(args) != op["arity"] or any(a not in labels for a in args) or tuple(q) in seen:
            raise ValueError(f"Invalid or duplicate initial observation {q!r}.")
        seen.add(tuple(q))
        result = op["table"]
        for a in args:
            result = result[labels.index(a)]
        records.append({"source": "S", "operation": name, "args": args, "value": result})
    schema = {"elements": labels, "operations": kinds, "declared_laws": laws}
    data = {"schema": {"sources": {"S": schema}}, "initial": {"S": records},
            "tables": {"S": {"elements": labels, "operations": operations}}}
    payload = json.dumps(data, ensure_ascii=True).replace("<", r"\u003c")
    template = (HERE / "sheet.html").read_text()
    return template.replace("{{SCRIPT}}", (HERE / "workbench.js").read_text()).replace("{{DATA}}", payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError("Choose a separate output path.")
        args.output.write_text(make_sheet(json.loads(args.source.read_text())))
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
