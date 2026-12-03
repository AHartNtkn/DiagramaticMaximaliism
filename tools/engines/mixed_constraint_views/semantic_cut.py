#!/usr/bin/env python3
"""Recognize a cut with named state bits and interior single-position flags.

For h >= 1 distinct states, all h+1 cuts occur. State j is [j<t].
Each other named bit equals rhs XOR [t=p] for one interior position 0<p<h.
Search uses only the set of source completions. The tree supplies exact counts
and a way to list the completions when the count is small enough.

For N bounded-arity bags, v variables and s <= v+1 completions, counting and
listing use O(N) and O(sN) local record operations. Testing all ordered pairs
of endpoint rows takes O(s^3 v) work in the worst case with the support sets
below. Working storage is O(N + sv) records. Counts use O(log(v+2)) bits.
"""
import argparse
import json
from pathlib import Path

from engine import Instance


class _CountingTree:
    """A separator entry counts subtree extensions, saturated at v+2.

    Each entry also lists its contributing rows with their multiplicities.
    Running intersection makes child extensions independent given one row.
    """

    def __init__(self, source):
        self.source = source
        self.cap = len(source.variables) + 2
        self.children = {}
        order = [source.root]
        parent = {source.root: None}
        for u in order:
            children = [w for w in source.adjacency[u] if w != parent[u]]
            self.children[u] = children
            for w in children:
                parent[w] = u
            order.extend(children)

        self.counts = {}
        self.choices = {}
        for u in reversed(order):
            bag = source.nodes[u]
            children = self.children[u]
            boundary = source.separators[u, parent[u]] if u != source.root else ()
            outer = [bag.variables.index(v) for v in boundary]
            inner = [[bag.variables.index(v) for v in source.separators[u, w]]
                     for w in children]
            counts, choices = {}, {}
            for row in bag.rows:
                key = tuple(row[i] for i in outer)
                parts = [tuple(row[i] for i in cols) for cols in inner]
                ways = 1
                for w, part in zip(children, parts):
                    ways = min(self.cap, ways * self.counts[w].get(part, 0))
                    if ways == 0:
                        break
                if ways:
                    counts[key] = min(self.cap, counts.get(key, 0) + ways)
                    choices.setdefault(key, []).append((ways, row, parts))
            self.counts[u], self.choices[u] = counts, choices
        self.total = self.counts[source.root].get((), 0)

    def assignments(self):
        """Decode each root rank by the row blocks and child mixed radices."""
        if self.total >= self.cap:
            raise ValueError('Completion count exceeds the grammar bound')
        for rank in range(self.total):
            assignment = {}
            work = [(self.source.root, (), rank)]
            while work:
                u, key, offset = work.pop()
                for ways, row, parts in self.choices[u][key]:
                    if offset < ways:
                        break
                    offset -= ways
                assignment.update(zip(self.source.nodes[u].variables, row))
                for w, part in zip(self.children[u], parts):
                    offset, child_rank = divmod(offset, self.counts[w][part])
                    work.append((w, part, child_rank))
            yield assignment


def _candidate(first, last, rows, ones):
    """States rise between endpoints. Each flag has equal endpoint values."""
    count = len(rows)
    states = [None] * (count - 1)
    flags = {}
    for var, support in ones.items():
        weight = len(support)
        if first in support and last not in support:
            return None
        if first not in support and last in support:
            # State j has exactly count - 1 - j ones.
            j = count - 1 - weight
            if states[j] is not None:
                return None
            states[j] = var
        elif first in support:
            if weight != count - 1:
                return None
            missing, = rows - support
            flags[var] = (1, missing)
        else:
            if weight != 1:
                return None
            present, = support
            flags[var] = (0, present)
    if None in states:
        return None

    # Descending supports lose exactly one row per step, revealing its cut.
    previous = rows
    position = {}
    for j, var in enumerate(states):
        support = ones[var]
        if not support < previous:
            return None
        removed, = previous - support
        position[removed] = j
        previous = support
    position[last] = count - 1
    return {'states': states, 'flags': {v: {'rhs': rhs, 'position': position[row]}
                                        for v, (rhs, row) in flags.items()}}


def _denotes(source, coordinate, count):
    if not isinstance(coordinate, dict):
        return False
    states, flags = coordinate.get('states'), coordinate.get('flags')
    if (not isinstance(states, list) or not states or not isinstance(flags, dict)
            or not all(isinstance(v, str) for v in states)
            or len(set(states)) != len(states) or set(states).intersection(flags)
            or set(states).union(flags) != set(source.variables) or count != len(states) + 1):
        return False
    for flag in flags.values():
        if (not isinstance(flag, dict) or type(flag.get('rhs')) is not int
                or flag['rhs'] not in (0, 1) or type(flag.get('position')) is not int
                or not 0 < flag['position'] < len(states)):
            return False
    for cut in range(count):
        assignment = {v: int(j < cut) for j, v in enumerate(states)}
        assignment.update({v: record['rhs'] ^ int(cut == record['position'])
                           for v, record in flags.items()})
        if any(tuple(assignment[v] for v in bag.variables) not in bag.rows
               for bag in source.nodes.values()):
            return False
    # Distinct cuts differ on a state. Their number equals the source count.
    return True


def verify_coordinate(raw, coordinate):
    """Independently of candidate search, check the count and every cut's rows."""
    source = Instance.from_dict(raw)
    return _denotes(source, coordinate, _CountingTree(source).total)


def recognize(raw):
    source = Instance.from_dict(raw)
    tree = _CountingTree(source)
    if tree.total == tree.cap:
        return {'status': 'too_many_completions', 'completion_count_at_least': tree.cap}
    result = {'completion_count': tree.total}
    if tree.total == 0:
        return dict(result, status='unsatisfiable')
    # A single completion has no nonempty state chain. With two completions,
    # there is just one state and no interior cut at which any flag could vary.
    if tree.total > 1:
        rows = set(range(tree.total))
        ones = {v: set() for v in source.variables}
        for i, assignment in enumerate(tree.assignments()):
            for v, bit in assignment.items():
                if bit:
                    ones[v].add(i)
        for first in range(tree.total):
            for last in range(tree.total):
                if first != last:
                    coordinate = _candidate(first, last, rows, ones)
                    if coordinate is not None:
                        if not _denotes(source, coordinate, tree.total):
                            raise AssertionError('Coordinate disagrees with counted source')
                        return dict(result, status='recognized', coordinate=coordinate)
    return dict(result, status='no_representation')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--out', type=Path, help='write the recognition result')
    mode.add_argument('--check', type=Path, help='check a recognized coordinate against this source')
    args = parser.parse_args()
    try:
        raw = json.loads(args.source.read_text())
        if args.check:
            result = json.loads(args.check.read_text())
            valid = (isinstance(result, dict) and result.get('status') == 'recognized'
                     and verify_coordinate(raw, result.get('coordinate'))
                     and type(result.get('completion_count')) is int
                     and result['completion_count'] == len(result['coordinate']['states']) + 1)
            print(json.dumps({'verified': valid}))
            return 0 if valid else 1
        data = json.dumps(recognize(raw), indent=2, ensure_ascii=False)
        if args.out:
            args.out.write_text(data + '\n')
        else:
            print(data)
        return 0
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    raise SystemExit(main())
