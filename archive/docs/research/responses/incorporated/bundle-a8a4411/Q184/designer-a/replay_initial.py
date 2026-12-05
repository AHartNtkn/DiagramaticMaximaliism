#!/usr/bin/env python3
"""Rebuild initial SVG/PNG from cached records, with no oracle or ledger writes."""
import argparse
import json
from pathlib import Path
import subprocess
from build_initial import render

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output-dir', type=Path, required=True)
args = parser.parse_args()
here = Path(__file__).resolve().parent
args.output_dir.mkdir(parents=True, exist_ok=True)
records = [json.loads(line) for line in (here/'records_initial.jsonl').read_text().splitlines()]
svg = args.output_dir/'initial.svg'
render(records, svg)
subprocess.run(['inkscape', str(svg), '--export-type=png',
                '--export-filename='+str(args.output_dir/'initial.png')], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
print(json.dumps({'native_queries': 0, 'records_replayed': len(records),
                  'output_dir': str(args.output_dir.resolve())}))
