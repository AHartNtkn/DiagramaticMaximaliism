"""Compile a named source, run a requested sequence and draw its editable transfer cards."""
import argparse
from html import escape
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from checker import check_directory, requested_operation
from producer import Engine, execute_workload, read_json, write_json


def workload_reading(labels, record):
    if record["op"] == "set":
        label = labels[record["vertex"]]
        action = "Enable" if record["value"] else "Disable"
        return f"{action} {label}. Rewritten intervals: {record['changed_intervals']}."
    source, target = labels[record["from"]], labels[record["to"]]
    reading = f"{source} → {target} gives {record['answer']}."
    if "path" in record:
        return reading + " Native path: " + " → ".join(labels[i] for i in record["path"]) + "."
    if "trace" in record:
        trace = record["trace"]
        if trace["kind"] == "topological-order":
            return reading + " The destination precedes the source in the supplied order."
        steps = [f"{labels[j]}={v}" for j, v in enumerate(trace["values"], start=record["from"])]
        return reading + " Native recurrence: " + ", ".join(steps) + "."
    return reading


def draw(artifact, transcript):
    base = Path(__file__).resolve().parent
    payload = json.dumps(artifact, ensure_ascii=False, separators=(",", ":"))
    encoded = payload.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    readings = [escape(workload_reading(artifact["labels"], rec)) for rec in transcript["records"]]
    replay = "<ol>" + "".join(f"<li>{row}</li>" for row in readings) + "</ol>" if readings else "<p>Empty workload.</p>"
    values = {"__CARDS__": encoded, "__TRANSCRIPT__": replay, "__SCRIPT__": (base / "workbench.js").read_text()}
    return re.sub(r"__CARDS__|__TRANSCRIPT__|__SCRIPT__", lambda m: values[m[0]], (base / "workbench.html").read_text())


def design(source, workload, out):
    engine = Engine.from_source(source)
    if not isinstance(workload, list):
        raise ValueError("workload must be a list")
    for operation in workload:
        requested_operation(operation, engine.n)
    artifact = engine.to_dict()
    transcript, final = execute_workload(artifact, workload)
    if out.exists():
        raise ValueError(f"choose a new output directory ({out} already exists)")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "design"
        stage.mkdir()
        for name, data in [("cards", artifact), ("transcript", transcript), ("final", final)]:
            write_json(stage / (name + ".json"), data)
        (stage / "diagram.html").write_text(draw(artifact, transcript), encoding="utf-8")
        report = check_directory(source, workload, stage)
        stage.rename(out)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("workload", type=Path)
    parser.add_argument("--out", required=True, type=Path, help="new evidence directory")
    args = parser.parse_args()
    try:
        report = design(read_json(args.source), read_json(args.workload), args.out)
        print(f"Checked {report['cards']['product_cards']} interval cards and "
              f"{report['operations']['records']} operations. Open {args.out / 'diagram.html'}")
        return 0
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print(f"Design failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
