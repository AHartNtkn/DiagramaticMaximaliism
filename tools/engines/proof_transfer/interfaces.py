#!/usr/bin/env python3
"""Complete finite discovery and audit of proof interfaces.

Searches unlabelled native switch coordinates, without given regions or cuts.
This is deliberately exponential.  It does not run on the large control by
default: that control has direct equality and conservation certificates.
"""
from __future__ import annotations

import itertools

import exchange as q


def projection(row, indices):
    return tuple(row[i] for i in indices)


def relation_for(spec):
    laws, disputed, _, _ = q.restricted(spec)
    relation = {h for h in itertools.product((0, 1), repeat=len(disputed))
                if not q.violations(laws, q.decode(spec, disputed, h))}
    return disputed, relation


def factorization(relation, left, right, boundary):
    """Certify original S = pi_(left,boundary) S join pi_(boundary,right) S."""
    lrel = {(projection(h, left), projection(h, boundary)) for h in relation}
    rrel = {(projection(h, boundary), projection(h, right)) for h in relation}
    actual = {(projection(h, left), projection(h, boundary), projection(h, right))
              for h in relation}
    joined = {(x, b, y) for x, b in lrel for c, y in rrel if b == c}
    bad = sorted(joined - actual)
    return {"lossless": not bad,
            "false_combination": bad[0] if bad else None,
            "left_relation": sorted(lrel), "right_relation": sorted(rrel)}


def audit_coarsening(left_relation, right_relation, classes):
    """classes maps each exact boundary tuple to a displayed mark.

    The external left/right choices remain distinguished; this is Theorem 3.
    A pair of q-matched witnesses is not a counterexample if another exact
    boundary assignment already completes that same external pair.
    """
    lrel = {(tuple(x), tuple(b)) for x, b in left_relation}
    rrel = {(tuple(b), tuple(y)) for b, y in right_relation}
    bounds = {b for _, b in lrel} | {b for b, _ in rrel}
    q.require(bounds <= set(classes), "missing boundary mark")
    actual = {(x, y) for x, b in lrel for c, y in rrel if b == c}
    matched = {(x, y) for x, b in lrel for c, y in rrel if classes[b] == classes[c]}
    bad = sorted(matched - actual)
    witness = None
    if bad:
        x, y = bad[0]
        witnesses = sorted((b, c) for xx, b in lrel for c, yy in rrel
                           if xx == x and yy == y and classes[b] == classes[c])
        witness = {"left_choice": x, "right_choice": y,
                   "unequal_boundary_witnesses": witnesses[0],
                   "left_possible_boundary": sorted(b for xx, b in lrel if xx == x),
                   "right_possible_boundary": sorted(b for b, yy in rrel if yy == y)}
    return {"exact": not bad, "actual_external_pairs": sorted(actual),
            "displayed_external_pairs": sorted(matched), "failure": witness}


def signature_partition(left_relation, contexts):
    """Coarsest exact one-way summary for a finite specified context class."""
    lrel = {(tuple(x), tuple(b)) for x, b in left_relation}
    contexts = [set(map(tuple, context)) for context in contexts]
    alternatives = sorted({x for x, _ in lrel})
    groups = {}
    for x in alternatives:
        residual = {b for xx, b in lrel if xx == x}
        signature = tuple(bool(residual & context) for context in contexts)
        groups.setdefault(signature, []).append(x)
    return [{"acceptance_signature": key, "local_choices": values}
            for key, values in sorted(groups.items())]


def discover(spec):
    """Enumerate all coordinate separators with nonempty left and right sides.

    For each lossless factorization, test forgetting each one boundary bit.
    Every proposed split is constructed from native facts, never name patterns.
    """
    disputed, relation = relation_for(spec)
    d = len(disputed)
    results = []
    for assignment in itertools.product(range(3), repeat=d):
        left = [i for i, a in enumerate(assignment) if a == 0]
        right = [i for i, a in enumerate(assignment) if a == 1]
        boundary = [i for i, a in enumerate(assignment) if a == 2]
        if not left or not right or left[0] > right[0]:
            continue
        f = factorization(relation, left, right, boundary)
        if not f["lossless"]:
            continue
        possible = {b for _, b in f["left_relation"]} | {b for b, _ in f["right_relation"]}
        drops = []
        for j, index in enumerate(boundary):
            classes = {b: b[:j] + b[j + 1:] for b in possible}
            drops.append({"forgotten_native_switch": disputed[index],
                          **audit_coarsening(f["left_relation"], f["right_relation"], classes)})
        results.append({"left_native_switches": [disputed[i] for i in left],
                        "right_native_switches": [disputed[i] for i in right],
                        "boundary_native_switches": [disputed[i] for i in boundary],
                        "lossless_factorization": f, "one_bit_forgetting": drops})
    return {"disputed": disputed,
            "legal_count": len(relation), "complete_separator_search": results,
            "scope": "all three-way coordinate partitions; both external sides nonempty; orientation counted once"}
