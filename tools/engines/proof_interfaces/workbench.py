"""Generate proof slots, use them without the native source, and check the resulting proof."""
import argparse
from html import escape
import json
from pathlib import Path

from evidence import make_policy, audit_evidence, compile_interface, export_reader, read_from_marks, verify_interface


def load(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def diagram(reader):
    blocks = []
    for entry in reader["seeds"] + reader["slots"]:
        blocks.append(f'<article><h2>{escape(entry["id"])} · {escape(entry["evidence_type"]["kind"])}</h2>'
                      f'<p>Request <code>{escape(json.dumps(entry["goal"]))}</code></p>'
                      f'<p>Available evidence <code>{escape(json.dumps(entry["value"]))}</code></p></article>')
    operations = ''.join(f'<li>{escape(row["label"])}</li>' for row in reader["constructors"])
    return ('<!doctype html><meta charset="utf-8"><title>Read a proof interface</title>'
            '<style>body{font:16px system-ui;max-width:70rem;margin:2rem auto}main{display:flex;flex-wrap:wrap}'
            'article{border:1px solid #368080;padding:1rem;margin:.3rem;max-width:26rem}code{overflow-wrap:anywhere}</style>'
            '<h1>Read a proof interface</h1><main>' + ''.join(blocks)
            + '</main><h2>Permitted operations on these marks</h2><ul>' + operations + '</ul>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="mode", required=True)
    build = subs.add_parser("build")
    build.add_argument("--reader", type=Path, help="Write marks for use without the source")
    build.add_argument("--html", type=Path)
    for command in (build, subs.add_parser("check")):
        command.add_argument("source", type=Path)
        command.add_argument("interface", type=Path)
    r = subs.add_parser("read")
    for name in ("reader", "query", "output"):
        r.add_argument(name, type=Path)
    a = subs.add_parser("audit")
    a.add_argument("source", type=Path)
    a.add_argument("evidence", type=Path)
    args = parser.parse_args()
    try:
        if args.mode == "read":
            produced = read_from_marks(load(args.reader), load(args.query))
            write(args.output, produced)
            print(json.dumps(produced["evidence"]))
        elif args.mode == "audit":
            result = audit_evidence(load(args.source), load(args.evidence))
            print(json.dumps(result))
            if result["accepted"] is not True:
                parser.exit(1)
        else:
            source = load(args.source)
            bundle = compile_interface(source) if args.mode == "build" else load(args.interface)
            if bundle["policy"] != source["policy"] or bundle["source"] != make_policy(source["policy"], source["source"]).source:
                raise ValueError("The proof interface uses different native premises")
            check = verify_interface(bundle)
            if not check["accepted"]:
                raise ValueError(str(check["failures"]))
            if args.mode == "build":
                write(args.interface, bundle)
                reader = export_reader(bundle)
                if args.reader:
                    write(args.reader, reader)
                if args.html:
                    args.html.write_text(diagram(reader))
            print(f'{len(bundle["slots"])} added proof slots; constructor coverage checked')
    except (OSError, ValueError, KeyError, TypeError, IndexError, ZeroDivisionError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
