"""Compile an inspection plan and read actual independently subdivided strip drawings."""
import argparse
from fractions import Fraction
from html import escape
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree.ElementTree import ParseError

from recipes import apply_word, check_certificate, decode_readings, dot, synthesize
from strips import draw, emission_totals, palette, read


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n")


def acquire(spec, sample, cert, directory, make_drawings):
    check_certificate(spec, cert)
    if set(sample) != set(spec["kinds"]):
        raise ValueError("Supply a quantity for each named native kind")
    initial = apply_word(spec, [sample[k] for k in spec["kinds"]], [])
    colors = palette(spec["pigments"])
    cases = {"sample": initial}
    if cert["outcome"] == "ambiguous":
        cases = {side: cert["witnesses"][side] for side in ("left", "right")}
    report = {"outcome":cert["outcome"], "colors":colors, "cases":{}}
    for side, source in cases.items():
        collected = []
        steps = []
        for index, record in enumerate(cert["basis"]):
            expected = emission_totals(spec, source, record["word"])
            count_reads = []
            value = None
            filenames = []
            for redraw in range(2):
                file = f"{side}-{index}-{redraw}.svg"
                path = directory / file
                if make_drawings:
                    draw(path, expected, colors, 2*index + redraw)
                measured, count = read(path, colors)
                if measured != expected:
                    raise ValueError("Visible calibrated lengths disagree with native emission")
                value = measured[record["pigment"]]
                count_reads.append(count)
                filenames.append(file)
            collected.append(value)
            steps.append({"word":record["word"], "pigment":record["pigment"], "length":str(value),
                          "intervals_scanned":count_reads, "drawings":filenames})
        target = dot([Fraction(x) for x in cert["task"]], [Fraction(x) for x in source])
        if cert["outcome"] == "recoverable" and decode_readings(cert, collected) != target:
            raise ValueError("Acquired readings fail to recover the native task")
        report["cases"][side] = {"quantities": dict(zip(spec["kinds"],map(str,source))),
                                 "steps":steps, "native_task":str(target)}
    return report


def figure(report, cert):
    parts = ['<!doctype html><meta charset="utf-8"><title>Inspect a redraw</title>',
             '<style>body{font:1.05rem system-ui;max-width:60rem;margin:2rem auto;padding:0 1rem}'
             'img{width:46%;vertical-align:middle}section{border-top:1px solid #aaa}</style>',
             '<h1>Inspect a redraw</h1><p>Each black bar represents one unit. The two drawings '
             'in each pair show the same native experiment.</p>']
    for side, case in report["cases"].items():
        parts.append(f"<h2>{escape(side.capitalize())}</h2>")
        readings = []
        for step in case["steps"]:
            label = " → ".join(step["word"]) or "Initial source"
            parts.append(f'<section><h3>{escape(label)}</h3>')
            parts.extend(f'<img src="{file}" alt="Calibrated strip">' for file in step["drawings"])
            color = report["colors"][step["pigment"]]
            parts.append(f'<p><b style="color:{color}">■ {escape(step["pigment"])}</b> totals '
                         f'{step["length"]} units in either drawing. Intervals inspected: '
                         f'{step["intervals_scanned"][0]} and {step["intervals_scanned"][1]}.</p></section>')
            readings.append(step["length"])
        if cert["outcome"] == "recoverable":
            terms = [f"({c}) × {v}" for c,v in zip(cert["coefficients"],readings) if Fraction(c)]
            parts.append(f'<h3>Readback</h3><p>{" + ".join(terms) or "0"} = {case["native_task"]}</p>')
        else:
            parts.append(f'<p>Native answer for this source: {case["native_task"]}.</p>')
    return "".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build","check"])
    parser.add_argument("source",type=Path)
    parser.add_argument("specimen",type=Path)
    parser.add_argument("out",type=Path)
    args = parser.parse_args()
    try:
        spec = json.loads(args.source.read_text())
        sample = json.loads(args.specimen.read_text())
        if args.action == "build":
            if args.out.exists():
                raise ValueError("Choose a new output directory")
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=args.out.parent) as staging:
                dest = Path(staging)/"result"
                dest.mkdir()
                cert = synthesize(spec)
                report = acquire(spec, sample, cert, dest, True)
                save(dest/"plan.json", cert)
                save(dest/"readings.json", report)
                (dest/"diagram.html").write_text(figure(report, cert))
                dest.rename(args.out)
        else:
            cert = json.loads((args.out/"plan.json").read_text())
            report = acquire(spec, sample, cert, args.out, False)
            if report != json.loads((args.out/"readings.json").read_text()):
                raise ValueError("Recorded readback differs from the measured drawings")
        print(f'{report["outcome"]}: '+", ".join(c["native_task"] for c in report["cases"].values()))
    except (KeyError, ValueError, TypeError, OSError, ParseError) as err:
        parser.exit(1, f"{err}\n")


if __name__ == "__main__":
    main()
