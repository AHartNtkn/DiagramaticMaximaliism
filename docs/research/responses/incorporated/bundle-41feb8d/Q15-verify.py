#!/usr/bin/env python3
"""Exhaustively check the unit-jump simulation and its bundle amplification.

Run with Python 3.10+ and no dependencies:
    python3 Q15-verify.py

Nodes use algebraic tuples: ('one', i), ('bot', i), ('tensor', A, B),
('par', A, B), and, after expansion, ('lit', polarity, color, strand,
block). A unit jump maps each bottom index to a one index.
"""

import itertools
import json
import math
from pathlib import Path


def one(i):
    return ('one', i)


def bot(i):
    return ('bot', i)


def tensor(a, b):
    return ('tensor', a, b)


def par(a, b):
    return ('par', a, b)


def fold_binary(op, terms):
    terms = list(terms)
    assert terms
    result = terms[-1]
    for term in reversed(terms[:-1]):
        result = (op, term, result)
    return result


def flatten(forest):
    nodes = []

    def visit(formula):
        if formula[0] in ('tensor', 'par'):
            a, b = visit(formula[1]), visit(formula[2])
            result = len(nodes)
            nodes.append((formula[0], a, b))
        else:
            result = len(nodes)
            nodes.append(formula)
        return result

    roots = [visit(formula) for formula in forest]
    return nodes, roots


def find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def join(parent, a, b):
    a, b = find(parent, a), find(parent, b)
    if a == b:
        return False
    parent[a] = b
    return True


def fixed_switching_partitions(nodes, terminals):
    tensors = [(i, x[1], x[2]) for i, x in enumerate(nodes)
               if x[0] == 'tensor']
    pars = [(i, x[1], x[2]) for i, x in enumerate(nodes)
            if x[0] == 'par']
    result = set()
    for choices in itertools.product((0, 1), repeat=len(pars)):
        parent = list(range(len(nodes)))
        for i, a, b in tensors:
            assert join(parent, i, a)
            assert join(parent, i, b)
        for choice, (i, a, b) in zip(choices, pars):
            assert join(parent, i, (a, b)[choice])
        names = {}
        partition = []
        for terminal in terminals:
            representative = find(parent, terminal)
            if representative not in names:
                names[representative] = len(names)
            partition.append(names[representative])
        # Every formula-switching connected component has a leaf.
        assert len(names) == len({find(parent, i) for i in range(len(nodes))})
        result.add(tuple(partition))
    return sorted(result), len(pars)


def valid_matching(partitions, matching):
    for partition in partitions:
        parent = list(range(max(partition) + 1))
        if len(matching) != len(parent) - 1:
            return False
        for a, b in matching:
            if not join(parent, partition[a], partition[b]):
                return False
    return True


def source_data(forest, ones, bottoms):
    nodes, _ = flatten(forest)
    leaves = [i for i, node in enumerate(nodes)
              if node[0] in ('one', 'bot')]
    terminals = {nodes[node_id]: i for i, node_id in enumerate(leaves)}
    assert {i for kind, i in terminals if kind == 'one'} == set(range(ones))
    assert {i for kind, i in terminals if kind == 'bot'} == set(range(bottoms))
    partitions, _ = fixed_switching_partitions(nodes, leaves)
    validity = {}
    for targets in itertools.product(range(ones), repeat=bottoms):
        jumps = [(terminals[bot(b)], terminals[one(targets[b])])
                 for b in range(bottoms)]
        validity[targets] = valid_matching(partitions, jumps)
    return validity


def expanded_data(forest, ones, bottoms, strands):
    def positive_block(color, target):
        return fold_binary('par',
                           [('lit', 1, color, strand, target)
                            for strand in range(strands)])

    def negative_block(color, source):
        return fold_binary('tensor',
                           [('lit', -1, color, strand, source)
                            for strand in range(strands)])

    def expand(formula):
        op = formula[0]
        if op == 'one':
            return fold_binary('tensor',
                               [positive_block(b, formula[1])
                                for b in range(bottoms)])
        if op == 'bot':
            return negative_block(formula[1], 0)
        assert op in ('tensor', 'par')
        return (op, expand(formula[1]), expand(formula[2]))

    expanded = [expand(formula) for formula in forest]
    expanded.extend(negative_block(color, source)
                    for color in range(bottoms)
                    for source in range(1, ones))
    nodes, _ = flatten(expanded)
    leaves = [i for i, node in enumerate(nodes) if node[0] == 'lit']
    terminals = {nodes[node_id]: i for i, node_id in enumerate(leaves)}
    assert len(terminals) == 2 * ones * bottoms * strands
    partitions, par_count = fixed_switching_partitions(nodes, leaves)
    return nodes, terminals, partitions, par_count


def verify_case(name, forest, ones, bottoms, strands):
    source_validity = source_data(forest, ones, bottoms)
    nodes, terminals, partitions, par_count = expanded_data(
        forest, ones, bottoms, strands)
    permutations = list(itertools.permutations(range(ones)))
    tested = 0
    valid = 0
    uniform_count = 0
    nonuniform_valid = 0
    valid_states = []
    for tuple_of_permutations in itertools.product(
            permutations, repeat=bottoms * strands):
        # A permutation maps negative-block IDs to positive-block IDs.
        color_permutations = [
            tuple_of_permutations[b * strands:(b + 1) * strands]
            for b in range(bottoms)]
        uniform = all(all(p == color[0] for p in color)
                      for color in color_permutations)
        targets = tuple(color[0][0] for color in color_permutations)
        expected = uniform and source_validity[targets]
        matching = []
        for b in range(bottoms):
            for strand in range(strands):
                permutation = color_permutations[b][strand]
                for source, target in enumerate(permutation):
                    matching.append((
                        terminals[('lit', -1, b, strand, source)],
                        terminals[('lit', 1, b, strand, target)]))
        actual = valid_matching(partitions, matching)
        tested += 1
        valid += actual
        uniform_count += uniform
        nonuniform_valid += actual and not uniform
        if actual:
            valid_states.append((tuple(color[0] for color in color_permutations), targets))
        assert actual == expected, {
            'case': name, 'permutations': tuple_of_permutations,
            'actual': actual, 'expected': expected}
    correct_unit_count = sum(source_validity.values())
    expected_count = correct_unit_count * math.factorial(ones - 1) ** bottoms
    assert tested == math.factorial(ones) ** (bottoms * strands)
    assert valid == expected_count
    budgets_checked = []
    for budget in (2 * strands, 2 * strands + 1):
        adjacency = [set() for _ in valid_states]
        for i, (perms_i, targets_i) in enumerate(valid_states):
            for j in range(i + 1, len(valid_states)):
                perms_j, targets_j = valid_states[j]
                cost = strands * sum(
                    a != b for pi, pj in zip(perms_i, perms_j)
                    for a, b in zip(pi, pj))
                if cost <= budget:
                    assert sum(a != b for a, b in zip(targets_i, targets_j)) <= 1
                    adjacency[i].add(j)
                    adjacency[j].add(i)
        unit_states = [x for x, valid_source in source_validity.items() if valid_source]
        unit_adjacency = {x: {y for y in unit_states
                              if sum(a != b for a, b in zip(x, y)) == 1}
                          for x in unit_states}

        def reached(start, graph):
            seen = {start}
            todo = [start]
            while todo:
                for neighbor in graph[todo.pop()] - seen:
                    seen.add(neighbor)
                    todo.append(neighbor)
            return seen

        # Check whole-graph reachability and paths that keep the projection fixed.
        for i, (_, targets_i) in enumerate(valid_states):
            expanded_reachable = reached(i, adjacency)
            fiber = {j for j, (_, targets_j) in enumerate(valid_states)
                     if targets_j == targets_i}
            fiber_adjacency = {j: adjacency[j] & fiber for j in fiber}
            assert reached(i, fiber_adjacency) == fiber
            unit_reachable = reached(targets_i, unit_adjacency)
            for j, (_, targets_j) in enumerate(valid_states):
                assert (j in expanded_reachable) == (targets_j in unit_reachable)
            # Every single source step lifts from each chosen expanded state.
            assert unit_adjacency[targets_i] <= {
                valid_states[j][1] for j in adjacency[i]}
        budgets_checked.append(budget)
    result = {
        'case': name,
        'ones': ones,
        'bottoms': bottoms,
        'strands': strands,
        'unit_assignments': ones ** bottoms,
        'correct_unit_assignments': correct_unit_count,
        'expanded_nodes': len(nodes),
        'expanded_raw_switchings': 2 ** par_count,
        'expanded_distinct_leaf_partitions': len(partitions),
        'expanded_matchings_tested': tested,
        'uniform_expanded_matchings': uniform_count,
        'correct_expanded_matchings': valid,
        'correct_nonuniform_matchings': nonuniform_valid,
        'iff_verified': True,
        'reachability_budgets_verified': budgets_checked,
    }
    print(json.dumps(result), flush=True)
    return result


def main():
    o0, o1, o2 = one(0), one(1), one(2)
    b0, b1 = bot(0), bot(1)
    cases = [
        ('two_tensor_m2', [tensor(o0, o1), b0], 2, 1, 2),
        ('two_tensor_m3', [tensor(o0, o1), b0], 2, 1, 3),
        ('two_attached_m2', [tensor(o0, b0), o1], 2, 1, 2),
        ('two_par_gate_m3', [tensor(par(o0, b0), o1)], 2, 1, 3),
        ('two_double_par_m2', [tensor(par(o0, b0), par(o1, b1))], 2, 2, 2),
        ('two_double_par_m3', [tensor(par(o0, b0), par(o1, b1))], 2, 2, 3),
        ('two_unprovable_m2', [tensor(par(par(b0, o0), o1), b1)], 2, 2, 2),
        ('three_attached_m1', [tensor(o0, b0), tensor(o1, b1), o2], 3, 2, 1),
        ('three_tensor_m2', [tensor(tensor(o0, o1), o2), b0, b1], 3, 2, 2),
        ('three_attached_m2', [tensor(o0, b0), tensor(o1, b1), o2], 3, 2, 2),
        ('three_par_gates_m2',
         [tensor(tensor(par(o0, b0), par(o1, b1)), o2)], 3, 2, 2),
        ('three_par_gates_m3',
         [tensor(tensor(par(o0, b0), par(o1, b1)), o2)], 3, 2, 3),
        ('three_unprovable_m2',
         [tensor(par(par(o1, o0), b0), tensor(b1, o2))], 3, 2, 2),
        ('three_crossed_m2', [par(tensor(o0, b0), tensor(o1, b1)), o2], 3, 2, 2),
        ('three_bottom_par_m2', [tensor(tensor(o0, o1), o2), par(b0, b1)], 3, 2, 2),
        ('three_single_m3', [tensor(par(o0, b0), tensor(o1, o2))], 3, 1, 3),
    ]
    results = [verify_case(*case) for case in cases]
    report = {
        'cases': results,
        'total_expanded_matchings': sum(x['expanded_matchings_tested'] for x in results),
        'total_correct_nonuniform_matchings': sum(x['correct_nonuniform_matchings'] for x in results),
        'all_iff_checks_passed': all(x['iff_verified'] for x in results),
    }
    report_path = Path(__file__).with_name('Q15-verification.json')
    report_path.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'cases'}))


if __name__ == '__main__':
    main()
