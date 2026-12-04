#!/usr/bin/env python3
"""Exact native adapters for free A/B histories and their commutative quotient.

This module constructs source relations and native reading functions.  It does
not choose requirements or look for requirement-specific counterexamples; the
generic engine consumes ``finite_word_source`` or ``finite_count_source``.

The finite exporters impose a genuine maximum length/total.  Extension at the
boundary is undefined.  Their finite checks are not proofs about unbounded
words; the accompanying mathematical induction establishes the latter claims.

All arithmetic is exact and uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import itertools
import json
from math import comb
from typing import Any, Iterable, NamedTuple, Optional, Sequence


Counts = tuple[int, int]
DepthObservation = tuple[int, Counts]


class ColexCode(NamedTuple):
    """A selected free word encoded by its totals and last-letter-first rank."""

    a: int
    b: int
    rank: int


def _nat(value: int, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def _counts(value: Sequence[int]) -> Counts:
    if len(value) != 2:
        raise ValueError("a count pair must have exactly two entries")
    return _nat(value[0], "A count"), _nat(value[1], "B count")


def _word(word: str) -> str:
    if not isinstance(word, str) or any(e not in "AB" for e in word):
        raise ValueError("a word must be a string over the alphabet A,B")
    return word


def _event(event: str) -> str:
    if event not in ("A", "B"):
        raise ValueError("an event must be A or B")
    return event


def count(word: str) -> Counts:
    word = _word(word)
    return word.count("A"), word.count("B")


def append_event(word: str, event: str) -> str:
    return _word(word) + _event(event)


def pop_actual(word: str) -> Optional[tuple[str, str]]:
    """Return (actual prefix, removed label), or None for the empty word."""
    word = _word(word)
    return (word[:-1], word[-1]) if word else None


def tail_view(word: str, k: int) -> str:
    word = _word(word)
    k = _nat(k, "suffix width")
    return word[-k:] if k else ""


def possible_history(a: int, b: int) -> str:
    """Produce a fresh possible word; this does not recover an earlier word."""
    a, b = _counts((a, b))
    return "A" * a + "B" * b


def words_with_counts(a: int, b: int) -> Iterable[str]:
    """Enumerate each word with these totals exactly once."""
    a, b = _counts((a, b))
    for positions in itertools.combinations(range(a + b), a):
        letters = ["B"] * (a + b)
        for position in positions:
            letters[position] = "A"
        yield "".join(letters)


def all_words(max_length: int) -> Iterable[str]:
    max_length = _nat(max_length, "maximum length")
    for length in range(max_length + 1):
        for letters in itertools.product("AB", repeat=length):
            yield "".join(letters)


def path_vertices(word: str) -> tuple[Counts, ...]:
    """Exact chronological grid path: A is east and B is north."""
    word = _word(word)
    a = b = 0
    vertices = [(a, b)]
    for event in word:
        if event == "A":
            a += 1
        else:
            b += 1
        vertices.append((a, b))
    return tuple(vertices)


def last_k_separator(k: int) -> dict[str, Any]:
    """A native example record, not a requirement-detection algorithm."""
    k = _nat(k, "suffix width")
    left, right = "AB" + "A" * k, "BA" + "A" * k
    steps = k + 1
    return {
        "suffix_width": k,
        "left_word": left,
        "right_word": right,
        "left_initial_view": [*count(left), tail_view(left, k)],
        "right_initial_view": [*count(right), tail_view(right, k)],
        "pop_steps": steps,
        "left_final_counts": list(count(left[:-steps])),
        "right_final_counts": list(count(right[:-steps])),
    }


def predecessor_alternatives(a: int, b: int) -> tuple[tuple[Counts, str], ...]:
    """All labeled inverse-construction answers in the commutative quotient."""
    a, b = _counts((a, b))
    answers = []
    if a:
        answers.append(((a - 1, b), "A"))
    if b:
        answers.append(((a, b - 1), "B"))
    return tuple(answers)


def predecessor_counts_after(a: int, b: int, depth: int) -> tuple[Counts, ...]:
    """Exact endpoint alternatives after the specified number of removals."""
    a, b = _counts((a, b))
    depth = _nat(depth, "depth")
    if depth > a + b:
        return ()
    return tuple(
        (a - removed_a, b - depth + removed_a)
        for removed_a in range(max(0, depth - b), min(depth, a) + 1)
    )


def _ordered_observations(
    start: Counts, observations: Sequence[DepthObservation]
) -> Optional[list[DepthObservation]]:
    a, b = _counts(start)
    by_depth: dict[int, Counts] = {0: (a, b)}
    for depth, pair in observations:
        depth = _nat(depth, "observation depth")
        try:
            remaining = _counts(pair)
        except ValueError:
            return None
        if depth > a + b or sum(remaining) != a + b - depth:
            return None
        if remaining[0] > a or remaining[1] > b:
            return None
        if depth in by_depth and by_depth[depth] != remaining:
            return None
        by_depth[depth] = remaining
    return sorted(by_depth.items())


def joint_predecessor_counts_feasible(
    start: Counts, observations: Sequence[DepthObservation]
) -> bool:
    """Whether all readings can belong to one branch from the selected start.

    Readings on independent branches require only their marginal feasibility.
    Repeated observations of one depth must name the same count pair.
    """
    ordered = _ordered_observations(start, observations)
    if ordered is None:
        return False
    for (old_depth, old_pair), (new_depth, new_pair) in zip(ordered, ordered[1:]):
        removed_a = old_pair[0] - new_pair[0]
        removed_b = old_pair[1] - new_pair[1]
        if removed_a < 0 or removed_b < 0:
            return False
        if removed_a + removed_b != new_depth - old_depth:
            return False
    return True


def quotient_removal_witness(
    start: Counts, observations: Sequence[DepthObservation]
) -> Optional[str]:
    """Return a possible removal-label sequence, never a recovered actual past."""
    if not joint_predecessor_counts_feasible(start, observations):
        return None
    ordered = _ordered_observations(start, observations)
    assert ordered is not None
    pieces = []
    for (_, old_pair), (_, new_pair) in zip(ordered, ordered[1:]):
        pieces.append("A" * (old_pair[0] - new_pair[0]))
        pieces.append("B" * (old_pair[1] - new_pair[1]))
    return "".join(pieces)


def colex_threshold(a: int, b: int) -> int:
    """Number of words at these totals whose last letter is A."""
    a, b = _counts((a, b))
    return comb(a + b - 1, a - 1) if a else 0


def _code(code: Sequence[int]) -> ColexCode:
    if len(code) != 3:
        raise ValueError("a colex code must have A count, B count, and rank")
    a, b = _counts(code[:2])
    rank = _nat(code[2], "rank")
    if rank >= comb(a + b, a):
        raise ValueError("rank is outside its exact count fiber")
    return ColexCode(a, b, rank)


def colex_append(code: Sequence[int], event: str) -> ColexCode:
    a, b, rank = _code(code)
    event = _event(event)
    if event == "A":
        return ColexCode(a + 1, b, rank)
    return ColexCode(a, b + 1, colex_threshold(a, b + 1) + rank)


def colex_pop(code: Sequence[int]) -> Optional[tuple[ColexCode, str]]:
    a, b, rank = _code(code)
    if a + b == 0:
        return None
    threshold = colex_threshold(a, b)
    if rank < threshold:
        return ColexCode(a - 1, b, rank), "A"
    return ColexCode(a, b - 1, rank - threshold), "B"


def colex_encode(word: str) -> ColexCode:
    code = ColexCode(0, 0, 0)
    for event in _word(word):
        code = colex_append(code, event)
    return code


def colex_rank(word: str) -> int:
    return colex_encode(word).rank


def colex_unrank(a: int, b: int, rank: int) -> str:
    code = _code((a, b, rank))
    reverse_letters = []
    while code.a + code.b:
        result = colex_pop(code)
        assert result is not None
        code, event = result
        reverse_letters.append(event)
    return "".join(reversed(reverse_letters))


def history_information_bound(a: int, b: int) -> dict[str, int]:
    """Exact state count and fixed-width bits at fixed displayed totals."""
    a, b = _counts((a, b))
    possibilities = comb(a + b, a)
    return {
        "a": a,
        "b": b,
        "candidate_histories": possibilities,
        "minimum_fixed_width_bits": (possibilities - 1).bit_length(),
    }


def suffix_information_bound(a: int, b: int, suffix: str) -> dict[str, int]:
    """Exact additional state requirement, conditional on a feasible suffix."""
    a, b = _counts((a, b))
    suffix_a, suffix_b = count(suffix)
    if suffix_a > a or suffix_b > b:
        raise ValueError("the suffix is incompatible with the displayed totals")
    possibilities = comb(a + b - len(suffix), a - suffix_a)
    return {
        "candidate_prefixes": possibilities,
        "minimum_additional_fixed_width_bits": (possibilities - 1).bit_length(),
    }


def balanced_suffix_worst_case(n: int, k: int) -> dict[str, int]:
    n = _nat(n, "balanced count")
    k = _nat(k, "suffix width")
    unknown_length = max(0, 2 * n - k)
    possibilities = comb(unknown_length, unknown_length // 2)
    return {
        "n": n,
        "suffix_width": k,
        "maximum_candidate_prefixes": possibilities,
        "minimum_worst_case_additional_bits": (possibilities - 1).bit_length(),
    }


def finite_word_source(
    max_length: int, suffix_k: Optional[int] = None, include_pop: bool = True
) -> dict[str, Any]:
    """Native finite word model in the generic engine's input schema.

    The semantic observations are the two totals.  A suffix, if requested,
    augments portfolio access, not the source observation language.  Each
    action relation explicitly includes empty successor lists at undefined
    states.  State identifier ``w:AB`` denotes the literal word ``AB``.
    """
    max_length = _nat(max_length, "maximum length")
    if suffix_k is not None:
        suffix_k = _nat(suffix_k, "suffix width")
    words = list(all_words(max_length))
    state_id = {word: "w:" + word for word in words}
    observations = {state_id[word]: list(count(word)) for word in words}
    portfolio = {
        state_id[word]: (
            list(count(word))
            if suffix_k is None
            else [*count(word), tail_view(word, suffix_k)]
        )
        for word in words
    }
    actions: dict[str, dict[str, list[str]]] = {}
    for event in ("A", "B"):
        actions["append" + event] = {
            state_id[word]: [state_id[word + event]] if len(word) < max_length else []
            for word in words
        }
    if include_pop:
        actions["pop"] = {
            state_id[word]: [state_id[word[:-1]]] if word else [] for word in words
        }
    return {
        "name": f"free_AB_words_length_at_most_{max_length}",
        "states": [state_id[word] for word in words],
        "observations": observations,
        "actions": actions,
        "named_predicates": {},
        "portfolio": portfolio,
        "metadata": {
            "native_signature": ["empty", "appendA", "appendB"],
            "native_equations": [],
            "state_encoding": "w: followed by the literal chronological word",
            "strict_length_bound": max_length,
            "boundary_semantics": "appendA and appendB are undefined at maximum length",
            "finite_scope_only": True,
            "actual_pop": "the unique prefix of a nonempty selected free word",
            "portfolio_suffix_width": suffix_k,
            "state_count": len(words),
            "edge_count": sum(len(targets) for relation in actions.values() for targets in relation.values()),
            "unbounded_claim": "requires the accompanying structural-induction proof; finite testing alone does not establish it",
        },
    }


def finite_count_source(max_total: int, include_pred: bool = True) -> dict[str, Any]:
    """Finite commutative model; pred is a relation, not an actual past."""
    max_total = _nat(max_total, "maximum total")
    pairs = [(a, total - a) for total in range(max_total + 1) for a in range(total + 1)]
    state_id = {pair: f"c:{pair[0]}:{pair[1]}" for pair in pairs}
    observations = {state_id[pair]: list(pair) for pair in pairs}
    actions = {
        "appendA": {
            state_id[(a, b)]: [state_id[(a + 1, b)]] if a + b < max_total else []
            for a, b in pairs
        },
        "appendB": {
            state_id[(a, b)]: [state_id[(a, b + 1)]] if a + b < max_total else []
            for a, b in pairs
        },
    }
    if include_pred:
        actions["pred"] = {
            state_id[(a, b)]: [state_id[pair] for pair, _ in predecessor_alternatives(a, b)]
            for a, b in pairs
        }
    return {
        "name": f"commutative_AB_counts_total_at_most_{max_total}",
        "states": [state_id[pair] for pair in pairs],
        "observations": observations,
        "actions": actions,
        "named_predicates": {},
        "portfolio": observations.copy(),
        "metadata": {
            "native_signature": ["empty", "appendA", "appendB"],
            "native_equations": ["appendA(appendB(x)) = appendB(appendA(x))"],
            "state_encoding": "c:A-count:B-count",
            "strict_total_bound": max_total,
            "boundary_semantics": "appendA and appendB are undefined at maximum total",
            "finite_scope_only": True,
            "pred_semantics": "all inverse-construction alternatives; no historical predecessor is named",
            "state_count": len(pairs),
            "edge_count": sum(len(targets) for relation in actions.values() for targets in relation.values()),
        },
    }


def _removal_trace(start: Counts, labels: str) -> list[Counts]:
    a, b = start
    trace = [(a, b)]
    for event in labels:
        if event == "A":
            a -= 1
        else:
            b -= 1
        if a < 0 or b < 0:
            raise ValueError("illegal removal sequence")
        trace.append((a, b))
    return trace


def selftest(max_length: int = 12) -> dict[str, Any]:
    """Independent finite checks of native identities and adapter correctness."""
    max_length = _nat(max_length, "self-test maximum length")
    word_cases = 0
    path_edges = 0
    fibers: dict[Counts, set[int]] = {}
    for word in all_words(max_length):
        pair = count(word)
        code = colex_encode(word)
        assert code[:2] == pair
        assert colex_unrank(*code) == word
        fibers.setdefault(pair, set()).add(code.rank)
        actual = pop_actual(word)
        encoded = colex_pop(code)
        if actual is None:
            assert encoded is None
        else:
            prefix, label = actual
            assert encoded == (colex_encode(prefix), label)
        for event in ("A", "B"):
            assert colex_append(code, event) == colex_encode(append_event(word, event))
        vertices = path_vertices(word)
        assert vertices[0] == (0, 0) and vertices[-1] == pair
        for index, event in enumerate(word):
            difference = tuple(vertices[index + 1][i] - vertices[index][i] for i in (0, 1))
            assert difference == ((1, 0) if event == "A" else (0, 1))
            path_edges += 1
        word_cases += 1
    for (a, b), ranks in fibers.items():
        assert ranks == set(range(comb(a + b, a)))

    suffix_cases = 33
    for k in range(suffix_cases):
        example = last_k_separator(k)
        assert example["left_initial_view"] == example["right_initial_view"]
        assert example["left_final_counts"] == [1, 0]
        assert example["right_final_counts"] == [0, 1]

    depth_cases = 0
    for a in range(8):
        for b in range(8):
            endpoints = {(a, b)}
            for depth in range(a + b + 2):
                assert endpoints == set(predecessor_counts_after(a, b, depth))
                endpoints = {
                    successor
                    for pair in endpoints
                    for successor, _ in predecessor_alternatives(*pair)
                }
                depth_cases += 1

    joint_cases = 0
    for a in range(4):
        for b in range(4):
            start = (a, b)
            traces = [_removal_trace(start, labels) for labels in words_with_counts(a, b)]
            for first_depth in range(a + b + 1):
                for second_depth in range(first_depth, a + b + 1):
                    for first_pair in predecessor_counts_after(a, b, first_depth):
                        for second_pair in predecessor_counts_after(a, b, second_depth):
                            readings = [(first_depth, first_pair), (second_depth, second_pair)]
                            brute = any(
                                trace[first_depth] == first_pair and trace[second_depth] == second_pair
                                for trace in traces
                            )
                            assert joint_predecessor_counts_feasible(start, readings) == brute
                            witness = quotient_removal_witness(start, readings)
                            assert (witness is not None) == brute
                            if witness is not None:
                                trace = _removal_trace(start, witness)
                                assert all(trace[depth] == pair for depth, pair in readings)
                            joint_cases += 1
    assert not joint_predecessor_counts_feasible((2, 2), [(1, (2, 1)), (2, (0, 2))])
    assert joint_predecessor_counts_feasible((2, 2), [(2, (1, 1)), (1, (2, 1))])
    assert not joint_predecessor_counts_feasible((1, 1), [(1, (1, 0)), (1, (0, 1))])
    assert not joint_predecessor_counts_feasible((1, 1), [(0, (0, 0))])
    assert quotient_removal_witness((1, 1), []) == ""

    suffix_bound_cases = 0
    for n in range(7):
        for k in range(2 * n + 3):
            observed_suffixes = {tail_view(word, k) for word in words_with_counts(n, n)}
            maximum = max(suffix_information_bound(n, n, suffix)["candidate_prefixes"] for suffix in observed_suffixes)
            assert maximum == balanced_suffix_worst_case(n, k)["maximum_candidate_prefixes"]
            suffix_bound_cases += 1

    free = finite_word_source(5)
    quotient = finite_count_source(5)
    known = set(free["states"])
    for action, relation in free["actions"].items():
        for source, targets in relation.items():
            assert set(targets) <= known
            word = source[2:]
            if action.startswith("append"):
                event = action[-1]
                assert targets == (["w:" + word + event] if len(word) < 5 else [])
            else:
                assert targets == (["w:" + word[:-1]] if word else [])
    for a in range(6):
        for b in range(6 - a):
            images = {
                count(word[:-1])
                for word in words_with_counts(a, b)
                if word
            }
            assert images == {pair for pair, _ in predecessor_alternatives(a, b)}
    assert free["metadata"]["state_count"] == 63
    assert free["metadata"]["edge_count"] == 124
    assert quotient["metadata"]["state_count"] == 21

    invalid_calls = [
        lambda: count("AC"),
        lambda: tail_view("A", -1),
        lambda: predecessor_counts_after(0, 0, -1),
        lambda: colex_unrank(1, 1, 2),
        lambda: suffix_information_bound(1, 0, "B"),
        lambda: history_information_bound(True, 1),
    ]
    for call in invalid_calls:
        try:
            call()
        except ValueError:
            pass
        else:
            raise AssertionError("invalid native input was accepted")

    return {
        "status": "passed",
        "max_word_length_tested": max_length,
        "word_codec_cases": word_cases,
        "fixed_count_rank_fibers_checked": len(fibers),
        "lattice_edges_checked": path_edges,
        "last_k_examples_checked": suffix_cases,
        "quotient_depth_cases": depth_cases,
        "joint_branch_pairs_checked": joint_cases,
        "suffix_information_cases": suffix_bound_cases,
        "invalid_input_cases": len(invalid_calls),
        "finite_word_source": {
            "strict_length_bound": 5,
            "states": free["metadata"]["state_count"],
            "edges": free["metadata"]["edge_count"],
        },
        "finite_quotient_source": {
            "strict_total_bound": 5,
            "states": quotient["metadata"]["state_count"],
            "edges": quotient["metadata"]["edge_count"],
        },
        "scope_warning": "These exhaustive finite checks support implementation correctness; unbounded coverage uses the separately supplied induction proof.",
    }


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    check = commands.add_parser("selftest", help="run exact native checks")
    check.add_argument("--max-length", type=int, default=12)
    source = commands.add_parser("source", help="emit a finite free-word source JSON")
    source.add_argument("--max-length", type=int, default=6)
    source.add_argument("--suffix-k", type=int)
    source.add_argument("--without-pop", action="store_true")
    quotient = commands.add_parser("quotient-source", help="emit a finite commutative source JSON")
    quotient.add_argument("--max-total", type=int, default=6)
    quotient.add_argument("--without-pred", action="store_true")
    encode = commands.add_parser("encode", help="encode a selected word")
    encode.add_argument("word")
    decode = commands.add_parser("decode", help="decode exact totals and colex rank")
    decode.add_argument("a", type=int)
    decode.add_argument("b", type=int)
    decode.add_argument("rank", type=int)
    args = parser.parse_args(argv)
    if args.command in (None, "selftest"):
        result = selftest(getattr(args, "max_length", 12))
    elif args.command == "source":
        result = finite_word_source(args.max_length, args.suffix_k, not args.without_pop)
    elif args.command == "quotient-source":
        result = finite_count_source(args.max_total, not args.without_pred)
    elif args.command == "encode":
        code = colex_encode(args.word)
        result = {"word": args.word, "code": list(code), **history_information_bound(code.a, code.b)}
    else:
        result = {"word": colex_unrank(args.a, args.b, args.rank)}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
