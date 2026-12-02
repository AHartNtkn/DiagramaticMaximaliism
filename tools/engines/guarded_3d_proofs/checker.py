"""Independently check a Q107 proof, finite exhaustion, or obstruction."""
import argparse
from itertools import combinations, product
import json
from pathlib import Path
import sys

from geometry import AND, OR, NOT, SORT_COORDS, exact_data, implies, keys, require
from guarded import atom_cells, read_guard
from incidence_models import verify_countermodel
from model import (Budget, Exhausted, Oracle, Problem, Term, TaintError, evaluate_outputs,
                   minimal_sets, read_dag, read_json, subsets)


def total(ctx, base, oracle):
    """Check every partial operation under only the roots available at that step."""
    return all(oracle.valid(implies(AND(base, ctx.graph(ob['roots_before'])),
                                    ob['formula']))['valid'] for ob in ctx.obligations)


def correct(ctx, goal, base, oracle):
    return (total(ctx, base, oracle) and
            oracle.valid(implies(AND(base, ctx.graph()), goal))['valid'])


def support_summary(rows):
    valid = [row['axioms'] for row in rows if row['valid']]
    consistent = [row['axioms'] for row in rows if row['valid'] and row['consistent']]
    return {'table': rows, 'minimal': minimal_sets(valid),
            'minimal_consistent': minimal_sets(consistent)}


def verify_positive(problem, branches, supplied_supports, oracle):
    require(isinstance(branches, list) and len(branches) <= problem.max_branches,
            'cover exceeds branch budget or is not a list')
    parsed = []
    for branch in branches:
        keys(branch, ('guard', 'dag'))
        guard = read_guard(problem, branch['guard'])
        outputs = read_dag(problem, branch['dag'])
        ctx, _ = evaluate_outputs(problem, outputs)
        parsed.append((guard, ctx, ctx.predicate(problem.raw_predicate)))

    coverage = OR(*(guard for guard, _, _ in parsed))
    disjoint = AND(*(NOT(AND(left[0], right[0])) for left, right in combinations(parsed, 2)))
    global_rows, branch_rows = [], [[] for _ in parsed]
    for subset in subsets(problem.axiom_names):
        base = problem.base(subset)
        feasible = oracle.valid(base)['satisfiable']
        warranted = (total(problem.context, base, oracle) and
                     oracle.valid(implies(base, AND(coverage, disjoint)))['valid'])
        active = frozenset(subset) == frozenset(problem.active)
        if active and not feasible:
            require(not branches, 'an empty active domain has the empty cover')
        for index, (guard, ctx, goal) in enumerate(parsed):
            local = AND(base, guard)
            branch_feasible = oracle.valid(local)['satisfiable']
            if active:
                require(branch_feasible, 'active proof branch has no legal instance')
            proves = correct(ctx, goal, local, oracle)
            warranted = warranted and proves
            branch_rows[index].append({'axioms': list(subset), 'valid': proves,
                                       'consistent': branch_feasible})
        if active:
            require(warranted, 'active cover fails premise totality, coverage, disjointness, '
                               'DAG totality or conclusion')
        global_rows.append({'axioms': list(subset), 'valid': warranted, 'consistent': feasible})

    supports = {'scope': 'fixed-cover-totality-coverage-disjointness-and-conclusion',
                'global': support_summary(global_rows),
                'branches': [support_summary(rows) for rows in branch_rows]}
    # JSON comparison distinguishes the Boolean true from the integer 1.
    require(json.dumps(supplied_supports, sort_keys=True) == json.dumps(supports, sort_keys=True),
            'fixed-cover or branch-local support table or antichain disagrees with reconstruction')


def all_terms(problem, budget):
    """Enumerate raw typed syntax by depth; no producer catalogue or pruning."""
    terms = {sort: [] for sort in SORT_COORDS}
    for name, value in problem.context.premises.items():
        budget.tick()
        terms[value.sort].append(Term('premise', (), name))
    for depth in range(1, problem.max_depth + 1):
        additions = {sort: [] for sort in SORT_COORDS}
        for op, inputs, result, option in problem.variants():
            for args in product(*(terms[sort] for sort in inputs)):
                if max(term.depth for term in args) == depth - 1:
                    budget.tick()
                    additions[result].append(Term(op, args, option))
        if not any(additions.values()):
            break
        for sort in terms:
            terms[sort].extend(additions[sort])
    return terms


def verify_finite_negative(problem, budget, oracle):
    """Test all output tuples and all set unions up to the branch bound."""
    base = problem.base()
    cells = [AND(base, guard) for _, guard in atom_cells(problem, oracle=oracle)]
    require(cells, 'the empty cover proves the claim on an empty active domain')
    terms = all_terms(problem, budget)
    # Each row denotes whole feasible guard atoms on which this complete
    # output tuple is total and warrants the conclusion. Any subset of a row
    # is expressible as a union of atoms. Covering rows can be made disjoint
    # by assigning each atom to the first selected row on which it is valid.
    full = (1 << len(cells)) - 1
    min_branches = {0: 0}
    seen = set()
    names = [name for name, _ in problem.binders]
    for chosen in product(*(terms[sort] for _, sort in problem.binders)):
        budget.tick()
        ctx, _ = evaluate_outputs(problem, dict(zip(names, chosen)))
        goal = ctx.predicate(problem.raw_predicate)
        row = sum(1 << i for i, local in enumerate(cells) if correct(ctx, goal, local, oracle))
        if not row or row in seen:
            continue
        seen.add(row)
        for covered, size in list(min_branches.items()):
            if size >= problem.max_branches:
                continue
            budget.tick()
            union = covered | row
            require(union != full, 'a permitted guarded proof exists within the declared bounds')
            if size + 1 < min_branches.get(union, problem.max_branches + 1):
                min_branches[union] = size + 1


def verify(certificate, budget=None):
    """Return True only after verification, or raise ValueError with the reason."""
    try:
        exact_data(certificate)
        require(isinstance(certificate, dict) and
                certificate.get('version') == 'Q107-certificate/1', 'unknown certificate version')
        status = certificate.get('status')
        common = ('version', 'status', 'input')
        optional = ('search',)
        steps = Budget(budget)
        spec = certificate['input']
        if status == 'COUNTERMODEL':
            keys(certificate, common + ('model', 'assignment'), optional)
            verify_countermodel(spec, certificate['model'], certificate['assignment'])
        elif status == 'PROVED':
            keys(certificate, common + ('cover', 'supports'), optional)
            verify_positive(Problem(spec), certificate['cover'], certificate['supports'], Oracle())
        elif status == 'NO_COVER_WITHIN_BUDGET':
            keys(certificate, common, optional)
            verify_finite_negative(Problem(spec), steps, Oracle())
        elif status == 'OBSTRUCTED':
            from obstructions import verify_obstruction
            keys(certificate, common + ('obstruction',), optional)
            require(verify_obstruction(Problem(spec), certificate['obstruction']) is True,
                    'obstruction verifier did not validate the supplied record')
        elif status == 'REJECTED_GUARD_LEAKAGE':
            keys(certificate, common + ('reason',), optional + ('candidate',))
            rejected = False
            try:
                problem = Problem(spec)
                if 'candidate' in certificate:
                    candidate = certificate['candidate']
                    require(isinstance(candidate,list),'candidate cover must be a list')
                    for branch in candidate:
                        keys(branch,('guard','dag'))
                        read_guard(problem,branch['guard'])
                        read_dag(problem,branch['dag'])
            except TaintError:
                rejected = True
            require(rejected,'no forbidden guard or construction channel was found')
        else:
            raise ValueError('status has no certifiable mathematical conclusion: ' + str(status))
        return True
    except Exhausted as exc:
        raise ValueError('independent verification inconclusive: ' + str(exc)) from exc
    except (KeyError, TypeError, IndexError, ZeroDivisionError) as exc:
        raise ValueError('invalid certificate: ' + str(exc)) from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate', nargs='?', help='certificate JSON (stdin when omitted)')
    parser.add_argument('--budget', type=int, help='maximum independent finite-enumeration steps')
    args = parser.parse_args(argv)
    try:
        source = Path(args.certificate).read_text(encoding='utf-8') if args.certificate else sys.stdin.read()
        verify(read_json(source), args.budget)
    except (OSError, ValueError) as exc:
        print('REJECTED', str(exc))
        return 1
    print('VERIFIED')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
