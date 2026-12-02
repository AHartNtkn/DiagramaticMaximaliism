"""Solve every supplied probe, independently check it, and save exact reports."""
import argparse
import json
from pathlib import Path

from engine import solve
from checker import check
from finite_input import loads


def run(destination):
    root = Path(__file__).resolve().parent
    destination.mkdir(parents=True, exist_ok=True)
    summary = []
    for path in sorted((root / 'probes').glob('*.json')):
        spec = loads(path.read_text(encoding='utf-8'))
        report = solve(spec)
        if not check(spec, report):
            raise ValueError('Mathematical checker rejected ' + path.name)
        target = destination / (path.stem + '.result.json')
        target.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        row = {'probe': path.name, 'schema': spec['schema'], 'verified': True}
        if spec['schema'] == 'q103.finite/1':
            row.update(status=report['status'], **report['counts'])
        elif spec['schema'] == 'q103.pl/1':
            row.update(trials=len(report['trials']), frontier=len(report['frontier']),
                       lawful=sum(x['lawful'] for x in report['trials']), obstruction=report['obstruction'])
        else:
            row.update(status=report['status'], obstruction=report['obstruction'])
            if 'objectives' in report:
                row['suprema'] = report['objectives']['suprema']
        summary.append(row)
        print(json.dumps(row, sort_keys=True), flush=True)
    (destination / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent / 'results')
    args = parser.parse_args()
    run(args.output)


if __name__ == '__main__':
    main()
