#!/usr/bin/env python3
"""Inspect consequences of a tree of small Boolean relations."""

import argparse
import json
from pathlib import Path

from app import Application


def build(raw, edits=(), selected=None):
    inspector = Application()
    loaded = inspector.load(raw)
    edit_costs = []
    for variable, bit in edits:
        status = inspector.edit(variable, bit)
        edit_costs.append(status['stats']['last_update'])
    status = inspector.select(loaded['variables'][0] if selected is None else selected)
    selected = status['selected']
    active = inspector.index if inspector.index is not None else inspector.solver
    commitments = dict(active.commitments)
    if inspector.audited is None:
        proof = inspector.solver.certificate(inspector.instance.owner[selected])
        witness = inspector.solver.witness()
    else:
        proof = {
            'kind': 'cut-evidence-bundle-v1',
            'model': inspector.audited.to_dict(),
            'certificate': inspector.current_evidence['certificate'],
            'selected_tests': [
                {'value': item['value'], 'certificate': item['certificate']}
                for item in inspector.current_evidence['selected_tests']
            ],
        }
        cut = status['first']
        witness = inspector.model.assignment(cut) if cut is not None else None
    result = {
        'mode': status['mode'],
        'commitments': commitments,
        'selected': selected,
        'domain': status['domain'],
        'feasible': status['feasible'],
        'one_witness': witness,
        'metadata': loaded['metadata'],
        'evidence': proof,
        'work': {'loading': loaded['load_stats'], 'edits': edit_costs,
                 'final_inspection': status['stats'], 'retained': active.storage()},
    }
    return result, loaded['svg']


def commitment(value):
    try:
        name, bit = value.rsplit('=', 1)
        if bit in ('0', '1'):
            return name, int(bit)
    except ValueError:
        pass
    raise argparse.ArgumentTypeError('use NAME=0 or NAME=1')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--commit', dest='edits', action='append', type=commitment, metavar='NAME=BIT')
    parser.add_argument('--withdraw', dest='edits', action='append', type=lambda name: (name, None), metavar='NAME')
    parser.add_argument('--select', metavar='NAME', help='return the exact domain of this variable')
    parser.add_argument('--out', type=Path, help='write the answer and proof as JSON')
    parser.add_argument('--svg', type=Path, help='draw the source laws and initial cut axis')
    args = parser.parse_args()
    try:
        result, svg = build(json.loads(args.source.read_text()), args.edits or [], args.select)
        if args.svg:
            args.svg.write_text(svg)
        output = json.dumps(result, indent=2, ensure_ascii=False)
        if args.out:
            args.out.write_text(output + '\n')
        else:
            print(output)
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
