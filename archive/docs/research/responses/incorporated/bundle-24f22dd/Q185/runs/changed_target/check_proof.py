#!/usr/bin/env python3
"""Exact post-construction checks for the proposed native meaning."""
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = Path('/workspace/scratch/19391672f94f/q185r2')
sys.path.insert(0, str(ROOT))
from geometry import convex_hull, intersect_all, point, contains_region_point
from native import evaluate
from visual import parse_svg, scene_regions, region_contains, read_bool, union_area

FORMS = ((1,0),(0,1),(1,1),(1,-1))
PAIRS = ((0,1),(1,2),(2,3),(3,0))
PAIRWISE = ['and',['all_marks',['ge',['dimension',['common','one']],0]],
            ['all_pairs',['ge',['dimension',['common','pair']],0]]]


def vertices(piece):
    if piece['kind'] == 'rect':
        x0,y0,x1,y1 = map(Fraction,piece['bounds'])
        return ((x0,y0),(x1,y0),(x1,y1),(x0,y1))
    assert piece['kind'] == 'polygon'
    return tuple(tuple(map(Fraction,p)) for p in piece['vertices'])


def form(i,p):
    a,b = FORMS[i]
    return a*p[0]+b*p[1]


def decode(p):
    return {f'x{i}':int(form(i,p) >= 1) for i in range(4)}


def main():
    selection = json.loads((OUT/'selection.json').read_text())
    selected = Path(selection['selected_candidate'])
    receipt = json.loads(Path(selection['selected_receipt']).read_text())
    assert receipt['accepted'] and selection['submitted_scenes'] == 1
    scene = json.loads(selected.read_text())
    visible = parse_svg(selected.with_suffix('.svg'))
    native = json.loads((ROOT/'target/public/changed.json').read_text())
    regions, visible_regions = scene_regions(scene), scene_regions(visible)
    certificates = []
    for i,mark in enumerate(scene['marks']):
        assert mark['owner'] == native['items'][i]['id']
        assert len(mark['pieces']) == 2
        for j,piece in enumerate(mark['pieces']):
            vs = vertices(piece)
            assert len(convex_hull(vs)) == len(vs)
            assert all(-4 <= c <= 4 for p in vs for c in p)
            sign = 1 if j == 0 else -1
            minima = [min(sign*form(k,p) for p in vs) for k in PAIRS[i]]
            assert all(value >= 1 for value in minima)
            certificates.append({'owner':mark['owner'],'piece':j,'sign':sign,
                                 'pair':list(PAIRS[i]),'minimum_margins':list(map(str,minima))})
        owner = mark['owner']
        assert region_contains(regions[owner],visible_regions[owner])
        assert region_contains(visible_regions[owner],regions[owner])
    common = intersect_all(regions.values())
    expected = (convex_hull((point(2,1),point(4,1),point(4,3))),
                convex_hull((point(-2,-1),point(-4,-1),point(-4,-3))))
    assert region_contains(expected,common) and region_contains(common,expected)
    assert union_area(common) == 4
    witnesses = []
    for p in (point(3,1),point(-3,-1)):
        assignment = decode(p)
        assert all(contains_region_point(region,p) for region in regions.values())
        assert all(bool(evaluate(item['formula'],assignment)) for item in native['items'])
        witnesses.append({'point':list(map(str,p)),'assignment':assignment})
    names = tuple(regions)
    queries = [q for size in range(1,5) for q in combinations(names,size)]
    for query in queries:
        assert read_bool(visible,query)
        assert read_bool(visible,query,PAIRWISE)
    result = {
        'status':'passed',
        'role':'Post-construction verification of runtime meanings; not a construction input',
        'signed_convex_piece_certificates':certificates,
        'exact_svg_region_equivalences':4,
        'joint_region':'Two closed triangles: (2,1),(4,1),(4,3) and their negatives',
        'joint_region_area':'4',
        'decoded_joint_witnesses':witnesses,
        'selected_reader_queries':len(queries),
        'alternative_pairwise_reader_queries':len(queries),
        'complete_native_assignment_display':False,
        'missing_assignment_example':{'x0':1,'x1':1,'x2':0,'x3':0},
        'missing_assignment_proof':'x0=x1=1 forces u>=1 and v>=1, hence u+v>=2 and x2=1',
        'scope':'Sound witness extraction and existential completeness for the committed changed target'
    }
    (OUT/'proof_check.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
