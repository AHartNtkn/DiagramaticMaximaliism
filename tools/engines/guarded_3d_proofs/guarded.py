"""Guard syntax, guarded proof obligations, and semantic support enumeration.

This module defines mathematics only. It does not perform constructor search.
The producer and checker may share it as part of their explicitly stated
trusted semantic/arithmetic kernel.
"""
from copy import copy
from itertools import product

from geometry import AND, OR, NOT, implies, keys, require, exact_data
from model import (TaintError, Oracle, subsets, minimal_sets, read_dag,
                   verify_outputs, check_context)


def restrict(problem, guard):
    result = copy(problem)
    result.domain = AND(problem.domain, guard)
    return result


def read_guard(problem, raw):
    """A guard is a union of complete Boolean atom-pattern classes."""
    try:
        exact_data(raw)
        keys(raw, ('cells',))
        require(isinstance(raw['cells'], list), 'guard cells must be a list')
        atoms = tuple(problem.guards.values())
        signatures = []
        for row in raw['cells']:
            require(isinstance(row, list) and len(row) == len(atoms), 'guard pattern width')
            require(all(type(x) is bool for x in row), 'guard patterns use Boolean literals only')
            require(tuple(row) not in signatures, 'duplicate guard pattern')
            signatures.append(tuple(row))
        return OR(*(AND(*(atom if bit else NOT(atom)
                          for atom, bit in zip(atoms, row))) for row in signatures))
    except (ValueError, KeyError, TypeError) as exc:
        raise TaintError('guard is not a union of declared premise-only atom patterns: ' + str(exc)) from exc


def atom_cells(problem, subset=None, oracle=None):
    oracle = oracle or Oracle()
    subset = problem.active if subset is None else subset
    result = []
    for bits in product((False, True), repeat=len(problem.guards)):
        raw = {'cells': [list(bits)]}
        formula = read_guard(problem, raw)
        decision = oracle.valid(AND(problem.base(subset), formula))
        if decision['satisfiable']:
            result.append((raw, formula))
    return result


def parse_cover(problem, cover):
    require(isinstance(cover, list) and 0 <= len(cover) <= problem.max_branches,
            'cover size is outside branch budget')
    parsed = []
    for branch in cover:
        keys(branch, ('guard', 'dag'))
        parsed.append((read_guard(problem, branch['guard']), read_dag(problem, branch['dag'])))
    return parsed


def check_cover(problem, cover, subset=None, oracle=None):
    oracle = oracle or Oracle()
    subset = problem.active if subset is None else tuple(subset)
    parsed = parse_cover(problem, cover)
    base = problem.base(subset)
    premise = check_context(problem, problem.context, subset, oracle, predicate=True)
    coverage = oracle.valid(implies(base, OR(*(g for g, _ in parsed))))
    pair_checks = []
    for i, (left, _) in enumerate(parsed):
        for j in range(i):
            pair_checks.append(oracle.valid(implies(base, NOT(AND(left, parsed[j][0])))))
    branches = []
    for guard, outputs in parsed:
        local = restrict(problem, guard)
        result = verify_outputs(local, outputs, subset, oracle)
        result['feasible'] = oracle.valid(local.base(subset))['satisfiable']
        branches.append(result)
    return {'valid': premise['valid'] and coverage['valid']
                     and all(x['valid'] for x in pair_checks)
                     and all(x['valid'] for x in branches),
            'premises_total': premise['total'], 'coverage': coverage,
            'disjointness': pair_checks, 'branches': branches}


def cover_supports(problem, cover, oracle=None):
    """Re-evaluate all obligations under every optional ambient axiom subset."""
    oracle = oracle or Oracle()
    parsed = parse_cover(problem, cover)
    global_rows, local_rows = [], [[] for _ in parsed]
    for subset in subsets(problem.axiom_names):
        checked = check_cover(problem, cover, subset, oracle)
        consistent = oracle.valid(problem.base(subset))['satisfiable']
        global_rows.append({'axioms':list(subset), 'valid':checked['valid'], 'consistent':consistent})
        for i, branch in enumerate(checked['branches']):
            local_rows[i].append({'axioms':list(subset), 'valid':branch['valid'],
                                  'consistent':branch['feasible']})

    def summarize(rows):
        return {'table': rows,
                'minimal':minimal_sets([r['axioms'] for r in rows if r['valid']]),
                'minimal_consistent':minimal_sets([r['axioms'] for r in rows
                                                   if r['valid'] and r['consistent']])}
    return {'scope':'fixed-cover-totality-coverage-disjointness-and-conclusion',
            'global':summarize(global_rows),
            'branches':[summarize(rows) for rows in local_rows]}
