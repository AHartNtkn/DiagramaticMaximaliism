"""Build and inspect alternative meanings for a selection through reversible motions."""
import argparse
from html import escape
import json
from pathlib import Path

import snapshot
from quotients import exact_json, normalize_spec, task_frontier, verify_task_frontier


def load(path):
    return json.loads(path.read_text())


def check(source, result):
    if source.get("kind") == "return_snapshot":
        if snapshot.solve(source) != result:
            raise ValueError("Return protocol disagrees with the native save and replay observations")
        return
    normalized, _ = normalize_spec(source)
    if exact_json(normalized) != exact_json(result["source"]):
        raise ValueError("These native motions and queries differ from the result's source")
    return verify_task_frontier(result)


def figure(result):
    payload = json.dumps(result, ensure_ascii=False).replace("<", r"\u003c")
    return (Path(__file__).with_name("viewer.html").read_text()
            .replace("TITLE_TEXT", escape(result["source"].get("title", "Compare retained selections")))
            .replace("RESULT_JSON", payload))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    for name in ("build", "check"):
        child = sub.add_parser(name)
        child.add_argument("source", type=Path)
        child.add_argument("result", type=Path)
        if name == "build":
            child.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        source = load(args.source)
        is_snapshot = source.get("kind") == "return_snapshot"
        derive = snapshot.solve if is_snapshot else task_frontier
        result = derive(source) if args.mode == "build" else load(args.result)
        check(source, result)
        if args.mode == "build":
            args.result.write_text(json.dumps(result, indent=2) + "\n")
            if args.html:
                render = snapshot.figure if is_snapshot else figure
                args.html.write_text(render(result))
        if is_snapshot:
            print("Minimum stored values:", result["minimum_states"])
            return
        for choice in sorted(result["frontier"], key=lambda row: row["state_count"]):
            print(choice["state_count"], "states ·", ", ".join(choice["supported_queries"]) or "public data only")
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
