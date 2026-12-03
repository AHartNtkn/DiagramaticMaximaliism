"""Minimum chain coordinates for the ideals of a finite poset or a distributive lattice."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from collections import deque
from dataclasses import dataclass
from itertools import combinations
from typing import Callable, Iterable, Sequence


@dataclass(frozen=True)
class Poset:
    labels: tuple[str, ...]
    leq: tuple[tuple[bool, ...], ...]

    @classmethod
    def from_edges(
        cls, labels: Sequence[str], edges: Iterable[tuple[int, int]]
    ) -> "Poset":
        labels = tuple(labels)
        if len(set(labels)) != len(labels):
            raise ValueError("Labels must be distinct.")
        n = len(labels)
        leq = [[i == j for j in range(n)] for i in range(n)]
        for i, j in edges:
            if type(i) is not int or type(j) is not int or not 0 <= i < n or not 0 <= j < n:
                raise ValueError("An edge has an unknown endpoint.")
            leq[i][j] = True
        for k in range(n):
            for i in range(n):
                if leq[i][k]:
                    for j in range(n):
                        leq[i][j] = leq[i][j] or leq[k][j]
        if any(
            leq[i][j] and leq[j][i]
            for i in range(n)
            for j in range(i + 1, n)
        ):
            raise ValueError("The edge relation has a directed cycle.")
        return cls(labels, tuple(tuple(row) for row in leq))

    def check(self) -> None:
        n = len(self.labels)
        if len(set(self.labels)) != n:
            raise ValueError("Labels must be distinct.")
        if len(self.leq) != n or any(len(row) != n for row in self.leq):
            raise ValueError("The order matrix has the wrong dimensions.")
        if any(type(x) is not bool for row in self.leq for x in row):
            raise ValueError("The order matrix must be Boolean.")
        for i in range(n):
            if not self.leq[i][i]:
                raise ValueError("The order is not reflexive.")
            for j in range(n):
                if i != j and self.leq[i][j] and self.leq[j][i]:
                    raise ValueError("The order is not antisymmetric.")
                for k in range(n):
                    if self.leq[i][j] and self.leq[j][k] and not self.leq[i][k]:
                        raise ValueError("The order is not transitive.")

    def is_ideal(self, subset: frozenset[int]) -> bool:
        n = len(self.labels)
        return (
            all(type(i) is int and 0 <= i < n for i in subset)
            and all(
                not self.leq[q][p] or q in subset
                for p in subset
                for q in range(n)
            )
        )


@dataclass(frozen=True)
class Certificate:
    chains: tuple[tuple[int, ...], ...]
    antichain: tuple[int, ...]


def construct_certificate(poset: Poset) -> Certificate:
    """Use augmenting paths in the strict-comparability bipartite graph."""
    poset.check()
    n = len(poset.labels)
    edges = [
        [j for j in range(n) if i != j and poset.leq[i][j]]
        for i in range(n)
    ]
    mate_left = [-1] * n
    mate_right = [-1] * n
    while True:
        reached_left = {i for i in range(n) if mate_left[i] == -1}
        reached_right: set[int] = set()
        predecessor_right: dict[int, int] = {}
        queue = deque(sorted(reached_left))
        free_right = -1
        while queue and free_right == -1:
            i = queue.popleft()
            for j in edges[i]:
                if mate_left[i] == j or j in reached_right:
                    continue
                reached_right.add(j)
                predecessor_right[j] = i
                if mate_right[j] == -1:
                    free_right = j
                    break
                predecessor = mate_right[j]
                if predecessor not in reached_left:
                    reached_left.add(predecessor)
                    queue.append(predecessor)
        if free_right == -1:
            break
        j = free_right
        while j != -1:
            i = predecessor_right[j]
            previous_j = mate_left[i]
            mate_left[i] = j
            mate_right[j] = i
            j = previous_j
    chains = []
    for first in range(n):
        if mate_right[first] != -1:
            continue
        chain = []
        current = first
        while current != -1:
            chain.append(current)
            current = mate_left[current]
        chains.append(tuple(chain))
    antichain = tuple(sorted(reached_left - reached_right))
    return Certificate(tuple(chains), antichain)


def check_certificate(poset: Poset, certificate: Certificate) -> None:
    """Check the source order, a chain partition, and an equal-sized antichain.

    This checker does not run or trust the matching construction.
    """
    poset.check()
    n = len(poset.labels)
    chains, antichain = certificate.chains, certificate.antichain
    if any(not chain for chain in chains):
        raise ValueError("A chain is empty.")
    if any(type(p) is not int for chain in chains for p in chain):
        raise ValueError("A chain contains a non-integer vertex index.")
    if sorted(p for chain in chains for p in chain) != list(range(n)):
        raise ValueError("The chains do not partition the source poset.")
    for chain in chains:
        for p, q in zip(chain, chain[1:]):
            if p == q or not poset.leq[p][q]:
                raise ValueError("A chain is not increasing in the source.")
    if len(set(antichain)) != len(antichain):
        raise ValueError("The antichain repeats a vertex.")
    if any(type(p) is not int or not 0 <= p < n for p in antichain):
        raise ValueError("The antichain has an unknown vertex.")
    for p, q in combinations(antichain, 2):
        if poset.leq[p][q] or poset.leq[q][p]:
            raise ValueError("The claimed antichain has a comparable pair.")
    if len(chains) != len(antichain):
        raise ValueError("The upper and lower dimension certificates disagree.")


class Coordinates:
    def __init__(self, poset: Poset, certificate: Certificate):
        check_certificate(poset, certificate)
        self.poset = poset
        self.chains = certificate.chains
        self.dimension = len(self.chains)
        self.position = {
            p: (i, r)
            for i, chain in enumerate(self.chains)
            for r, p in enumerate(chain, 1)
        }
        self.down_vectors = []
        self.delete_vectors = []
        for p in range(len(poset.labels)):
            down = [0] * self.dimension
            delete = [len(chain) for chain in self.chains]
            for q, (i, r) in self.position.items():
                if poset.leq[q][p]:
                    down[i] = max(down[i], r)
                if poset.leq[p][q]:
                    delete[i] = min(delete[i], r - 1)
            self.down_vectors.append(tuple(down))
            self.delete_vectors.append(tuple(delete))

    def valid(self, cuts: tuple[int, ...]) -> bool:
        if len(cuts) != self.dimension:
            return False
        if any(
            type(t) is not int or not 0 <= t <= len(chain)
            for t, chain in zip(cuts, self.chains)
        ):
            return False
        for chain, t in zip(self.chains, cuts):
            if t:
                required = self.down_vectors[chain[t - 1]]
                if any(cut < lower for cut, lower in zip(cuts, required)):
                    return False
        return True

    def load_prefixes(self, contains: Callable[[int], bool]) -> tuple[int, ...]:
        """Load a promised ideal using binary search on each chain.

        With random access to membership, each chain of length n costs at
        most ceil(log2(n+1)) reads. Validation of an arbitrary subset is
        separate: encode() performs the full downward-closure check.
        """
        cuts = []
        for chain in self.chains:
            low, high = 0, len(chain)
            while low < high:
                middle = (low + high) // 2
                if contains(chain[middle]):
                    low = middle + 1
                else:
                    high = middle
            cuts.append(low)
        return tuple(cuts)

    def encode(self, ideal: frozenset[int]) -> tuple[int, ...]:
        if not self.poset.is_ideal(ideal):
            raise ValueError("The input set is not a source ideal.")
        cuts = [0] * self.dimension
        for p in ideal:
            i, r = self.position[p]
            cuts[i] = max(cuts[i], r)
        return tuple(cuts)

    def decode(self, cuts: tuple[int, ...]) -> frozenset[int]:
        if not self.valid(cuts):
            raise ValueError("The coordinates violate ideal compatibility.")
        return frozenset(
            p for chain, t in zip(self.chains, cuts) for p in chain[:t]
        )

    def _check_vertex(self, p):
        if type(p) is not int or not 0 <= p < len(self.poset.labels):
            raise ValueError("Unknown source vertex.")

    def insert_downset(self, cuts: tuple[int, ...], p: int) -> tuple[int, ...]:
        """Precondition: cuts is valid and p is a source vertex."""
        self._check_vertex(p)
        return tuple(max(x, y) for x, y in zip(cuts, self.down_vectors[p]))

    def delete_upset(self, cuts: tuple[int, ...], p: int) -> tuple[int, ...]:
        """Precondition: cuts is valid and p is a source vertex."""
        self._check_vertex(p)
        return tuple(min(x, y) for x, y in zip(cuts, self.delete_vectors[p]))


@dataclass(frozen=True)
class LatticeTables:
    join: tuple[tuple[int, ...], ...]
    meet: tuple[tuple[int, ...], ...]

    def check(self, labels=None) -> None:
        """O(N^3) validation of lattice and distributive identities."""
        n = len(self.join)
        if n == 0 or len(self.meet) != n:
            raise ValueError("A finite lattice must have a nonempty domain.")
        for table in (self.join, self.meet):
            if len(table) != n or any(len(row) != n for row in table):
                raise ValueError("A table has the wrong dimensions.")
            if any(type(value) is not int or not 0 <= value < n for row in table for value in row):
                raise ValueError("A table result is outside the domain.")
        labels = range(n) if labels is None else labels
        join, meet = self.join, self.meet
        for a in range(n):
            if join[a][a] != a or meet[a][a] != a:
                raise ValueError(f"Idempotence fails at {labels[a]!r}.")
            for b in range(n):
                if join[a][b] != join[b][a] or meet[a][b] != meet[b][a]:
                    raise ValueError(f"Commutativity fails at {labels[a]!r}, {labels[b]!r}.")
                if join[a][meet[a][b]] != a or meet[a][join[a][b]] != a:
                    raise ValueError(f"Absorption fails at {labels[a]!r}, {labels[b]!r}.")
                for c in range(n):
                    if join[join[a][b]][c] != join[a][join[b][c]]:
                        raise ValueError(f"Join associativity fails at {labels[a]!r}, {labels[b]!r}, {labels[c]!r}.")
                    if meet[meet[a][b]][c] != meet[a][meet[b][c]]:
                        raise ValueError(f"Meet associativity fails at {labels[a]!r}, {labels[b]!r}, {labels[c]!r}.")
                    if meet[a][join[b][c]] != join[meet[a][b]][meet[a][c]]:
                        raise ValueError(f"Meet-over-join distributivity fails at {labels[a]!r}, {labels[b]!r}, {labels[c]!r}.")
                    if join[a][meet[b][c]] != meet[join[a][b]][join[a][c]]:
                        raise ValueError(f"Join-over-meet distributivity fails at {labels[a]!r}, {labels[b]!r}, {labels[c]!r}.")

    def bottom(self) -> int:
        current = 0
        for a in range(len(self.meet)):
            current = self.meet[current][a]
        return current

    def irreducibles(self) -> tuple[tuple[int, ...], dict[int, int]]:
        """O(N^2) after validation; no search over pairs of lower covers."""
        bottom = self.bottom()
        irreducibles = []
        lower_covers = {}
        for j in range(len(self.join)):
            if j == bottom:
                continue
            below_join = bottom
            for a in range(len(self.join)):
                if a != j and self.meet[a][j] == a:
                    below_join = self.join[below_join][a]
            if below_join != j:
                irreducibles.append(j)
                lower_covers[j] = below_join
        return tuple(irreducibles), lower_covers

    def irreducible_poset(self, labels=None) -> tuple[Poset, tuple[int, ...]]:
        self.check(labels)
        irreducibles, _ = self.irreducibles()
        poset = Poset(
            tuple(str(j) for j in irreducibles),
            tuple(
                tuple(self.meet[j][k] == j for k in irreducibles)
                for j in irreducibles
            ),
        )
        return poset, irreducibles


def check_table_witness(
    tables: LatticeTables,
    irreducibles: tuple[int, ...],
    certificate: Certificate,
) -> tuple[tuple[int, ...], ...]:
    """Bind a coordinate certificate to the original join/meet tables.

    Recompute the source irreducibles, check the structural optimality witness,
    then independently check injectivity, both operations, and decoding against
    every source table row.  This costs O(N^3) including source validation.
    """
    source_poset, actual_irreducibles = tables.irreducible_poset()
    if irreducibles != actual_irreducibles:
        raise ValueError("The proposed irreducibles disagree with the source.")
    check_certificate(source_poset, certificate)
    n = len(tables.join)
    # Count with the source order directly. The checker need not trust the
    # binary-search loader that produced the displayed coordinates.
    rows = tuple(
        tuple(sum(tables.meet[irreducibles[i]][x] == irreducibles[i] for i in chain)
              for chain in certificate.chains)
        for x in range(n)
    )
    if len(set(rows)) != n:
        raise ValueError("The source coordinate map is not injective.")
    bottom = tables.bottom()
    for a in range(n):
        decoded = bottom
        for chain, t in zip(certificate.chains, rows[a]):
            if t:
                decoded = tables.join[decoded][irreducibles[chain[t - 1]]]
        if decoded != a:
            raise ValueError("The coordinate decoder changes a source label.")
        for b in range(n):
            if rows[tables.join[a][b]] != tuple(
                max(x, y) for x, y in zip(rows[a], rows[b])
            ):
                raise ValueError("The coordinates do not preserve source join.")
            if rows[tables.meet[a][b]] != tuple(
                min(x, y) for x, y in zip(rows[a], rows[b])
            ):
                raise ValueError("The coordinates do not preserve source meet.")
    return rows


def source_data(source):
    if not isinstance(source, dict) or set(source) not in ({"labels", "edges"}, {"labels", "join", "meet"}):
        raise ValueError("Supply lattice labels and join/meet tables, or poset labels and generating edges.")
    labels = source["labels"]
    if not isinstance(labels, list) or any(not isinstance(x, str) for x in labels) or len(set(labels)) != len(labels):
        raise ValueError("Source labels must be distinct strings.")
    if "edges" in source:
        edges = source["edges"]
        if not isinstance(edges, list) or any(not isinstance(edge, list) or len(edge) != 2 for edge in edges):
            raise ValueError("Each order edge must be a pair of source indices.")
        return Poset.from_edges(labels, edges), None, ()
    for name in ("join", "meet"):
        if not isinstance(source[name], list) or len(source[name]) != len(labels) or any(not isinstance(row, list) for row in source[name]):
            raise ValueError(f"The {name} table must have one row per source label.")
    tables = LatticeTables(tuple(map(tuple, source["join"])), tuple(map(tuple, source["meet"])))
    order, irreducibles = tables.irreducible_poset(labels)
    return Poset(tuple(labels[i] for i in irreducibles), order.leq), tables, irreducibles


def synthesize(source):
    """Return named upper and lower bounds on the same coordinate dimension."""
    order, tables, irreducibles = source_data(source)
    certificate = construct_certificate(order)
    result = {
        "status": "OPTIMAL",
        "dimension": len(certificate.chains),
        "chains": [[order.labels[i] for i in chain] for chain in certificate.chains],
        "antichain": [order.labels[i] for i in certificate.antichain],
    }
    if tables is not None:
        axes = Coordinates(order, certificate)
        result["label_coordinates"] = {
            label: list(axes.load_prefixes(lambda i: tables.meet[irreducibles[i]][x] == irreducibles[i]))
            for x, label in enumerate(source["labels"])}
    return result


def verify(source, result):
    """Verify the proposed axes without rerunning the matching search."""
    order, tables, irreducibles = source_data(source)
    fields = {"status", "dimension", "chains", "antichain"}
    if tables is not None:
        fields.add("label_coordinates")
    if not isinstance(result, dict) or set(result) != fields or result["status"] != "OPTIMAL":
        raise ValueError("Incorrect fields or verdict in chain-coordinate certificate.")
    chains = result["chains"]
    if not isinstance(chains, list) or type(result["dimension"]) is not int or result["dimension"] != len(chains):
        raise ValueError("The dimension must be the number of displayed chains.")
    index = {label: i for i, label in enumerate(order.labels)}

    def indexed(group):
        if not isinstance(group, list) or any(not isinstance(x, str) or x not in index for x in group):
            raise ValueError("A witness group names an unknown source element or join-irreducible.")
        return tuple(index[x] for x in group)
    cert = Certificate(tuple(indexed(chain) for chain in chains), indexed(result["antichain"]))
    check_certificate(order, cert)
    if tables is not None:
        coordinates = result["label_coordinates"]
        if not isinstance(coordinates, dict) or set(coordinates) != set(source["labels"]):
            raise ValueError("Every source lattice label needs exactly one coordinate tuple.")
        rows = check_table_witness(tables, irreducibles, cert)
        for label, expected in zip(source["labels"], rows):
            row = coordinates[label]
            if not isinstance(row, list) or any(type(x) is not int for x in row) or tuple(row) != expected:
                raise ValueError(f"The displayed coordinates for {label!r} do not match its source order.")
    return {"verified": True, "dimension": len(chains), "irreducibles": len(order.labels)}


def read_json(path):
    def distinct(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError(f"Repeated JSON key: {k}")
            result[k] = v
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=distinct)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", type=Path, help="Check a certificate against this original source")
    group.add_argument("--out", type=Path, help="Write a chain-coordinate certificate")
    args = parser.parse_args()
    try:
        source = read_json(args.source)
        if args.check:
            print(json.dumps(verify(source, read_json(args.check))))
        else:
            result = synthesize(source)
            args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (ValueError, OSError) as exc:
        parser.exit(2, str(exc) + "\n")


if __name__ == "__main__":
    main()
