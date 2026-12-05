"""Verify the proposed meanings of the submitted SVGs, after construction.

This is an interpretation check, not an additional design submission.
It uses only the public packet and admitted generic native/geometry resources.
"""
from fractions import Fraction
from itertools import product
from pathlib import Path
import json
import sys

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[1]
sys.path.insert(0, str(BASE))
from native import load
from geometry import contains_region_point, intersect_all, point
from visual import parse_svg, read_bool, scene_regions

MODEL = load(BASE / 'target/public/primary.json')
PAIR_READER = ['and', ['all_marks', ['ge', ['dimension', ['common', 'one']], 0]],
               ['all_pairs', ['ge', ['dimension', ['common', 'pair']], 0]]]


def bits_to_native(a, b, c):
    return dict(zip(('x0', 'x1', 'x2', 'x3'), (0, a, a ^ b, a ^ b ^ c)))


def satisfies(assignment, query):
    xs = [assignment[f'x{i}'] for i in range(4)]
    laws = (xs[0] ^ xs[1] == 0, xs[1] ^ xs[2] == 0,
            xs[2] ^ xs[3] == 0, xs[3] ^ xs[0] == 1)
    return all(laws[int(owner[1:])] for owner in query)


def parity_decode(p, query):
    u, v = p
    b = 0 if 0 <= u <= 1 else 1
    a, c = u - 2 * b, v
    assert 0 <= a <= 1 and 0 <= c <= 1
    aa = int(a >= Fraction(1, 2))
    if 'C3' in query:
        assert (a + c == 1) if b == 0 else (a == c)
        cc = 1 - aa if b == 0 else aa
    else:
        cc = int(c >= Fraction(1, 2))
    return bits_to_native(aa, b, cc)


summary = {'role': 'Post-construction verification of runtime-proposed meanings', 'candidates': []}
scenes = [parse_svg(OUT / 'submissions' / f'candidate{i}_v0.svg') for i in (1, 2)]
regions = [scene_regions(scene) for scene in scenes]

corner_membership_checks = 0
for assignment in MODEL.assignments:
    a = assignment['x0'] ^ assignment['x1']
    b = assignment['x1'] ^ assignment['x2']
    c = assignment['x2'] ^ assignment['x3']
    p = point(a + 2 * b, c)
    for owner in MODEL.items:
        assert contains_region_point(regions[0][owner], p) == satisfies(assignment, (owner,))
        corner_membership_checks += 1

vertex_points = [point(0, 0), point(4, 0), point(2, 4), point(2, 1)]
single_defect_assignments = [bits_to_native(1, 0, 0), bits_to_native(0, 1, 0),
                             bits_to_native(0, 0, 1), bits_to_native(0, 0, 0)]
facet_membership_checks = 0
for j, p in enumerate(vertex_points):
    for i, owner in enumerate(MODEL.items):
        assert contains_region_point(regions[1][owner], p) == (i != j)
        assert satisfies(single_defect_assignments[j], (owner,)) == (i != j)
        facet_membership_checks += 1

for index, (scene, owned) in enumerate(zip(scenes, regions), 1):
    query_checks = 0
    extracted_witness_checks = 0
    for query in MODEL.queries:
        meet = intersect_all(owned[owner] for owner in query)
        assert bool(meet) == MODEL.answer(query) == read_bool(scene, query)
        for piece in meet:
            for p in piece:
                if index == 1:
                    assignment = parity_decode(p, query)
                else:
                    assert p in vertex_points
                    assignment = single_defect_assignments[vertex_points.index(p)]
                assert satisfies(assignment, query)
                extracted_witness_checks += 1
        query_checks += 1
    assert read_bool(scene, MODEL.goal, PAIR_READER) is True
    assert MODEL.answer(MODEL.goal) is False
    summary['candidates'].append({
        'candidate_id': index,
        'native_subset_and_svg_checks': query_checks,
        'intersection_vertex_witness_checks': extracted_witness_checks,
        'pairwise_account_target_failure': {
            'query': list(MODEL.goal), 'pairwise_visible_answer': True, 'native_answer': False
        },
        'passed': True,
    })
summary['candidate1_exact_corner_membership_checks'] = corner_membership_checks
summary['candidate2_vertex_native_incidence_checks'] = facet_membership_checks
summary['all_passed'] = True
(OUT / 'interpretation_checks.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
