"""Independent comparisons for the submitted implementation. Pass the extracted Q145-solution directory."""

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
import sys


def binary_role_permutations():
    intervals = [(start, size) for size in (2, 4, 8) for start in range(0, 8, size)]
    identity = tuple(range(8))
    seen, queue = {identity}, [identity]
    while queue:
        row = queue.pop()
        for start, size in intervals:
            mid = start + size // 2
            end = start + size
            after = row[:start] + row[mid:end] + row[start:mid] + row[end:]
            if after not in seen:
                seen.add(after)
                queue.append(after)
    return seen


def patterns(prefix=()):
    if len(prefix) == 8:
        yield prefix
        return
    for value in range(max(prefix, default=-1) + 2):
        yield from patterns(prefix + (value,))


def check_charts():
    from engine import OrbitChart
    permutations = binary_role_permutations()
    assert len(permutations) == 128
    histogram = Counter()
    ranks = transports = 0
    for i, row in enumerate(patterns()):
        expected = {tuple(row[k] for k in perm) for perm in permutations}
        chart = OrbitChart(row)
        assert chart.count == len(expected) and chart.bits == (len(expected) - 1).bit_length()
        decoded = {chart.unrank(rank): rank for rank in range(chart.count)}
        assert set(decoded) == expected and all(chart.rank(word) == rank for word, rank in decoded.items())
        ranks += len(expected)
        histogram[len(expected)] += 1
        if i % 113 == 0:
            def first(x):
                return x % 3 - 1

            def second(x):
                return int(x < 0)

            for rank in sorted({0, chart.count // 2, chart.count - 1}):
                image, intermediate = chart.transport(rank, first)
                final, index = image.transport(intermediate, second)
                assert final.unrank(index) == tuple(second(first(x)) for x in chart.unrank(rank))
                transports += 1
    print(f"{sum(histogram.values())} eight-role patterns, {ranks} ranks, {transports} two-stage transports")


def check_unsynchronized_histories():
    from controls import Pair, Triple, nested_map
    shared_source = Pair(Pair("a", "b"), Pair("c", "d"))
    colors = ("red", "blue")
    outcomes = set()
    for outer, left, middle, right in product(colors, repeat=4):
        inners = [Triple(color, frozenset(range(3*i, 3*i+3))) for i, color in enumerate((left, middle, right))]
        origin = Triple(outer, frozenset(inners))
        mapping = ("a", "a", "b", "a", "a", "b", "c", "c", "d")
        assert nested_map(origin, mapping.__getitem__, 2, "majority") == shared_source
        outcomes.add(nested_map(origin, mapping.__getitem__, 2, "mixed"))
    kinds = Counter(type(v).__name__ for v in outcomes)
    assert kinds == {"Pair": 8, "Triple": 4}
    print(f"16 colorings, {len(outcomes)} partners, {kinds['Pair']} ordered pairs, {kinds['Triple']} colored triples")


def check_tagged_product():
    from engine import FiniteReader, Native, finite_alignment
    a = Native("atom")
    unit = Native("power", (a,), degree=0)
    left = Native("sum", (a, a))
    right = Native("product", (a, Native("sum", (unit, unit))))
    baseline = finite_alignment(left, right)
    assert len(baseline["solutions"]) == 2
    labels = ("oak", "maple", "gum", "ash")
    checked = 0
    for code in baseline["solutions"]:
        reader = FiniteReader(left, right, code)
        for images in product(("p", "q"), repeat=4):
            relabel = dict(zip(labels, images)).__getitem__
            for item in left.items(labels):
                partner = reader.forward(item)
                assert reader.backward(partner) == item
                assert reader.forward(left.act(item, relabel)) == right.act(partner, relabel)
                checked += 1
    print(f"2 natural readers found; {checked} native squares and inverses checked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission", type=Path)
    sys.path.insert(0, str(parser.parse_args().submission.resolve()))
    check_charts()
    check_unsynchronized_histories()
    check_tagged_product()
