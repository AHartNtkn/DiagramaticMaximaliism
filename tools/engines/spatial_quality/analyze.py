#!/usr/bin/env python3
"""Q58 exact analyzer: python analyze.py specification.json report.json."""
import argparse
import json
from finite import solve, classify, edit_report
from specification import finite_rows, digest


def analyze_finite(spec):
    data = finite_rows(spec)
    primitive_weights = [p.get('cost', 1) for p in spec.get('primitives', [])]
    site_weights = [s.get('cost', 1) for s in spec.get('site_selectors', [])]
    sequential = solve(data['site_rows'], data['answers'], data['site_names'], site_weights)
    parallel = solve(data['parallel_rows'], data['answers'], data['parallel_names'],
                     primitive_weights + site_weights)
    classification = classify(data['parallel_rows'], data['answers'], data['ids'],
                              data['instances'], data['parallel_names'],
                              salient=spec.get('salient'), cue_names=data['primitive_names'])
    # edit_report needs only the geometry columns, while classifications refer
    # to the same named geometry observations and the full reading certificates.
    gestures = edit_report(data['primitive_rows'], data['ids'], data['primitive_names'],
                           spec.get('edges', []), classification)
    return {'schema': 'q58-report/1', 'mode': 'finite', 'name': spec.get('name', ''),
            'spec_sha256': digest(spec), 'data': data, 'sequential': sequential,
            'parallel': parallel, 'classification': classification, 'gestures': gestures,
            'metrics': {'sequential_cost': sequential['cost'], 'parallel_cost': parallel['cost'],
                        'max_unwarranted_burden': max(x['unwarranted_burden'] for x in classification),
                        'exposure': gestures['exposure']}}


def analyze(spec):
    if spec.get('mode') == 'finite':
        return analyze_finite(spec)
    if spec.get('mode') == 'continuous':
        from motion import analyze_motion
        return analyze_motion(spec)
    if spec.get('mode') == 'linear':
        from linear_scene import analyze_linear_scene
        return analyze_linear_scene(spec)
    if spec.get('mode') == 'product':
        from product import analyze_product
        return analyze_product(spec)
    raise ValueError('supported modes are finite, continuous, linear, and product')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('specification')
    parser.add_argument('report')
    args = parser.parse_args()
    with open(args.specification, encoding='utf-8') as stream:
        spec = json.load(stream)
    result = analyze(spec)
    with open(args.report, 'w', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
    print(json.dumps({'name': result['name'], 'mode': result['mode'], 'metrics': result.get('metrics', {})}))


if __name__ == '__main__':
    main()
