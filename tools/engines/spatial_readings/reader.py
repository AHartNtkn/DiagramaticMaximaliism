#!/usr/bin/env python3
"""A reader using only named scene endpoints and their order, never source rows."""
import argparse
import json
from fractions import Fraction as F
from pathlib import Path


def bound_references(panel, left, right):
    if panel['kind'] == 'overlap':
        return [('upper', (right, 'lo'), (left, 'hi')),
                ('lower', (left, 'lo'), (right, 'hi'))]
    if panel['kind'] == 'point_interval':
        return [('lower', (left, 'lo'), (right, 'point')),
                ('upper', (right, 'point'), (left, 'hi'))]
    if panel['upper'] is not None:
        return [('upper', (right, 'point'), (left, 'threshold'))]
    return [('lower', (left, 'threshold'), (right, 'point'))]


def read_query(scene, left, right):
    if left not in scene['record_index'] or right not in scene['record_index']:
        raise ValueError('query identifier is not a loaded record')
    observations = []
    probes = 0
    for pi, panel in enumerate(scene['per_panel']):
        for bound, first, second in bound_references(panel, left, right):
            a = F(panel['marks'][first[0]][first[1]])
            b = F(panel['marks'][second[0]][second[1]])
            probes += 1
            observation = {'panel': pi, 'bound': bound,
                           'left_endpoint': list(first), 'right_endpoint': list(second),
                           'relation': '<=' if a <= b else '>'}
            if a > b:
                return {'query': [left, right], 'answer': False,
                        'observations': [observation], 'comparisons_to_find_evidence': probes}
            observations.append(observation)
    return {'query': [left, right], 'answer': True,
            'observations': observations, 'comparisons_to_find_evidence': probes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('construction', type=Path)
    parser.add_argument('left')
    parser.add_argument('right')
    args = parser.parse_args()
    construction = json.loads(args.construction.read_text())
    if 'scene' in construction:
        if construction['status'] not in ('full_dimensional', 'all_space'):
            raise ValueError('this source has no compiled scene in the declared fragment')
        scene = construction['scene']
    else:
        scene = construction
        if 'panels' in scene and 'per_panel' not in scene:
            scene = {**scene, 'per_panel': scene['panels']}
    print(json.dumps(read_query(scene, args.left, args.right), indent=2))


if __name__ == '__main__':
    main()
