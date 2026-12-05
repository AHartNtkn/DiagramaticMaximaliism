#!/usr/bin/env python3
"""Prove the surviving source expressions equivalent on every binary relation.

This script does not call the finite relation evaluator in design.py.  It parses
the reported expression strings, translates them to epsilon NFAs over two
letters (a forward R step and a backward R step), and proves language equality
with a fixed reference DFA by a finite, transition-closed simulation relation.
Language equality implies equality of the interpreted binary relations on
arbitrary sets, including infinite sets.  Run:

    python3 source_equivalence.py
"""
from __future__ import annotations

import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import re

ALPHABET = ("forward", "backward")


def parse(source):
    compact = "".join(source.split())
    tokens = re.findall(r"star|rev|R|I|[();|]", compact)
    if "".join(tokens) != compact:
        raise ValueError(f"Invalid expression: {source}")
    cursor = 0

    def take(expected=None):
        nonlocal cursor
        if cursor >= len(tokens):
            raise ValueError("Unexpected end")
        token = tokens[cursor]
        cursor += 1
        if expected is not None and token != expected:
            raise ValueError((expected, token))
        return token

    def expression():
        token = take()
        if token in ("R", "I"):
            return (token,)
        if token in ("star", "rev"):
            take("(")
            child = expression()
            take(")")
            return token, child
        if token == "(":
            left = expression()
            operator = take()
            if operator not in ("|", ";"):
                raise ValueError(operator)
            right = expression()
            take(")")
            return ("union" if operator == "|" else "compose"), left, right
        raise ValueError(token)

    result = expression()
    if cursor != len(tokens):
        raise ValueError("Trailing tokens")
    return result


class NFA:
    def __init__(self, expression):
        self.arcs = []
        self.start, self.finish = self.compile(expression, False)

    def fresh(self):
        result = len(self.arcs)
        self.arcs.append({"epsilon": set(), "forward": set(), "backward": set()})
        return result

    def link(self, source, label, target):
        self.arcs[source][label].add(target)

    def compile(self, expression, backwards):
        operator = expression[0]
        if operator == "rev":
            return self.compile(expression[1], not backwards)
        if operator in ("I", "R"):
            start, finish = self.fresh(), self.fresh()
            label = "epsilon" if operator == "I" else "backward" if backwards else "forward"
            self.link(start, label, finish)
            return start, finish
        if operator == "compose":
            first, second = expression[1:]
            if backwards:
                first, second = second, first
            a, b = self.compile(first, backwards)
            c, d = self.compile(second, backwards)
            self.link(b, "epsilon", c)
            return a, d
        if operator == "union":
            start, finish = self.fresh(), self.fresh()
            for child in expression[1:]:
                a, b = self.compile(child, backwards)
                self.link(start, "epsilon", a)
                self.link(b, "epsilon", finish)
            return start, finish
        if operator == "star":
            start, finish = self.fresh(), self.fresh()
            a, b = self.compile(expression[1], backwards)
            self.link(start, "epsilon", finish)
            self.link(start, "epsilon", a)
            self.link(b, "epsilon", a)
            self.link(b, "epsilon", finish)
            return start, finish
        raise ValueError(operator)

    def closure(self, states):
        reached = set(states)
        todo = list(reached)
        while todo:
            source = todo.pop()
            for target in self.arcs[source]["epsilon"]:
                if target not in reached:
                    reached.add(target)
                    todo.append(target)
        return frozenset(reached)

    def move(self, states, label):
        return self.closure(target for source in states for target in self.arcs[source][label])

    def accepts(self, states):
        return self.finish in states


def reference(kind):
    if kind == "all_forward_words":
        return {
            "start": "good", "accepting": {"good"},
            "arcs": {"good": {"forward": "good", "backward": "dead"},
                     "dead": {"forward": "dead", "backward": "dead"}},
        }
    if kind == "zero_or_one_forward_step":
        return {
            "start": "zero", "accepting": {"zero", "one"},
            "arcs": {"zero": {"forward": "one", "backward": "dead"},
                     "one": {"forward": "dead", "backward": "dead"},
                     "dead": {"forward": "dead", "backward": "dead"}},
        }
    raise ValueError(kind)


def construct_certificate(nfa, dfa):
    start = (nfa.closure([nfa.start]), dfa["start"])
    indices = {start: 0}
    queue = deque([start])
    records = []
    words = {start: ()}
    while queue:
        pair = queue.popleft()
        subset, state = pair
        actual = nfa.accepts(subset)
        expected = state in dfa["accepting"]
        if actual != expected:
            raise AssertionError({"distinguishing_word": words[pair],
                                  "expression_accepts": actual,
                                  "reference_accepts": expected})
        transitions = {}
        for label in ALPHABET:
            target = (nfa.move(subset, label), dfa["arcs"][state][label])
            if target not in indices:
                indices[target] = len(indices)
                words[target] = words[pair] + (label,)
                queue.append(target)
            transitions[label] = indices[target]
        records.append({"id": indices[pair], "nfa_subset": sorted(subset),
                        "reference_state": state, "accepting": actual,
                        "transitions": transitions})
    return {"start": 0, "pairs": records}


def verify_certificate(nfa, dfa, certificate):
    """Check closure and agreement without trusting the certificate builder."""
    records = certificate["pairs"]
    assert [record["id"] for record in records] == list(range(len(records)))
    pairs = [(frozenset(record["nfa_subset"]), record["reference_state"]) for record in records]
    assert len(set(pairs)) == len(pairs)
    assert pairs[certificate["start"]] == (nfa.closure([nfa.start]), dfa["start"])
    for index, (subset, state) in enumerate(pairs):
        assert subset == nfa.closure(subset)
        assert records[index]["accepting"] == nfa.accepts(subset)
        assert nfa.accepts(subset) == (state in dfa["accepting"])
        assert set(records[index]["transitions"]) == set(ALPHABET)
        for label in ALPHABET:
            target = records[index]["transitions"][label]
            assert 0 <= target < len(pairs)
            assert pairs[target] == (nfa.move(subset, label), dfa["arcs"][state][label])
    return True


def run(evidence_path, output_path):
    evidence_bytes = evidence_path.read_bytes()
    evidence = json.loads(evidence_bytes)
    groups = []
    for field, kind, canonical in (("donor", "all_forward_words", "star(R)"),
                                   ("changed_donor", "zero_or_one_forward_step", "(I | R)")):
        dfa = reference(kind)
        members = []
        for source in evidence[field]["surviving"]:
            expression = parse(source)
            nfa = NFA(expression)
            certificate = construct_certificate(nfa, dfa)
            assert verify_certificate(nfa, dfa, certificate)
            members.append({"expression": source, "expression_ast": expression,
                            "nfa_states": len(nfa.arcs), "certificate": certificate})
        assert len(members) == evidence[field]["surviving_count"]
        groups.append({"source": field, "canonical_relation_expression": canonical,
                       "reference_language": kind, "proved_count": len(members),
                       "certificates": members})
    result = {
        "evidence_sha256": hashlib.sha256(evidence_bytes).hexdigest(),
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "method": "epsilon-NFA versus explicit reference-DFA language equivalence",
        "scope": "Every binary relation on every set, finite or infinite",
        "soundness_argument": [
            "Interpret forward as R, backward as the converse of R, and the empty word as identity.",
            "Interpret a word as relational composition of its letters, and a language as the union of those word relations.",
            "Structural induction on an expression proves that the compiled NFA language denotes that expression.",
            "Converse reverses a word and swaps forward/backward; the compiler implements both operations.",
            "The certificate pairs the initial determinized NFA state with the reference DFA start.",
            "Every pair has equal acceptance, and the listed pairs are closed under both letters.",
            "Induction on word length proves equal acceptance of every finite word, not merely tested words.",
            "Equal languages have equal relation denotations on every set."
        ],
        "groups": groups,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n")
    return {"universal_equivalence_proved": True,
            "groups": [{"source": g["source"], "count": g["proved_count"],
                        "canonical": g["canonical_relation_expression"],
                        "max_certificate_pairs": max(len(c["certificate"]["pairs"]) for c in g["certificates"])}
                       for g in groups]}


if __name__ == "__main__":
    root = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", type=Path, default=root / "generated" / "evidence.json")
    parser.add_argument("--out", type=Path, default=root / "generated" / "source_equivalence.json")
    arguments = parser.parse_args()
    print(json.dumps(run(arguments.evidence, arguments.out), indent=2))
