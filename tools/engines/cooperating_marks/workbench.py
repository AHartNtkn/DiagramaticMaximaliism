"""Derive a communication plan on an allowed tree and inspect its native trace."""
import argparse
from html import escape
import json
from pathlib import Path

from routing import derive_source


def marks(label, values):
    return f'<h3>{escape(label)}</h3><div class="row">' + ''.join(
        f'<div class="mark"><small>site {i}</small><b>{bit}</b></div>'
        for i, bit in enumerate(values)) + '</div>'


def figure(report):
    body = []
    if "plan" in report:
        body.append(f'<p>{report["plan"]["transmitted_bits"]} bits across the chosen contacts</p>')
        if "input" in report:
            body.append(marks("Native input", report["input"]))
            for step in report["message_trace"]:
                if step["bits_sent"]:
                    formulas = ', '.join(escape(text) for text in step["local_formulas"])
                    body.append(f'<p>Site {step["from"]} → {step["to"]} · {formulas}'
                                f' = {" ".join(map(str, step["values"]))}</p>')
            body.append(marks("Native result", report["output"]))
        for mark in report["plan"]["outputs"]:
            body.append(f'<p>Site {mark["vertex"]} reads {escape(mark["formula"])}</p>')
    else:
        body.append('<h2>The available contacts leave a required distinction unresolved</h2>'
                    f'<pre>{escape(json.dumps(report["selection"], indent=2))}</pre>')
    return ('<!doctype html><meta charset="utf-8"><title>Cooperating marks</title>'
            '<style>body{font:1rem system-ui;max-width:54rem;margin:2rem auto;padding:1rem}'
            '.row{display:flex;flex-wrap:wrap;gap:.5rem}.mark{padding:.5rem;border:1px solid #246}'
            '.mark b{display:block;text-align:center}pre{white-space:pre-wrap}</style>'
            '<h1>Cooperating marks</h1>' + ''.join(body))


def check(source, report):
    replay = derive_source(source)
    if replay != report:
        raise ValueError("The derived cut capacities, local recipes or execution disagree with the source")
    return report.get("status", "constructed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for mode in ["build", "check"]:
        command = commands.add_parser(mode)
        command.add_argument("source", type=Path)
        command.add_argument("plan", type=Path)
        if mode == "build":
            command.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text())
        if args.mode == "build":
            report = derive_source(source)
            args.plan.write_text(json.dumps(report, indent=2) + "\n")
            if args.html:
                args.html.write_text(figure(report))
        else:
            report = json.loads(args.plan.read_text())
            check(source, report)
        print(report.get("status", "constructed"), report.get("output", ""))
    except (ValueError, OSError, TypeError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
