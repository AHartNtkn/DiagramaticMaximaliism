#!/usr/bin/env python3
"""Generate all specifications, analyze them, independently check every report.

Run from any directory: python /path/to/q58/run_all.py
The default n=2 gives 15 exact reports. --n 3 increases the finite examples.
"""
import argparse
import json
from pathlib import Path
import examples
import continuous_examples
import product_examples
from analyze import analyze
from check import check
from quality import pareto_front, quality_vector


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n', type=int, default=2)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    if args.n < 2:
        raise ValueError('strict ranking inversions require n >= 2')
    spec_dir = args.output / 'examples'
    report_dir = args.output / 'reports'
    report_dir.mkdir(parents=True, exist_ok=True)
    paths = (examples.write_examples(spec_dir, args.n) + continuous_examples.write_examples(spec_dir, args.n)
             + product_examples.write_examples(spec_dir, args.n))
    summary, reports = [], {}
    for path in paths:
        path = Path(path)
        spec = json.loads(path.read_text(encoding='utf-8'))
        report = analyze(spec)
        result = check(spec, report)
        reports[spec['name']] = report
        (report_dir / path.name).write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n', encoding='utf-8')
        metrics = dict(report['metrics'])
        metrics.pop('exposure', None)
        summary.append({'name': spec['name'], 'mode': spec['mode'], 'verified': result, 'metrics': metrics})
        print(json.dumps(summary[-1], sort_keys=True))
    comparisons = []
    for world in ('relational', 'order', 'geometry', 'linear'):
        names = [f'{world}_table_n{args.n}', f'{world}_geometry_n{args.n}']
        vectors = {name: quality_vector(reports[name]) for name in names}
        comparisons.append({'world': world,
                            'coordinates': ['sequential_cost', 'parallel_cost', 'max_unwarranted_burden', 'max_unrefuted_specialization'],
                            'vectors': vectors, 'pareto_front': pareto_front(vectors)})
    names = [f'product_table_locked_n{args.n}', f'product_geometry_drag_n{args.n}']
    vectors = {name: quality_vector(reports[name]) for name in names}
    comparisons.append({'world': 'same_input_layout_drag',
                        'coordinates': ['sequential_cost', 'parallel_cost', 'final_current_burden', 'unrefuted_initial_burden'],
                        'vectors': vectors, 'pareto_front': pareto_front(vectors)})
    output = {'reports': summary, 'comparisons': comparisons}
    (args.output / 'results.json').write_text(json.dumps(output, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps({'all_reports_verified': len(summary), 'pareto_comparisons': len(comparisons)}))


if __name__ == '__main__':
    main()
