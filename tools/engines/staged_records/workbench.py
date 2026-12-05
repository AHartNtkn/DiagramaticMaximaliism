"""Compile a record for destructive stages and execute it on an original specimen."""
import argparse
from html import escape
import json
from pathlib import Path

import branch_method
import mixed_subject
import order_method
import stream_method


def compile_plan(source):
    if "layers" in source:
        return mixed_subject.synthesize(source)
    if "modes" in source:
        return branch_method.synthesize(source, source.get("marker_positions"))
    if "access" in source:
        return order_method.synthesize(source)
    if source.get("medium", {}).get("kind") == "local_cells":
        return stream_method.synthesize_local_updates(source)
    return stream_method.compile_raw(source)


def check(source, plan):
    if "layers" in source:
        mixed_subject.check_plan(source, plan)
    elif "modes" in source:
        branch_method.check_plan(source, plan)
    elif "access" in source:
        order_method.check_plan(source, plan)
    elif source.get("medium", {}).get("kind") == "local_cells":
        stream_method.verify_local_policy(source, plan)
    else:
        stream_method.verify(source, plan)


def run_specimen(source, plan, specimen):
    if "layers" in source:
        history = []
        original = mixed_subject.initial_denotation(source, specimen)
        native = mixed_subject.NativeMixedSubject(source, specimen)
        verdict = mixed_subject.execute(source, plan, native, history.append)
        if verdict["answer"] != original:
            raise ValueError("Final native leaf disagrees with the original denotation")
        return {"execution": verdict, "trace": history}
    if "modes" in source:
        return branch_method.execute(source, plan, specimen["mode"], specimen["payload"])
    if "access" in source:
        source, plan = plan["stream_source"], plan["stream_plan"]
    tape = stream_method.NativeTapeGate(source, specimen["assignment"], tuple(specimen["panels"]))
    history = []
    execute = (stream_method.execute_local_policy if source.get("medium", {}).get("kind") == "local_cells"
               else stream_method.execute)
    verdict = execute(source, plan, tape, history.append)
    return {"execution": verdict, "trace": history}


def figure(plan, execution):
    stages = plan.get("layers", [plan])
    rows = []
    for stage in stages:
        label = stage.get("kind", stage.get("method", "Panel choice"))
        states = stage.get("minimum_states", stage.get("minimum_record_states", stage.get("minimum_peak_states", stage.get("cells"))))
        size = f"{states} record positions" if states is not None else stage.get("status", "capacity not reported")
        rows.append(f'<li><strong>{escape(str(label))}</strong> · {escape(str(size))}</li>')
    trace = "" if execution is None else '<h2>Specimen and handoffs</h2><pre>' + escape(
        json.dumps(execution, indent=2)) + '</pre>'
    return ('<!doctype html><meta charset="utf-8"><title>Staged inspection</title>'
            '<style>body{font:1rem system-ui;max-width:65rem;margin:auto}li{border-left:.4rem solid teal;'
            'padding:1rem;margin:.5rem}pre{white-space:pre-wrap}</style><h1>Staged inspection</h1><ol>'
            + ''.join(rows) + '</ol><p>Each handoff exposes only the declared record and public phase.</p>' + trace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="mode", required=True)
    for name in ("build", "check"):
        child = subs.add_parser(name)
        child.add_argument("source", type=Path)
        child.add_argument("report", type=Path)
        if name == "build":
            child.add_argument("--specimen", type=Path)
            child.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text())
        if args.mode == "check":
            report = json.loads(args.report.read_text())
            check(source, report["plan"])
            if "specimen" in report and report.get("execution") != run_specimen(source, report["plan"], report["specimen"]):
                raise ValueError("The recorded handoff disagrees with native execution")
        else:
            plan = compile_plan(source)
            check(source, plan)
            report = {"plan": plan}
            if args.specimen:
                report["specimen"] = json.loads(args.specimen.read_text())
                report["execution"] = run_specimen(source, plan, report["specimen"])
            args.report.write_text(json.dumps(report, indent=2) + "\n")
            if args.html:
                args.html.write_text(figure(plan, report.get("execution")))
        plan = report["plan"]
        print(plan.get("status", "constructed"), "·", plan.get("minimum_peak_marker_states",
              plan.get("minimum_record_states", plan.get("minimum_states", plan.get("minimum_peak_states")))), "positions")
    except (ValueError, TypeError, KeyError, IndexError, RuntimeError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
