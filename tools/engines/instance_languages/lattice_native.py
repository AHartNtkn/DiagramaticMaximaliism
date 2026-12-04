"""Derive positive and negative irreducible tests from native operations."""
from __future__ import annotations

from typing import Any, Sequence


Table = list[list[int]]
Native = dict[str, Any]


def _table(value: Sequence[Sequence[int]], name: str, n: int) -> Table:
    if len(value) != n:
        raise ValueError(f"{name} must have {n} rows")
    result: Table = []
    for row in value:
        if len(row) != n:
            raise ValueError(f"every {name} row must have {n} entries")
        if any(type(x) is not int or not 0 <= x < n for x in row):
            raise ValueError(f"{name} entries must be integers from 0 through {n - 1}")
        result.append(list(row))
    return result


def analyze_lattice(meet: Sequence[Sequence[int]], join: Sequence[Sequence[int]]) -> Native:
    """Validate a nonempty finite lattice and derive both binary test systems.

    ``codes_meet[x]`` selects the join-irreducibles below x.  Meet is bitwise
    intersection; join is ``closure`` after bitwise union.

    ``codes_join[x]`` selects the meet-irreducibles m for which x is not below m.
    Join is bitwise union; meet is ``interior`` after bitwise intersection.

    A support bitset records the native states on which the corresponding
    binary test is true.  The same support-to-threshold compiler can consume
    these supports and the metric compiler's cut supports.
    """
    n = len(meet)
    if n == 0:
        raise ValueError("a finite lattice must be nonempty")
    meet = _table(meet, "meet", n)
    join = _table(join, "join", n)
    for x in range(n):
        if meet[x][x] != x or join[x][x] != x:
            raise ValueError(f"idempotence fails at {x}")
        for y in range(n):
            if meet[x][y] != meet[y][x] or join[x][y] != join[y][x]:
                raise ValueError(f"commutativity fails at {(x, y)}")
            if meet[x][join[x][y]] != x or join[x][meet[x][y]] != x:
                raise ValueError(f"absorption fails at {(x, y)}")
            for z in range(n):
                if meet[meet[x][y]][z] != meet[x][meet[y][z]]:
                    raise ValueError(f"meet associativity fails at {(x, y, z)}")
                if join[join[x][y]][z] != join[x][join[y][z]]:
                    raise ValueError(f"join associativity fails at {(x, y, z)}")

    leq = [[meet[x][y] == x for y in range(n)] for x in range(n)]
    bottom = next(x for x in range(n) if all(leq[x]))
    top = next(x for x in range(n) if all(leq[y][x] for y in range(n)))
    join_irreducibles = [
        x for x in range(n)
        if x != bottom and all(
            join[a][b] != x or a == x or b == x
            for a in range(n) for b in range(n)
        )
    ]
    meet_irreducibles = [
        x for x in range(n)
        if x != top and all(
            meet[a][b] != x or a == x or b == x
            for a in range(n) for b in range(n)
        )
    ]
    supports_meet = [
        sum(1 << x for x in range(n) if leq[j][x])
        for j in join_irreducibles
    ]
    supports_join = [
        sum(1 << x for x in range(n) if not leq[x][m])
        for m in meet_irreducibles
    ]
    return {
        "n": n, "meet": meet, "join": join, "leq": leq,
        "join_irreducibles": join_irreducibles,
        "meet_irreducibles": meet_irreducibles,
        "supports_meet": supports_meet, "supports_join": supports_join,
    }
