#!/usr/bin/env python3
"""Independent hand-built certificates, forgeries, and an integer determinant ray oracle."""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
import pathlib
import random
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent
CHECKER = ROOT / 'checker.py'


def poset_case(n, order, conflict=(), trace=None):
    relation = set(order)
    events = list(range(n))
    ideals = [m for m in range(1 << n) if all(not (m >> b & 1) or (m >> a & 1) for a, b in relation)]
    extensions = [list(p) for p in itertools.permutations(events) if all(p.index(a) < p.index(b) for a, b in relation)]
    hasse = sorted([a, b] for a, b in relation if not any((a, c) in relation and (c, b) in relation for c in events))
    if n == 0:
        chains, antichain, realizer = [], [], []
    elif n == 3 and relation == {(0, 2)}:
        chains, antichain = [[0, 2], [1]], [0, 1]
        realizer = [[0, 2, 1], [1, 0, 2]]
    elif n == 6:
        chains, antichain = [[0, 4], [1, 5], [2, 3]], [0, 1, 2]
        realizer = [[1, 2, 3, 0, 4, 5], [2, 0, 4, 1, 5, 3], [0, 1, 5, 2, 3, 4]]
    elif not relation:
        chains, antichain = [[e] for e in events], events
        realizer = [events, list(reversed(events))] if n > 1 else [events]
    else:
        chains, antichain, realizer = [extensions[0]], [0], [extensions[0]]
    dimension = len(realizer)
    obstruction = None
    if dimension == 3:
        rows = []
        for p in extensions:
            def reverse_edge(a, b):
                return (a, b) in relation or ((b, a) not in relation and p.index(a) > p.index(b))
            cycle = next(list(t) for t in itertools.permutations(events, 3) if reverse_edge(t[0], t[1]) and reverse_edge(t[1], t[2]) and reverse_edge(t[2], t[0]))
            rows.append({'order': p, 'cycle': cycle})
        obstruction = {'kind': 'reverse_extension_triangles', 'rows': rows}
    configs = [m for m in ideals if not any((m >> a & 1) and (m >> b & 1) for a, b in conflict)]
    cuts_in = [{'name': 'valid', 'members': [0, 1]}, {'name': 'invalid', 'members': [2]}] if n == 3 and relation == {(0, 2)} else []
    cuts_out = [{'name': 'valid', 'mask': 3, 'consistent': True, 'witness': None}, {'name': 'invalid', 'mask': 4, 'consistent': False, 'witness': [0, 2]}] if cuts_in else []
    world = {'id': 'p', 'title': 'poset', 'events': [str(e) for e in events], 'edges': [list(p) for p in sorted(relation)], 'conflict': [list(p) for p in conflict], 'cuts': cuts_in, 'trace': trace}
    cert = {'id': 'p', 'closure': [list(p) for p in sorted(relation)], 'hasse': hasse, 'chains': chains, 'antichain': antichain,
            'clocks': [[sum(1 for x in chain if x == e or (x, e) in relation) for chain in chains] for e in events],
            'linearization_count': len(extensions), 'false_order_pairs': n * (n - 1) // 2 - len(relation),
            'ideal_masks': ideals, 'lattice_edges': sorted([m, m | (1 << e)] for m in ideals for e in events if not (m >> e & 1) and (m | (1 << e)) in ideals),
            'join_irreducibles': [{'event': e, 'mask': (1 << e) | sum(1 << a for a, b in relation if b == e)} for e in events],
            'configuration_masks': configs, 'joinless_pair': [1, 2] if conflict else None, 'cuts': cuts_out,
            'trace_equivalence': [True, False, True, False] if trace else None,
            'dimension': {'lower': dimension, 'upper': dimension, 'realizer': realizer, 'obstruction': obstruction}}
    return world, cert


def ring_case():
    world = {'id': 'n', 'title': 'ring', 'places': ['A', 'B'], 'transitions': ['move', 'back'], 'pre': [[1, 0], [0, 1]], 'post': [[0, 1], [1, 0]], 'initial': [1, 0],
             'queries': [{'name': 'moved', 'marking': [0, 1], 'counts': [1, 0]}, {'name': 'extra', 'marking': [1, 1], 'counts': None}, {'name': 'empty', 'marking': [0, 0], 'counts': None}],
             'traces': [{'name': 'cycle', 'steps': [0, 1]}]}
    cert = {'id': 'n', 'incidence': [[-1, 1], [1, -1]], 's_invariants': [[1, 1]], 't_invariants': [[1, 1]], 'siphons': [3], 'traps': [3],
            'reachable': [[0, 1], [1, 0]], 'reach_edges': [[0, 1, 1], [1, 0, 0]], 'bounds': [1, 1], 'deadlocks': [], 'live_transitions': [True, True], 'live': True,
            'queries': [{'name': 'moved', 'reachable': True, 'path': [0], 'counts': [1, 0], 'invariant_obstruction': None, 'siphon_obstruction': None, 'trap_obstruction': None},
                        {'name': 'extra', 'reachable': False, 'path': None, 'counts': None, 'invariant_obstruction': 0, 'siphon_obstruction': None, 'trap_obstruction': None},
                        {'name': 'empty', 'reachable': False, 'path': None, 'counts': None, 'invariant_obstruction': 0, 'siphon_obstruction': None, 'trap_obstruction': 3}],
            'traces': [{'name': 'cycle', 'markings': [[1, 0], [0, 1], [1, 0]], 'deadlock': False, 'emptied_siphons': []}]}
    return world, cert


def drain_case():
    world = {'id': 'n', 'title': 'drain', 'places': ['P'], 'transitions': ['consume'], 'pre': [[1]], 'post': [[0]], 'initial': [1],
             'queries': [{'name': 'empty', 'marking': [0], 'counts': [1]}, {'name': 'larger', 'marking': [2], 'counts': None}], 'traces': [{'name': 'drained', 'steps': [0]}]}
    cert = {'id': 'n', 'incidence': [[-1]], 's_invariants': [], 't_invariants': [], 'siphons': [1], 'traps': [], 'reachable': [[0], [1]], 'reach_edges': [[1, 0, 0]], 'bounds': [1], 'deadlocks': [0], 'live_transitions': [False], 'live': False,
            'queries': [{'name': 'empty', 'reachable': True, 'path': [0], 'counts': [1], 'invariant_obstruction': None, 'siphon_obstruction': None, 'trap_obstruction': None}, {'name': 'larger', 'reachable': False, 'path': None, 'counts': None, 'invariant_obstruction': None, 'siphon_obstruction': None, 'trap_obstruction': None}],
            'traces': [{'name': 'drained', 'markings': [[1], [0]], 'deadlock': True, 'emptied_siphons': [1]}]}
    return world, cert


def idle_case():
    world = {'id': 'n', 'title': 'idle', 'places': ['P'], 'transitions': ['idle'], 'pre': [[0]], 'post': [[0]], 'initial': [0],
             'queries': [{'name': 'extra', 'marking': [1], 'counts': None}], 'traces': []}
    cert = {'id': 'n', 'incidence': [[0]], 's_invariants': [[1]], 't_invariants': [[1]], 'siphons': [1], 'traps': [1], 'reachable': [[0]], 'reach_edges': [[0, 0, 0]], 'bounds': [0], 'deadlocks': [], 'live_transitions': [True], 'live': True,
            'queries': [{'name': 'extra', 'reachable': False, 'path': None, 'counts': None, 'invariant_obstruction': 0, 'siphon_obstruction': 1, 'trap_obstruction': None}], 'traces': []}
    return world, cert


def determinant(rows):
    n = len(rows)
    total = 0
    for permutation in itertools.permutations(range(n)):
        inversions = sum(permutation[a] > permutation[b] for a in range(n) for b in range(a + 1, n))
        value = -1 if inversions % 2 else 1
        for i in range(n):
            value *= rows[i][permutation[i]]
        total += value
    return total


def support_determinant_rays(matrix, d):
    rays = set()
    for size in range(1, min(d, len(matrix) + 1) + 1):
        for support in itertools.combinations(range(d), size):
            for selected_rows in itertools.combinations(range(len(matrix)), size - 1):
                restricted = [[matrix[i][j] for j in support] for i in selected_rows]
                vector = [(-1 if column % 2 else 1) * determinant([row[:column] + row[column + 1:] for row in restricted]) for column in range(size)]
                if not any(vector):
                    continue
                if not all(sum(row[j] * value for j, value in zip(support, vector)) == 0 for row in matrix):
                    continue
                if all(value < 0 for value in vector):
                    vector = [-value for value in vector]
                if not all(value > 0 for value in vector):
                    continue
                divisor = math.gcd(*vector)
                full = [0] * d
                for j, value in zip(support, vector):
                    full[j] = value // divisor
                rays.add(tuple(full))
    return [list(ray) for ray in sorted(rays)]


class CheckerTests(unittest.TestCase):
    def run_case(self, pc=None, nc=None, mutate=None, input_raw=None, cert_raw=None, good=True, options=()):
        world = {'format': 'q90-world-v1', 'title': 'independent tests', 'posets': [copy.deepcopy(pc[0])] if pc else [], 'nets': [copy.deepcopy(nc[0])] if nc else []}
        cert = {'format': 'q90-certificate-v1', 'input_sha256': '', 'posets': [copy.deepcopy(pc[1])] if pc else [], 'nets': [copy.deepcopy(nc[1])] if nc else []}
        if mutate:
            mutate(world, cert)
        raw = json.dumps(world, separators=(',', ':')).encode() if input_raw is None else input_raw
        cert['input_sha256'] = hashlib.sha256(raw).hexdigest()
        cr = json.dumps(cert, separators=(',', ':')).encode() if cert_raw is None else cert_raw(cert)
        with tempfile.TemporaryDirectory() as td:
            inp, out = pathlib.Path(td) / 'i.json', pathlib.Path(td) / 'c.json'
            inp.write_bytes(raw)
            out.write_bytes(cr)
            result = subprocess.run([sys.executable, '-I', str(CHECKER), *options, str(inp), str(out)], capture_output=True, text=True)
        if good:
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertTrue(json.loads(result.stdout)['ok'])
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn('error', result.stderr.lower(), result.stderr)
        return result

    def test_empty(self):
        self.run_case(pc=poset_case(0, []))

    def test_chain(self):
        self.run_case(pc=poset_case(3, [(0, 1), (1, 2), (0, 2)]))

    def trace_case(self):
        trace = {'alphabet': ['a', 'b'], 'independence': [['a', 'b']], 'word': ['a', 'b', 'a'], 'compare_words': [['a', 'a', 'b'], ['a', 'b'], ['b', 'a', 'a'], ['a', 'a', 'a']]}
        return poset_case(3, [(0, 2)], trace=trace)

    def test_repeated_letter_trace(self):
        self.run_case(pc=self.trace_case())

    def test_conflict(self):
        self.run_case(pc=poset_case(2, [], [(0, 1)]))

    def crown(self):
        return poset_case(6, [(a, b + 3) for a in range(3) for b in range(3) if a != b])

    def test_non2_complete(self):
        self.run_case(pc=self.crown())

    def test_ring(self):
        self.run_case(nc=ring_case())

    def test_drain(self):
        self.run_case(nc=drain_case())

    def test_empty_siphon(self):
        self.run_case(nc=idle_case())

    def test_exact_large_integers(self):
        def modify(w, c):
            value = 10 ** 30 + 7
            w['nets'][0]['initial'] = [value]
            w['nets'][0]['queries'] = []
            c['nets'][0]['reachable'] = [[value]]
            c['nets'][0]['bounds'] = [value]
            c['nets'][0]['queries'] = []
        self.run_case(nc=idle_case(), mutate=modify)

    def test_top_and_nested_unknown_fields(self):
        for where in ('input', 'certificate', 'dimension', 'query'):
            with self.subTest(where=where):
                def modify(w, c):
                    target = {'input': w, 'certificate': c, 'dimension': c['posets'][0]['dimension'], 'query': c['nets'][0]['queries'][0]}[where]
                    target['unrecognized'] = 1
                self.run_case(pc=self.trace_case(), nc=ring_case(), mutate=modify, good=False)

    def test_missing_field(self):
        self.run_case(nc=ring_case(), mutate=lambda w, c: c['nets'][0].pop('traps'), good=False)

    def test_duplicate_keys(self):
        self.run_case(input_raw=b'{"format":"q90-world-v1","format":"q90-world-v1","title":"x","posets":[],"nets":[]}', good=False)
        self.run_case(cert_raw=lambda c: json.dumps(c).replace('"nets": []', '"nets": [], "nets": []').encode(), good=False)

    def test_number_types(self):
        for value in (True, '1', None):
            with self.subTest(value=value):
                self.run_case(nc=ring_case(), mutate=lambda w, c: c['nets'][0]['bounds'].__setitem__(0, value), good=False)
        for token in ('1.0', 'NaN', 'Infinity', '1e0'):
            with self.subTest(token=token):
                self.run_case(cert_raw=lambda c: json.dumps(c).replace('"nets": []', '"nets": [], "extra": ' + token).encode(), good=False)

    def test_sha_mismatch(self):
        self.run_case(cert_raw=lambda c: json.dumps(dict(c, input_sha256='0' * 64)).encode(), good=False)

    def test_poset_forgeries(self):
        mods = [
            lambda p: p['closure'].clear(),
            lambda p: p['hasse'].clear(),
            lambda p: p['chains'].__setitem__(0, [2, 0]),
            lambda p: p.__setitem__('antichain', [0, 2]),
            lambda p: p['clocks'][2].__setitem__(0, 1),
            lambda p: p.__setitem__('linearization_count', 4),
            lambda p: p.__setitem__('false_order_pairs', 1),
            lambda p: p['ideal_masks'].remove(5),
            lambda p: p['lattice_edges'].pop(),
            lambda p: p['join_irreducibles'][2].__setitem__('mask', 4),
            lambda p: p['configuration_masks'].append(4),
            lambda p: p['cuts'][1].__setitem__('witness', [2, 0]),
            lambda p: p['trace_equivalence'].__setitem__(0, False),
            lambda p: p['dimension'].__setitem__('realizer', [[0, 1, 2], [0, 2, 1]]),
        ]
        for i, mod in enumerate(mods):
            with self.subTest(case=i):
                self.run_case(pc=self.trace_case(), mutate=lambda w, c: mod(c['posets'][0]), good=False)

    def test_conflict_forgeries(self):
        self.run_case(pc=poset_case(2, [], [(0, 1)]), mutate=lambda w, c: c['posets'][0].__setitem__('configuration_masks', [0, 1, 2, 3]), good=False)
        self.run_case(pc=poset_case(2, [], [(0, 1)]), mutate=lambda w, c: c['posets'][0].__setitem__('joinless_pair', [0, 1]), good=False)
        self.run_case(pc=self.trace_case(), mutate=lambda w, c: w['posets'][0].__setitem__('conflict', [[0, 1]]), good=False)

    def test_non2_forgeries(self):
        mods = [lambda p: p['dimension']['obstruction']['rows'].pop(),
                lambda p: p['dimension']['obstruction']['rows'].__setitem__(0, copy.deepcopy(p['dimension']['obstruction']['rows'][1])),
                lambda p: p['dimension']['obstruction']['rows'][0].__setitem__('cycle', [0, 1, 2]),
                lambda p: p['dimension'].__setitem__('lower', 4)]
        for i, mod in enumerate(mods):
            with self.subTest(case=i):
                self.run_case(pc=self.crown(), mutate=lambda w, c: mod(c['posets'][0]), good=False)

    def test_net_forgeries(self):
        mods = [lambda n: n['incidence'][0].__setitem__(0, 0),
                lambda n: n.__setitem__('s_invariants', [[2, 2]]),
                lambda n: n.__setitem__('t_invariants', []),
                lambda n: n.__setitem__('siphons', [1, 3]),
                lambda n: n.__setitem__('traps', []),
                lambda n: n['reach_edges'].pop(),
                lambda n: n['bounds'].__setitem__(0, 2),
                lambda n: n.__setitem__('deadlocks', [0]),
                lambda n: n['live_transitions'].__setitem__(0, False),
                lambda n: n.__setitem__('live', False),
                lambda n: n['queries'][0].__setitem__('path', [1]),
                lambda n: n['queries'][0].__setitem__('counts', [0, 1]),
                lambda n: n['queries'][1].__setitem__('invariant_obstruction', None),
                lambda n: n['queries'][2].__setitem__('trap_obstruction', None),
                lambda n: n['traces'][0]['markings'].__setitem__(1, [1, 0])]
        for i, mod in enumerate(mods):
            with self.subTest(case=i):
                self.run_case(nc=ring_case(), mutate=lambda w, c: mod(c['nets'][0]), good=False)

    def test_emptied_siphon_forgery(self):
        self.run_case(nc=drain_case(), mutate=lambda w, c: c['nets'][0]['traces'][0].__setitem__('emptied_siphons', []), good=False)
        self.run_case(nc=idle_case(), mutate=lambda w, c: c['nets'][0]['queries'][0].__setitem__('siphon_obstruction', None), good=False)

    def test_closed_but_unreachable_markings(self):
        def modify(w, c):
            n = c['nets'][0]
            n['reachable'] = [[0, 1], [0, 2], [1, 0], [1, 1], [2, 0]]
            n['reach_edges'] = [[0, 1, 2], [1, 1, 3], [2, 0, 0], [3, 0, 1], [3, 1, 4], [4, 0, 3]]
            n['bounds'] = [2, 2]
        result = self.run_case(nc=ring_case(), mutate=modify, good=False)
        self.assertIn('unreachable from the initial marking', result.stderr)

    def test_no_artificial_capacity(self):
        def modify(w, c):
            n, nc = w['nets'][0], c['nets'][0]
            n.update(pre=[[1]], post=[[2]], initial=[1], queries=[], traces=[])
            nc.update(incidence=[[1]], s_invariants=[], t_invariants=[], reachable=[[1], [2]], reach_edges=[[0, 0, 1], [1, 0, 1]], bounds=[2], queries=[])
        result = self.run_case(nc=idle_case(), mutate=modify, good=False)
        self.assertIn('not closed under enabled transition', result.stderr)

    def test_input_semantic_errors(self):
        self.run_case(pc=self.trace_case(), mutate=lambda w, c: w['posets'][0]['edges'].append([2, 0]), good=False)
        self.run_case(pc=self.trace_case(), mutate=lambda w, c: w['posets'][0]['trace'].__setitem__('word', ['a', 'b', 'b']), good=False)
        self.run_case(nc=ring_case(), mutate=lambda w, c: w['nets'][0]['queries'][0].__setitem__('counts', [0, 1]), good=False)
        self.run_case(nc=ring_case(), mutate=lambda w, c: w['nets'][0]['traces'][0].__setitem__('steps', [1]), good=False)

    def test_alternative_witnesses(self):
        def modify(w, c):
            p, n = c['posets'][0], c['nets'][0]
            p['chains'] = [[1], [0, 2]]
            p['antichain'] = [1, 2]
            p['clocks'] = [[0, 1], [1, 0], [0, 2]]
            p['dimension']['realizer'].reverse()
            n['queries'][0]['path'] = [0, 1, 0]
        self.run_case(pc=self.trace_case(), nc=ring_case(), mutate=modify)

    def test_resource_caps(self):
        result = self.run_case(pc=poset_case(0, []), mutate=lambda w, c: w['posets'][0].__setitem__('events', [str(i) for i in range(17)]), good=False)
        self.assertEqual(json.loads(result.stderr)['kind'], 'resource_limit')

        def nine_events(w, c):
            w['posets'][0]['events'] = [str(i) for i in range(9)]
            c['posets'][0].update(chains=[[i] for i in range(9)], antichain=list(range(9)), clocks=[[int(i == j) for j in range(9)] for i in range(9)])
        result = self.run_case(pc=poset_case(0, []), mutate=nine_events, good=False)
        self.assertEqual(json.loads(result.stderr)['kind'], 'resource_limit')
        self.assertIn('362880', result.stderr)
        for field in ('places', 'transitions'):
            with self.subTest(field=field):
                result = self.run_case(nc=idle_case(), mutate=lambda w, c: w['nets'][0].__setitem__(field, [str(i) for i in range(17)]), good=False)
                self.assertEqual(json.loads(result.stderr)['kind'], 'resource_limit')
        result = self.run_case(nc=idle_case(), mutate=lambda w, c: c['nets'][0].__setitem__('reachable', [[i] for i in range(10001)]), good=False)
        self.assertEqual(json.loads(result.stderr)['kind'], 'resource_limit')


    def test_unlimited_removes_extension_cap(self):
        n = 9
        world, cert = poset_case(0, [])
        world['events'] = [str(i) for i in range(n)]
        cert.update(chains=[[i] for i in range(n)], antichain=list(range(n)),
                    clocks=[[int(i == j) for j in range(n)] for i in range(n)],
                    linearization_count=math.factorial(n), false_order_pairs=n * (n - 1) // 2,
                    ideal_masks=list(range(1 << n)), configuration_masks=list(range(1 << n)),
                    lattice_edges=sorted([mask, mask | (1 << e)] for mask in range(1 << n) for e in range(n) if not mask & (1 << e)),
                    join_irreducibles=[{'event': e, 'mask': 1 << e} for e in range(n)],
                    dimension={'lower': 2, 'upper': 2, 'realizer': [list(range(n)), list(reversed(range(n)))], 'obstruction': None})
        self.run_case(pc=(world, cert), options=('--unlimited',))

    def test_kernel_extreme_rays(self):
        self.assertTrue(CHECKER.exists(), 'checker implementation not yet present')
        spec = importlib.util.spec_from_file_location('independent_checker', CHECKER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        examples = [([[2, -3]], 2, [[3, 2]]),
                    ([[1, 1]], 2, []),
                    ([[0, 0, 0]], 3, [[0, 0, 1], [0, 1, 0], [1, 0, 0]]),
                    ([[1, -1, 0], [0, 0, 1]], 3, [[1, 1, 0]]),
                    ([[1, 1, -1, -1]], 4, [[0, 1, 0, 1], [0, 1, 1, 0], [1, 0, 0, 1], [1, 0, 1, 0]])]
        for matrix, columns, expected in examples:
            self.assertEqual(module.nonnegative_null_rays(matrix, columns), expected)


    def test_kernel_rays_against_integer_determinants(self):
        spec = importlib.util.spec_from_file_location('independent_checker', CHECKER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        rng = random.Random(90113)
        for rows in range(1, 5):
            for columns in range(1, 7):
                for iteration in range(20):
                    matrix = [[rng.randrange(-3, 4) for unused in range(columns)] for unused in range(rows)]
                    with self.subTest(matrix=matrix):
                        self.assertEqual(module.nonnegative_null_rays(matrix, columns), support_determinant_rays(matrix, columns))


if __name__ == '__main__':
    unittest.main(verbosity=2)
