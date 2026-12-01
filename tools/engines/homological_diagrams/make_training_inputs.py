#!/usr/bin/env python3
"""Encode the four predeclared training complexes. Not imported by algorithms."""
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def base(name, title, facets, positions, queries):
    return {'schema': 'q82-input-v1', 'id': name, 'title': title,
            'facets': [sorted(f) for f in facets], 'positions': {str(v): xy for v, xy in positions.items()},
            'queries': queries, 'filtrations': [
                {'name': 'f', 'default_by_dimension': ['0', '1', '2'], 'values': []},
                {'name': 'g', 'default_by_dimension': ['1/4', '5/4', '9/4'], 'values': []}]}


def query(name, edges, multiplier=1):
    return {'name': name, 'chain': [[list(e), multiplier] for e in edges]}


def inputs():
    sectors = []
    for i in range(4):
        j = (i + 1) % 4
        sectors.append([[i, j, 4 + j], [i, 4 + i, 4 + j]])
    annulus = base('annulus', 'World 1 · Annulus and Mayer–Vietoris',
                   [f for sector in sectors for f in sector],
                   {0: [-3, -3], 1: [3, -3], 2: [3, 3], 3: [-3, 3],
                    4: [-1, -1], 5: [1, -1], 6: [1, 1], 7: [-1, 1]},
                   [query('triangle boundary', [(0, 1), (1, 5), (5, 0)]),
                    query('outer cycle', [(0, 1), (1, 2), (2, 3), (3, 0)]),
                    query('inner cycle', [(4, 5), (5, 6), (6, 7), (7, 4)])])
    annulus['cover'] = {'A': [sorted(f) for i in (0, 1, 2) for f in sectors[i]],
                        'B': [sorted(f) for i in (0, 2, 3) for f in sectors[i]], 'query': 'outer cycle'}
    rp2 = base('rp2', 'World 2 · Projective plane: exact order-two torsion',
               [[0, 1, 2], [0, 1, 3], [0, 2, 4], [0, 3, 5], [0, 4, 5],
                [1, 2, 5], [1, 3, 4], [1, 4, 5], [2, 3, 4], [2, 3, 5]],
               {0: [0, -3], 1: [2.6, -1.5], 2: [2.6, 1.5],
                3: [0, 3], 4: [-2.6, 1.5], 5: [-2.6, -1.5]},
               [query('torsion gamma', [(0, 1), (1, 5), (5, 0)]),
                query('twice gamma', [(0, 1), (1, 5), (5, 0)], 2),
                query('triangle boundary', [(0, 1), (1, 2), (2, 0)])])
    rp2['field_queries'] = [
        {'name': 'positive parity gamma', 'ring': 'F2',
         'chain': [[[0, 1], 1], [[1, 5], 1], [[0, 5], 1]]},
        {'name': 'half gamma', 'ring': 'Q',
         'chain': [[[0, 1], '1/2'], [[1, 5], '1/2'], [[0, 5], '-1/2']]}]
    def vid(i, j):
        return 3 * (i % 3) + j % 3
    torus_faces = []
    for i in range(3):
        for j in range(3):
            torus_faces.extend([[vid(i, j), vid(i + 1, j), vid(i + 1, j + 1)],
                                [vid(i, j), vid(i, j + 1), vid(i + 1, j + 1)]])
    torus = base('torus', 'World 2 · Torus: two free generators', torus_faces,
                 {vid(i, j): [i * 2, j * 2] for i in range(3) for j in range(3)},
                 [query('horizontal generator', [(0, 3), (3, 6), (6, 0)]),
                  query('vertical generator', [(0, 1), (1, 2), (2, 0)]),
                  query('triangle boundary', [(0, 3), (3, 4), (4, 0)])])
    swap = base('swap', 'World 3 · Exact swap wall and stable diagrams',
                [[0, 1, 4], [1, 2, 4], [2, 3, 4], [0, 3, 4], [0, 1, 2], [5, 6], [0, 5]],
                {0: [0, 0], 1: [2, 0.7], 2: [4, 0], 3: [2, 4], 4: [2, 2],
                 5: [-2, 1], 6: [-3, 3]},
                [query('inner triangle cycle', [(0, 1), (1, 2), (2, 0)]),
                 query('outer triangle cycle', [(0, 2), (2, 3), (3, 0)])])
    affine = [[[5], '-1', '1'], [[6], '-1', '-1'],
              [[1, 2], '1', '1'], [[2, 3], '1', '-1'],
              [[1, 4], '2', '0'], [[2, 4], '2', '0'], [[3, 4], '2', '0'],
              [[5, 6], '0', '0'], [[0, 5], '5', '0'], [[0, 1, 2], '4', '0']]
    swap['family'] = {'range': ['-1/2', '1/2'],
                       'default_by_dimension': [['-2', '0'], ['-1', '0'], ['3', '0']],
                       'affine': affine}
    defaults = [Fraction(-2), Fraction(-1), Fraction(3)]
    swap['filtrations'] = []
    for name, offset in (('f', Fraction(0)), ('g', Fraction(1, 4))):
        swap['filtrations'].append({'name': name,
                                    'default_by_dimension': [str(x + offset) for x in defaults],
                                    'values': [[simplex, str(Fraction(a) - Fraction(b) / 4 + offset)]
                                               for simplex, a, b in affine]})
    return [annulus, rp2, torus, swap]


def main():
    destination = ROOT / 'inputs'
    destination.mkdir(exist_ok=True)
    for inp in inputs():
        (destination / (inp['id'] + '.json')).write_text(
            json.dumps(inp, indent=2, sort_keys=True, ensure_ascii=False) + '\n', encoding='utf-8')
        print(inp['id'])


if __name__ == '__main__':
    main()
