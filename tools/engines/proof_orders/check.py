"""Check graph validity, boundaries, proof meaning and the explanation of a difference."""
import argparse
from collections import Counter
from itertools import combinations
import json
import sys
from pathlib import Path

from interface import legend, observe_difference, read_diagram, read_source


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tag_word(compiler, start, word):
    tags = []
    state = start
    for action in word:
        phase = compiler.phase[state]
        state = compiler._step(state, action)
        tags.extend((phase, a) for a in compiler.expansions[phase].get(action, (action,)))
    return tags, state


def check_source_meaning(compiler, diagram, start, word):
    expected, end = tag_word(compiler, start, word)
    require((start, end) == (diagram.source, diagram.target), "Wrong source or target")
    actual, _ = tag_word(compiler, start, compiler.decode(diagram))
    require(Counter(expected) == Counter(actual), "Wrong multiset of proof steps")
    for a, b in combinations(sorted(set(expected)), 2):
        if compiler._dependent(a, b):
            require([t for t in actual if t in (a, b)] == [t for t in expected if t in (a, b)],
                    f"Incorrect order of dependent tags {a}, {b}")


def check(compiler, source, report):
    require(report["phases"] == legend(compiler), "Reported proof rules do not match source")
    require(len(report["parts"]) == len(source["parts"]), "Incorrect number of proof segments")
    state = source["start"]
    for word, record in zip(source["parts"], report["parts"]):
        diagram = read_diagram(compiler, record)
        check_source_meaning(compiler, diagram, state, word)
        state = diagram.target
    result = read_diagram(compiler, report["composite"])
    check_source_meaning(compiler, result, source["start"], [a for word in source["parts"] for a in word])
    representative = report["representative"]
    require(isinstance(representative, list) and all(isinstance(a, str) for a in representative),
            "Invalid representative path")
    check_source_meaning(compiler, result, source["start"], representative)
    equal = None
    if "compare" in source:
        other = read_diagram(compiler, report["comparison"])
        check_source_meaning(compiler, other, source["start"], source["compare"])
        diff = observe_difference(compiler, result, other)
        require(json.loads(json.dumps(diff)) == report["difference"], "Incorrect difference observation")
        equal = diff is None
    else:
        require("comparison" not in report and "difference" not in report, "Unexpected comparison")
    return {"verified": True, "boundary": [result.source, result.target],
            "vertices": len(result.labels), "equal_to_comparison": equal}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        compiler, source = read_source(args.source)
        result = check(compiler, source, json.loads(args.report.read_text(encoding="utf-8")))
        print(json.dumps(result))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Proof check failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
