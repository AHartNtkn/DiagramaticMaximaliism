#!/usr/bin/env python3
"""Write claim-only probes, synthesize certificates, and check every result."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import checker
import engine
import probes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'evidence')
    parser.add_argument('--budget', type=int, default=50000)
    args = parser.parse_args(argv)
    requests = args.output / 'probes'
    certificates = args.output / 'certificates'
    audits = args.output / 'audits'
    requests.mkdir(parents=True, exist_ok=True)
    certificates.mkdir(parents=True, exist_ok=True)
    audits.mkdir(parents=True, exist_ok=True)
    rows = []
    generated = {}

    def write(name, spec, result, expected, depth=None):
        if result['status'] != expected or depth is not None and result['proof']['depth'] != depth:
            raise ValueError('unexpected probe outcome: ' + name + ': ' + result['status'])
        verified = checker.verify(result)
        (requests / (name + '.json')).write_text(json.dumps(spec, indent=2) + '\n', encoding='utf-8')
        (certificates / (name + '.json')).write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        if 'candidate' in result:
            (audits / (name + '.json')).write_text(json.dumps(result['candidate'], indent=2) + '\n', encoding='utf-8')
        row = {'probe': name, 'status': result['status'], 'depth': result.get('proof', {}).get('depth'),
               'checker': verified['status'], 'exact_queries': len(result['queries'])}
        if 'proof' in result:
            row['fixed_DAG_minimal_supports'] = result['proof']['supports']['minimal_consistent']
            row['claim_minimal_supports'] = result['claim_supports']['minimal_consistent']
            row['policy_minimal_supports'] = result['policy_supports']['minimal_consistent']
        if 'truth' in result:
            row['counterexample'] = result['truth']['counterexample']
        if 'audit' in result:
            row['counterexample'] = result['audit']['counterexample']
        if 'premise_check' in result:
            row['counterexample'] = result['premise_check']['counterexample']
        rows.append(row)
        print(name + ': ' + result['status'] + ' / ' + verified['status'], flush=True)

    for name, spec in probes.catalogue().items():
        result = engine.solve(spec, budget=args.budget)
        expected, depth = probes.EXPECTED[name]
        write(name, spec, result, expected, depth)
        generated[name] = result
    spec = probes.intersection(False)
    result = engine.audit(spec, generated['09-intersection-gated']['proof']['dag'])
    write('18-audited-degenerate-gap', spec, result, 'REJECTED_NON_TOTAL_CONSTRUCTION')
    spec = probes.projection()
    dag = {'nodes': [{'id': 'answer', 'op': 'oracle', 'args': []}], 'outputs': {'H': 'answer'}}
    write('19-audited-answer-channel', spec, engine.audit(spec, dag), 'REJECTED_POST_HOC_TAINT')
    write('20-search-budget', spec, engine.solve(spec, budget=0), 'INCONCLUSIVE')
    renamed = probes.rename(probes.projection(), {'t': 'slope', 'A': 'base', 'B': 'endpoint', 'P': 'source', 'H': 'foot'})
    write('21-renamed-projection', renamed, engine.solve(renamed), 'PROVED', 2)
    transformed = probes.shear_chart(probes.projection())
    write('22-affine-chart-projection', transformed, engine.solve(transformed), 'PROVED', 2)
    transformed = probes.shear_chart(probes.equilateral())
    write('23-affine-chart-quadratic', transformed, engine.solve(transformed), 'PROVED', 2)
    spec = probes.premise_signature()
    write('24-non-total-premise-signature', spec, engine.solve(spec), 'REJECTED_NON_TOTAL_PREMISES')
    spec = probes.premise_signature(True)
    write('25-explicit-premise-gate', spec, engine.solve(spec), 'PROVED', 0)
    spec = probes.projection(1)
    write('26-audited-depth-violation', spec,
          engine.audit(spec, generated['01-projection-depth2']['proof']['dag']), 'REJECTED_INVALID_CONSTRUCTION')
    spec = probes.support_antichains()
    write('27-distinct-support-antichains', spec, engine.solve(spec), 'PROVED', 0)
    report = {'arithmetic': 'exact rational and ordered real-algebraic; no floating-point decisions',
              'probes': rows, 'total': len(rows), 'all_checked': True}
    (args.output / 'RESULTS.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
