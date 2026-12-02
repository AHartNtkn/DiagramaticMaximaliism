#!/usr/bin/env python3
"""Exact finite-policy synthesis of guarded and dimension-lifted proof DAGs.

The claim tests generated terms; it supplies no construction data. Finite
exhaustion is distinct from the separate unbounded obstruction recognizers.
"""
import argparse
from itertools import product
import json
from pathlib import Path
import signal
import sys

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from geometry import SORT_COORDS, require, exact_data
from model import (Problem, Oracle, Term, Budget, Exhausted, TaintError,
                   InvalidConstruction, evaluate_outputs, semantic_key,
                   verify_outputs, local_predicate, serialize_dag, read_json,
                   check_context)
from guarded import atom_cells, restrict, check_cover, cover_supports
from obstructions import discover


def catalogue(problem, budget, stats):
    pools = {sort:[] for sort in SORT_COORDS}
    seen = set()

    def accept(term):
        budget.tick()
        stats['generated'] += 1
        ctx, unused = evaluate_outputs(problem, {'@candidate':term})
        key = semantic_key(ctx, ctx.bindings['@candidate'])
        if key in seen:
            stats['equivalent_terms'] += 1
            return False
        seen.add(key)
        stats['retained'] += 1
        return True

    for name, value in problem.context.premises.items():
        term = Term('premise', (), name)
        if accept(term):
            pools[value.sort].append(term)
            yield term, value.sort
    for depth in range(1, problem.max_depth+1):
        previous = {sort:tuple(terms) for sort,terms in pools.items()}
        fresh = {sort:[] for sort in pools}
        for op, inputs, output, option in problem.variants():
            for args in product(*(previous[sort] for sort in inputs)):
                if max(t.depth for t in args) != depth-1:
                    continue
                term = Term(op,args,option)
                if accept(term):
                    fresh[output].append(term)
                    yield term,output
        for sort in pools:
            pools[sort].extend(fresh[sort])


def select_masks(candidates, full, limit):
    best = {0:[]}
    for mask in candidates:
        for covered, choice in tuple(best.items()):
            combined = covered | mask
            proposal = choice+[mask]
            if len(proposal) <= limit and (combined not in best or len(proposal) < len(best[combined])):
                best[combined] = proposal
        if full in best:
            return best[full]
    return None


def make_cover(cells, selected):
    assigned = 0
    cover = []
    for mask, outputs in selected:
        novel = mask & ~assigned
        if novel:
            signatures = [cells[i][0]['cells'][0] for i in range(len(cells)) if novel & (1<<i)]
            cover.append({'guard':{'cells':signatures},'dag':serialize_dag(outputs)})
            assigned |= novel
    return cover


def search(problem, budget, oracle):
    stats = {'complete':False,'generated':0,'retained':0,'equivalent_terms':0,'checks':0}
    cells = atom_cells(problem, oracle=oracle)
    if not cells:
        stats['complete'] = True
        return [], stats
    full = (1<<len(cells))-1
    locals_ = [restrict(problem, f) for unused,f in cells]
    candidates, first = {}, {}
    checked_assignments = set()

    def inspect(outputs, possible=full):
        signature = tuple(outputs.items())
        if signature in checked_assignments:
            return None
        checked_assignments.add(signature)
        mask = 0
        for i,local in enumerate(locals_):
            if possible & (1<<i):
                budget.tick()
                stats['checks'] += 1
                if verify_outputs(local,outputs,problem.active,oracle)['valid']:
                    mask |= 1<<i
                    first.setdefault(i,outputs)
        if mask:
            candidates.setdefault(mask,outputs)
        # Preserve useful branch-local witnesses when the atom partition fits.
        # Minimum branch count is not an output promise.
        if len(cells) <= problem.max_branches and len(first) == len(cells):
            return make_cover(cells,[(1<<i,first[i]) for i in range(len(cells))])
        selected = select_masks(candidates,full,problem.max_branches)
        if selected is not None:
            return make_cover(cells,[(mask,candidates[mask]) for mask in selected])
        return None

    if not problem.binders:
        result = inspect({})
        stats['complete'] = True
        return result,stats
    matches = {name:[] for name,unused in problem.binders}
    predicates = {name:local_predicate(problem,name) for name,unused in problem.binders}
    for term,sort in catalogue(problem,budget,stats):
        changed = False
        for name,target in problem.binders:
            if target != sort:
                continue
            mask = 0
            for i,local in enumerate(locals_):
                budget.tick()
                stats['checks'] += 1
                if verify_outputs(local,{name:term},problem.active,oracle,predicates[name])['valid']:
                    mask |= 1<<i
            if mask:
                matches[name].append((term,mask))
                changed = True
        if not changed or not all(matches.values()):
            continue
        names = [name for name,unused in problem.binders]
        for row in product(*(matches[name] for name in names)):
            if not any(candidate == term for candidate,unused in row):
                continue
            possible = full
            for unused,mask in row:
                possible &= mask
            if not possible:
                continue
            output = dict(zip(names,(candidate for candidate,unused in row)))
            result = inspect(output,possible)
            if result is not None:
                return result,stats
    stats['complete'] = True
    stats['guard_cells'] = len(cells)
    stats['output_assignments_checked'] = len(checked_assignments)
    return None,stats


def envelope(spec,status,**fields):
    return dict(version='Q107-certificate/1',input=spec,status=status,**fields)


def proved(problem,cover,stats):
    oracle = Oracle()
    checked = check_cover(problem,cover,oracle=oracle)
    require(checked['valid'],'internal synthesis result failed semantic verification')
    supports = cover_supports(problem,cover,oracle)
    return envelope(problem.spec,'PROVED',cover=cover,supports=supports,search=stats)


def solve(spec,budget=None):
    resource = Budget(budget)
    try:
        problem = Problem(spec)
        oracle = Oracle()
        premise = check_context(problem,problem.context,problem.active,oracle,predicate=True)
        if not premise['total']:
            return envelope(spec,'REJECTED_NON_TOTAL_PREMISES',reason='premise signature is not total on legal domain',evidence=premise)
        obstruction = discover(problem)
        if obstruction is not None:
            return envelope(spec,'OBSTRUCTED',obstruction=obstruction)
        cover,stats = search(problem,resource,oracle)
        if cover is not None:
            return proved(problem,cover,stats)
        return envelope(spec,'NO_COVER_WITHIN_BUDGET',search=stats)
    except TaintError as exc:
        return envelope(spec,'REJECTED_GUARD_LEAKAGE',reason=str(exc))
    except (Exhausted,MemoryError,RecursionError) as exc:
        return envelope(spec,'INCONCLUSIVE',reason=type(exc).__name__+': '+str(exc),
                        search={'complete':False},work_units=resource.used)


def audit(spec,cover):
    try:
        problem = Problem(spec)
        result = check_cover(problem,cover)
        if result['valid']:
            feasible = Oracle().valid(problem.base())['satisfiable']
            require(not cover if not feasible else all(row['feasible'] for row in result['branches']),
                    'canonical covers have no infeasible active branch and use the empty cover on an empty domain')
            return proved(problem,cover,{'complete':False,'mode':'supplied-DAG-audit'})
        return envelope(spec,'REJECTED_MATHEMATICAL',candidate=cover,evidence=result)
    except TaintError as exc:
        return envelope(spec,'REJECTED_GUARD_LEAKAGE',candidate=cover,reason=str(exc))
    except (InvalidConstruction,ValueError,KeyError,TypeError) as exc:
        return envelope(spec,'REJECTED_INVALID_CONSTRUCTION',candidate=cover,reason=str(exc))


def countermodel(spec,model,assignment):
    from incidence_models import verify_countermodel
    exact_data(spec)
    exact_data(model)
    exact_data(assignment)
    verify_countermodel(spec,model,assignment)
    return envelope(spec,'COUNTERMODEL',model=model,assignment=assignment)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request')
    parser.add_argument('-o','--output')
    parser.add_argument('--audit',help='JSON array of guarded candidate DAGs')
    parser.add_argument('--countermodel',help='JSON record with model and assignment')
    parser.add_argument('--budget',type=int)
    parser.add_argument('--seconds',type=int,default=0)
    args = parser.parse_args(argv)
    require(not(args.audit and args.countermodel),'audit and countermodel are mutually exclusive')
    spec = read_json(Path(args.request).read_text())
    def interrupted(unused_signal,unused_frame):
        raise Exhausted('declared integer-second time limit exhausted')
    if args.seconds:
        require(args.seconds>0 and hasattr(signal,'SIGALRM'),'positive POSIX seconds required')
        signal.signal(signal.SIGALRM,interrupted)
        signal.alarm(args.seconds)
    try:
        if args.audit:
            result = audit(spec,read_json(Path(args.audit).read_text()))
        elif args.countermodel:
            candidate = read_json(Path(args.countermodel).read_text())
            result = countermodel(spec,candidate['model'],candidate['assignment'])
        else:
            result = solve(spec,args.budget)
    except (Exhausted,MemoryError,RecursionError) as exc:
        result = envelope(spec,'INCONCLUSIVE',reason=type(exc).__name__+': '+str(exc))
    finally:
        if args.seconds:
            signal.alarm(0)
    data = json.dumps(result,indent=2)+'\n'
    if args.output:
        Path(args.output).write_text(data)
    else:
        print(data,end='')
    return 0 if result['status'] in ('PROVED','OBSTRUCTED','COUNTERMODEL','NO_COVER_WITHIN_BUDGET') else 1


if __name__ == '__main__':
    raise SystemExit(main())
