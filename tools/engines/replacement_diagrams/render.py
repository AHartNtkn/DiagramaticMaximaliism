#!/usr/bin/env python3
"""Render a retained compact replacement design as a standalone HTML reader."""

import argparse
import json
from pathlib import Path


TEMPLATE = Path(__file__).with_name('viewer.html')


def render(design, title):
    if any(n['certificate']['kind'] == 'table' for n in design['nodes'] if 'certificate' in n):
        raise ValueError('This diagram uses an explicit join table. Read it with engine.py query.')
    positions = design['positions']
    aliases = {'semantic_names': [p['name'] for p in positions],
               'position_order': list(range(len(positions))),
               'alphabet_orders': [list(range(len(p['alphabet']))) for p in positions],
               'output_order': list(range(len(design['outputs'])))}
    case = {'title': title, 'design': design, 'aliases': aliases,
            'design_bytes': len(json.dumps(design, separators=(',', ':')).encode()),
            'alias_bytes': len(json.dumps(aliases, separators=(',', ':')).encode())}
    data = json.dumps({'cases': {'design': case}, 'default_aliases': False}, separators=(',', ':'))
    opener = '<script id="gallery-data" type="application/json">'
    before, rest = TEMPLATE.read_text(encoding='utf-8').split(opener, 1)
    _, after = rest.split('</script>', 1)
    return before + opener + data.replace('<', '\\u003c') + '</script>' + after


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('design', type=Path)
    parser.add_argument('html', type=Path)
    args = parser.parse_args()
    try:
        page = render(json.loads(args.design.read_text(encoding='utf-8')), args.design.stem)
    except ValueError as error:
        parser.error(str(error))
    args.html.write_text(page, encoding='utf-8')


if __name__ == '__main__':
    main()
