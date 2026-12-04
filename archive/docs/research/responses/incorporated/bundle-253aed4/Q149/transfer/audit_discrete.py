#!/usr/bin/env python3
"""Fresh binary-graph examples and an exact affine-chart invariance audit."""
from __future__ import annotations

import argparse
import copy
import itertools
import json
from pathlib import Path

from affine import solve_integer, check_integer, minimum_block_repairs, check_repairs
from discrete import (affine_action, compile_source, check_decision, decode_solution,
                      decode_solution_family, minimum_invariant_plural_sets,
                      native_comparison)
from fixtures_discrete import (affine_space, colored_pairs, dependent_stage,
                               pair, single_edge_graph)


def compile_alternative_chart(compiled, chart):
    """Use a deliberately different bijection in the same native action.

    Return None if it does not make every action affine.  The ordinary compiler
    chooses its own canonical chart; this function is only an invariance audit.
    """
    p, k = compiled['modulus'], compiled['primary_variables']
    coefficient_rows, rhs = [], []
    for comparison in compiled['comparisons']:
        derived = affine_action(comparison['witness_images'], chart, p, k)
        if derived is None:
            return None
        linear, translation = derived
        for i in range(k):
            row = [linear[i][j]-int(i == j) for j in range(k)]
            if any(row) or translation[i]:
                coefficient_rows.append(row)
                rhs.append(-translation[i])
    a = [row+[-p if i == j else 0 for j in range(len(rhs))]
         for i, row in enumerate(coefficient_rows)]
    # This is an audit-only decode description, not a claimed canonical-source
    # certificate.  Its arithmetic is checked against A and b independently.
    description = dict(compiled, matrix=a, rhs=rhs, nvars=k+len(rhs),
                       coordinate_chart=[list(point) for point in chart])
    return description


def directed_cycle(number=5):
    names = [f'vertex-{i}' for i in range(number)]
    return {'name': f'directed_cycle_{number}', 'tokens': names,
            'relations': {'Next': {'arity': 2,
                                  'tuples': [[names[i], names[(i+1)%number]] for i in range(number)]}},
            'scores': {}, 'witness': {'variables': ['mark'], 'formula': True},
            'compatibility': {'mode': 'all_renamings'}}


def chart_audit():
    sources = [pair(), pair(True), colored_pairs(), single_edge_graph(),
               dependent_stage(), affine_space(2), directed_cycle(5)]
    results = []
    for source in sources:
        c = compile_source(source)
        baseline = solve_integer(c['matrix'], c['rhs'], c['nvars'])
        native_fixed = {tuple(source['tokens'][c['canonical_to_native'][j]] for j in witness)
                        for i, witness in enumerate(c['witnesses'])
                        if all(comparison['witness_images'][i] == i for comparison in c['comparisons'])}
        checked = recognized = 0
        particular_answers = set()
        for chart in itertools.permutations(map(tuple, c['coordinate_chart'])):
            checked += 1
            alternate = compile_alternative_chart(c, chart)
            if alternate is None:
                continue
            recognized += 1
            cert = solve_integer(alternate['matrix'], alternate['rhs'], alternate['nvars'])
            check_integer(alternate['matrix'], alternate['rhs'], cert, alternate['nvars'])
            assert cert['verdict'] == baseline['verdict']
            assert cert['obstruction_order'] == baseline['obstruction_order']
            if cert['verdict'] == 'YES':
                family = decode_solution_family(source, alternate, cert)
                assert {tuple(w) for w in family['tuples']} == native_fixed
                particular_answers.add(tuple(decode_solution(source, alternate, cert['solution'])['tuple']))
        results.append({'source': source['name'], 'bijections_examined': checked,
                        'affine_identifications': recognized,
                        'verdict': baseline['verdict'],
                        'obstruction_order_in_every_affine_identification': baseline['obstruction_order'],
                        'different_particular_native_answers': [list(x) for x in sorted(particular_answers)],
                        'entire_native_answer_family_unchanged': True})
    return {'results': results,
            'total_bijections_examined': sum(r['bijections_examined'] for r in results),
            'total_affine_systems_checked': sum(r['affine_identifications'] for r in results),
            'proof': 'The modulus p is determined by |W|=p^k. Slack columns are -p I, so p[b]=0. Exact native solvability gives order1 on YES and prime orderp on NO. This does not assert canonical identification of arbitrary cokernel modules.',
            'qualification': 'Equivalent satisfiability predicates alone do not make arbitrary integer encoding cokernel orders intrinsic. A third frontend needs a native additive-defect theorem or must label the order as encoding-dependent.'}


def subsystem(c, comparisons):
    rows = [i for block in c['row_blocks'] if block['comparison'] in comparisons for i in block['rows']]
    cert = solve_integer([c['matrix'][i] for i in rows], [c['rhs'][i] for i in rows], c['nvars'])
    check_integer([c['matrix'][i] for i in rows], [c['rhs'][i] for i in rows], cert, c['nvars'])
    return rows, cert


def write_fresh_graph(destination):
    base = single_edge_graph()
    framed = copy.deepcopy(base)
    framed['name'] += '_with_label_frame'
    framed['compatibility']['mode'] = 'identity_frame'
    records = []
    for source in (base, framed):
        c = compile_source(source)
        cert = solve_integer(c['matrix'], c['rhs'], c['nvars'])
        checked = check_decision(source, c, cert)
        transcript = {'source': source['name'], 'complete_native_tuple_count': len(c['witnesses']),
                      'required_comparisons': [native_comparison(source, c, i) for i in range(len(c['comparisons']))],
                      'checked': checked}
        if c['generator_comparisons']:
            individual = []
            for index in c['generator_comparisons']:
                rows, local = subsystem(c, [index])
                individual.append({'comparison': index, 'native_images': native_comparison(source, c, index),
                                   'verdict': local['verdict'],
                                   'allowed_native_tuples': decode_solution_family(source, c, local)['tuples']})
            rows, joined = subsystem(c, c['generator_comparisons'])
            transcript['individually_satisfiable_comparisons'] = individual
            transcript['combined'] = {'verdict': joined['verdict'], 'rows': rows,
                                      'obstruction_order': joined['obstruction_order'],
                                      'obstruction': joined.get('obstruction')}
            cuts = minimum_block_repairs(c['matrix'], c['rhs'], c['row_blocks'], c['nvars'])
            transcript['minimum_comparison_release'] = check_repairs(c['matrix'], c['rhs'], c['row_blocks'], cuts, c['nvars'])
            transcript['release_readings'] = [{'removed': repair['removed'],
                                              'all_allowed_native_tuples': decode_solution_family(source, c, repair['integer_certificate'])['tuples']}
                                             for repair in cuts['repairs']]
        else:
            alternate_frame = copy.deepcopy(source)
            alternate_frame['tokens'].reverse()
            ac = compile_source(alternate_frame)
            alternate = solve_integer(ac['matrix'], ac['rhs'], ac['nvars'])
            transcript['same_underlying_graph_different_retained_frame'] = {
                'first_frame': source['tokens'],
                'first_answer': checked['native_witness']['tuple'],
                'second_frame': alternate_frame['tokens'],
                'second_answer': decode_solution(alternate_frame, ac, alternate['solution'])['tuple'],
                'promise_changed': 'The retained frame is an additional input; only identity comparisons are required.'}
        (destination/f"{source['name']}.source.json").write_text(json.dumps(source, indent=2)+'\n')
        (destination/f"{source['name']}.certificate.json").write_text(json.dumps({'compiled': c, 'linear_certificate': cert, 'checked': checked}, indent=2)+'\n')
        (destination/f"{source['name']}.transcript.json").write_text(json.dumps(transcript, indent=2)+'\n')
        records.append({'name': source['name'], 'verdict': cert['verdict'], 'obstruction_order': cert['obstruction_order'],
                        'native_complete_tuples': len(c['witnesses']), 'rows': len(c['rhs']),
                        'comparisons': len(c['comparisons'])})
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', nargs='?', default='fresh_discrete')
    args = parser.parse_args()
    destination = Path(args.destination)
    destination.mkdir(parents=True, exist_ok=True)
    fresh = write_fresh_graph(destination)
    audit = chart_audit()
    (destination/'chart_invariance_audit.json').write_text(json.dumps(audit, indent=2)+'\n')
    print(json.dumps({'fresh': fresh, 'chart_bijections': audit['total_bijections_examined'],
                      'affine_systems_checked': audit['total_affine_systems_checked']}, indent=2))


if __name__ == '__main__':
    main()
