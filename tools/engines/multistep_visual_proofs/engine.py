#!/usr/bin/env python3
"""Claim-only finite-policy synthesis of typed premise-driven geometric DAGs.

Usage: python engine.py request.json -o certificate.json
       python engine.py request.json --audit candidate.json -o audit.json
No constructor reads the claim. The claim is used only to check generated terms.
"""
import argparse
from itertools import product
import json
from pathlib import Path
import signal
import sys

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from geometry import Context
from model import (Budget, Exhausted, InvalidConstruction, Oracle, Problem, TaintError, Term,
                   check_context, claim_truth, evaluate_outputs, fixed_supports, local_predicate,
                   minimal_sets, read_dag, read_json, semantic_key, serialize_dag, truth_supports,
                   verify_outputs)


def catalogue(problem, budget, stats):
    """Generate the bounded term algebra modulo a proved semantic congruence.

    All constants and selectors come from the policy. Same-key merging retains
    complete root equations and every original definedness obligation, not only
    simplified coordinates. A smaller-depth representative is always retained.
    """
    pools = {sort: [] for sort in ('Point', 'Line', 'Circle', 'Conic')}
    equivalences = set()

    def accept(term, sort):
        budget.tick()
        stats['generated'] += 1
        ctx, unused = evaluate_outputs(problem, {'@candidate': term})
        key = semantic_key(ctx, ctx.bindings['@candidate'])
        if key in equivalences:
            stats['equivalent_terms'] += 1
            return False
        equivalences.add(key)
        stats['retained'] += 1
        return True

    for name, value in problem.context.premises.items():
        term = Term('premise', (), name)
        if accept(term, value.sort):
            pools[value.sort].append(term)
            yield term, value.sort
    for depth in range(1, problem.max_depth + 1):
        previous = {sort: tuple(values) for sort, values in pools.items()}
        new = {sort: [] for sort in pools}
        for op, inputs, output, option in problem.variants():
            for args in product(*(previous[sort] for sort in inputs)):
                if max(a.depth for a in args) != depth - 1:
                    continue
                term = Term(op, args, option)
                if accept(term, output):
                    new[output].append(term)
                    yield term, output
        for sort in pools:
            pools[sort].extend(new[sort])


def search(problem, budget, oracle):
    stats = {'complete': False, 'generated': 0, 'retained': 0,
             'equivalent_terms': 0, 'checks': 0}
    matches = {name: [] for name, sort in problem.binders}
    if not problem.binders:
        budget.tick()
        stats['checks'] += 1
        result = verify_outputs(problem, {}, problem.active, oracle)
        stats['complete'] = True
        return ({} if result['valid'] else None), stats
    local = {name: local_predicate(problem, name) for name, sort in problem.binders}
    try:
        for term, sort in catalogue(problem, budget, stats):
            changed = False
            for name, target_sort in problem.binders:
                if sort != target_sort:
                    continue
                budget.tick()
                stats['checks'] += 1
                test = verify_outputs(problem, {name: term}, problem.active, oracle, local[name])
                if test['valid']:
                    matches[name].append(term)
                    changed = True
            if not changed or not all(matches.values()):
                continue
            names = [name for name, unused in problem.binders]
            for assignment in product(*(matches[name] for name in names)):
                if term not in assignment:
                    continue
                budget.tick()
                stats['checks'] += 1
                outputs = dict(zip(names, assignment))
                test = verify_outputs(problem, outputs, problem.active, oracle)
                if test['valid']:
                    return outputs, stats
        stats['complete'] = True
        return None, stats
    except Exhausted as exc:
        exc.stats = stats
        raise


def policy_supports(problem, outputs, fixed, semantic, budget):
    fixed_rows = {frozenset(row['axioms']): row for row in fixed['table']}
    rows = []
    for truth in semantic['table']:
        subset = truth['axioms']
        same = fixed_rows[frozenset(subset)]
        row = {'axioms': subset, 'consistent': same['consistent']}
        if same['valid']:
            row.update({'valid': True, 'basis': 'emitted-dag'})
        elif not truth['valid']:
            row.update({'valid': False, 'basis': 'false-claim',
                        'counterexample': truth['decision']['counterexample']})
        else:
            restricted = Problem(dict(problem.spec, active_axioms=list(subset)))
            alternative, report = search(restricted, budget, Oracle())
            if alternative is None:
                row.update({'valid': False, 'basis': 'exhaustive-search', 'search': report})
            else:
                row.update({'valid': True, 'basis': 'alternative-dag',
                            'dag': serialize_dag(alternative), 'search': report})
        rows.append(row)
    return {'scope': 'bounded-policy-construction-existence', 'complete': True, 'table': rows,
            'minimal': minimal_sets([r['axioms'] for r in rows if r['valid']]),
            'minimal_consistent': minimal_sets([r['axioms'] for r in rows if r['valid'] and r['consistent']])}


def success(problem, outputs, stats, oracle, budget=None):
    verification = verify_outputs(problem, outputs, problem.active, oracle)
    vacuous = not oracle.valid(problem.base(problem.active))['satisfiable']
    supports = fixed_supports(problem, outputs, oracle)
    claim_support = truth_supports(problem, oracle, outputs)
    policy_support = policy_supports(problem, outputs, supports, claim_support, budget or Budget())
    return {'version': 'Q104-certificate/1', 'input': problem.spec, 'status': 'PROVED',
            'proof': {'dag': serialize_dag(outputs), 'depth': verification['depth'], 'vacuous': vacuous,
                      'verification': verification, 'supports': supports},
            'claim_supports': claim_support, 'policy_supports': policy_support,
            'search': stats, 'queries': oracle.queries}


def inconclusive(spec, error, resource=None):
    reason = type(error).__name__ + (': ' + str(error) if str(error) else '')
    result = {'version': 'Q104-certificate/1', 'input': spec, 'status': 'INCONCLUSIVE',
              'reason': reason, 'search': getattr(error, 'stats', {'complete': False}), 'queries': []}
    if resource is not None:
        result['budget'] = {'limit': resource.limit, 'used': resource.used}
    return result


def solve(spec, budget=None):
    resource = Budget(budget)
    try:
        problem = Problem(spec)
        resource.tick()
        premise_evidence = Oracle(record=True)
        premise_check = check_context(problem, Context(spec), problem.active, premise_evidence, predicate=True)
        if not premise_check['total']:
            return {'version': 'Q104-certificate/1', 'input': spec, 'status': 'REJECTED_NON_TOTAL_PREMISES',
                    'premise_check': premise_check, 'search': {'complete': False, 'mode': 'premise-signature-audit'},
                    'queries': premise_evidence.queries}
        work = Oracle()
        outputs, stats = search(problem, resource, work)
        evidence = Oracle(record=True)
        if outputs is not None:
            return success(problem, outputs, stats, evidence, resource)
        full = claim_truth(problem, problem.axiom_names, evidence)
        reference_consistent = evidence.valid(problem.base(problem.axiom_names))['satisfiable']
        active_consistent = evidence.valid(problem.base(problem.active))['satisfiable']
        if not full['valid']:
            return {'version': 'Q104-certificate/1', 'input': spec, 'status': 'FALSE_CLAIM',
                    'truth': full, 'reference_consistent': reference_consistent,
                    'active_consistent': active_consistent, 'search': stats, 'queries': evidence.queries}
        active = full if set(problem.active) == set(problem.axiom_names) else claim_truth(problem, problem.active, evidence)
        status = 'NO_CONSTRUCTION_IN_POLICY' if active['valid'] else 'INSUFFICIENT_AMBIENT_AXIOMS'
        return {'version': 'Q104-certificate/1', 'input': spec, 'status': status,
                'truth': active, 'reference_truth': full, 'reference_consistent': reference_consistent,
                'active_consistent': active_consistent, 'search': stats, 'queries': evidence.queries}
    except (Exhausted, MemoryError, RecursionError) as exc:
        return inconclusive(spec, exc, resource)


def audit(spec, dag, budget=None):
    try:
        return _audit(spec, dag, budget)
    except (Exhausted, MemoryError, RecursionError) as exc:
        return inconclusive(spec, exc)


def _audit(spec, dag, budget=None):
    problem, evidence = Problem(spec), Oracle(record=True)
    try:
        outputs = read_dag(problem, dag)
    except TaintError as exc:
        return {'version': 'Q104-certificate/1', 'input': spec, 'status': 'REJECTED_POST_HOC_TAINT',
                'candidate': dag, 'reason': str(exc), 'queries': []}
    except InvalidConstruction as exc:
        return {'version': 'Q104-certificate/1', 'input': spec, 'status': 'REJECTED_INVALID_CONSTRUCTION',
                'candidate': dag, 'reason': str(exc), 'queries': []}
    premise_check = check_context(problem, Context(spec), problem.active, evidence, predicate=True)
    if not premise_check['total']:
        return {'version': 'Q104-certificate/1', 'input': spec, 'status': 'REJECTED_NON_TOTAL_PREMISES',
                'premise_check': premise_check, 'search': {'complete': False, 'mode': 'premise-signature-audit'},
                'queries': evidence.queries}
    checked = verify_outputs(problem, outputs, problem.active, evidence)
    if checked['valid']:
        resource = Budget(budget)
        try:
            return success(problem, outputs, {'complete': False, 'mode': 'candidate-audit'}, evidence, resource)
        except (Exhausted, MemoryError, RecursionError) as exc:
            return inconclusive(spec, exc, resource)
    return {'version': 'Q104-certificate/1', 'input': spec,
            'status': 'REJECTED_NON_TOTAL_CONSTRUCTION' if not checked['total'] else 'REJECTED_NATIVE_OBSERVATION',
            'candidate': dag, 'audit': checked, 'queries': evidence.queries}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request', help='claim-only JSON input')
    parser.add_argument('-o', '--output')
    parser.add_argument('--audit', help='audit an existing DAG instead of searching')
    parser.add_argument('--budget', type=int, default=None, help='maximum finite search work units')
    parser.add_argument('--seconds', type=int, default=0, help='integer POSIX alarm; interruption is INCONCLUSIVE')
    args = parser.parse_args(argv)
    try:
        spec = read_json(Path(args.request).read_text(encoding='utf-8'))
    except (ValueError, TypeError) as exc:
        print(json.dumps({'status': 'INVALID_INPUT', 'reason': str(exc)}), file=sys.stderr)
        return 2
    def interrupted(signum, frame):
        raise Exhausted('declared wall-clock limit exhausted')
    if args.seconds:
        if args.seconds < 0 or not hasattr(signal, 'SIGALRM'):
            parser.error('--seconds requires a nonnegative POSIX alarm interval')
        signal.signal(signal.SIGALRM, interrupted)
        signal.alarm(args.seconds)
    try:
        result = audit(spec, read_json(Path(args.audit).read_text(encoding='utf-8')), args.budget) if args.audit else solve(spec, args.budget)
    except (Exhausted, MemoryError, RecursionError) as exc:
        result = inconclusive(spec, exc)
    except (ValueError, TypeError, KeyError, ZeroDivisionError) as exc:
        print(json.dumps({'status': 'INVALID_INPUT', 'reason': str(exc)}), file=sys.stderr)
        return 2
    finally:
        if args.seconds and hasattr(signal, 'SIGALRM'):
            signal.alarm(0)
    text = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
    if args.output:
        Path(args.output).write_text(text, encoding='utf-8')
    else:
        sys.stdout.write(text)
    return 0 if result['status'] != 'INCONCLUSIVE' else 3


if __name__ == '__main__':
    raise SystemExit(main())
