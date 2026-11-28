#!/usr/bin/env python3
"""Finite, exhaustive checks for the three-state Q16 normalization example."""

from collections import deque
from itertools import product, combinations

Q = (0, 1, 2)
T = (((0,), (0,), (1, 2)), ((2,), (0, 2), (1,)))
PAIRS = tuple(combinations(Q, 2))
ALL = frozenset(Q)


def image(mapping, subset):
    return frozenset(mapping[q] for q in subset)


def pair_image(mapping, pairs):
    return frozenset(tuple(sorted((mapping[p], mapping[q])))
                     for p, q in pairs if mapping[p] != mapping[q])


CHOICES = tuple(tuple(product(*rows)) for rows in T)
TABLES = tuple(product(*CHOICES))


def relation_mul(left, right):
    return tuple(frozenset(s for r in row for s in right[r]) for row in left)


REL = tuple(tuple(frozenset(row) for row in rows) for rows in T)
IDENTITY = tuple(frozenset((q,)) for q in Q)
UNIVERSAL = tuple(ALL for _ in Q)


def relation_word(word):
    result = IDENTITY
    for a in word:
        result = relation_mul(result, REL[a])
    return result


def relation_monoid():
    witnesses = {IDENTITY: ()}
    pending = deque((IDENTITY,))
    while pending:
        current = pending.popleft()
        for a in (0, 1):
            successor = relation_mul(current, REL[a])
            if successor not in witnesses:
                witnesses[successor] = witnesses[current] + (a,)
                pending.append(successor)
    return witnesses


def feedback_strategy():
    subsets = tuple(frozenset(q for q in Q if mask & (1 << q))
                    for mask in range(1, 1 << len(Q)))
    rank = {subset: 0 for subset in subsets if len(subset) == 1}
    strategy = {}
    for subset in rank:
        for a in (0, 1):
            strategy[subset, a] = CHOICES[a][0]
    while True:
        additions = {}
        for subset in subsets:
            if subset in rank:
                continue
            selected = []
            for a in (0, 1):
                candidates = [(rank[image(mapping, subset)], mapping)
                              for mapping in CHOICES[a]
                              if image(mapping, subset) in rank]
                if not candidates:
                    break
                selected.append(min(candidates))
            if len(selected) == 2:
                additions[subset] = 1 + max(r for r, _ in selected)
                for a, (_, mapping) in enumerate(selected):
                    strategy[subset, a] = mapping
        if not additions:
            break
        rank.update(additions)
    return rank, strategy


def build_controller(rank, strategy):
    block = rank[ALL]
    start = (0, 0, ALL)
    states = [start]
    indices = {start: 0}
    transitions = []
    for q, phase, subset in states:
        row = []
        for a in (0, 1):
            mapping = strategy[subset, a]
            q_new = mapping[q]
            subset_new = image(mapping, subset)
            phase_new = (phase + 1) % block
            if phase_new == 0:
                assert len(subset_new) == 1
                subset_new = ALL
            successor = (q_new, phase_new, subset_new)
            assert q_new in subset_new
            if successor not in indices:
                indices[successor] = len(states)
                states.append(successor)
            row.append((q_new, indices[successor]))
        transitions.append(tuple(row))
    return states, transitions


def exact_sensitivity(transitions):
    states = [(0, 0, 0)]
    indices = {states[0]: 0}
    edges = []
    for p, q, edits in states:
        row = []
        for a, b in product((0, 1), repeat=2):
            edits_new = edits + (a != b)
            if edits_new > 1:
                continue
            output_p, p_new = transitions[p][a]
            output_q, q_new = transitions[q][b]
            successor = (p_new, q_new, edits_new)
            if successor not in indices:
                indices[successor] = len(states)
                states.append(successor)
            row.append((indices[successor], int(output_p != output_q)))
        edges.append(row)
    distances = [-1] * len(states)
    distances[0] = 0
    for iteration in range(len(states) + 1):
        new = distances.copy()
        for source, row in enumerate(edges):
            if distances[source] < 0:
                continue
            for target, weight in row:
                new[target] = max(new[target], distances[source] + weight)
        if new == distances:
            return max(distance for distance, state in zip(distances, states)
                       if state[2] == 1), len(states)
        distances = new
    return None, len(states)


def run_controller(transitions, word):
    state = 0
    output = []
    for letter in word:
        emitted, state = transitions[state][int(letter)]
        output.append(str(emitted))
    return ''.join(output)


def verify_three_letter_blocks():
    expected = {
        '000': 0, '001': 2, '010': 1, '011': 1,
        '100': 0, '101': 2, '110': 0, '111': 2,
    }
    f = (0, 0, 1)
    g_plus = (2, 2, 1)
    g_minus = (2, 0, 1)
    for word, target in expected.items():
        final_states = []
        for initial in Q:
            state = initial
            for position, letter in enumerate(word):
                if letter == '0':
                    mapping = f
                elif position == 1 and word[0] == '1':
                    mapping = g_minus
                else:
                    mapping = g_plus
                assert mapping[state] in T[int(letter)][state]
                state = mapping[state]
            final_states.append(state)
        assert final_states == [target] * len(Q), (word, final_states)
    return expected


def all_time_tables_reach_all(depth):
    failures = []
    for q in Q:
        for sequence in product(TABLES, repeat=depth):
            subset = frozenset((q,))
            for table in sequence:
                subset = image(table[0], subset) | image(table[1], subset)
            if subset != ALL:
                failures.append((q, sequence, subset))
    return failures


def verify_pair_invariant():
    family = tuple(frozenset(subset) for size in (2, 3)
                   for subset in combinations(PAIRS, size))
    rows = []
    for subset in family:
        for table in TABLES:
            successor = pair_image(table[0], subset) | pair_image(table[1], subset)
            rows.append((subset, table, successor))
            assert len(successor) >= 2, (subset, table, successor)
    return rows


SINK = len(Q)
FULL_Q = Q + (SINK,)
TRANSFORM_ID = tuple(FULL_Q)
GENERATORS = tuple(frozenset(tuple(b if q in Q and b in T[a][q] else SINK
                                  for q in FULL_Q) for b in Q)
                   for a in (0, 1))


def transform_mul(first, second):
    return tuple(second[first[q]] for q in FULL_Q)


def power_mul(left, right):
    return frozenset(transform_mul(first, second)
                     for first in left for second in right)


def power_word(word):
    current = frozenset((TRANSFORM_ID,))
    for a in word:
        current = power_mul(current, GENERATORS[a])
    return current


def lookahead_one_blind_synchronizer():
    # A table can depend on the current input a and the next input b.
    actions = tuple(product(CHOICES[0], CHOICES[0],
                            CHOICES[1], CHOICES[1]))
    start = frozenset((pair, a) for pair in PAIRS for a in (0, 1))
    parent = {start: None}
    pending = deque((start,))
    while pending:
        subset = pending.popleft()
        if not subset:
            answer = []
            while parent[subset] is not None:
                previous, action = parent[subset]
                answer.append(action)
                subset = previous
            return list(reversed(answer)), len(parent)
        for action in actions:
            successor = set()
            for (p, q), a in subset:
                for b in (0, 1):
                    mapping = action[2 * a + b]
                    if mapping[p] != mapping[q]:
                        successor.add((tuple(sorted((mapping[p], mapping[q]))), b))
            successor = frozenset(successor)
            if successor not in parent:
                parent[successor] = (subset, action)
                pending.append(successor)
    return None, len(parent)


def verify_lookahead_reachability():
    actions = tuple(product(CHOICES[0], CHOICES[0],
                            CHOICES[1], CHOICES[1]))
    subsets = tuple(frozenset(q for q in Q if mask & (1 << q))
                    for mask in range(1 << len(Q)))
    vectors = tuple(vector for vector in product(subsets, repeat=2)
                    if vector[0] or vector[1])
    target = (ALL, ALL)
    rank = {target: 0}
    while True:
        additions = {}
        for vector in vectors:
            if vector in rank:
                continue
            successors = [tuple(image(action[b], vector[0]) |
                                image(action[2 + b], vector[1]) for b in (0, 1))
                          for action in actions]
            if all(successor in rank for successor in successors):
                additions[vector] = 1 + max(rank[successor] for successor in successors)
        if not additions:
            break
        rank.update(additions)
    assert len(rank) == len(vectors)
    return rank


def verify_lookahead_pair_invariant():
    actions = tuple(product(CHOICES[0], CHOICES[0],
                            CHOICES[1], CHOICES[1]))
    a_pair, b_pair, c_pair = PAIRS
    pairsets = tuple(frozenset(pair for i, pair in enumerate(PAIRS) if mask & (1 << i))
                    for mask in range(1 << len(PAIRS)))

    def invariant(vector):
        p0, p1 = vector
        return bool(({b_pair, c_pair} & p0) and
                    (b_pair in p1 or {a_pair, c_pair} <= p1))

    checked = 0
    for vector in product(pairsets, repeat=2):
        if not invariant(vector):
            continue
        for action in actions:
            successor = tuple(pair_image(action[b], vector[0]) |
                              pair_image(action[2 + b], vector[1]) for b in (0, 1))
            assert invariant(successor), (vector, action, successor)
            checked += 1
    assert invariant((frozenset(PAIRS), frozenset(PAIRS)))
    return checked


def main():
    print('Three-letter block endpoints:', verify_three_letter_blocks())
    monoid = relation_monoid()
    assert UNIVERSAL in monoid
    word = monoid[UNIVERSAL]
    assert all(relation_mul(UNIVERSAL, relation) == UNIVERSAL for relation in REL)
    assert all(relation_mul(relation, UNIVERSAL) == UNIVERSAL for relation in REL)
    print('Relation monoid size:', len(monoid))
    print('Shortest universal-relation word:', ''.join(map(str, word)))
    print('Stationary tables:', len(TABLES), TABLES)
    for depth in range(1, 5):
        failures = all_time_tables_reach_all(depth)
        print('Reach-all depth', depth, ': counterexamples =', len(failures))
    assert not all_time_tables_reach_all(4)
    invariant = verify_pair_invariant()
    print('Pair invariant verified cases:', len(invariant))
    for subset, table, successor in invariant:
        print('Pair step:', sorted(subset), table, sorted(successor))
    rank, strategy = feedback_strategy()
    print('Feedback ranks:', {tuple(sorted(subset)): r for subset, r in rank.items()})
    for subset in sorted(rank, key=lambda s: (len(s), tuple(sorted(s)))):
        print('Feedback choice:', tuple(sorted(subset)),
              '0:', strategy[subset, 0], '1:', strategy[subset, 1])
    states, transitions = build_controller(rank, strategy)
    sensitivity, product_size = exact_sensitivity(transitions)
    print('Controller reachable states:', len(states))
    print('Controller exact sensitivity:', sensitivity,
          '(checked product states:', product_size, ')')
    for index, (state, row) in enumerate(zip(states, transitions)):
        q, phase, subset = state
        print('Controller state:', index, (q, phase, tuple(sorted(subset))), row)
    assert sensitivity == 5
    assert run_controller(transitions, '01110') == '02121'
    assert run_controller(transitions, '11110') == '21210'
    print('Distance-five witness:', '01110 ->',
          run_controller(transitions, '01110'), '; 11110 ->',
          run_controller(transitions, '11110'))
    for first in (0, 1):
        absorbing = power_word((first,) + word)
        print('Power-monoid prefix:', ''.join(map(str, (first,) + word)),
              'size:', len(absorbing),
              'absorbing:', all(power_mul(absorbing, g) == absorbing for g in GENERATORS))
        assert all(power_mul(absorbing, g) == absorbing for g in GENERATORS)
        print('Power-monoid value:', sorted(absorbing))
    lookahead, visited = lookahead_one_blind_synchronizer()
    assert lookahead is None
    print('One-letter-lookahead blind synchronization:', lookahead,
          '(visited subsets:', visited, ')')
    lookahead_rank = verify_lookahead_reachability()
    print('One-letter-lookahead all-state reachability:', len(lookahead_rank),
          'nonempty vectors, maximum depth:', max(lookahead_rank.values()))
    print('One-letter-lookahead initial singleton-vector maximum depth:',
          max(r for (s0, s1), r in lookahead_rank.items() if len(s0) == len(s1) == 1))
    print('One-letter-lookahead pair-invariant cases verified:',
          verify_lookahead_pair_invariant())


if __name__ == '__main__':
    main()
