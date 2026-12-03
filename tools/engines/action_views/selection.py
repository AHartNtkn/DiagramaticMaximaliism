"""Follow a selection through execution, output and inverse-image membership."""

import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from discover import load_json, verify


def selection(source, certificate, members=None, history=None, start=None, output=None):
    verify(source, certificate)
    states = source['states']
    wanted = None if members is None else {states.index(name) for name in members}
    start_id = None if start is None else states.index(start)
    output_id = None if output is None else states.index(output)
    effect = None
    prefix = None
    if history is not None:
        by_name = {command['name']: i for i, command in enumerate(source['commands'])}
        effect = certificate['identity']
        for name in history:
            if name not in by_name:
                raise ValueError(f'Unknown command {name!r}')
            prefix = effect
            effect = certificate['append_command'][effect][by_name[name]]
    rows = []
    for row in certificate['execution_incidence']:
        if effect is not None and row['effect'] != effect:
            continue
        if start_id is not None and row['input'] != start_id:
            continue
        if output_id is not None and row['output'] != output_id:
            continue
        fibre = certificate['inverse_fibres'][row['fibre']]
        if wanted is not None and set(fibre['members']) != wanted:
            continue
        rows.append(row)
    result = {'execution_rows': rows, 'nonempty': bool(rows)}
    if history is not None:
        result.update(history=history, effect=effect,
                      undo=None if not history else {'last': history[-1], 'prefix': history[:-1],
                                                    'prefix_effect': prefix})
    return result


def render_svg(source, certificate, result):
    states = source['states']
    rows = result['execution_rows']
    effects = sorted({r['effect'] for r in rows})
    width = max(440, 200 + 16 * max(map(len, states)))
    height = 75 + len(effects) * (95 + 32 * len(states))
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(width), height=str(height))
    ET.SubElement(svg, 'title').text = 'Execution witnesses in the selected inverse images'
    def label(x, y, text, **attrs):
        ET.SubElement(svg, 'text', x=str(x), y=str(y),
                      attrib={'font-family': 'sans-serif', 'fill': '#17283b', **attrs}).text = text

    ET.SubElement(svg, 'rect', width='100%', height='100%', fill='white')
    label(18, 25, f'{len(rows)} compatible executions across {len(effects)} effects')
    top = 46
    left, right = width // 3, 2 * width // 3
    for e in effects:
        table = certificate['effects'][e]['table']
        label(18, top + 12, f'Effect e{e}', **{'font-weight': 'bold'})
        label(left, top + 36, 'Start', **{'text-anchor': 'end'})
        label(right, top + 36, 'End')
        active = {r['input'] for r in rows if r['effect'] == e}
        for x in sorted(range(len(states)), key=lambda x: x in active):
            y = table[x]
            ET.SubElement(svg, 'line', x1=str(left), y1=str(top + 60 + 32*x),
                          x2=str(right), y2=str(top + 60 + 32*y),
                          stroke='#11725f' if x in active else '#d8dfe5',
                          attrib={'stroke-width': '3' if x in active else '1'})
        for i, name in enumerate(states):
            y = top + 60 + 32*i
            label(left - 8, y + 4, name, **{'text-anchor': 'end'})
            label(right + 8, y + 4, name)
        top += 95 + 32*len(states)
    return ET.tostring(svg, encoding='unicode')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('--members', nargs='+', help='Select the inverse image with exactly these state names')
    parser.add_argument('--history', nargs='*', help='Keep this actual command sequence, including an empty one')
    parser.add_argument('--start')
    parser.add_argument('--output-state')
    parser.add_argument('--svg', type=Path)
    args = parser.parse_args()
    if args.svg and args.svg.resolve() in {args.source.resolve(), args.certificate.resolve()}:
        parser.error('Choose an SVG path distinct from the source and certificate')
    try:
        source, certificate = load_json(args.source), load_json(args.certificate)
        result = selection(source, certificate, args.members, args.history, args.start, args.output_state)
        if args.svg:
            args.svg.write_text(render_svg(source, certificate, result) + '\n', encoding='utf-8')
        print(json.dumps(result, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
