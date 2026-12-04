"""Choose and replay finite refinements for a selected affine specimen."""
import argparse
from fractions import Fraction
from html import escape
import json
from pathlib import Path

from affine import FixtureOracle, check_certificate, run


class RecordedReads:
    def __init__(self, observations):
        self.readings = iter(observations)

    def read(self, probe_id, level):
        try:
            return next(self.readings)
        except StopIteration as exc:
            raise ValueError("Missing a requested native report") from exc


def check(source, trace):
    oracle = RecordedReads(trace["observations"])
    replay = run(source, oracle, trace["preview_refinement_limit"])
    for field in ["source", "status", "selection", "observations", "panels", "derived", "costs"]:
        if trace[field] != replay[field]:
            raise ValueError(f"The {field} field disagrees with the native replay")
    certificate = trace["certificate"]
    if certificate is None:
        if replay["certificate"] is not None:
            raise ValueError("Missing stopping evidence")
    else:
        check_certificate(source, certificate)
        if certificate["observations"] != trace["observations"] or certificate["answer"] != trace["panels"][-1]["answer"]:
            raise ValueError("The stopping evidence concerns a different reading")
    return trace["status"]


def figure(trace):
    panels = []
    intervals = [extent for panel in trace["panels"]
                 for extent in panel["task_intervals"].values() if extent is not None]
    values = [Fraction(endpoint) for extent in intervals for endpoint in extent] + [Fraction(0)]
    minimum, maximum = min(values), max(values)
    span = maximum - minimum or Fraction(1)

    def position(value):
        return 5 + 490 * float((Fraction(value) - minimum) / span)

    for panel in trace["panels"]:
        title = f"Panel {panel['number'] + 1} · {panel['observations_so_far']} observations"
        drawings = []
        for name, extent in panel["task_intervals"].items():
            if extent is None:
                drawings.append(f"<p>{escape(name)} has no finite bounds at this stage.</p>")
                continue
            low, high = extent
            label = escape(f"{name} in [{low}, {high}]")
            drawings.append(
                f'<p>{label}</p><svg viewBox="0 0 500 22" role="img" aria-label="{label}">'
                f'<path d="M5 11 H495" stroke="#aaa"/><path d="M{position(0):.2f} 0 v22" stroke="black"/>'
                f'<path d="M{position(low):.2f} 11 H{position(high):.2f}" stroke="#067780" stroke-width="7"/>'
                f'<circle cx="{position(low):.2f}" cy="11" r="3.5" fill="#067780"/></svg>'
            )
        panels.append(f'<details open><summary>{escape(title)}</summary>{"".join(drawings)}'
                      f'<pre>{escape(panel["text"])}</pre></details>')
    return ('<!doctype html><meta charset="utf-8"><title>Refine a reading</title>'
            '<style>svg{width:100%;max-width:32rem}body{font:1rem system-ui;max-width:52rem;margin:2rem auto}details{padding:1em;'
            'border:1px solid #9bb;margin:.6rem}pre{white-space:pre-wrap}</style>'
            '<h1>Refine a reading</h1><p>' + escape(trace["status"].replace("_"," ")) + '</p>'
            + ''.join(panels))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode",required=True)
    build = sub.add_parser("build")
    build.add_argument("source",type=Path)
    build.add_argument("fixture",type=Path)
    build.add_argument("trace",type=Path)
    build.add_argument("--limit",type=int,default=30)
    build.add_argument("--html",type=Path)
    replay = sub.add_parser("check")
    replay.add_argument("source",type=Path)
    replay.add_argument("trace",type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text())
        if args.mode == "build":
            oracle = FixtureOracle(source,json.loads(args.fixture.read_text()))
            trace = run(source,oracle,args.limit)
            check(source,trace)
            args.trace.write_text(json.dumps(trace,indent=2,ensure_ascii=False)+"\n")
            if args.html:
                args.html.write_text(figure(trace))
        else:
            trace = json.loads(args.trace.read_text())
            check(source,trace)
        print(trace["status"], "·", trace["costs"]["native_calls"], "native calls")
    except (KeyError, IndexError, TypeError, ValueError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
