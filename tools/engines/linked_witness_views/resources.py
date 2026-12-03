"""Compare binary-cell representations, with executable encodings and finite checks.

The cost model counts auxiliary binary cells, cells probed by a named-position
reading, and cells changed by an edit. The target count is separate; on the
0/1-count workload every successful insertion/deletion changes its one bit.
Only ``target`` and ``cells`` below depend on the selected source. Python object
overhead, static program text, n, and the chosen scheme are not comparator bits.
Temporary arithmetic is discarded after an operation. Edit-internal reads and
arithmetic time are not charged by this comparator.

Run ``python resources.py`` for measured endpoints and exhaustive rank checks.
The accompanying mathematical proof, rather than finite tests, supplies the
quantifiers over all designs and every n.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
from typing import Iterable, Sequence


def _choose(n: int, k: int) -> int:
    return comb(n, k) if 0 <= k <= n else 0


def ceil_log2(value: int) -> int:
    if value < 1:
        raise ValueError("The number of alternatives must be positive")
    return (value - 1).bit_length()


def rank_binary(word: Iterable[int]) -> int:
    """Zero-based lexicographic rank among words with this weight; 0 precedes 1."""
    word = tuple(word)
    if any(bit not in (0, 1) for bit in word):
        raise ValueError("A binary word has only 0 and 1 entries")
    remaining = sum(word)
    rank = 0
    for position, bit in enumerate(word):
        if bit:
            rank += _choose(len(word) - position - 1, remaining)
            remaining -= 1
    return rank


def unrank_binary(n: int, k: int, rank: int) -> tuple[int, ...]:
    """Inverse lexicographic unranking without a table of source words."""
    if n < 0 or not 0 <= k <= n or not 0 <= rank < _choose(n, k):
        raise ValueError("The requested rank is outside the declared fibre")
    answer = []
    remaining = k
    for position in range(n):
        zeros = _choose(n - position - 1, remaining)
        if rank < zeros:
            answer.append(0)
        else:
            answer.append(1)
            rank -= zeros
            remaining -= 1
    return tuple(answer)


def hamming_ball_size(b: int, u: int, alphabet_size: int = 2) -> int:
    if b < 0 or u < 0 or alphabet_size < 2:
        raise ValueError("Require b >= 0, u >= 0, and alphabet_size >= 2")
    return sum(comb(b, j) * (alphabet_size - 1) ** j for j in range(min(b, u) + 1))


def minimum_update_bound(n: int, b: int, alphabet_size: int = 2) -> int:
    """Least u not excluded by the sharp unrestricted-reading star bound."""
    if n < 1 or b < 0 or alphabet_size < 2 or n > alphabet_size ** b:
        raise ValueError("The declared memory cannot distinguish all successors")
    for u in range(b + 1):
        if hamming_ball_size(b, u, alphabet_size) >= n:
            return u
    raise AssertionError("Finite alphabet capacity calculation is inconsistent")


def ball_star_codes(n: int, b: int, u: int) -> tuple[tuple[int, ...], ...]:
    """A sharp update construction: zero is the centre, n successors use this ball.

    The generated codebook is a finite witness-independent description of a
    design. Only one b-bit code is current state. Equality queries may read b bits.
    """
    if n < 1 or b < 0 or u < 0 or n > hamming_ball_size(b, u):
        raise ValueError("Too many requested successors for this Hamming ball")
    codes = []
    for weight in range(min(b, u) + 1):
        for support in combinations(range(b), weight):
            support = set(support)
            codes.append(tuple(int(j in support) for j in range(b)))
            if len(codes) == n:
                return tuple(codes)
    raise AssertionError("Hamming ball enumeration is inconsistent")


def positive_certificate_size(codes: Sequence[Sequence[int]], chosen: int) -> int:
    """Exhaustively find the smallest bit subset distinguishing one current code.

    Every exact adaptive equality reader must probe such a subset on its positive
    execution. This routine computes the finite lower bound without using a reader.
    """
    codes = tuple(tuple(code) for code in codes)
    if not codes or not 0 <= chosen < len(codes) or len(set(codes)) != len(codes):
        raise ValueError("Require distinct codewords and a valid chosen index")
    b = len(codes[0])
    if any(len(code) != b or any(bit not in (0, 1) for bit in code) for code in codes):
        raise ValueError("Codes must be binary words of the same length")
    for count in range(b + 1):
        for inspected in combinations(range(b), count):
            if all(j == chosen or any(codes[j][p] != codes[chosen][p] for p in inspected)
                   for j in range(len(codes))):
                return count
    raise AssertionError("Distinct codewords lack a separating full reading")


def fixed_weight_literal_classes(n: int, k: int) -> int:
    """Finite check of the one-probe lower bound: predicates modulo negation."""
    if n < 1 or not 0 <= k <= n:
        raise ValueError("Invalid binary fibre")
    words = [word for word in product((0, 1), repeat=n) if sum(word) == k]
    literals = set()
    for position in range(n):
        values = tuple(word[position] for word in words)
        if len(set(values)) == 1:
            continue
        negated = tuple(1 - value for value in values)
        literals.add(min(values, negated))
    return len(literals)


@dataclass(frozen=True)
class EditCost:
    auxiliary: int
    target: int

    @property
    def total(self) -> int:
        return self.auxiliary + self.target


class StarMachine:
    """Executable selected-source state for the count-0/count-1 workload.

    Legal calls alternate ``insert(i)`` at zero with ``delete(i)`` at the selected
    singleton. A different deletion is disabled. Other full-system local edits
    leave this restricted workload and are deliberately not this class's API.

    Persistent witness-dependent state is exactly one target bit and ``b`` binary
    cells. There is no saved current index, source word, address map, or read cache.
    """

    __slots__ = ("n", "scheme", "b", "target", "cells")

    def __init__(self, n: int, scheme: str):
        if n < 1 or scheme not in ("packed", "unary"):
            raise ValueError("Require n >= 1 and scheme packed or unary")
        self.n = n
        self.scheme = scheme
        self.b = ceil_log2(n) if scheme == "packed" else n
        self.target = 0
        self.cells = [0] * self.b

    def _check_position(self, position: int) -> None:
        if not isinstance(position, int) or not 0 <= position < self.n:
            raise ValueError("Position is outside the source word")

    def _code(self, position: int) -> list[int]:
        if self.scheme == "unary":
            return [int(j == position) for j in range(self.n)]
        return [(position >> shift) & 1 for shift in range(self.b - 1, -1, -1)]

    def _replace(self, values: Sequence[int], target: int) -> EditCost:
        # Values and the returned cost are temporary output, never retained state.
        auxiliary = sum(old != new for old, new in zip(self.cells, values))
        cost = EditCost(auxiliary, int(self.target != target))
        self.cells[:] = values
        self.target = target
        return cost

    def read(self, position: int) -> tuple[int, int]:
        """Return the actual named source bit and the number of auxiliary probes."""
        self._check_position(position)
        if self.target == 0:
            return 0, 0
        if self.scheme == "unary":
            return self.cells[position], 1
        for index in range(self.b):
            wanted = (position >> (self.b - 1 - index)) & 1
            if self.cells[index] != wanted:
                return 0, index + 1
        return 1, self.b

    def resume(self) -> tuple[int, ...]:
        """Decode the exact selected word; the returned word is not cached."""
        if self.target == 0:
            return (0,) * self.n
        if self.scheme == "unary":
            return tuple(self.cells)
        selected = 0
        for bit in self.cells:
            selected = 2 * selected + bit
        return tuple(int(j == selected) for j in range(self.n))

    def insert(self, position: int) -> EditCost:
        self._check_position(position)
        if self.target != 0:
            raise ValueError("Insertion is outside the count-0/count-1 workload")
        return self._replace(self._code(position), 1)

    def delete(self, position: int) -> EditCost:
        self._check_position(position)
        if self.target != 1 or self.read(position)[0] != 1:
            raise ValueError("The named position is not an enabled deletion")
        return self._replace([0] * self.b, 0)


def measure_star(n: int, scheme: str) -> dict[str, int | str]:
    worst_read = worst_auxiliary = worst_total = 0
    b = StarMachine(n, scheme).b
    for chosen in range(n):
        machine = StarMachine(n, scheme)
        insertion = machine.insert(chosen)
        for position in range(n):
            value, probes = machine.read(position)
            if value != int(chosen == position):
                raise AssertionError("The selected-source reading is incorrect")
            worst_read = max(worst_read, probes)
        if machine.resume() != tuple(int(j == chosen) for j in range(n)):
            raise AssertionError("The retained source cannot be resumed exactly")
        deletion = machine.delete(chosen)
        if machine.resume() != (0,) * n:
            raise AssertionError("Deletion did not select the all-zero source")
        worst_auxiliary = max(worst_auxiliary, insertion.auxiliary, deletion.auxiliary)
        worst_total = max(worst_total, insertion.total, deletion.total)
    return {"n": n, "scheme": scheme, "auxiliary_bits": b,
            "read_probes": worst_read, "auxiliary_changes": worst_auxiliary,
            "target_changes": 1, "total_changes": worst_total,
            "readings_checked": n * n, "edits_checked": 2 * n}


def render_star_svg(machine: StarMachine) -> str:
    """Export the addressable cell drawing, with no extra selected-index label.

    The export is a snapshot artifact, not additional comparator memory. Its cell
    addresses and layout depend only on n and the selected design convention.
    """
    columns = min(max(machine.b, 1), 16)
    rows = max(1, (machine.b + columns - 1) // columns)
    width = max(480, 56 * columns + 48)
    height = 162 + rows * 66
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#ffffff"/>',
             '<g font-family="monospace" fill="#172335">',
             f'<text x="24" y="30" font-size="18">{machine.scheme} cells; n = {machine.n}</text>',
             '<text x="24" y="62" font-size="13">Target count</text>',
             '<rect x="150" y="42" width="38" height="30" fill="#eef3fa" stroke="#8393a6"/>',
             f'<text x="165" y="63" font-size="18">{machine.target}</text>',
             f'<text x="24" y="103" font-size="13">Auxiliary storage: {machine.b} binary cells</text>']
    for address, bit in enumerate(machine.cells):
        x, y = 24 + 56 * (address % columns), 120 + 66 * (address // columns)
        label = f"x{address}" if machine.scheme == "unary" else f"r{address}"
        parts += [f'<rect x="{x}" y="{y}" width="40" height="32" fill="#eef3fa" stroke="#8393a6"/>',
                  f'<text x="{x + 15}" y="{y + 23}" font-size="19">{bit}</text>',
                  f'<text x="{x}" y="{y + 48}" font-size="11">{label}</text>']
    if machine.b == 0:
        parts.append('<text x="24" y="143" font-size="13">No auxiliary bits required.</text>')
    parts.append('</g></svg>')
    return "\n".join(parts)


def resource_report(max_m: int = 6, rank_max_n: int = 8) -> dict:
    if max_m < 2 or rank_max_n < 1:
        raise ValueError("Require max_m >= 2 and rank_max_n >= 1")
    ranks_checked = 0
    for n in range(1, rank_max_n + 1):
        for k in range(n + 1):
            words = [word for word in product((0, 1), repeat=n) if sum(word) == k]
            for expected_rank, word in enumerate(words):
                if rank_binary(word) != expected_rank or unrank_binary(n, k, expected_rank) != word:
                    raise AssertionError("Rank/unrank disagrees with independent enumeration")
                ranks_checked += 1
    endpoints = []
    for m in range(2, max_m + 1):
        n = 2 ** m
        packed, unary = measure_star(n, "packed"), measure_star(n, "unary")
        if (packed["auxiliary_bits"], packed["read_probes"], packed["auxiliary_changes"]) != (m, m, m):
            raise AssertionError("Packed endpoint measurements disagree with the theorem")
        if (unary["auxiliary_bits"], unary["read_probes"], unary["auxiliary_changes"]) != (n, 1, 1):
            raise AssertionError("Unary endpoint measurements disagree with the theorem")
        endpoints.append({"m": m, "universal_minimum_bits": m,
                          "minimum_update_at_minimum_bits": minimum_update_bound(n, m),
                          "packed": packed, "unary": unary})
    return {"comparator": "binary addressable cells; target counted separately",
            "scope": "selected exact resumption and membership; local count-0/count-1 workload",
            "ranks_checked": ranks_checked, "rank_max_n": rank_max_n,
            "endpoints": endpoints,
            "qualification": "Finite checks supplement the all-n proof; they do not quantify over all designs."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-m", type=int, default=6)
    parser.add_argument("--rank-max-n", type=int, default=8)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--svg-dir", type=Path)
    args = parser.parse_args()
    report = resource_report(args.max_m, args.rank_max_n)
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    else:
        print(text, end="")
    if args.svg_dir:
        args.svg_dir.mkdir(parents=True, exist_ok=True)
        for scheme in ("packed", "unary"):
            machine = StarMachine(8, scheme)
            machine.insert(5)
            (args.svg_dir / f"resource-{scheme}.svg").write_text(render_star_svg(machine))


if __name__ == "__main__":
    main()
