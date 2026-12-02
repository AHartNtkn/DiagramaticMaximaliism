#!/usr/bin/env python3
"""Independent mathematical verification; never imports a discovery module."""
import argparse
from fractions import Fraction
from itertools import product
import json

import verify_affine
import verify_groups
import verify_lattice
import verify_projective
import verify_structure


def require(condition, message):
    if not condition:
        raise ValueError(message)


def _json(path):
    def reject(token):
        raise ValueError('noninteger JSON number '+token)
    with open(path, encoding='utf-8') as stream:
        return json.load(stream, parse_float=reject, parse_constant=reject)


def validate_source(spec):
    require(type(spec) is dict and set(spec) == {'schema', 'elements', 'operations', 'relations', 'equations'}, 'invalid source fields')
    require(spec['schema'] == 'q105.spec/1', 'wrong source schema')
    require(type(spec['elements']) is list and 2 <= len(spec['elements']) <= 64, 'invalid source size')
    n = len(spec['elements'])
    require(all(type(x) is str and x for x in spec['elements']) and len(set(spec['elements'])) == n, 'invalid element labels')
    names = set()
    for category in ('operations', 'relations'):
        require(type(spec[category]) is list, 'signature must be a list')
        for declaration in spec[category]:
            require(type(declaration) is dict and set(declaration) == {'symbol', 'arity', 'table'}, 'invalid declaration')
            name = declaration['symbol']
            require(type(name) is str and name and name not in names, 'invalid symbol')
            names.add(name)
            arity = declaration['arity']
            require(type(arity) is int and arity in (range(3) if category == 'operations' else range(1, 4)), 'invalid arity')
            table = declaration['table']
            require(type(table) is list and len(table) == n**arity, 'invalid table length')
            require(all(type(value) is int and 0 <= value < (n if category == 'operations' else 2) for value in table), 'invalid table entry')
    operations = {op['symbol']: op for op in spec['operations']}
    require(type(spec['equations']) is list, 'equations must be a list')
    for law_index, law in enumerate(spec['equations']):
        require(type(law) is dict and set(law) == {'variables', 'left', 'right'}, 'invalid law')
        k = law['variables']
        require(type(k) is int and 1 <= k <= 4, 'invalid law variable count')
        node_count = [0]
        def term_function(t, depth=0):
            node_count[0] += 1
            require(type(t) is list and len(t) >= 2 and depth <= 16, 'invalid term')
            if t[0] == 'v':
                require(len(t) == 2 and type(t[1]) is int and 0 <= t[1] < k, 'invalid variable')
                position = t[1]
                return lambda values: values[position]
            require(t[0] == 'op' and t[1] in operations, 'invalid operation term')
            operation = operations[t[1]]
            require(len(t)-2 == operation['arity'], 'invalid operation term arity')
            fs = [term_function(child, depth+1) for child in t[2:]]
            table = operation['table']
            if not fs:
                return lambda values: table[0]
            if len(fs) == 1:
                return lambda values: table[fs[0](values)]
            return lambda values: table[fs[0](values)*n+fs[1](values)]
        left, right = term_function(law['left']), term_function(law['right'])
        require(node_count[0] <= 256, 'law too large')
        for assignment in product(range(n), repeat=k):
            require(left(assignment) == right(assignment), 'source law '+str(law_index)+' is false')
    return n


def candidate_cost(candidate):
    def q(x):
        return Fraction(x[0], x[1]) if type(x) is list else Fraction(x)
    score = 0
    for descriptor in candidate['operations']:
        if descriptor['kind'] == 'matrix_affine':
            for row_index, offset in enumerate(descriptor['offset']):
                coefficients = []
                for matrix in descriptor['matrices']:
                    coefficients.extend(q(x) for x in matrix[row_index] if q(x) != 0)
                score += (len(coefficients)-1 if coefficients else 0)
                score += len([x for x in coefficients if x != 1])
                score += 1 if coefficients else 0
        elif candidate['domain']['kind'] == 'orthogonal_blocks':
            if descriptor['kind'] in ('group_multiply', 'group_inverse'):
                repetitions = 1 if descriptor['kind'] == 'group_multiply' else 2
                for block in candidate['domain']['blocks']:
                    size = block['size']
                    score += repetitions*(size**3+size**2*(size-1))
    return [candidate['dimension'], score]


def check(spec, certificate):
    n = validate_source(spec)
    require(type(certificate) is dict and certificate.get('schema') == 'q105.certificate/1', 'wrong certificate schema')
    require(certificate.get('policy') == 'q105.structural/1', 'wrong native policy')
    require(certificate.get('scope') == 'verified constructions and exclusions; frontier only over emitted candidates', 'incorrect completeness claim')
    require(certificate.get('cost_axes') == ['stored_scalar_ports', 'declared_scalar_arithmetic_budget'], 'wrong objectives')
    require(type(certificate.get('runtime_ns')) is int and certificate['runtime_ns'] >= 0, 'invalid runtime measurement')
    require(all(type(v) is int and v >= 0 for v in certificate['phase_runtime_ns'].values()), 'invalid phase measurement')
    require(verify_structure.verify(spec, certificate['structure']) is True, 'invalid structural proof')
    reports = certificate['families']
    require(set(reports) == {'affine', 'lattice', 'groups', 'projective'}, 'missing family report')
    verifiers = {'affine': verify_affine, 'lattice': verify_lattice, 'groups': verify_groups, 'projective': verify_projective}
    costs = {}
    for family_name, verifier in verifiers.items():
        report = reports[family_name]
        require(verifier.verify(spec, report) is True, 'invalid '+family_name+' mathematics')
        for index, candidate in enumerate(report['candidates']):
            d = candidate['dimension']
            require(type(d) is int and 0 < d < n, 'strict compression failed')
            coordinates = candidate['coordinates']
            require(type(coordinates) is list and len(coordinates) == n, 'wrong encoding row count')
            require(all(type(row) is list and len(row) == d for row in coordinates), 'wrong scalar port count')
            require(len({json.dumps(row, separators=(',', ':')) for row in coordinates}) == n, 'encoding is not injective')
            require(candidate['absorbed'] == list(range(len(spec['equations']))), 'an equation was omitted')
            require(len(candidate['operations']) == len(spec['operations']) and len(candidate['relations']) == len(spec['relations']), 'a source symbol was omitted')
            for native, source in zip(candidate['operations'], spec['operations']):
                require(native['symbol'] == source['symbol'] and native['arity'] == source['arity'], 'wrong operation assignment')
            for native, source in zip(candidate['relations'], spec['relations']):
                require(native['symbol'] == source['symbol'] and native['arity'] == source['arity'], 'wrong relation assignment')
            # A complete indicator bank for n source states requires n DISTINCT
            # scalar ports. The verified d<n inequality rules it out exactly.
            require(candidate['barrier'] == {
                'strict_compression': True,
                'complete_distinct_port_indicator_bank': False,
                'native_program_policy': 'q105.structural/1'}, 'wrong barrier statement')
            computed = candidate_cost(candidate)
            require(candidate['cost'] == computed, 'wrong resource cost')
            costs[family_name+':'+str(index)] = computed
    expected = []
    for identifier, point in costs.items():
        better = any(all(a <= b for a, b in zip(other, point)) and any(a < b for a, b in zip(other, point))
                     for other in costs.values())
        if not better:
            expected.append(identifier)
    require(certificate['frontier'] == sorted(expected), 'incorrect discovered Pareto frontier')
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('specification')
    parser.add_argument('certificate')
    args = parser.parse_args()
    try:
        check(_json(args.specification), _json(args.certificate))
        print(json.dumps({'verified': True, 'scope': 'mathematical claims, native laws, compression, emitted-candidate frontier'}))
    except (ValueError, KeyError, TypeError, IndexError) as error:
        parser.exit(2, 'Q105 verification error: '+str(error)+'\n')


if __name__ == '__main__':
    main()
