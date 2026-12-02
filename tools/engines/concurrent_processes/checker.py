#!/usr/bin/env python3
"""Independent, exact verifier for the closed Q90 certificate protocol.

Usage: python3 -I checker.py [--unlimited] INPUT.json CERTIFICATE.json

This file uses only the standard library and does not import synthesis code.
The certificate's finite net graph must be reachable from the initial marking
and closed under ordinary weighted P/T firing. No stated bound is a capacity.
"""

import hashlib
import itertools
import json
import math
import pathlib
import sys
from collections import deque
from fractions import Fraction


MAX_EVENTS = 16
MAX_PLACES = 16
MAX_TRANSITIONS = 16
MAX_LINEAR_EXTENSIONS = 200000
MAX_REACHABLE_MARKINGS = 10000


class Rejected(Exception):
    """A malformed input or mathematically invalid certificate."""


class ResourceExceeded(Exception):
    """Verification did not establish a verdict within the stated limits."""


def demand(condition, path, message):
    if not condition:
        raise Rejected(path + ': ' + message)


def record(value, fields, path):
    demand(type(value) is dict, path, 'expected a JSON record')
    expected = set(fields.split())
    actual = set(value)
    if actual != expected:
        missing = sorted(expected - actual)
        unknown = sorted(actual - expected)
        raise Rejected(path + ': wrong fields; missing=' + repr(missing) + ', unknown=' + repr(unknown))
    return value


def array(value, path, length=None, maximum=None):
    demand(type(value) is list, path, 'expected a JSON array')
    if maximum is not None and len(value) > maximum:
        raise ResourceExceeded(path + ': array exceeds limit ' + str(maximum))
    if length is not None:
        demand(len(value) == length, path, 'wrong array length; expected ' + str(length))
    return value


def integer(value, path, minimum=None, maximum=None):
    demand(type(value) is int, path, 'expected an integer, excluding booleans')
    if minimum is not None:
        demand(value >= minimum, path, 'integer is below ' + str(minimum))
    if maximum is not None:
        demand(value <= maximum, path, 'integer is above ' + str(maximum))
    return value


def boolean(value, path):
    demand(type(value) is bool, path, 'expected a boolean')
    return value


def string(value, path):
    demand(type(value) is str, path, 'expected a string')
    return value


def strings(value, path, distinct=False, maximum=None):
    array(value, path, maximum=maximum)
    for i, item in enumerate(value):
        string(item, path + '[' + str(i) + ']')
    if distinct:
        demand(len(value) == len(set(value)), path, 'strings must be distinct')
    return value


def integers(value, path, length=None, minimum=None, maximum=None, canonical=False):
    array(value, path, length=length)
    for i, item in enumerate(value):
        integer(item, path + '[' + str(i) + ']', minimum, maximum)
    if canonical:
        demand(value == sorted(set(value)), path, 'expected sorted distinct integers')
    return value


def matrix(value, rows, columns, path, nonnegative=False):
    array(value, path, length=rows)
    for i, row in enumerate(value):
        integers(row, path + '[' + str(i) + ']', length=columns, minimum=0 if nonnegative else None)
    return value


def pairs(value, n, path, canonical=False, unordered=False):
    array(value, path)
    tuples = []
    for i, pair in enumerate(value):
        loc = path + '[' + str(i) + ']'
        integers(pair, loc, length=2, minimum=0, maximum=n - 1)
        demand(pair[0] != pair[1], loc, 'endpoints must be distinct')
        if unordered:
            demand(pair[0] < pair[1], loc, 'unordered pair must have its smaller endpoint first')
        tuples.append(tuple(pair))
    demand(len(tuples) == len(set(tuples)), path, 'duplicate pair')
    if canonical:
        demand(tuples == sorted(tuples), path, 'pairs must be lexicographically sorted')
    return tuples


def masks(value, n, path, nonempty=False):
    return integers(value, path, minimum=1 if nonempty else 0, maximum=(1 << n) - 1, canonical=True)


def equal(actual, expected, path, message='incorrect value'):
    demand(actual == expected, path, message)


def reject_number(token):
    raise Rejected('JSON: noninteger numeric token ' + token)


def unique_record(items):
    result = {}
    for key, value in items:
        if key in result:
            raise Rejected('JSON: duplicate key ' + repr(key))
        result[key] = value
    return result


def decode(raw, path):
    try:
        return json.loads(raw.decode('utf-8'), object_pairs_hook=unique_record,
                          parse_float=reject_number, parse_constant=reject_number)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise Rejected(path + ': invalid UTF-8 JSON: ' + str(exc)) from None


def successor_masks(n, relation):
    successors = [0] * n
    for a, b in relation:
        successors[a] |= 1 << b
    for intermediate in range(n):
        for a in range(n):
            if successors[a] & (1 << intermediate):
                successors[a] |= successors[intermediate]
    return successors


def trace_successors(word, independence):
    relation = []
    for a in range(len(word)):
        for b in range(a + 1, len(word)):
            letter_pair = tuple(sorted((word[a], word[b])))
            if word[a] == word[b] or letter_pair not in independence:
                relation.append((a, b))
    return successor_masks(len(word), relation)


def labelled_trace_equal(reference, comparison, independence, reference_successors):
    if len(reference) != len(comparison):
        return False
    source_positions = {}
    target_positions = {}
    for i, letter in enumerate(reference):
        source_positions.setdefault(letter, []).append(i)
    for i, letter in enumerate(comparison):
        target_positions.setdefault(letter, []).append(i)
    if set(source_positions) != set(target_positions):
        return False
    correspondence = [0] * len(reference)
    for letter, positions in source_positions.items():
        if len(positions) != len(target_positions[letter]):
            return False
        for a, b in zip(positions, target_positions[letter]):
            correspondence[a] = b
    target_successors = trace_successors(comparison, independence)
    for a in range(len(reference)):
        for b in range(len(reference)):
            source_ordered = bool(reference_successors[a] & (1 << b))
            target_ordered = bool(target_successors[correspondence[a]] & (1 << correspondence[b]))
            if source_ordered != target_ordered:
                return False
    return True


def validate_poset_input(value, path):
    record(value, 'id title events edges conflict cuts trace', path)
    string(value['id'], path + '.id')
    string(value['title'], path + '.title')
    strings(value['events'], path + '.events', distinct=True, maximum=MAX_EVENTS)
    n = len(value['events'])
    edges = pairs(value['edges'], n, path + '.edges')
    successors = successor_masks(n, edges)
    demand(all(not (successors[e] & (1 << e)) for e in range(n)), path + '.edges', 'directed cycle')
    predecessors = [sum(1 << a for a in range(n) if successors[a] & (1 << b)) for b in range(n)]
    closure = [(a, b) for a in range(n) for b in range(n) if successors[a] & (1 << b)]
    cover = [(a, b) for a, b in closure if not (successors[a] & predecessors[b])]
    conflicts = set(pairs(value['conflict'], n, path + '.conflict', unordered=True))
    for a, b in conflicts:
        for above_a in range(n):
            if above_a != a and not (successors[a] & (1 << above_a)):
                continue
            for above_b in range(n):
                if above_b != b and not (successors[b] & (1 << above_b)):
                    continue
                inherited = tuple(sorted((above_a, above_b)))
                demand(above_a != above_b and inherited in conflicts, path + '.conflict',
                       'conflict is not irreflexive and hereditary along the order')
    array(value['cuts'], path + '.cuts')
    cut_masks = []
    for i, cut in enumerate(value['cuts']):
        loc = path + '.cuts[' + str(i) + ']'
        record(cut, 'name members', loc)
        string(cut['name'], loc + '.name')
        integers(cut['members'], loc + '.members', minimum=0, maximum=n - 1, canonical=True)
        cut_masks.append(sum(1 << e for e in cut['members']))
    trace_results = None
    trace = value['trace']
    if trace is not None:
        loc = path + '.trace'
        record(trace, 'alphabet independence word compare_words', loc)
        alphabet = set(strings(trace['alphabet'], loc + '.alphabet', distinct=True))
        array(trace['independence'], loc + '.independence')
        independence = set()
        for i, pair in enumerate(trace['independence']):
            ploc = loc + '.independence[' + str(i) + ']'
            array(pair, ploc, length=2)
            strings(pair, ploc)
            demand(pair[0] in alphabet and pair[1] in alphabet, ploc, 'letter is outside alphabet')
            demand(pair[0] < pair[1], ploc, 'independence pair must be strictly lexicographically increasing')
            demand(tuple(pair) not in independence, ploc, 'duplicate independence pair')
            independence.add(tuple(pair))
        strings(trace['word'], loc + '.word')
        demand(len(trace['word']) == n, loc + '.word', 'word length differs from event count')
        demand(all(letter in alphabet for letter in trace['word']), loc + '.word', 'letter is outside alphabet')
        generated = trace_successors(trace['word'], independence)
        equal(successors, generated, loc, 'input order is not the word dependence order on position indices')
        array(trace['compare_words'], loc + '.compare_words')
        trace_results = []
        for i, word in enumerate(trace['compare_words']):
            wloc = loc + '.compare_words[' + str(i) + ']'
            strings(word, wloc)
            demand(all(letter in alphabet for letter in word), wloc, 'letter is outside alphabet')
            trace_results.append(labelled_trace_equal(trace['word'], word, independence, generated))
    return n, successors, predecessors, closure, cover, conflicts, cut_masks, trace_results


def ideal_data(n, predecessors):
    ideal_list = []
    for mask in range(1 << n):
        if all(not (mask & (1 << e)) or predecessors[e] & mask == predecessors[e] for e in range(n)):
            ideal_list.append(mask)
    ideal_set = set(ideal_list)
    lattice_edges = []
    counts = [0] * (1 << n)
    counts[0] = 1
    for mask in ideal_list:
        for e in range(n):
            if not (mask & (1 << e)):
                larger = mask | (1 << e)
                if larger in ideal_set:
                    lattice_edges.append((mask, larger))
                    counts[larger] += counts[mask]
    extension_count = counts[-1]
    if MAX_LINEAR_EXTENSIONS is not None and extension_count > MAX_LINEAR_EXTENSIONS:
        raise ResourceExceeded('poset: ' + str(extension_count) + ' linear extensions exceed limit ' + str(MAX_LINEAR_EXTENSIONS))
    return ideal_list, sorted(lattice_edges), extension_count


def linear_extension(value, n, closure, path):
    integers(value, path, length=n, minimum=0, maximum=n - 1)
    demand(len(set(value)) == n, path, 'linear extension must list each event exactly once')
    rank = [0] * n
    for i, event in enumerate(value):
        rank[event] = i
    demand(all(rank[a] < rank[b] for a, b in closure), path, 'order violates a causal comparison')
    return rank


def verify_dimension(value, n, successors, closure, extension_count, path):
    record(value, 'lower upper realizer obstruction', path)
    lower = integer(value['lower'], path + '.lower', minimum=0, maximum=3)
    upper = integer(value['upper'], path + '.upper', minimum=0)
    array(value['realizer'], path + '.realizer', maximum=MAX_LINEAR_EXTENSIONS)
    equal(upper, len(value['realizer']), path + '.upper', 'upper bound differs from realizer length')
    ranks = [linear_extension(order, n, closure, path + '.realizer[' + str(i) + ']')
             for i, order in enumerate(value['realizer'])]
    if n == 0:
        demand(lower == 0 and upper == 0 and value['obstruction'] is None, path, 'empty poset requires dimension bounds zero and no obstruction')
        return
    demand(upper >= 1, path, 'nonempty poset needs a nonempty realizer')
    for a in range(n):
        for b in range(n):
            if a != b:
                intersection = all(rank[a] < rank[b] for rank in ranks)
                expected = bool(successors[a] & (1 << b))
                demand(intersection == expected, path + '.realizer', 'intersection is not exactly the input order')
    chain = len(closure) == n * (n - 1) // 2
    if chain:
        demand(lower == 1 and upper == 1 and value['obstruction'] is None, path, 'chain requires exact dimension one and no obstruction')
        return
    if lower == 2:
        demand(upper == 2 and value['obstruction'] is None, path, 'dimension-two case requires two extensions and no obstruction')
        return
    demand(lower == 3 and upper >= 3, path, 'non-2D case requires lower bound three and realizer length at least three')
    obstruction = record(value['obstruction'], 'kind rows', path + '.obstruction')
    string(obstruction['kind'], path + '.obstruction.kind')
    equal(obstruction['kind'], 'reverse_extension_triangles', path + '.obstruction.kind')
    array(obstruction['rows'], path + '.obstruction.rows', length=extension_count, maximum=MAX_LINEAR_EXTENSIONS)
    seen = set()
    for i, row in enumerate(obstruction['rows']):
        loc = path + '.obstruction.rows[' + str(i) + ']'
        record(row, 'order cycle', loc)
        rank = linear_extension(row['order'], n, closure, loc + '.order')
        key = tuple(row['order'])
        demand(key not in seen, loc + '.order', 'duplicate extension in exhaustive obstruction')
        seen.add(key)
        integers(row['cycle'], loc + '.cycle', length=3, minimum=0, maximum=n - 1)
        demand(len(set(row['cycle'])) == 3, loc + '.cycle', 'triangle needs three distinct events')
        a, b, c = row['cycle']
        for source, target in ((a, b), (b, c), (c, a)):
            causal = bool(successors[source] & (1 << target))
            converse_causal = bool(successors[target] & (1 << source))
            reversed_incomparable = not causal and not converse_causal and rank[source] > rank[target]
            demand(causal or reversed_incomparable, loc + '.cycle', 'not a directed triangle after reversing incomparable comparisons')
    # Every row is a different extension, and independent ideal DP counted
    # exactly this many extensions. Thus the row set is exhaustive.
    equal(len(seen), extension_count, path + '.obstruction.rows', 'incomplete extension coverage')


def verify_poset(world, cert, path):
    n, successors, predecessors, closure, cover, conflicts, cut_masks, trace_results = validate_poset_input(world, path + '.input')
    fields = ('id closure hasse chains antichain clocks linearization_count false_order_pairs '
              'ideal_masks lattice_edges join_irreducibles configuration_masks joinless_pair cuts trace_equivalence dimension')
    record(cert, fields, path + '.certificate')
    string(cert['id'], path + '.id')
    equal(cert['id'], world['id'], path + '.id', 'certificate does not match input identifier/order')
    equal(pairs(cert['closure'], n, path + '.closure', canonical=True), closure, path + '.closure', 'wrong strict transitive closure')
    equal(pairs(cert['hasse'], n, path + '.hasse', canonical=True), cover, path + '.hasse', 'wrong cover relation')
    array(cert['chains'], path + '.chains')
    chain_of = [-1] * n
    for i, chain in enumerate(cert['chains']):
        loc = path + '.chains[' + str(i) + ']'
        integers(chain, loc, minimum=0, maximum=n - 1)
        demand(len(chain) > 0, loc, 'chain must be nonempty')
        for event in chain:
            demand(chain_of[event] == -1, loc, 'event is assigned to multiple chain positions')
            chain_of[event] = i
        demand(all(successors[a] & (1 << b) for a, b in zip(chain, chain[1:])), loc, 'chain is not strictly increasing')
    demand(all(i >= 0 for i in chain_of), path + '.chains', 'chain partition omits an event')
    k = len(cert['chains'])
    integers(cert['antichain'], path + '.antichain', length=k, minimum=0, maximum=n - 1, canonical=True)
    for a, b in itertools.combinations(cert['antichain'], 2):
        demand(not (successors[a] & (1 << b)) and not (successors[b] & (1 << a)), path + '.antichain', 'antichain has a comparable pair')
    matrix(cert['clocks'], n, k, path + '.clocks', nonnegative=True)
    for e in range(n):
        expected = [sum(1 for a in chain if a == e or predecessors[e] & (1 << a)) for chain in cert['chains']]
        equal(cert['clocks'][e], expected, path + '.clocks[' + str(e) + ']', 'clock does not count weakly preceding chain events')
        causal_predecessors = [a for a, b in cover if b == e]
        merged = [max((cert['clocks'][a][i] for a in causal_predecessors), default=0) for i in range(k)]
        merged[chain_of[e]] += 1
        equal(cert['clocks'][e], merged, path + '.clocks[' + str(e) + ']', 'max-merge and own-chain increment recurrence fails')
    for a in range(n):
        for b in range(n):
            dominated = all(x <= y for x, y in zip(cert['clocks'][a], cert['clocks'][b]))
            demand(dominated == (a == b or bool(successors[a] & (1 << b))), path + '.clocks', 'coordinatewise order is not faithful')
    ideals, lattice, extension_count = ideal_data(n, predecessors)
    integer(cert['linearization_count'], path + '.linearization_count', minimum=1)
    equal(cert['linearization_count'], extension_count, path + '.linearization_count', 'wrong linear-extension count')
    integer(cert['false_order_pairs'], path + '.false_order_pairs', minimum=0)
    equal(cert['false_order_pairs'], n * (n - 1) // 2 - len(closure), path + '.false_order_pairs', 'wrong incomparable-pair count')
    masks(cert['ideal_masks'], n, path + '.ideal_masks')
    equal(cert['ideal_masks'], ideals, path + '.ideal_masks', 'not the complete ideal set')
    array(cert['lattice_edges'], path + '.lattice_edges')
    listed_lattice = []
    for i, edge in enumerate(cert['lattice_edges']):
        integers(edge, path + '.lattice_edges[' + str(i) + ']', length=2, minimum=0, maximum=(1 << n) - 1)
        listed_lattice.append(tuple(edge))
    equal(listed_lattice, lattice, path + '.lattice_edges', 'not the sorted complete lattice cover relation')
    array(cert['join_irreducibles'], path + '.join_irreducibles', length=n)
    lower_cover_counts = {mask: 0 for mask in ideals}
    for smaller, larger in lattice:
        lower_cover_counts[larger] += 1
    ji_masks = set()
    for e, item in enumerate(cert['join_irreducibles']):
        loc = path + '.join_irreducibles[' + str(e) + ']'
        record(item, 'event mask', loc)
        integer(item['event'], loc + '.event', minimum=0, maximum=n - 1)
        integer(item['mask'], loc + '.mask', minimum=0, maximum=(1 << n) - 1)
        equal(item['event'], e, loc + '.event', 'join-irreducibles must be in event order')
        equal(item['mask'], predecessors[e] | (1 << e), loc + '.mask', 'not the principal ideal of this event')
        ji_masks.add(item['mask'])
    equal(ji_masks, {mask for mask in ideals if lower_cover_counts[mask] == 1}, path + '.join_irreducibles', 'not the complete set of lattice join-irreducibles')
    configurations = [mask for mask in ideals if all(not (mask & (1 << a) and mask & (1 << b)) for a, b in conflicts)]
    masks(cert['configuration_masks'], n, path + '.configuration_masks')
    equal(cert['configuration_masks'], configurations, path + '.configuration_masks', 'not the complete conflict-free ideal set')
    if not conflicts:
        demand(cert['joinless_pair'] is None, path + '.joinless_pair', 'empty conflict requires null witness')
    else:
        integers(cert['joinless_pair'], path + '.joinless_pair', length=2, minimum=0, maximum=(1 << n) - 1)
        a, b = cert['joinless_pair']
        demand(a in configurations and b in configurations, path + '.joinless_pair', 'witness masks must be legal configurations')
        union = a | b
        demand(any(union & (1 << x) and union & (1 << y) for x, y in conflicts), path + '.joinless_pair', 'union has no conflicting pair')
    array(cert['cuts'], path + '.cuts', length=len(world['cuts']))
    ideal_set = set(ideals)
    for i, (given, witness, cut_mask) in enumerate(zip(world['cuts'], cert['cuts'], cut_masks)):
        loc = path + '.cuts[' + str(i) + ']'
        record(witness, 'name mask consistent witness', loc)
        string(witness['name'], loc + '.name')
        equal(witness['name'], given['name'], loc + '.name')
        integer(witness['mask'], loc + '.mask', minimum=0, maximum=(1 << n) - 1)
        equal(witness['mask'], cut_mask, loc + '.mask')
        boolean(witness['consistent'], loc + '.consistent')
        consistent = cut_mask in ideal_set
        equal(witness['consistent'], consistent, loc + '.consistent', 'incorrect cut consistency')
        if consistent:
            demand(witness['witness'] is None, loc + '.witness', 'consistent cut requires null witness')
        else:
            integers(witness['witness'], loc + '.witness', length=2, minimum=0, maximum=n - 1)
            a, b = witness['witness']
            demand((a, b) in cover and not cut_mask & (1 << a) and bool(cut_mask & (1 << b)), loc + '.witness', 'not a backward-crossed cover arrow')
    if trace_results is None:
        demand(cert['trace_equivalence'] is None, path + '.trace_equivalence', 'nontrace input requires null')
    else:
        array(cert['trace_equivalence'], path + '.trace_equivalence', length=len(trace_results))
        for i, item in enumerate(cert['trace_equivalence']):
            boolean(item, path + '.trace_equivalence[' + str(i) + ']')
        equal(cert['trace_equivalence'], trace_results, path + '.trace_equivalence', 'wrong labelled dependence-order isomorphism result')
    verify_dimension(cert['dimension'], n, successors, closure, extension_count, path + '.dimension')


def rational_kernel(matrix_rows, columns):
    """Return a rational basis of the kernel using independent Gauss-Jordan elimination."""
    rows = [[Fraction(entry) for entry in row] for row in matrix_rows]
    pivot_columns = []
    pivot_row = 0
    for column in range(columns):
        selected = next((i for i in range(pivot_row, len(rows)) if rows[i][column]), None)
        if selected is None:
            continue
        rows[pivot_row], rows[selected] = rows[selected], rows[pivot_row]
        divisor = rows[pivot_row][column]
        rows[pivot_row] = [entry / divisor for entry in rows[pivot_row]]
        for i in range(len(rows)):
            if i != pivot_row and rows[i][column]:
                factor = rows[i][column]
                rows[i] = [a - factor * b for a, b in zip(rows[i], rows[pivot_row])]
        pivot_columns.append(column)
        pivot_row += 1
        if pivot_row == len(rows):
            break
    free_columns = [column for column in range(columns) if column not in pivot_columns]
    basis = []
    for free in free_columns:
        vector = [Fraction(0) for unused in range(columns)]
        vector[free] = Fraction(1)
        for row_index, pivot in enumerate(pivot_columns):
            vector[pivot] = -rows[row_index][free]
        basis.append(vector)
    return basis


def primitive_nonnegative(vector):
    if all(entry <= 0 for entry in vector):
        vector = [-entry for entry in vector]
    if not any(vector) or any(entry < 0 for entry in vector):
        return None
    denominator = 1
    for entry in vector:
        denominator = math.lcm(denominator, entry.denominator)
    scaled = [entry.numerator * (denominator // entry.denominator) for entry in vector]
    divisor = 0
    for entry in scaled:
        divisor = math.gcd(divisor, entry)
    return tuple(entry // divisor for entry in scaled)


def nonnegative_null_rays(matrix_rows, columns):
    """Enumerate every primitive extreme ray of ker(A) intersected with the orthant.

    Let the kernel basis matrix B have k columns. An extreme ray has k-1
    independent active coordinate equalities (Bz)_i=0. Enumerate all choices
    of k-1 coordinates, solve their kernel, and retain precisely the resulting
    one-dimensional nonnegative rays. This also covers cones whose span is
    smaller than ker(A). Exact Fraction elimination decides every rank/sign.
    """
    basis = rational_kernel(matrix_rows, columns)
    dimension = len(basis)
    if dimension == 0:
        return []
    basis_rows = [[basis[j][i] for j in range(dimension)] for i in range(columns)]
    rays = set()
    for active_coordinates in itertools.combinations(range(columns), dimension - 1):
        equations = [basis_rows[i] for i in active_coordinates]
        coefficient_kernel = rational_kernel(equations, dimension)
        if len(coefficient_kernel) != 1:
            continue
        coefficients = coefficient_kernel[0]
        vector = [sum((a * b for a, b in zip(row, coefficients)), Fraction(0)) for row in basis_rows]
        primitive = primitive_nonnegative(vector)
        if primitive is not None:
            rays.add(primitive)
    return [list(ray) for ray in sorted(rays)]


def transition_enabled(marking, pre, transition):
    return all(marking[p] >= pre[p][transition] for p in range(len(marking)))


def fired(marking, incidence, transition):
    return tuple(marking[p] + incidence[p][transition] for p in range(len(marking)))


def firing_path(steps, initial, pre, incidence, transitions, path):
    integers(steps, path, minimum=0, maximum=transitions - 1)
    marking = tuple(initial)
    markings = [marking]
    for i, transition in enumerate(steps):
        demand(transition_enabled(marking, pre, transition), path + '[' + str(i) + ']', 'transition is disabled')
        marking = fired(marking, incidence, transition)
        markings.append(marking)
    return markings


def validate_net_input(value, path):
    record(value, 'id title places transitions pre post initial queries traces', path)
    string(value['id'], path + '.id')
    string(value['title'], path + '.title')
    strings(value['places'], path + '.places', distinct=True, maximum=MAX_PLACES)
    strings(value['transitions'], path + '.transitions', distinct=True, maximum=MAX_TRANSITIONS)
    places, transitions = len(value['places']), len(value['transitions'])
    demand(places >= 1 and transitions >= 1, path, 'net requires at least one place and one transition')
    matrix(value['pre'], places, transitions, path + '.pre', nonnegative=True)
    matrix(value['post'], places, transitions, path + '.post', nonnegative=True)
    integers(value['initial'], path + '.initial', length=places, minimum=0)
    incidence = [[value['post'][p][t] - value['pre'][p][t] for t in range(transitions)] for p in range(places)]
    array(value['queries'], path + '.queries')
    for i, query in enumerate(value['queries']):
        loc = path + '.queries[' + str(i) + ']'
        record(query, 'name marking counts', loc)
        string(query['name'], loc + '.name')
        integers(query['marking'], loc + '.marking', length=places, minimum=0)
        if query['counts'] is not None:
            integers(query['counts'], loc + '.counts', length=transitions, minimum=0)
            computed = [value['initial'][p] + sum(incidence[p][t] * query['counts'][t] for t in range(transitions)) for p in range(places)]
            equal(computed, query['marking'], loc + '.counts', 'counts do not satisfy the state equation')
    array(value['traces'], path + '.traces')
    traces = []
    for i, trace in enumerate(value['traces']):
        loc = path + '.traces[' + str(i) + ']'
        record(trace, 'name steps', loc)
        string(trace['name'], loc + '.name')
        traces.append(firing_path(trace['steps'], value['initial'], value['pre'], incidence, transitions, loc + '.steps'))
    return places, transitions, incidence, traces


def support_sets(pre, post, places, transitions):
    consumption = [sum(1 << p for p in range(places) if pre[p][t] > 0) for t in range(transitions)]
    production = [sum(1 << p for p in range(places) if post[p][t] > 0) for t in range(transitions)]
    siphons = []
    traps = []
    for mask in range(1, 1 << places):
        if all(not (production[t] & mask) or bool(consumption[t] & mask) for t in range(transitions)):
            siphons.append(mask)
        if all(not (consumption[t] & mask) or bool(production[t] & mask) for t in range(transitions)):
            traps.append(mask)
    return siphons, traps


def mask_tokens(mask, marking):
    return sum(value for i, value in enumerate(marking) if mask & (1 << i))


def cone_certificate(value, expected, dimension, path):
    array(value, path)
    rows = []
    for i, vector in enumerate(value):
        integers(vector, path + '[' + str(i) + ']', length=dimension, minimum=0)
        demand(any(vector), path + '[' + str(i) + ']', 'zero is not a ray')
        divisor = 0
        for coordinate in vector:
            divisor = math.gcd(divisor, coordinate)
        demand(divisor == 1, path + '[' + str(i) + ']', 'ray is not primitive')
        rows.append(tuple(vector))
    demand(rows == sorted(set(rows)), path, 'rays must be sorted and distinct')
    equal(value, expected, path, 'not the complete primitive nonnegative extreme-ray set')


def verify_net(world, cert, path):
    places, transitions, incidence, trace_markings = validate_net_input(world, path + '.input')
    fields = ('id incidence s_invariants t_invariants siphons traps reachable reach_edges bounds '
              'deadlocks live_transitions live queries traces')
    record(cert, fields, path + '.certificate')
    string(cert['id'], path + '.id')
    equal(cert['id'], world['id'], path + '.id', 'certificate does not match input identifier/order')
    matrix(cert['incidence'], places, transitions, path + '.incidence')
    equal(cert['incidence'], incidence, path + '.incidence', 'incidence is not post minus pre')
    transposed = [[incidence[p][t] for p in range(places)] for t in range(transitions)]
    s_rays = nonnegative_null_rays(transposed, places)
    t_rays = nonnegative_null_rays(incidence, transitions)
    cone_certificate(cert['s_invariants'], s_rays, places, path + '.s_invariants')
    cone_certificate(cert['t_invariants'], t_rays, transitions, path + '.t_invariants')
    siphons, traps = support_sets(world['pre'], world['post'], places, transitions)
    masks(cert['siphons'], places, path + '.siphons', nonempty=True)
    masks(cert['traps'], places, path + '.traps', nonempty=True)
    equal(cert['siphons'], siphons, path + '.siphons', 'not all and only siphons')
    equal(cert['traps'], traps, path + '.traps', 'not all and only traps')
    array(cert['reachable'], path + '.reachable', maximum=MAX_REACHABLE_MARKINGS)
    demand(len(cert['reachable']) > 0, path + '.reachable', 'reachable graph is empty')
    markings = []
    for i, marking in enumerate(cert['reachable']):
        integers(marking, path + '.reachable[' + str(i) + ']', length=places, minimum=0)
        markings.append(tuple(marking))
    demand(markings == sorted(set(markings)), path + '.reachable', 'markings must be lexicographically sorted and distinct')
    index = {marking: i for i, marking in enumerate(markings)}
    initial = tuple(world['initial'])
    demand(initial in index, path + '.reachable', 'initial marking is absent')
    edges = []
    forward = [[] for unused in markings]
    backward = [[] for unused in markings]
    enabling = [set() for unused in range(transitions)]
    deadlocks = []
    for source, marking in enumerate(markings):
        enabled_count = 0
        for transition in range(transitions):
            if transition_enabled(marking, world['pre'], transition):
                enabled_count += 1
                target_marking = fired(marking, incidence, transition)
                demand(target_marking in index, path + '.reachable',
                       'graph is not closed under enabled transition ' + str(transition) + ' at marking index ' + str(source))
                target = index[target_marking]
                edges.append((source, transition, target))
                forward[source].append(target)
                backward[target].append(source)
                enabling[transition].add(source)
        if enabled_count == 0:
            deadlocks.append(source)
    reached = {index[initial]}
    pending = deque(reached)
    while pending:
        source = pending.popleft()
        for target in forward[source]:
            if target not in reached:
                reached.add(target)
                pending.append(target)
    demand(len(reached) == len(markings), path + '.reachable', 'listed markings include states unreachable from the initial marking')
    array(cert['reach_edges'], path + '.reach_edges')
    listed_edges = []
    for i, edge in enumerate(cert['reach_edges']):
        loc = path + '.reach_edges[' + str(i) + ']'
        array(edge, loc, length=3)
        integer(edge[0], loc + '[0]', minimum=0, maximum=len(markings) - 1)
        integer(edge[1], loc + '[1]', minimum=0, maximum=transitions - 1)
        integer(edge[2], loc + '[2]', minimum=0, maximum=len(markings) - 1)
        listed_edges.append(tuple(edge))
    equal(listed_edges, edges, path + '.reach_edges', 'not the sorted complete enabled-firing relation')
    integers(cert['bounds'], path + '.bounds', length=places, minimum=0)
    equal(cert['bounds'], [max(marking[p] for marking in markings) for p in range(places)], path + '.bounds', 'incorrect derived token maxima')
    integers(cert['deadlocks'], path + '.deadlocks', minimum=0, maximum=len(markings) - 1, canonical=True)
    equal(cert['deadlocks'], deadlocks, path + '.deadlocks', 'incorrect deadlock set')
    live_transitions = []
    for transition in range(transitions):
        ancestors = set(enabling[transition])
        pending = deque(ancestors)
        while pending:
            target = pending.popleft()
            for source in backward[target]:
                if source not in ancestors:
                    ancestors.add(source)
                    pending.append(source)
        live_transitions.append(len(ancestors) == len(markings))
    array(cert['live_transitions'], path + '.live_transitions', length=transitions)
    for i, item in enumerate(cert['live_transitions']):
        boolean(item, path + '.live_transitions[' + str(i) + ']')
    equal(cert['live_transitions'], live_transitions, path + '.live_transitions', 'incorrect per-transition liveness')
    boolean(cert['live'], path + '.live')
    equal(cert['live'], all(live_transitions), path + '.live', 'incorrect net liveness')
    array(cert['queries'], path + '.queries', length=len(world['queries']))
    for i, (query, answer) in enumerate(zip(world['queries'], cert['queries'])):
        loc = path + '.queries[' + str(i) + ']'
        record(answer, 'name reachable path counts invariant_obstruction siphon_obstruction trap_obstruction', loc)
        string(answer['name'], loc + '.name')
        equal(answer['name'], query['name'], loc + '.name')
        boolean(answer['reachable'], loc + '.reachable')
        target = tuple(query['marking'])
        is_reachable = target in index
        equal(answer['reachable'], is_reachable, loc + '.reachable', 'query disagrees with the exact reachable graph')
        if is_reachable:
            reached_path = firing_path(answer['path'], initial, world['pre'], incidence, transitions, loc + '.path')
            equal(reached_path[-1], target, loc + '.path', 'enabled path does not end at the query marking')
        else:
            demand(answer['path'] is None, loc + '.path', 'unreachable query requires null path')
        if answer['counts'] is not None:
            integers(answer['counts'], loc + '.counts', length=transitions, minimum=0)
        equal(answer['counts'], query['counts'], loc + '.counts', 'counts do not copy the input')
        invariant_obstructions = [j for j, ray in enumerate(s_rays)
                                  if sum(a * b for a, b in zip(ray, initial)) != sum(a * b for a, b in zip(ray, target))]
        siphon_obstructions = [mask for mask in siphons if mask_tokens(mask, initial) == 0 and mask_tokens(mask, target) > 0]
        trap_obstructions = [mask for mask in traps if mask_tokens(mask, initial) > 0 and mask_tokens(mask, target) == 0]
        for field, available in (('invariant_obstruction', invariant_obstructions),
                                 ('siphon_obstruction', siphon_obstructions),
                                 ('trap_obstruction', trap_obstructions)):
            witness = answer[field]
            if available:
                integer(witness, loc + '.' + field, minimum=0)
                demand(witness in available, loc + '.' + field, 'missing or invalid available obstruction')
            else:
                demand(witness is None, loc + '.' + field, 'obstruction does not exist')
    array(cert['traces'], path + '.traces', length=len(world['traces']))
    for i, (trace, answer, expected_markings) in enumerate(zip(world['traces'], cert['traces'], trace_markings)):
        loc = path + '.traces[' + str(i) + ']'
        record(answer, 'name markings deadlock emptied_siphons', loc)
        string(answer['name'], loc + '.name')
        equal(answer['name'], trace['name'], loc + '.name')
        matrix(answer['markings'], len(expected_markings), places, loc + '.markings', nonnegative=True)
        equal([tuple(marking) for marking in answer['markings']], expected_markings, loc + '.markings', 'trace markings do not follow the input firing sequence')
        final = expected_markings[-1]
        boolean(answer['deadlock'], loc + '.deadlock')
        equal(answer['deadlock'], not any(transition_enabled(final, world['pre'], t) for t in range(transitions)), loc + '.deadlock', 'incorrect final deadlock status')
        masks(answer['emptied_siphons'], places, loc + '.emptied_siphons', nonempty=True)
        expected_emptied = [mask for mask in siphons if mask_tokens(mask, initial) > 0 and mask_tokens(mask, final) == 0]
        equal(answer['emptied_siphons'], expected_emptied, loc + '.emptied_siphons', 'not all and only initially marked siphons emptied by the trace')


def verify(world, cert, digest):
    record(world, 'format title posets nets', 'input')
    string(world['format'], 'input.format')
    equal(world['format'], 'q90-world-v1', 'input.format')
    string(world['title'], 'input.title')
    array(world['posets'], 'input.posets')
    array(world['nets'], 'input.nets')
    record(cert, 'format input_sha256 posets nets', 'certificate')
    string(cert['format'], 'certificate.format')
    equal(cert['format'], 'q90-certificate-v1', 'certificate.format')
    string(cert['input_sha256'], 'certificate.input_sha256')
    equal(cert['input_sha256'], digest, 'certificate.input_sha256', 'SHA-256 does not match the exact input bytes')
    array(cert['posets'], 'certificate.posets', length=len(world['posets']))
    array(cert['nets'], 'certificate.nets', length=len(world['nets']))
    for collection, verifier in (('posets', verify_poset), ('nets', verify_net)):
        identifiers = set()
        for i, (input_item, certificate_item) in enumerate(zip(world[collection], cert[collection])):
            loc = collection + '[' + str(i) + ']'
            verifier(input_item, certificate_item, loc)
            identifier = input_item['id']
            demand(identifier not in identifiers, 'input.' + collection, 'duplicate identifier ' + repr(identifier))
            identifiers.add(identifier)
    return {'ok': True, 'input_sha256': digest, 'posets': len(world['posets']), 'nets': len(world['nets'])}


def limits():
    return {'max_events': MAX_EVENTS, 'max_places': MAX_PLACES, 'max_transitions': MAX_TRANSITIONS,
            'max_linear_extensions': MAX_LINEAR_EXTENSIONS, 'max_reachable_markings': MAX_REACHABLE_MARKINGS}


def main(argv):
    global MAX_EVENTS, MAX_PLACES, MAX_TRANSITIONS
    global MAX_LINEAR_EXTENSIONS, MAX_REACHABLE_MARKINGS
    if len(argv) == 2 and argv[1] == '--limits':
        print(json.dumps(limits(), sort_keys=True, separators=(',', ':')))
        return 0
    arguments = list(argv[1:])
    unlimited = arguments.count('--unlimited') == 1
    if unlimited:
        arguments.remove('--unlimited')
    if len(arguments) != 2 or any(argument.startswith('--') for argument in arguments):
        print(json.dumps({'ok': False, 'error': 'usage: python3 -I checker.py [--unlimited] INPUT.json CERTIFICATE.json'}), file=sys.stderr)
        return 2
    if unlimited:
        MAX_EVENTS = None
        MAX_PLACES = None
        MAX_TRANSITIONS = None
        MAX_LINEAR_EXTENSIONS = None
        MAX_REACHABLE_MARKINGS = None
    try:
        sys.set_int_max_str_digits(0)
        raw_input = pathlib.Path(arguments[0]).read_bytes()
        raw_certificate = pathlib.Path(arguments[1]).read_bytes()
        world = decode(raw_input, 'input')
        certificate = decode(raw_certificate, 'certificate')
        result = verify(world, certificate, hashlib.sha256(raw_input).hexdigest())
    except ResourceExceeded as exc:
        print(json.dumps({'ok': False, 'error': str(exc), 'kind': 'resource_limit', 'verdict': None}), file=sys.stderr)
        return 3
    except (MemoryError, RecursionError) as exc:
        print(json.dumps({'ok': False, 'error': type(exc).__name__, 'kind': 'resource_exhaustion', 'verdict': None}), file=sys.stderr)
        return 3
    except (Rejected, OSError, ValueError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc), 'kind': 'rejected'}), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, separators=(',', ':')))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
