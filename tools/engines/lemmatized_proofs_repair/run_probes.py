#!/usr/bin/env python3
"""Synthesize every mathematical probe and independently check its result."""
import argparse
import json
from pathlib import Path

import checker
import engine
from probes import all_probes


def run(destination):
    destination.mkdir(parents=True, exist_ok=True)
    records = []
    for name, (request, expected) in all_probes().items():
        result = engine.solve(request)
        if result['status'] != expected:
            raise AssertionError(name + ': expected ' + expected + ', got ' + result['status'] + ': ' + str(result['result']))
        verification = checker.verify(result, request)
        (destination/(name+'.request.json')).write_text(json.dumps(request, indent=2)+'\n', encoding='utf-8')
        (destination/(name+'.certificate.json')).write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
        record = {'probe': name, 'status': result['status'], 'checker': verification}
        if 'depth' in result['result']:
            record['depth'] = result['result']['depth']
        records.append(record)
        print(name + ': ' + result['status'] + ', checked')
    summary = {'probe_count': len(records), 'records': records}
    (destination/'PROBE_RESULTS.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='evidence')
    args = parser.parse_args()
    run(Path(args.output))
