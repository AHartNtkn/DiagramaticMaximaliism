#!/usr/bin/env python3
"""Exact finite named-prerequisite drawings; Python standard library only."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
import itertools
import json
from pathlib import Path
import re
import sys

FORMAT = "named-precedence-drawing-v1"
IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z", re.ASCII)


def require_identifier(value):
    if not isinstance(value, str) or IDENTIFIER.fullmatch(value) is None:
        raise ValueError(f"Invalid ASCII job identifier: {value!r}")
    return value


@dataclass(frozen=True)
class Drawing:
    """predecessors[i] is the bit set of strict predecessors of jobs[i]."""
    jobs: tuple[str, ...]
    predecessors: tuple[int, ...]
    inconsistent: bool = False


def make(jobs, arrows=(), inconsistent=False):
    if not isinstance(inconsistent, bool):
        raise ValueError("inconsistent must be a Boolean")
    names = tuple(sorted({require_identifier(j) for j in jobs}))
    indices = {j: i for i, j in enumerate(names)}
    predecessors = [0] * len(names)
    for pair in arrows:
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise ValueError(f"An arrow must be a pair of identifiers: {pair!r}")
        u, v = pair
        require_identifier(u)
        require_identifier(v)
        if u not in indices or v not in indices:
            raise ValueError(f"Arrow endpoints must be declared: {pair!r}")
        predecessors[indices[v]] |= 1 << indices[u]
    if inconsistent and not names:
        raise ValueError("The empty job set cannot be inconsistent under native rules")
    for k in range(len(names)):
        for v in range(len(names)):
            if predecessors[v] & (1 << k):
                predecessors[v] |= predecessors[k]
    cyclic = any(bits & (1 << i) for i, bits in enumerate(predecessors))
    if inconsistent or cyclic:
        return Drawing(names, (0,) * len(names), True)
    return Drawing(names, tuple(predecessors), False)


def closure_arrows(drawing):
    return [(u, v) for i, u in enumerate(drawing.jobs)
            for k, v in enumerate(drawing.jobs)
            if drawing.predecessors[k] & (1 << i)]


def cover_arrows(drawing):
    if drawing.inconsistent:
        return []
    n = len(drawing.jobs)
    successors = [sum(1 << j for j in range(n)
                      if drawing.predecessors[j] & (1 << i)) for i in range(n)]
    return [(drawing.jobs[i], drawing.jobs[j]) for i in range(n) for j in range(n)
            if drawing.predecessors[j] & (1 << i)
            and not (successors[i] & drawing.predecessors[j])]


def export(drawing):
    return {"format": FORMAT, "jobs": list(drawing.jobs),
            "arrows": [list(pair) for pair in cover_arrows(drawing)],
            "inconsistent": drawing.inconsistent}


def load_drawing(document):
    if not isinstance(document, dict) or document.get("format") != FORMAT:
        raise ValueError(f"Expected drawing format {FORMAT}")
    if not isinstance(document.get("jobs"), list):
        raise ValueError("jobs must be an array")
    if not isinstance(document.get("arrows"), list):
        raise ValueError("arrows must be an array")
    return make(document["jobs"], document["arrows"], document.get("inconsistent", False))


def assemble(*drawings):
    names = {j for drawing in drawings for j in drawing.jobs}
    arrows = [pair for drawing in drawings for pair in closure_arrows(drawing)]
    return make(names, arrows, any(drawing.inconsistent for drawing in drawings))


def rename(drawing, mapping):
    if not isinstance(mapping, dict) or set(mapping) != set(drawing.jobs):
        raise ValueError("A renaming must assign every declared job exactly once")
    targets = [require_identifier(mapping[j]) for j in drawing.jobs]
    if len(set(targets)) != len(targets):
        raise ValueError("A renaming must be injective")
    return make(targets, [(mapping[u], mapping[v]) for u, v in closure_arrows(drawing)],
                drawing.inconsistent)


class Reader:
    def __init__(self, drawing):
        self.drawing = drawing
        self.jobs = drawing.jobs
        self.n = len(self.jobs)
        self.full = (1 << self.n) - 1
        self.layers = [dict() for _ in range(self.n + 1)]
        self.forward = {}
        self.backward = {}
        if drawing.inconsistent:
            self.total = 0
            return
        self.layers[0][0] = 1
        for rank in range(self.n):
            for mask, count in self.layers[rank].items():
                for i in self.eligible(mask):
                    target = mask | (1 << i)
                    self.layers[rank + 1][target] = self.layers[rank + 1].get(target, 0) + count
        self.forward = {mask: count for layer in self.layers for mask, count in layer.items()}
        self.backward[self.full] = 1
        for rank in reversed(range(self.n)):
            for mask in self.layers[rank]:
                self.backward[mask] = sum(self.backward[mask | (1 << i)]
                                          for i in self.eligible(mask))
        self.total = self.backward[0]

    def eligible(self, mask):
        return [i for i in range(self.n) if not mask & (1 << i)
                and self.drawing.predecessors[i] & ~mask == 0]

    def extreme(self, largest=False):
        if self.total == 0:
            return None
        mask = 0
        order = []
        while mask != self.full:
            candidates = [i for i in self.eligible(mask)
                          if self.backward.get(mask | (1 << i), 0)]
            i = max(candidates) if largest else min(candidates)
            order.append(self.jobs[i])
            mask |= 1 << i
        return order

    def histogram(self, job):
        require_identifier(job)
        if job not in self.jobs:
            raise ValueError(f"Requested job is undeclared: {job}")
        i = self.jobs.index(job)
        result = [0] * self.n
        if not self.total:
            return result
        for rank in range(self.n):
            for mask, prefixes in self.layers[rank].items():
                if not mask & (1 << i) and self.drawing.predecessors[i] & ~mask == 0:
                    result[rank] += prefixes * self.backward[mask | (1 << i)]
        return result

    def observation(self, job, deadline):
        if not isinstance(deadline, int) or isinstance(deadline, bool):
            raise ValueError("A deadline must be an integer")
        hist = self.histogram(job)
        count = sum(hist[:max(0, min(self.n, deadline))])
        support = [i + 1 for i, value in enumerate(hist) if value]
        ratio = Fraction(count, self.total) if self.total else None
        return {"job": job, "deadline": deadline, "full_rank_histogram": hist,
                "deadline_count": count,
                "reduced_deadline_fraction_or_null":
                    f"{ratio.numerator}/{ratio.denominator}" if ratio is not None else None,
                "earliest_rank_or_null": min(support) if support else None,
                "latest_rank_or_null": max(support) if support else None}

    def result(self, observations=()):
        return {"distinct_job_count": self.n, "legal_order_count": self.total,
                "lexicographically_first_order": self.extreme(),
                "lexicographically_last_order": self.extreme(True),
                "observations": [self.observation(item["job"], item["deadline"])
                                 for item in observations]}


def native_equal(left, right):
    return left == right


def first_difference(left, right):
    reader = Reader(left)
    if not reader.total:
        return None
    if left.jobs != right.jobs or right.inconsistent:
        return reader.extreme()
    if native_equal(left, right):
        return None

    can_violate = {reader.full: False}
    for rank in reversed(range(reader.n)):
        for mask in reader.layers[rank]:
            can_violate[mask] = any(
                (reader.backward[mask | (1 << i)] > 0
                 if right.predecessors[i] & ~mask else can_violate[mask | (1 << i)])
                for i in reader.eligible(mask))

    if not can_violate[0]:
        return None
    mask = 0
    violated = False
    order = []
    while mask != reader.full:
        for i in reader.eligible(mask):
            next_violated = violated or bool(right.predecessors[i] & ~mask)
            target = mask | (1 << i)
            if ((reader.backward[target] > 0) if next_violated else can_violate[target]):
                order.append(left.jobs[i])
                mask |= 1 << i
                violated = next_violated
                break
    return order


def compare(left, right):
    return {"native_equality_boolean": native_equal(left, right),
            "lexicographically_first_left_only_order_or_null": first_difference(left, right),
            "lexicographically_first_right_only_order_or_null": first_difference(right, left)}


def solve_packet(source):
    cards = {name: make(card["jobs"], card["before"])
             for name, card in source["cards"].items()}
    cases = {}
    answers = []
    for case in source["cases"]:
        case_id = case["id"]
        if case_id in cases:
            raise ValueError(f"Repeated case id: {case_id}")
        imported = []
        for item in case["inputs"]:
            if ("card" in item) == ("case" in item):
                raise ValueError("Every import must name exactly one card or earlier case")
            drawing = cards[item["card"]] if "card" in item else cases[item["case"]]
            if "rename" in item:
                drawing = rename(drawing, item["rename"])
            imported.append(drawing)
        cases[case_id] = assemble(*imported)
        answer = {"id": case_id}
        answer.update(Reader(cases[case_id]).result(case.get("observations", [])))
        answers.append(answer)
    equalities = [{**question, **compare(cases[question["left"]], cases[question["right"]])}
                  for question in source.get("equality_questions", [])]
    choice_spec = source.get("revision_choice")
    choice = None
    if choice_spec:
        counts = {case_id: Reader(cases[case_id]).observation(
            choice_spec["job"], choice_spec["deadline"])["deadline_count"]
            for case_id in choice_spec["candidates"]}
        chosen = min(counts, key=lambda case_id: (-counts[case_id], case_id))
        choice = {"id": choice_spec["id"], "chosen_case": chosen,
                  "deadline_count_for_each_candidate": counts}
    result = {"format": "named-precedence-answer-key-v1", "cases": answers,
              "equality_questions": equalities, "revision_choice": choice}
    return result, cases


def markdown_answer(result):
    def seq(value):
        return "null" if value is None else "[" + ", ".join(value) + "]"
    lines = ["# Independently computed native answer key", "",
             "Each histogram lists positions 1 through the declared job count. Fractions use the total legal-order count as denominator. `null` is literal absence of a legal witness or defined fraction.", "",
             "| Case | Jobs | Legal orders | First order | Last order |",
             "|---|---:|---:|---|---|"]
    for case in result["cases"]:
        lines.append(f"| {case['id']} | {case['distinct_job_count']} | {case['legal_order_count']} | "
                     f"{seq(case['lexicographically_first_order'])} | {seq(case['lexicographically_last_order'])} |")
    lines += ["", "## Requested observations", "",
              "| Case | Job | Histogram | Deadline | Meeting count | Fraction | Earliest | Latest |",
              "|---|---|---|---:|---:|---|---:|---:|"]
    for case in result["cases"]:
        for item in case["observations"]:
            lines.append(f"| {case['id']} | {item['job']} | {item['full_rank_histogram']} | "
                         f"{item['deadline']} | {item['deadline_count']} | "
                         f"{item['reduced_deadline_fraction_or_null']} | "
                         f"{item['earliest_rank_or_null']} | {item['latest_rank_or_null']} |".replace("None", "null"))
    lines += ["", "## Native equality", "",
              "| Question | Equal | First left-only order | First right-only order |",
              "|---|---|---|---|"]
    for question in result["equality_questions"]:
        lines.append(f"| {question['id']} | {str(question['native_equality_boolean']).lower()} | "
                     f"{seq(question['lexicographically_first_left_only_order_or_null'])} | "
                     f"{seq(question['lexicographically_first_right_only_order_or_null'])} |")
    if result["revision_choice"]:
        choice = result["revision_choice"]
        lines += ["", "## Revision choice", "",
                  f"Retain **{choice['chosen_case']}**. Deadline counts: " +
                  "; ".join(f"`{k}` = {v}" for k, v in choice["deadline_count_for_each_candidate"].items()) + "."]
    return "\n".join(lines) + "\n"


def brute_orders(drawing):
    if drawing.inconsistent:
        return []
    edges = closure_arrows(drawing)
    result = []
    for order in itertools.permutations(drawing.jobs):
        positions = {j: i for i, j in enumerate(order)}
        if all(positions[u] < positions[v] for u, v in edges):
            result.append(list(order))
    return result


def selftest(source=None):
    assertions = 0
    raw_graphs = 0
    for n in range(4):
        jobs = tuple("ABC"[:n])
        pairs = list(itertools.product(jobs, repeat=2))
        for edge_mask in range(1 << len(pairs)):
            arrows = [pair for i, pair in enumerate(pairs) if edge_mask & (1 << i)]
            drawing = make(jobs, arrows)
            brute = []
            for order in itertools.permutations(jobs):
                positions = {j: i for i, j in enumerate(order)}
                if all(positions[u] < positions[v] for u, v in arrows):
                    brute.append(list(order))
            reader = Reader(drawing)
            assert reader.total == len(brute)
            assert reader.extreme() == (brute[0] if brute else None)
            assert reader.extreme(True) == (brute[-1] if brute else None)
            assert load_drawing(export(drawing)) == drawing
            assertions += 4
            for job in jobs:
                hist = [sum(order.index(job) == k for order in brute) for k in range(n)]
                assert reader.histogram(job) == hist
                assertions += 1
            raw_graphs += 1
    packet_cases = 0
    if source is not None:
        result, cases = solve_packet(source)
        for case in source["cases"]:
            drawing = cases[case["id"]]
            if len(drawing.jobs) > 8:
                continue
            brute = brute_orders(drawing)
            answer = next(item for item in result["cases"] if item["id"] == case["id"])
            assert answer["legal_order_count"] == len(brute)
            assert answer["lexicographically_first_order"] == (brute[0] if brute else None)
            assert answer["lexicographically_last_order"] == (brute[-1] if brute else None)
            assertions += 3
            for observation in answer["observations"]:
                hist = [sum(order.index(observation["job"]) == k for order in brute)
                        for k in range(len(drawing.jobs))]
                assert observation["full_rank_histogram"] == hist
                assert observation["deadline_count"] == sum(hist[:observation["deadline"]])
                assertions += 2
            packet_cases += 1
        for question in source["equality_questions"]:
            left = cases[question["left"]]
            right = cases[question["right"]]
            lset = {tuple(order) for order in brute_orders(left)}
            rset = {tuple(order) for order in brute_orders(right)}
            for first, second, expected in [(left, right, lset - rset), (right, left, rset - lset)]:
                assert first_difference(first, second) == (list(min(expected)) if expected else None)
                assertions += 1
        if "two_units" in cases and "p" in cases:
            from math import comb
            base = Reader(cases["p"])
            both = Reader(cases["two_units"])
            assert both.total == comb(12, 6) * base.total ** 2
            assertions += 1
            for job in ("D", "F", "F2"):
                original_job = job[:-1] if job.endswith("2") else job
                expected = []
                hist = base.histogram(original_job)
                for k in range(1, 13):
                    value = 0
                    for r in range(1, 7):
                        if 0 <= r - 1 <= k - 1 and 0 <= 6 - r <= 12 - k:
                            value += hist[r - 1] * base.total * comb(k - 1, r - 1) * comb(12 - k, 6 - r)
                    expected.append(value)
                assert both.histogram(job) == expected
                assertions += 1
    return {"status": "passed", "raw_graphs_exhaustively_checked_through_three_jobs": raw_graphs,
            "packet_cases_checked_by_permutations": packet_cases,
            "assertions": assertions,
            "two_units_check": "independent binomial interleaving formula" if source else None}


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(value, path=None):
    text = json.dumps(value, indent=2, ensure_ascii=True) + "\n"
    if path:
        Path(path).write_text(text, encoding="utf-8")
    else:
        print(text, end="")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    compile_parser = commands.add_parser("compile", help="canonicalize one drawing")
    compile_parser.add_argument("drawing")
    compile_parser.add_argument("--out")
    join_parser = commands.add_parser("join", help="import any finite list of drawings")
    join_parser.add_argument("drawings", nargs="*")
    join_parser.add_argument("--out")
    rename_parser = commands.add_parser("rename", help="apply an injective total JSON renaming")
    rename_parser.add_argument("drawing")
    rename_parser.add_argument("mapping")
    rename_parser.add_argument("--out")
    analyze_parser = commands.add_parser("analyze", help="read counts and optional observations")
    analyze_parser.add_argument("drawing")
    analyze_parser.add_argument("--observe", action="append", nargs=2, default=[], metavar=("JOB", "DEADLINE"))
    analyze_parser.add_argument("--out")
    equal_parser = commands.add_parser("equal", help="compare native equality and give difference witnesses")
    equal_parser.add_argument("left")
    equal_parser.add_argument("right")
    equal_parser.add_argument("--out")
    solve_parser = commands.add_parser("solve", help="solve a native rule-card packet")
    solve_parser.add_argument("source")
    solve_parser.add_argument("--out")
    solve_parser.add_argument("--markdown")
    solve_parser.add_argument("--exports")
    test_parser = commands.add_parser("selftest", help="run independent finite checks")
    test_parser.add_argument("--source")
    test_parser.add_argument("--out")
    args = parser.parse_args(argv)
    if args.command == "compile":
        result = export(load_drawing(read_json(args.drawing)))
    elif args.command == "join":
        result = export(assemble(*(load_drawing(read_json(path)) for path in args.drawings)))
    elif args.command == "rename":
        result = export(rename(load_drawing(read_json(args.drawing)), read_json(args.mapping)))
    elif args.command == "analyze":
        observations = [{"job": job, "deadline": int(deadline)} for job, deadline in args.observe]
        result = Reader(load_drawing(read_json(args.drawing))).result(observations)
    elif args.command == "equal":
        result = compare(load_drawing(read_json(args.left)), load_drawing(read_json(args.right)))
    elif args.command == "solve":
        result, cases = solve_packet(read_json(args.source))
        if args.markdown:
            Path(args.markdown).write_text(markdown_answer(result), encoding="utf-8")
        if args.exports:
            write_json({case_id: export(drawing) for case_id, drawing in cases.items()}, args.exports)
    elif args.command == "selftest":
        result = selftest(read_json(args.source) if args.source else None)
    else:
        raise AssertionError("Unreachable command")
    write_json(result, args.out)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(2)
