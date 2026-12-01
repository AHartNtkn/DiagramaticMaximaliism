#!/usr/bin/env python3
"""Regenerate the data-only fourth calculus; never changes the frozen core."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def op(name, *args):
    return {"op": name, "args": list(args)}


def each(name, values, bind, body):
    return {"op": name, "args": [values], "bind": bind, "body": body}


def stable(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def unique(values):
    return [json.loads(s) for s in sorted({stable(v) for v in values})]


def clause(*literals):
    return ["clause", *unique(literals)]


def state(*clauses):
    return ["cnf", ["clauses", *unique(clause(*c) for c in clauses)]]


def select(positive_parent, negative_parent, pivot):
    return {"rule": "resolve", "path": [], "handle": [], "params": {
        "?C": clause(*positive_parent), "?D": clause(*negative_parent), "?pivot": pivot}}


members = op("slice", "?S", 1)
literals_c = op("slice", "?C", 1)
literals_d = op("slice", "?D", 1)
literals_a = op("slice", "?A", 1)
resolvent = op("concat", ["clause"], op("unique", op("concat",
    each("filter", literals_c, "?lit", op("ne", "?lit", "?pivot")),
    each("filter", literals_d, "?lit", op("ne", "?lit", op("neg", "?pivot"))))))
source_domain = op("and",
    op("eq", members, op("unique", members)),
    each("all", members, "?A", op("and",
        op("eq", literals_a, op("unique", literals_a)),
        each("all", literals_a, "?lit", op("and",
            op("ne", "?lit", 0),
            op("not", op("contains", literals_a, op("neg", "?lit"))))))))
new_literals = op("slice", "?R", 1)
rule = {
    "id": "resolve",
    "label": "resolve complementary literals",
    "lhs": ["cnf", "?S"],
    "rhs": ["cnf", op("concat", ["clauses"], op("unique", op("append", members, "?R")))],
    "params": [
        {"name": "?C", "values": members},
        {"name": "?D", "values": members},
        {"name": "?pivot", "values": each("filter", literals_c, "?lit", op("gt", "?lit", 0))},
        {"name": "?R", "values": [resolvent]},
    ],
    "guards": [
        source_domain,
        op("ne", "?C", "?D"),
        op("contains", literals_d, op("neg", "?pivot")),
        each("all", new_literals, "?lit", op("not", op("contains", new_literals, op("neg", "?lit")))),
        op("not", op("contains", members, "?R")),
    ],
    "handle": [],
    "semantic": "equivalence",
    "search": "forward",
    "inverse": None,
    "evidence": ["resolution", "?pivot", "?C", "?D", "?R"],
}


def problem(pid, name, clauses, replay, description):
    return {
        "id": pid, "name": name, "initial": state(*clauses),
        "goal_test": op("contains", op("get", "?state", 1), ["clause"]),
        "facts": [], "palette": [], "config": [], "replay": replay,
        "description": description,
        "goal_description": "Derive the empty clause (shown as clause with no literals). Signed integer k means variable |k|, positive for true and negative for negated.",
    }


spec = {
    "format": "q71-calculus-v1", "id": "w4",
    "name": "Classical resolution by clause saturation",
    "root_sort": "State",
    "signature": {
        "cnf": {"result": "State", "args": ["ClauseSet"]},
        "clauses": {"result": "ClauseSet", "variadic": "Clause"},
        "clause": {"result": "Clause", "variadic": "$int"},
    },
    "rules": [rule],
    "problems": [
        problem("chain-refutation", "Three-link refutation",
            [[1], [-1, 2], [-2, 3], [-3]],
            [select([1], [-1, 2], 1), select([2], [-2, 3], 2), select([3], [-3], 3)],
            "Propagate 1 to 2 to 3, then resolve 3 against -3. Each deduction adds a clause and preserves every satisfying assignment."),
        problem("diamond-refutation", "Two derived units contradict",
            [[1, 2], [1, -2], [-1, 2], [-1, -2]],
            [select([1, 2], [1, -2], 2), select([-1, 2], [-1, -2], 2), select([1], [-1], 1)],
            "Derive both 1 and -1 from four binary clauses, then derive the empty clause. Reversing the order of the two unit derivations gives the same final clause set and a different canonical derivation."),
        problem("multipage-refutation", "Five legal targets on one handle",
            [[-1], [1, 2], [1, -2], [-1, 2], [-1, -2]],
            [select([1, 2], [1, -2], 2), select([1], [-1], 1)],
            "The root initially has exactly five resolution instances. The unit 1 is the fifth target, reached on page 2; it then resolves with -1. Different parent selections can also derive the same unit 2."),
        problem("satisfiable-moving", "A dead end with a legal consequence",
            [[1, 2], [-1, 2]], [select([1, 2], [-1, 2], 1)],
            "Derive 2, then saturate. Assigning variable 2 true satisfies every state, so no sequence can derive the empty clause."),
        problem("tautological-resolvents", "Two pivots, both resolvents tautological",
            [[1, 2], [-1, -2]], [],
            "Resolving on 1 leaves both signs of 2; resolving on 2 leaves both signs of 1. Both proposed additions are excluded before target presentation."),
        problem("no-complement", "No complementary pivot",
            [[1, 2], [1, 3]], [],
            "Both clauses use only positive literals. No complementary-pivot resolution instance exists."),
        problem("already-known", "The only resolvent is already stored",
            [[1, 2], [-1, 2], [2]], [],
            "The parents entail 2, but 2 already belongs to the clause set. The fresh-clause guard removes the identity transition."),
        problem("empty-conjunction", "Empty conjunction is true", [], [],
            "With no clauses, every valuation satisfies the conjunction. There are no inference targets and no refutation."),
        problem("empty-clause", "Empty clause is already false", [[]], [],
            "The empty clause is false under every valuation. This problem begins at the refutation goal and needs zero deductions."),
    ],
    "view": {"kind": "tree", "labels": {"cnf": "CNF", "clauses": "clause set",
        "clause": op("if", op("eq", op("len", "?term"), 1), "empty clause", op("slice", "?term", 1))}},
    "notes": "This post-freeze holdout uses classical clause sets and forward resolution, not positive intuitionistic backward sequent obligations. A clause node lists signed integer literals separated by commas; its literals are disjoined. Clause nodes are conjoined. The one uniform rule preserves the full model set and admits no exact reverse. Every finite valid CNF is refutable exactly when unsatisfiable; finite-budget graph analysis may still report unknown. See HOLDOUT.md for domain guards, proof, branching bounds, and exact certificate identity limitations.",
}

if __name__ == "__main__":
    target = ROOT / "worlds" / "w4.json"
    target.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"written": str(target), "rules": len(spec["rules"]), "problems": len(spec["problems"])}))
