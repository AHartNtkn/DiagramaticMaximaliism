"""Design a record and read a native fact after the original access disappears."""
import argparse
from html import escape
import json
from pathlib import Path

from edge_inspections import construct
from retention import NativeDevice, check_certificate, check_trace, execute, synthesize


def build(source, specimen=None):
    if "vertices" in source:
        report = construct(source)
    else:
        certificate = synthesize(source)
        report = {"source": source, "certificate": certificate, "status": certificate["status"]}
    if specimen is not None and report["status"] == "possible":
        n = report["source"]["n"]
        if len(specimen) != n or any(bit not in "01" for bit in specimen):
            raise ValueError(f"Supply exactly {n} native bits beginning with coordinate 0")
        value = sum(int(bit) << i for i, bit in enumerate(specimen))
        events = []
        readback = execute(report["source"], report["certificate"],
                           NativeDevice(report["source"], value), events.append)
        report["trace"] = {"events": events, "readback": readback}
    return report


def check(source, report):
    expected = build(source)
    if any(expected[k] != report[k] for k in expected):
        raise ValueError("The derived record or acquisition plan differs from the native source")
    check_certificate(report["source"], report["certificate"])
    if "trace" in report:
        trace = report["trace"]
        check_trace(report["source"], report["certificate"], trace["events"], trace["readback"])


def figure(report):
    c = report["certificate"]
    body = []
    if c["status"] == "possible":
        body.append(f'<p>{c["retained_bits"]} persistent bits across the release. '
                    f'{c["acquisition_count"]} native probes before the release.</p>')
        for i, record in enumerate(c["records"]):
            labels = [gate for j, gate in enumerate(c["sensor_gates"])
                      if record["sensor_coefficients"] >> j & 1]
            body.append(f'<p>Record {i} = {escape(" XOR ".join(labels))}</p>')
        trace = report.get("trace")
        if trace:
            for event in trace["events"]:
                if event["action"] == "probe":
                    label = f'{event["gate"]} flashed {event["bit"]}'
                    cells = event["accumulators_after"]
                else:
                    label = f'Release returned {event["bits"]}. Original probes disabled.'
                    cells = event["record_at_erasure"]
                body.append(f'<section>{escape(label)}<p>Retained cells ' + ''.join(
                    f'<b>{bit}</b>' for bit in cells) + '</p></section>')
            body.append(f'<p>Original target coordinates read back as {trace["readback"]["answer"]}.</p>')
    else:
        body.append(f'<p>Native assignments 0 and {c["obstruction"]} agree on all permitted '
                    f'probes and the release. Their target reading {c["changed_target_index"]} differs.</p>')
    return ('<!doctype html><meta charset="utf-8"><title>Preserve an initial reading</title>'
            '<style>body{font:1rem system-ui;max-width:48rem;margin:2rem auto;padding:1rem}'
            'section{border-left:4px solid #297e78;padding:1rem;margin:.6rem 0;background:#edf6f4}'
            'b{display:inline-block;border:1px solid;padding:.3rem;margin:.2rem}</style>'
            '<h1>Preserve an initial reading</h1>' + ''.join(body))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for mode in ["build", "check"]:
        command = commands.add_parser(mode)
        command.add_argument("source", type=Path)
        command.add_argument("record", type=Path)
        if mode == "build":
            command.add_argument("--specimen", help="Coordinate bits in source order for a worked trace")
            command.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text())
        if args.mode == "build":
            report = build(source, args.specimen)
            args.record.write_text(json.dumps(report, indent=2) + "\n")
            if args.html:
                args.html.write_text(figure(report))
        else:
            report = json.loads(args.record.read_text())
            check(source, report)
        print(report["status"], report["certificate"].get("retained_bits", ""))
    except (ValueError, OSError, KeyError, IndexError, TypeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
