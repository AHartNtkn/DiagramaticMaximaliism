#!/usr/bin/env python3
"""Replay a later literal sheet, keeping the frozen initial renderer unchanged."""
from __future__ import annotations

import argparse
from pathlib import Path
from render_records import render


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--records', type=Path, required=True)
    parser.add_argument('--svg', type=Path, required=True)
    parser.add_argument('--title', required=True)
    parser.add_argument('--native-cells', type=int, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    render(root / 'B.schema.json', args.records, args.svg, args.title)
    svg = args.svg.read_text()
    svg = svg.replace('Source B · role designer_b · initial query budget: 24 of 128 cells · No derived feature is calculated by this renderer.',
                      f'Source B · role designer_b · cumulative native calls: {args.native_cells} of 128 · Literal records only; nominal columns.')
    args.svg.write_text(svg)


if __name__ == '__main__':
    main()
