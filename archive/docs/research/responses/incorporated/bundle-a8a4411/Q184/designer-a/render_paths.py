#!/usr/bin/env python3
"""Replay a logged path-copying move using cached literal records only."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
IDS = [f'a{i:02d}' for i in range(12)]
SEEDS = ['a00', 'a03', 'a04', 'a05']


def txt(x, y, message, size=19, fill='#182638', anchor='start', bold=False):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}">{escape(message)}</text>'


def render(files: list[Path], out: Path, stage: str) -> None:
    records = [json.loads(line) for file in files for line in file.read_text().splitlines()]
    literal = {(r['operation'], tuple(r['args'])): r['value'] for r in records}
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1240" viewBox="0 0 1600 1240">',
             '<rect width="1600" height="1240" fill="#fffdf8"/>',
             '<style>text{font-family:DejaVu Sans,sans-serif}</style>',
             '<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="#215a78"/></marker></defs>',
             txt(40,48,'SOURCE A · COPIED PATH WORKSHEET',27,bold=True),
             txt(40,82,'Move: copy records, then join an output name to an identical input name.',20),
             txt(40,111,'Every solid arrow is compose(a01, input) = output. No coordinate has native meaning.',18),
             txt(40,139,'A dashed arrow ending at ? is an uninspected native cell. Its destination is not a drawn fact.',18)]
    for row, seed in enumerate(SEEDS):
        y = 223 + row*161
        parts.append(f'<rect x="28" y="{y-50}" width="1544" height="138" rx="8" fill="#f5f7f9" stroke="#a2afbb"/>')
        parts.append(txt(49,y+7,'start '+seed,20,bold=True))
        current = seed
        x = 350
        for step in range(4):
            label = current if current is not None else '?'
            parts.append(f'<rect x="{x-58}" y="{y-26}" width="116" height="52" rx="8" fill="white" stroke="#718094"/>')
            parts.append(txt(x,y+8,label,25,anchor='middle'))
            if step == 3 or current is None:
                break
            key = ('compose',('a01',current))
            known = key in literal
            dash = '' if known else ' stroke-dasharray="9 7"'
            parts.append(f'<path d="M{x+60},{y} L{x+222},{y}" stroke="#215a78" stroke-width="2.5" fill="none"{dash} marker-end="url(#arr)"/>')
            parts.append(txt(x+141,y-15,'a01 ·',16,anchor='middle'))
            parts.append(txt(x+141,y+48,'record' if known else 'uninspected',14,anchor='middle'))
            current = literal.get(key)
            x += 282
    parts += [txt(42,886,'INVERSE RECORD CARDS',22,bold=True),
              txt(42,914,'These cards assert only the literal unary records. They do not assert that inverse preserves a path row.',17)]
    for i, label in enumerate(IDS):
        col, row = i%6, i//6
        x, y = 42+260*col, 960+88*row
        value = literal.get(('inverse',(label,)), '?')
        parts.append(f'<rect x="{x}" y="{y-25}" width="240" height="62" rx="6" fill="#ffffff" stroke="#a2afbb"/>')
        parts.append(txt(x+120,y+1,'inverse('+label+')',16,anchor='middle'))
        parts.append(txt(x+120,y+25,'= '+value,20,anchor='middle'))
    if stage == 'pretest':
        parts += [txt(42,1141,'LIVE LABEL CONTINUATIONS — NOT NATIVE RECORDS',20,bold=True),
                  txt(42,1170,'H: a06 → a09.     K: a06 → a10.     Both complete lawful tables match the 24 inspected cells.',18),
                  txt(42,1200,'The first guess selects H. The literal native test is compose(a01,a06); the current worksheet keeps it unknown.',17)]
    else:
        parts += [txt(42,1141,'Working comparison: choose two names in one row, follow their inverse cards, and locate both results.',18),
                  txt(42,1170,'A row-level inverse would require the two inverse results to occupy the same row.',18),
                  txt(42,1200,'Copied labels preserve element identity. Row identity is a newly proposed equivalence and requires proof.',17)]
    parts.append('</svg>')
    out.write_text('\n'.join(parts)+'\n')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=['pretest','completed'], required=True)
    parser.add_argument('--output-dir', type=Path, default=HERE)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    files = [HERE/'records_initial.jsonl']
    if args.stage == 'completed':
        files += [HERE/'records_test01.jsonl', HERE/'records_completion.jsonl']
    output = args.output_dir/('paths_'+args.stage+'.svg')
    render(files,output,args.stage)
    subprocess.run(['inkscape',str(output),'--export-type=png',
                    '--export-filename='+str(output.with_suffix('.png'))],check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    print(json.dumps({'native_queries':0,'stage':args.stage,'svg':str(output)}))


if __name__ == '__main__':
    main()
