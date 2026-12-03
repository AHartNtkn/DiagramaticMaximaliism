#!/usr/bin/env python3
"""Check a monitor against an independently constructed suffix NFA.

The verifier explores the finite product, proving agreement on all words,
and checks source-level distinguishing words, proving minimum state count.
"""
import argparse
import itertools
import json
from collections import deque
from pathlib import Path

from display_json import read


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(spec, cert, budget=None):
    require(type(spec) is dict and {"alphabet", "forbidden"} <= spec.keys() <= {"alphabet", "forbidden", "state_budget"},
            "Specify alphabet, forbidden and optionally state_budget")
    alphabet, patterns = spec["alphabet"], spec["forbidden"]
    require(type(alphabet) is list and all(type(a) is str and len(a) == 1 for a in alphabet)
            and len(set(alphabet)) == len(alphabet), "invalid alphabet")
    require(type(patterns) is list and all(type(p) is str and all(a in alphabet for a in p) for p in patterns),
            "invalid forbidden words")
    if budget is not None:
        require(type(budget) is int and budget >= 0, "invalid budget")
    if "state_budget" in spec:
        supplied = spec["state_budget"]
        require(type(supplied) is int and supplied >= 0 and (budget is None or budget == supplied),
                "state_budget must be nonnegative and agree with the requested bound")
        budget = supplied
    require(type(cert) is dict and set(cert) == {"schema", "start", "transition", "accepting", "histories",
            "distinguishing_suffixes", "minimum_states"} and cert["schema"] == "dm.factor-monitor/1",
            "invalid monitor certificate")
    rows, accepts = cert["transition"], cert["accepting"]
    require(type(rows) is list and type(accepts) is list, "expected arrays of states and acceptance flags")
    n = len(rows)
    require(n > 0 and len(accepts) == n and all(type(a) is bool for a in accepts), "invalid states")
    require(all(type(row) is list and len(row) == len(alphabet) and all(type(t) is int and 0 <= t < n for t in row)
                for row in rows), "invalid transition table")
    start = cert["start"]
    require(type(start) is int and 0 <= start < n, "invalid start state")

    # Independently nondeterministically start a match at every character.
    # A pair (j,k) denotes a partial match of the first k letters of pattern j.
    def source_step(active, found, letter):
        after = set()
        new_found = found
        for j, p in enumerate(patterns):
            if p and p[0] == letter:
                if len(p) == 1:
                    new_found = True
                else:
                    after.add((j, 1))
        for j, k in active:
            if patterns[j][k] == letter:
                if k + 1 == len(patterns[j]):
                    new_found = True
                else:
                    after.add((j, k + 1))
        return frozenset(after), new_found

    beginning = (start, frozenset(), "" in patterns)
    work, visited = deque([beginning]), {beginning}
    while work:
        state, active, found = work.popleft()
        require(accepts[state] == (not found), "candidate disagrees with source language")
        for i, letter in enumerate(alphabet):
            after, result = source_step(active, found, letter)
            triple = (rows[state][i], after, result)
            if triple not in visited:
                visited.add(triple)
                work.append(triple)

    def run(word):
        s = start
        for a in word:
            require(a in alphabet, "history uses an unknown letter")
            s = rows[s][alphabet.index(a)]
        return s

    histories = cert["histories"]
    require(type(histories) is list and len(histories) == n and all(type(w) is str and run(w) == i for i, w in enumerate(histories)), "unreachable or misnamed state")
    pairs = set(itertools.combinations(range(n), 2))
    require(type(cert["distinguishing_suffixes"]) is list, "expected an array of distinguishing suffixes")
    for entry in cert["distinguishing_suffixes"]:
        require(type(entry) is list and len(entry) == 3, "invalid suffix certificate")
        i, j, suffix = entry
        require(type(i) is int and type(j) is int and (i, j) in pairs and type(suffix) is str and all(a in alphabet for a in suffix), "repeated or invalid pair")
        pairs.remove((i, j))
        first = not any(p in histories[i] + suffix for p in patterns)
        second = not any(p in histories[j] + suffix for p in patterns)
        require(first != second, "suffix does not distinguish source residuals")
    require(not pairs and type(cert["minimum_states"]) is int and cert["minimum_states"] == n, "incomplete minimality proof")
    result = {"status": "verified_minimal", "minimum_states": n, "product_states_checked": len(visited),
              "source_distinctions": n * (n - 1) // 2}
    if budget is not None:
        result["budget"] = budget
        result["budget_feasible"] = n <= budget
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("state_budget", type=int, nargs="?")
    args = parser.parse_args()
    try:
        result = verify(read(args.source), read(args.certificate), args.state_budget)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"monitor check: {exc}\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
