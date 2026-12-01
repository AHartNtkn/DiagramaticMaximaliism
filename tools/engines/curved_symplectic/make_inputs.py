#!/usr/bin/env python3
"""Deterministic training fixtures; no holdout fixture is selected by this file."""
import argparse
import json
from pathlib import Path
from make_mesh_inputs import mesh_inputs


def affine(matrix, translation=None):
    return {'kind': 'affine', 'matrix': [[str(x) for x in row] for row in matrix],
            'translation': [str(x) for x in (translation if translation is not None else [0]*len(matrix))]}


def phase(identifier, title, steps, iterations=8, polygon=None):
    return {'id': identifier, 'title': title, 'dimension': 2, 'steps': steps, 'iterations': iterations,
            'polygon': polygon or [['-1', '-1'], ['1', '-1'], ['1', '1'], ['-1', '1']],
            'target': [['0', '0'], ['1', '0'], ['1', '1'], ['0', '1']], 'pairs': []}


def four(identifier, title, steps):
    basis = [[str(int(i == j)) for j in range(4)] for i in range(4)]
    return {'id': identifier, 'title': title, 'dimension': 4, 'steps': steps, 'iterations': 0,
            'polygon': None, 'target': None,
            'pairs': [{'u': basis[i], 'v': basis[j]} for i in range(4) for j in range(i+1, 4)]}


def map_inputs():
    kink = {'kind': 'shear_q', 'knots': [['-1', '1'], ['0', '0'], ['1', '1']],
            'left_slope': '-1', 'right_slope': '1'}
    kick = {'kind': 'shear_p', 'knots': [['-1', '-1/2'], ['0', '0'], ['1', '1/2']],
            'left_slope': '0', 'right_slope': '0'}
    coupled_p = [[1, 0, 0, 0], [1, 1, 1, 0], [0, 0, 1, 0], [1, 0, 2, 1]]
    coupled_q = [[1, 1, 0, 1], [0, 1, 0, 0], [0, 1, 1, 2], [0, 0, 0, 1]]
    return [
        phase('rational_rotation', 'Harmonic oscillator · exact Cayley step h = 1',
              [affine([['3/5', '4/5'], ['-4/5', '3/5']])], 12),
        phase('cat_map', 'Arnold cat matrix · area-preserving linear map', [affine([[2, 1], [1, 1]])], 10),
        phase('canonical_shear_word', 'Two canonical shears · exact cat matrix',
              [affine([[1, 0], [1, 1]]), affine([[1, 1], [0, 1]])], 8),
        phase('pl_kick_drift', 'Continuous PL kick and drift · edge splitting', [kick, kink], 8),
        phase('dissipative', 'Dissipation · phase area halves every step', [affine([[1, 0], [0, '1/2']])], 12),
        phase('mixed_recovery', 'PL word · inverse area factors cancel',
              [affine([[2, 0], [0, 1]]), kink, affine([['1/2', 0], [0, 1]])], 6),
        phase('affine_recovery', 'Affine word · two noncanonical factors compose to identity',
              [affine([[2, 0], [0, 1]]), affine([['1/2', 0], [0, 1]])], 4),
        phase('orientation_reversal', 'Reflection control · signed area alternates', [affine([[-1, 0], [0, 1]])], 4),
        phase('translated_shear', 'Affine canonical shear with rational translation',
              [affine([[1, '2/3'], [0, 1]], ['1/7', '-2/11'])], 8),
        phase('concave_pl_shear', 'Concave polygon · exact PL image boundary', [kink, kick], 6,
              [['-2', '-2'], ['2', '-2'], ['2', '2'], ['0', '0'], ['-2', '2']]),
        four('symplectic_4d', '4D reciprocal canonical scaling',
             [affine([[2, 0, 0, 0], [0, '1/2', 0, 0], [0, 0, 3, 0], [0, 0, 0, '1/3']])]),
        four('coupled_4d', '4D coupled rational canonical shears', [affine(coupled_p), affine(coupled_q)]),
        four('volume_only_4d', '4D volume preservation without symplecticity',
             [affine([[2, 0, 0, 0], [0, 1, 0, 0], [0, 0, '1/2', 0], [0, 0, 0, 1]])])]


def training_input():
    return {'schema': 'q84-input-v1', 'meshes': mesh_inputs(), 'maps': map_inputs()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', default='inputs/training.json')
    args = parser.parse_args()
    source = training_input()
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(source, sort_keys=True, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print(json.dumps({'status': 'GENERATED', 'meshes': len(source['meshes']), 'maps': len(source['maps']), 'output': str(path)}))


if __name__ == '__main__':
    main()
