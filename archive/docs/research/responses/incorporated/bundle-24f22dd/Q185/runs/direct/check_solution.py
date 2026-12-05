#!/usr/bin/env python3
"""Recheck this runtime construction using only admitted generic resources."""
from __future__ import annotations
import json
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
METHOD = ROOT.parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(METHOD))
from native import Native
from geometry import contains_region_point, intersect_all, point, region_dimension
from visual import ExactMeasure, parse_svg, read_bool, scene_regions

invocation = json.loads((ROOT / 'invocation.json').read_text())
native = Native(json.loads(Path(invocation['native_path']).read_text()))
scene = json.loads((ROOT / 'submissions/candidate1_v0.json').read_text())
visible = parse_svg(ROOT / 'submissions/candidate1_v0.svg')
regions = scene_regions(visible)
centres = [point(Fraction(1, 2), Fraction(1, 2)),
           point(Fraction(7, 2), Fraction(1, 2)),
           point(Fraction(7, 2), Fraction(7, 2)),
           point(Fraction(1, 2), Fraction(7, 2))]
witnesses = [{f'x{k}': int(k > j) for k in range(4)} for j in range(4)]
for j, centre in enumerate(centres):
    for i, owner in enumerate(native.items):
        assert contains_region_point(regions[owner], centre) == (i != j)
    for i, owner in enumerate(native.items):
        assert (witnesses[j] in native.witnesses([owner])) == (i != j)

rows = []
ordered_checks = 0
for query in native.queries:
    expected = bool(native.witnesses(query))
    common = intersect_all([regions[owner] for owner in query])
    dimension = region_dimension(common)
    area = ExactMeasure().area(common)
    assert (dimension >= 0) == expected
    surviving = [j for j, centre in enumerate(centres)
                 if contains_region_point(common, centre)]
    assert bool(surviving) == expected
    for j in surviving:
        assert witnesses[j] in native.witnesses(query)
    for ordering in permutations(query):
        assert read_bool(scene, ordering) == expected
        assert read_bool(visible, ordering) == expected
        ordered_checks += 1
    rows.append({'query': list(query), 'native_answer': expected,
                 'common_dimension': dimension, 'common_area': str(area),
                 'surviving_corner_indices': surviving,
                 'decoded_witnesses': [witnesses[j] for j in surviving]})

rearranged = parse_svg(ROOT / 'submissions/candidate1_v0-rearranged.svg')
assert read_bool(visible, ['C0', 'C2']) is True
assert read_bool(rearranged, ['C0', 'C2']) is False
report = {'native_subsets_checked': len(rows),
          'ordered_scene_and_export_checks_each': ordered_checks,
          'corner_membership_checks': 16,
          'native_witness_incidence_checks': 16,
          'geometry_ablation_reproduced': True,
          'all_checks_passed': True, 'queries': rows}
(ROOT / 'proof_checks.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({k: v for k, v in report.items() if k != 'queries'}, indent=2))
