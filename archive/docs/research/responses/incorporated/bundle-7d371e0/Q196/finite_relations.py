#!/usr/bin/env python3
"""Exact finite decision-relation checks; independent of any native subject."""
from itertools import combinations, product


def powerset(values):
    values=tuple(values)
    for k in range(len(values)+1):
        yield from combinations(values,k)


def projection(relation, coordinates):
    return frozenset(tuple(row[j] for j in coordinates) for row in relation)


def projected_join(relation, domains, basis):
    tests=[(tuple(s),projection(relation,s)) for s in basis]
    return frozenset(row for row in product(*domains)
                     if all(tuple(row[j] for j in s) in table for s,table in tests))


def minimum_obstructions(relation, row):
    if row in relation:
        return []
    for k in range(len(row)+1):
        found=[s for s in combinations(range(len(row)),k)
               if tuple(row[j] for j in s) not in projection(relation,s)]
        if found:
            return found
    raise AssertionError("The full tuple must refute an infeasible tuple")


def relation_comparison(left, right):
    only_left=sorted(left-right)
    only_right=sorted(right-left)
    classification=("equal" if not only_left and not only_right else
                    "left_strict_subset" if not only_left else
                    "right_strict_subset" if not only_right else "incomparable")
    return {"classification":classification,"left_implies_right":not only_left,
            "right_implies_left":not only_right,
            "left_only":only_left,"right_only":only_right}


def mask_to_row(mask, n):
    return tuple(int(bool(mask&(1<<j))) for j in range(n))


def subset_masks(mask):
    sub=mask
    while True:
        yield sub
        if sub==0:
            break
        sub=(sub-1)&mask


def minimal_nonfaces(feasible, n):
    bad=set(range(1<<n))-set(feasible)
    return sorted(q for q in bad if all((q^(1<<j)) in feasible
                  for j in range(n) if q&(1<<j)))


def minimum_clause_bases(feasible, n):
    """Unit cost per displayed exact clause; no psychometric cost claim.

    Candidate clauses are the derived maximum load and each inclusion-minimal
    forbidden request. Find every minimum-cardinality exact cover of the
    infeasible requests. All candidates are checked as native consequences.
    """
    universe=set(range(1<<n))
    feasible=set(feasible)
    if not feasible<=universe or any(sub not in feasible for q in feasible for sub in subset_masks(q)):
        raise ValueError("Display clauses require a downward-closed Boolean request family.")
    bad=universe-feasible
    maximum=max((q.bit_count() for q in feasible),default=-1)
    clauses=[{"kind":"capacity","bound":maximum,
              "rejects":sorted(q for q in universe if q.bit_count()>maximum)}]
    clauses += [{"kind":"forbidden_subset","mask":q,
                 "rejects":sorted(t for t in universe if t&q==q)}
                for q in minimal_nonfaces(feasible,n)]
    clauses=[c for c in clauses if c["rejects"]]
    for c in clauses:
        assert set(c["rejects"])<=bad
    for k in range(len(clauses)+1):
        bases=[]
        for ids in combinations(range(len(clauses)),k):
            covered=set().union(*(set(clauses[j]["rejects"]) for j in ids)) if ids else set()
            if covered==bad:
                bases.append(list(ids))
        if bases:
            return {"candidate_clauses":clauses,"minimum_clause_count":k,"all_minimum_bases":bases}
    raise AssertionError("Minimal forbidden requests must characterize a downward-closed family")


def optimum_observations(world_ids, decisions, observations):
    """All minimax first tests and a complete exact contingent decision tree.

    observations maps test names to a dictionary of world_id -> exact label.
    Labels must be hashable. All tests cost one observation. There is no prior
    probability on the possible worlds.
    """
    world_ids=tuple(world_ids)
    if not world_ids:
        raise ValueError("An empty interpretation family does not warrant a decision.")
    memo={}
    def visit(ids):
        ids=tuple(sorted(ids))
        if ids in memo:
            return memo[ids]
        values={decisions[i] for i in ids}
        if len(values)<=1:
            out={"cost":0,"world_ids":list(ids),"decision":next(iter(values),None),"optimal_tests":[]}
            memo[ids]=out
            return out
        choices=[]
        for name,answers in observations.items():
            blocks={}
            for i in ids:
                blocks.setdefault(answers[i],[]).append(i)
            if len(blocks)==1:
                continue
            branches=[{"answer":list(answer) if isinstance(answer,tuple) else answer,
                       "continuation":visit(block)} for answer,block in sorted(blocks.items())]
            if any(b["continuation"]["cost"] is None for b in branches):
                continue
            choices.append({"test":name,"cost":1+max(b["continuation"]["cost"] for b in branches),"branches":branches})
        if not choices:
            out={"cost":None,"world_ids":list(ids),"optimal_tests":[],
                 "obstruction":"Available observations cannot distinguish different required decisions."}
        else:
            best=min(c["cost"] for c in choices)
            out={"cost":best,"world_ids":list(ids),"optimal_tests":[c for c in choices if c["cost"]==best]}
        memo[ids]=out
        return out
    return {"plan":visit(world_ids),"decision_states_solved":len(memo)}
