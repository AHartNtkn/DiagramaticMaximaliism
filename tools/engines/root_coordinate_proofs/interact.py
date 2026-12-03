"""JSON-line interaction. One command in, one exact mathematical result out."""
import argparse
import json
import sys

from contract import load_json, parse_json
from runtime import Session
from render import render_svg


def initial_state(request, atlas):
    if "initial" in request:
        return "supplied initial state", request["initial"]
    verdict = atlas["verdict"]
    for name in ("counterexample", "witness"):
        if verdict.get(name) is not None:
            return name, verdict[name]
    rows = atlas["inference"]
    if not rows:
        return "empty source domain", None
    # Prefer a hypothesis-satisfying chart when one exists.
    chart = next((r for r in rows if r["hypotheses"]), rows[0])
    leaf = next(c for c in atlas["cad"]["cells"] if c["id"] == chart["chart_id"])
    return "generated chart sample", dict(zip(atlas["problem"]["variables"], leaf["sample"]))


def execute(session, command, inspect=False):
    if not isinstance(command, dict):
        raise ValueError("expected a command object")
    op = command.get("op")
    fields = {"state": ({"values"}, set()), "chart": ({"location"}, set()), "show": (set(), set()),
              "edit": ({"id"}, {"choice", "witness"}), "fiber": ({"parameter"}, set()), "svg": ({"path"}, set())}
    if not isinstance(op, str) or op not in fields:
        raise ValueError("commands: state, chart, show, edit, fiber, svg")
    required, optional = fields[op]
    supplied = set(command) - {"op"}
    if not required <= supplied <= (required | optional):
        raise ValueError(f"invalid {op} command fields: missing {sorted(required - supplied)}, unexpected {sorted(supplied - required - optional)}")
    if op in ("state", "chart") and session.point is not None and not inspect:
        raise ValueError("state resets are inspection operations; use only declared edits or explicitly enable --inspect")
    if op == "state":
        return session.set_state(command["values"])
    if op == "chart":
        return session.set_chart(command["location"])
    if op == "show":
        return session.snapshot()
    if op == "edit":
        return session.edit(command["id"], command.get("choice"), command.get("witness"))
    if op == "fiber":
        return session.fiber_at(command["parameter"])
    if op == "svg":
        snapshot = session.snapshot()
        render_svg(snapshot, command["path"])
        return {"status": "RENDERED", "path": command["path"], "chart_id": snapshot["chart_id"]}
    raise ValueError("commands: state, chart, show, edit, fiber, svg")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request")
    parser.add_argument("program")
    parser.add_argument("--view", default="normalized")
    parser.add_argument("--commands", help="JSONL replay file; otherwise read standard input")
    parser.add_argument("--inspect", action="store_true", help="enable explicit source resets for inspection and independent replay")
    args = parser.parse_args()
    request = load_json(args.request)
    program = load_json(args.program)
    session = Session(request, program, args.view)
    _, start = initial_state(request, session.atlas)
    if start is not None:
        session.set_state(start)
    stream = open(args.commands) if args.commands else sys.stdin
    try:
        for line in stream:
            if not line.strip():
                continue
            try:
                result = execute(session, parse_json(line), inspect=args.inspect)
            except (ValueError, KeyError, TypeError) as exc:
                result = {"status": "REJECTED", "reason": str(exc)}
            print(json.dumps(result, allow_nan=False), flush=True)
    finally:
        if stream is not sys.stdin:
            stream.close()


if __name__ == "__main__":
    main()
