#!/usr/bin/env python3
"""Exact structural synthesis in the explicitly declared Q105 policy."""
import argparse
import json
from fractions import Fraction
from time import perf_counter_ns

import affine
import groups
import lattice
import projective
import structure
from input_schema import read_json, validate


def scalar(value):
    return Fraction(*value) if type(value) is list else Fraction(value)


def arithmetic_budget(candidate):
    """Declared circuit score, not measured time or global program optimality."""
    domain = candidate['domain']
    total = 0
    for operation in candidate['operations']:
        kind = operation['kind']
        if kind == 'matrix_affine':
            matrices = operation['matrices']
            for row, offset in enumerate(operation['offset']):
                entries = [scalar(v) for matrix in matrices for v in matrix[row] if scalar(v)]
                total += max(0, len(entries)-1)
                total += sum(value != 1 for value in entries)
                # Charge the fixed offset addition for every nonconstant row,
                # including offset zero. This circuit budget does not change
                # when a different source element is selected as affine origin.
                total += int(bool(entries))
        elif domain['kind'] == 'orthogonal_blocks':
            for block in domain['blocks']:
                r = block['size']
                if kind == 'group_multiply':
                    total += r*r*(2*r-1)
                elif kind == 'group_inverse':
                    total += 2*r*r*(2*r-1)
    return total


def dominates(left, right):
    return all(x <= y for x, y in zip(left, right)) and any(x < y for x, y in zip(left, right))


def compile_spec(spec):
    start = perf_counter_ns()
    n = validate(spec)
    decomposition_start = perf_counter_ns()
    decomposition = structure.analyze(spec)
    timings = {'structure_ns': perf_counter_ns()-decomposition_start}
    reports = {}
    for name, module in [('affine', affine), ('lattice', lattice), ('groups', groups), ('projective', projective)]:
        phase_start = perf_counter_ns()
        report = module.discover(spec)
        accepted = []
        for candidate in report['candidates']:
            dimension = candidate['dimension']
            if not (type(dimension) is int and 0 < dimension < n):
                report['notes'].append('Constructed '+candidate['family']+' with '+str(dimension)+
                                       ' scalar ports; excluded by strict dimension < source-size policy.')
                continue
            candidate['cost'] = [dimension, arithmetic_budget(candidate)]
            candidate['barrier'] = {
                'strict_compression': True,
                'complete_distinct_port_indicator_bank': False,
                'native_program_policy': 'q105.structural/1'}
            accepted.append(candidate)
        report['candidates'] = accepted
        reports[name] = report
        timings[name+'_ns'] = perf_counter_ns()-phase_start
    costs = {name+':'+str(i): c['cost'] for name, report in reports.items()
             for i, c in enumerate(report['candidates'])}
    frontier = sorted(identifier for identifier, cost in costs.items()
                      if not any(dominates(other, cost) for other in costs.values()))
    return {'schema': 'q105.certificate/1', 'policy': 'q105.structural/1',
            'scope': 'verified constructions and exclusions; frontier only over emitted candidates',
            'structure': decomposition, 'families': reports,
            'cost_axes': ['stored_scalar_ports', 'declared_scalar_arithmetic_budget'],
            'frontier': frontier, 'phase_runtime_ns': timings,
            'runtime_ns': perf_counter_ns()-start}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('specification')
    args = parser.parse_args()
    try:
        print(json.dumps(compile_spec(read_json(args.specification)), indent=2))
    except (ValueError, KeyError, TypeError) as error:
        parser.exit(2, 'Q105 compilation error: '+str(error)+'\n')


if __name__ == '__main__':
    main()
