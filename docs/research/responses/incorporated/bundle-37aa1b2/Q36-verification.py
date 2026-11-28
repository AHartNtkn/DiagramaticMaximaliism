#!/usr/bin/env python3
"""Finite checks for the Q36 proof; these do not replace its universal proof."""

from itertools import product
from math import factorial
from random import Random


def compose(first, second):
    return tuple(second[first[q]] for q in range(len(first)))


def power(transformation, exponent):
    result = tuple(range(len(transformation)))
    while exponent:
        if exponent & 1:
            result = compose(result, transformation)
        transformation = compose(transformation, transformation)
        exponent //= 2
    return result


def check_wait_powers():
    transformations = assertions = 0
    for n in range(1, 6):
        spacing = factorial(n + 1)
        for wait in product(range(n), repeat=n):
            transformations += 1
            before = power(wait, spacing - 1)
            after = power(wait, spacing)
            for multiple in range(1, n + 3):
                assert power(wait, multiple * spacing - 1) == before
                assert power(wait, multiple * spacing) == after
                assertions += 2
    return transformations, assertions


def state_after(transitions, word, initial):
    state = initial
    for letter in word:
        state = transitions[letter][state]
    return state


def canonical(word, spacing):
    return ''.join('z' * (spacing - 1) + a for a in word) + 'z' * spacing


def schedule(events, spacing):
    length = (len(events) + 1) * spacing
    left = ['z'] * length
    right = ['z'] * length
    erased = [[], []]
    for index, (side, letter) in enumerate(events, start=1):
        (left if side == 0 else right)[index * spacing - 1] = letter
        erased[side].append(letter)
    return ''.join(left), ''.join(right), ''.join(erased[0]), ''.join(erased[1])


def check_schedules():
    rng = Random(36)
    trials = assertions = 0
    for n in range(1, 6):
        spacing = factorial(n + 1)
        for trial in range(120):
            transitions = {
                a: tuple(rng.randrange(n) for _ in range(n)) for a in 'abz'
            }
            count = trial % 13
            if trial % 4 == 0:
                events = [(0, rng.choice('ab')) for _ in range(count)]
            elif trial % 4 == 1:
                events = [(1, rng.choice('ab')) for _ in range(count)]
            else:
                events = [(rng.randrange(2), rng.choice('ab')) for _ in range(count)]
            left, right, u, v = schedule(events, spacing)
            assert len(left) == len(right)
            assert left.replace('z', '') == u
            assert right.replace('z', '') == v
            for initial in range(n):
                assert state_after(transitions, left, initial) == state_after(
                    transitions, canonical(u, spacing), initial
                )
                assert state_after(transitions, right, initial) == state_after(
                    transitions, canonical(v, spacing), initial
                )
                assertions += 2
            trials += 1
    return trials, assertions


def initial_run(step, initial=0):
    path = []
    state = initial
    while state not in path:
        path.append(state)
        if step[state] == -1:
            return path, True
        state = step[state]
    return path, False


def prefix_rank(word, halting_path):
    length = 0
    for actual, expected in zip(word, halting_path):
        if actual != expected:
            break
        length += 1
    return length


def edge(step, u, v):
    return bool(u) and len(v) >= len(u) + 1 and v[0] == 0 and all(
        step[a] != -1 and step[a] == b for a, b in zip(u, v[1:])
    )


def check_history_graphs():
    systems = halting_edges = nonhalting_edges = 0
    for n in range(1, 4):
        for step in product(range(-1, n), repeat=n):
            systems += 1
            run, halts = initial_run(step)
            if halts:
                for size in range(1, 5):
                    for source in product(range(n), repeat=size):
                        if any(step[q] == -1 for q in source):
                            continue
                        forced = (0,) + tuple(step[q] for q in source)
                        for tail_size in range(3):
                            for tail in product(range(n), repeat=tail_size):
                                target = forced + tail
                                assert edge(step, source, target)
                                assert prefix_rank(source, run) < prefix_rank(target, run)
                                assert len(source) < len(target)
                                halting_edges += 1
            else:
                infinite_prefix = [0]
                for _ in range(9):
                    infinite_prefix.append(step[infinite_prefix[-1]])
                for i in range(9):
                    for j in range(i + 1, 10):
                        assert edge(step, infinite_prefix[:i + 1], infinite_prefix[:j + 1])
                        nonhalting_edges += 1
    return systems, halting_edges, nonhalting_edges


def main():
    transforms, power_assertions = check_wait_powers()
    schedules, schedule_assertions = check_schedules()
    systems, halting_edges, nonhalting_edges = check_history_graphs()
    print(f'Wait transformations exhaustively checked (1..5 states): {transforms}')
    print(f'Wait-power equality checks: {power_assertions}')
    print(f'Scheduled runs checked: {schedules}')
    print(f'Endpoint-state equality checks: {schedule_assertions}')
    print(f'Finite deterministic partial systems exhaustively checked (1..3 states): {systems}')
    print(f'Halting-case history edges with strict rank increase: {halting_edges}')
    print(f'Nonhalting-case history clique edges: {nonhalting_edges}')
    print('PASS: all finite checks; universal conclusions depend on the written proof.')


if __name__ == '__main__':
    main()
