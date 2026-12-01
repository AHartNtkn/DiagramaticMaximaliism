"""Combine complete polynomial sign cells with finite-alphabet reader proofs.

Each declared sign site is a visible -1/0/+1 glyph. These are deliberately
different observations from an entire exact real coordinate. Use linear mode
for the latter; this module never discretizes a numeric coordinate lookup.

``task_exposure`` assesses only true incidental cues that have a specialization
counterexample in the full family. It is distinct from the continuous kernel's
task-independent nonuniversal-cue exposure. Each protocol reports artifact and
exposure counts, false reachable cell witnesses, and unrefuted cues for every
reachable starting cell. ``degrees_of_freedom`` measures the generic dimension of
the point-coordinate image; ``parameter_degrees_of_freedom`` measures the interval.
"""
import sympy as sp

from continuous import analyze_continuous
from finite import solve, classify
from geometry import compile_scene, rational
from specification import motion_data, digest
from quantities import quantity_report


def task_exposure(certificate, data, classification):
    """Task-relative incidental specialization exposure on each interval protocol."""
    indices = {case: i for i, case in enumerate(data['ids'])}
    primitive_indices = {name: j for j, name in enumerate(data['primitive_names'])}
    reports = []
    for gesture in certificate['gestures']:
        reachable = gesture['reachable_cells']
        cases = []
        for case in reachable:
            cues = [cue for cue in classification[indices[case]]['cues']
                    if cue['class'] == 'incidental' and cue['specialization_counterexample'] is not None]
            witnesses, unrefuted = [], []
            for cue in cues:
                name = cue['primitive']
                column = primitive_indices[name]
                counterexample = next((target for target in reachable
                                       if not data['primitive_rows'][indices[target]][column]), None)
                witnesses.append({'primitive': name, 'counterexample': counterexample})
                if counterexample is None:
                    unrefuted.append(name)
            cases.append({'case': case, 'artifacts': len(cues), 'exposed': len(cues)-len(unrefuted),
                          'unrefuted': unrefuted, 'witnesses': witnesses})
        reports.append({'id': gesture['id'], 'cases': cases,
                        'exposure_complete': all(not case['unrefuted'] for case in cases)})
    return reports


def analyze_motion(spec):
    certificate = analyze_continuous(spec['family'])
    data = motion_data(spec, certificate)
    primitive_weights = [p.get('cost', 1) for p in spec['family'].get('primitives', [])]
    site_weights = [s.get('cost', 1) for s in spec.get('site_observations', [])]
    sequential = solve(data['site_rows'], data['answers'], data['site_names'], site_weights)
    parallel = solve(data['parallel_rows'], data['answers'], data['parallel_names'], primitive_weights + site_weights)
    classification = classify(data['parallel_rows'], data['answers'], data['ids'], data['instances'],
                              data['parallel_names'], spec.get('salient'), data['primitive_names'])
    t = sp.Symbol('t')
    compiled = compile_scene(spec['family'].get('scene', {}), spec['family'].get('primitives', []), t)
    parameter_dimension = int(rational(certificate['interval'][0]) != rational(certificate['interval'][1]))
    geometry_varies = any(sp.Poly(coordinate, t).degree() > 0
                         for point in compiled.points.values() for coordinate in point)
    geometric_dimension = int(bool(parameter_dimension and geometry_varies))
    return {'schema': 'q58-report/1', 'mode': 'continuous', 'name': spec.get('name', ''),
            'spec_sha256': digest(spec), 'continuous': certificate, 'data': data,
            'quantities': quantity_report(spec['family'], spec.get('quantities', [])),
            'sequential': sequential, 'parallel': parallel, 'classification': classification,
            'task_exposure': task_exposure(certificate, data, classification),
            'metrics': {'sequential_cost': sequential['cost'], 'parallel_cost': parallel['cost'],
                        'max_unwarranted_burden': max(c['unwarranted_burden'] for c in classification),
                        'primitive_jump_count': len(certificate['boundaries']),
                        'degrees_of_freedom': geometric_dimension,
                        'parameter_degrees_of_freedom': parameter_dimension}}
