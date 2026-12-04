#!/usr/bin/env python3
"""Generate contextual requirements from finite native readings and relations.

No missing-task list or proposed repair is an input.  The declared question
language is Boolean modal logic over all native readings, native predicates,
and the admitted source relations.  Converse is a purpose option.  The output
is a proof certificate for that language, not a human-performance claim.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from checker import admit, strict_json, question_text


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


class FormulaDAG:
    def __init__(self, states, observations, actions, predicates):
        self.states = states
        self.position = {s: i for i, s in enumerate(states)}
        self.observations = observations
        self.actions = actions
        self.predicates = predicates
        self.nodes = []
        self.extents = []
        self.expression_sizes = []
        self.interned = {}
        self.full = (1 << len(states)) - 1

    def make(self, node):
        key = canonical(node)
        if key in self.interned:
            return self.interned[key]
        op = node[0]
        if op == "true":
            extent = self.full
        elif op == "obs":
            extent = sum(1 << i for i, s in enumerate(self.states)
                         if canonical(self.observations[s]) == canonical(node[1]))
        elif op == "pred":
            extent = sum(1 << self.position[s] for s in set(self.predicates[node[1]]))
        elif op == "not":
            extent = self.full ^ self.extents[node[1]]
        elif op == "and":
            extent = self.full
            for child in node[1]:
                extent &= self.extents[child]
        elif op == "may":
            target = self.extents[node[2]]
            extent = sum(1 << i for i, s in enumerate(self.states)
                         if any(target & (1 << self.position[t])
                                for t in self.actions[node[1]][s]))
        else:
            raise ValueError("unknown formula operator " + str(op))
        index = len(self.nodes)
        self.interned[key] = index
        self.nodes.append(node)
        self.extents.append(extent)
        if op == "and":
            children = node[1]
        elif op == "may":
            children = [node[2]]
        elif op == "not":
            children = [node[1]]
        else:
            children = []
        self.expression_sizes.append(1 + sum(self.expression_sizes[j] for j in children))
        return index

    def conjunction(self, nodes):
        # On this source keep only tests needed to define the same block.
        nodes = list(dict.fromkeys(nodes))
        prefix = [self.full]
        for child in nodes:
            prefix.append(prefix[-1] & self.extents[child])
        suffix = self.full
        retained = []
        for i in reversed(range(len(nodes))):
            if prefix[i] & suffix != prefix[-1]:
                retained.append(nodes[i])
                suffix &= self.extents[nodes[i]]
        retained.reverse()
        if not retained:
            return self.make(["true"])
        return retained[0] if len(retained) == 1 else self.make(["and", retained])


def group(states, key):
    groups = {}
    for s in states:
        groups.setdefault(key(s), []).append(s)
    return list(groups.values())


def analyze(source, converse=True):
    states, _, _, actions, preds = admit(source, converse)
    obs = source["observations"]
    view = source.get("portfolio", obs)
    dag = FormulaDAG(states, obs, actions, preds)
    dag.make(["true"])
    atoms = []
    for value in {canonical(obs[s]): obs[s] for s in states}.values():
        atoms.append(dag.make(["obs", value]))
    for p in preds:
        atoms.append(dag.make(["pred", p]))
    partitions = group(states, lambda s: (
        canonical(obs[s]), tuple(s in preds[p] for p in preds)))
    characteristics = []
    for block in partitions:
        s = block[0]
        nodes = [dag.make(["obs", obs[s]])]
        nodes.extend(dag.make(["pred", p]) if s in preds[p]
                     else dag.make(["not", dag.make(["pred", p])]) for p in preds)
        characteristics.append(dag.conjunction(nodes))
    candidates = list(atoms)
    rounds = [len(partitions)]
    while True:
        colors = {s: i for i, b in enumerate(partitions) for s in b}
        def signature(s):
            return (colors[s], tuple(tuple(sorted({colors[t] for t in actions[a][s]}))
                                     for a in actions))
        refined = group(states, signature)
        if len(refined) == len(partitions):
            break
        new_chars = []
        for block in refined:
            s = block[0]
            pieces = [characteristics[colors[s]]]
            for a in actions:
                reached = {colors[t] for t in actions[a][s]}
                for j, char in enumerate(characteristics):
                    modal = dag.make(["may", a, char])
                    candidates.append(modal)
                    pieces.append(modal if j in reached else dag.make(["not", modal]))
            new_chars.append(dag.conjunction(pieces))
        partitions, characteristics = refined, new_chars
        rounds.append(len(partitions))
    colors = {s: i for i, b in enumerate(partitions) for s in b}
    candidates = sorted(dict.fromkeys(candidates + characteristics), key=dag.expression_sizes.__getitem__)
    residuals = []
    used = set()
    for fiber in group(states, lambda s: canonical(view[s])):
        representatives = {}
        for s in fiber:
            representatives.setdefault(colors[s], s)
        reps = list(representatives.values())
        for offset, s in enumerate(reps):
            for t in reps[offset + 1:]:
                si, ti = dag.position[s], dag.position[t]
                formula = next(j for j in candidates
                               if bool(dag.extents[j] & (1 << si)) !=
                                  bool(dag.extents[j] & (1 << ti)))
                if formula in used:
                    continue
                used.add(formula)
                residuals.append({
                    "source_pair": [s, t], "portfolio_reading": view[s],
                    "formula": formula, "question": question_text(dag.nodes, formula),
                    "answers": [bool(dag.extents[formula] & (1 << si)),
                                bool(dag.extents[formula] & (1 << ti))],
                    "status": "separated_in_source_not_in_passive_portfolio"
                })
    quotient = {
        a: [sorted({colors[t] for t in actions[a][block[0]]}) for block in partitions] for a in actions
    }
    return {
        "schema": "portfolio-requirements/1",
        "purpose": {"converse": converse},
        "states": states, "actions": list(actions),
        "partition": partitions, "characteristics": characteristics,
        "formula_dag": dag.nodes, "quotient_transitions": quotient,
        "refinement_block_counts": rounds, "generated_residuals": residuals,
        "semantic_coverage": not residuals,
        "direct_reader_coverage": "requires_separate_priced_protocol_certificate",
        "scope": "all finite Boolean modal formulas over native readings, predicates, and admitted relations",
        "excluded_claims": ["raw named-witness production", "unknown human cognitive cost",
                            "unbounded source class inferred from a finite model"],
        "size": {"states": len(states), "native_relations": len(source.get("actions", {})),
                 "admitted_relations": len(actions),
                 "admitted_edges": sum(len(v) for a in actions.values() for v in a.values()),
                 "formula_dag_nodes": len(dag.nodes)}
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--forward-only", action="store_true")
    args = parser.parse_args()
    source = strict_json(args.source)
    result = analyze(source, converse=not args.forward_only)
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
        print(json.dumps({"output": str(args.output), "blocks": len(result["partition"]),
                          "residuals": len(result["generated_residuals"])}))
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
