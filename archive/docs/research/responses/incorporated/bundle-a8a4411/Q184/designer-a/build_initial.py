#!/usr/bin/env python3
"""Frozen, literal-record renderer. Query values are never printed by this program."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from html import escape
import itertools
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
IDS = [f"a{i:02d}" for i in range(12)]


def initial_requests() -> list[dict]:
    # This is an input-only allocation: reserve the smaller half-domain first,
    # breaking a size tie by operation name; truncate the final domain prefix.
    domains = [
        ("compose", list(itertools.product(IDS, repeat=2))[:72]),
        ("inverse", [(x,) for x in IDS[:6]]),
    ]
    remaining = 24
    requests = []
    for name, inputs in sorted(domains, key=lambda pair: (len(pair[1]), pair[0])):
        take = inputs[:remaining]
        requests.extend({"operation": name, "args": list(args)} for args in take)
        remaining -= len(take)
    return requests


def hash_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text(x: float, y: float, message: str, size: int = 17,
         anchor: str = "start", fill: str = "#182638", weight: str = "normal") -> str:
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{fill}" font-weight="{weight}">{escape(message)}</text>')


def render(records: list[dict], output: Path) -> None:
    # Native values are used only as labels and destination identifiers.
    # No rank, invariant, orbit, score, equality test, or selected subset is derived.
    literal = {(r["operation"], tuple(r["args"])): r["value"] for r in records}
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1430" viewBox="0 0 1600 1430">',
             '<rect width="1600" height="1430" fill="#fffdf8"/>',
             '<style>text{font-family:DejaVu Sans,sans-serif} .track{fill:#fff;stroke:#718094;stroke-width:1.2}</style>',
             '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="#215a78"/></marker></defs>']
    parts += [text(42, 49, "SOURCE A · PRE-QUESTION WORKING SHEET", 27, weight="bold"),
              text(42, 83, "Each arrow is one native record. All positions use identifier order only.", 20),
              text(42, 111, "Arrow tail: varying argument. Arrow head: native result. Repeated names denote the same element.", 18),
              text(42, 137, "? means uninspected. No arrow means unknown here, never false, zero, or absent from the operation.", 18)]
    xpos = {label: 186 + 116 * i for i, label in enumerate(IDS)}
    panels = [("compose", "a00", 181), ("compose", "a01", 513), ("inverse", None, 845)]
    for name, fixed, top in panels:
        title = f"compose({fixed}, y) = result" if fixed is not None else "inverse(x) = result"
        parts.append(f'<rect x="28" y="{top}" width="1544" height="306" rx="10" fill="#f5f7f9" stroke="#a2afbb"/>')
        parts.append(text(48, top+34, title, 23, weight="bold"))
        parts.append(text(48, top+61, "Fixed first argument: "+fixed if fixed else "One unary argument; no fixed second argument.", 16))
        y1, y2 = top+107, top+227
        parts.append(text(46, y1+6, "input y" if fixed else "input x", 17))
        parts.append(text(46, y2+6, "result", 17))
        # Draw links before all labelled marks, so every endpoint label is legible.
        for label in IDS:
            key = (name, (fixed, label) if fixed else (label,))
            if key in literal:
                x1, x2 = xpos[label], xpos[literal[key]]
                parts.append(f'<path d="M{x1},{y1+19} L{x2},{y2-20}" stroke="#215a78" stroke-width="2.2" opacity="0.78" fill="none" marker-end="url(#arrow)"/>')
        for label in IDS:
            x = xpos[label]
            key = (name, (fixed, label) if fixed else (label,))
            for y in [y1, y2]:
                parts.append(f'<rect class="track" x="{x-37}" y="{y-18}" width="74" height="36" rx="6"/>')
                parts.append(text(x, y+6, label, 19, "middle"))
            if key in literal:
                # Result repeated immediately beneath the input as a literal
                # record aid. It is not a derived comparison or summary.
                parts.append(text(x, top+282, "→ "+literal[key], 16, "middle", "#215a78"))
            else:
                parts.append(text(x, top+282, "?", 23, "middle", "#7a5f55", "bold"))
    parts += [text(42, 1190, "UNINSPECTED COMPOSE RECORDS", 20, weight="bold"),
              text(42, 1218, "compose(a01, a06…a11): ? for each input. compose(a02…a11, any identifier): ? for every input pair.", 18),
              text(42, 1246, "inverse(a06…a11): ? for each input. The visible empty output marks assert no additional native record.", 18),
              text(42, 1291, "ALLOWED WORKING MOVES", 20, weight="bold"),
              text(42, 1320, "Copy a labelled record; follow the same name between tracks; trace arrows; mark a suspected equality/difference.", 17),
              text(42, 1348, "Reorder all copies by one written permutation; request one specified native cell; keep earlier sheets and unknowns.", 17),
              text(42, 1387, "Coordinates are a reading aid. Order, distance, crossing and slope have no declared algebraic meaning.", 17, fill="#5f4e40"),
              '</svg>']
    output.write_text('\n'.join(parts)+'\n', encoding='utf-8')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["freeze", "query-and-render"])
    args = parser.parse_args()
    if args.phase == "freeze":
        source = json.loads((ROOT/'sources/schema.json').read_text())
        (HERE/'schema_A.json').write_text(json.dumps(source['sources']['A'], indent=2)+'\n')
        (HERE/'requests_initial.json').write_text(json.dumps(initial_requests(), indent=2)+'\n')
        names = ['build_initial.py', 'schema_A.json', 'requests_initial.json', 'protocol.md', 'prequestion_reader.md']
        frozen = {'phase': 'before any native evaluator request or native-value inspection',
                  'time_utc': datetime.now(timezone.utc).isoformat(),
                  'sha256': {name: hash_file(HERE/name) for name in names}}
        (HERE/'prequery_freeze.json').write_text(json.dumps(frozen, indent=2)+'\n')
        print(json.dumps({'phase': 'frozen', 'native_values_read': 0, 'requests': 24}))
        return
    frozen = json.loads((HERE/'prequery_freeze.json').read_text())
    for name, expected in frozen['sha256'].items():
        if hash_file(HERE/name) != expected:
            raise RuntimeError('frozen input changed: '+name)
    records_file = HERE/'records_initial.jsonl'
    if records_file.exists():
        raise RuntimeError('Initial batch already exists; do not consume native budget twice.')
    subprocess.run([sys.executable, str(ROOT/'sources/query.py'), 'designer_a', 'A',
                    '@'+str(HERE/'requests_initial.json'), '--out', str(records_file)], check=True)
    records = [json.loads(line) for line in records_file.read_text().splitlines()]
    if any('error' in record for record in records):
        raise RuntimeError('A native request failed; no native values printed.')
    render(records, HERE/'initial.svg')
    subprocess.run(['inkscape', str(HERE/'initial.svg'), '--export-type=png',
                    '--export-filename='+str(HERE/'initial.png')], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    names = ['schema_A.json', 'protocol.md', 'requests_initial.json', 'build_initial.py',
             'prequery_freeze.json', 'records_initial.jsonl', 'initial.svg', 'initial.png',
             'prequestion_reader.md']
    manifest = {'phase': 'rendered; no image or literal-value inspection has yet occurred',
                'time_utc': datetime.now(timezone.utc).isoformat(),
                'requested_native_cells': len(records),
                'sha256': {name: hash_file(HERE/name) for name in names}}
    (HERE/'prequestion_hashes.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps({'phase': 'prequestion_saved', 'values_printed': False,
                      'manifest': str(HERE/'prequestion_hashes.json')}))


if __name__ == '__main__':
    main()
