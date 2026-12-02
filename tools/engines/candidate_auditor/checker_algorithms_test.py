"""Reproducible exhaustive tests for the independent checker algorithms.

Run: python3 -I -O checker_algorithms_test.py
The production checker imports no project files. This test runner loads the
production files explicitly to compare their algorithms and literal behavior.
"""
import importlib.util
import itertools
from pathlib import Path

module_path = Path(__file__).with_name('checker.py')
specification = importlib.util.spec_from_file_location('q100_checker_under_test', module_path)
module = importlib.util.module_from_spec(specification)
specification.loader.exec_module(module)

class AlgorithmAdapter:
    def all_pairs_shortest(self, nodes, edges):
        commands=sorted({command for row in edges.values() for command,_ in row})
        transition={a:{} for a in commands}
        for s in nodes:
            mapping=dict(edges[s])
            for a in commands:
                transition[a][s]=('ok',mapping[a]) if a in mapping else ('refused',s)
        return {s:{t:tuple(word) for t,word in row.items()}
                for s,row in module.all_reach_paths(nodes,commands,transition).items()}
    def refine_trace_partition(self,nodes,outputs,transitions,commands):
        transition={a:{s:transitions[s][a] for s in nodes} for a in commands}
        return module.trace_analysis(nodes,commands,transition,outputs)[0]
    def distinguishing_word(self,nodes,outputs,transitions,commands,a,b):
        if a==b:
            return None
        transition={c:{s:transitions[s][c] for s in nodes} for c in commands}
        word=module.trace_analysis(nodes,commands,transition,outputs)[1][tuple(sorted((a,b)))]
        return None if word is None else tuple(word)
algorithms=AlgorithmAdapter()


def visible(outputs, transitions, start, word):
    state = start
    trace = [outputs[state]]
    for command in word:
        status, state = transitions[state][command]
        trace.append((status, outputs[state]))
    return tuple(trace)


def direct_min_word(outputs, transitions, commands, left, right, bound):
    for length in range(bound + 1):
        for word in itertools.product(commands, repeat=length):
            if visible(outputs, transitions, left, word) != visible(outputs, transitions, right, word):
                return word
    return None


count = 0
for n in range(1, 4):
    nodes = tuple(range(n))
    commands = ('a',)
    for endpoint_vector in itertools.product(nodes, repeat=n):
        for statuses in itertools.product(('ok', 'refused'), repeat=n):
            transitions = {s: {'a': (statuses[s], endpoint_vector[s])} for s in nodes}
            edges = {s: [('a', endpoint_vector[s])] if statuses[s] == 'ok' else [] for s in nodes}
            shortest = algorithms.all_pairs_shortest(nodes, edges)
            for s in nodes:
                reached = {s: ()}
                cursor = s
                for length in range(1, n + 1):
                    if statuses[cursor] != 'ok':
                        break
                    cursor = endpoint_vector[cursor]
                    reached.setdefault(cursor, ('a',) * length)
                if shortest[s] != reached:
                    raise RuntimeError(('reachability', n, endpoint_vector, statuses, s))
            for bits in itertools.product((0, 1), repeat=n):
                outputs = {s: (str(bits[s]),) for s in nodes}
                partition = algorithms.refine_trace_partition(nodes, outputs, transitions, commands)
                blocks = {s: i for i, group in enumerate(partition) for s in group}
                for a in nodes:
                    for b in nodes:
                        expected = direct_min_word(outputs, transitions, commands, a, b, n * n)
                        actual = algorithms.distinguishing_word(nodes, outputs, transitions, commands, a, b)
                        if actual != expected or (blocks[a] == blocks[b]) != (expected is None):
                            raise RuntimeError(('trace', n, endpoint_vector, statuses, bits, a, b, expected, actual))
                count += 1
print('exhaustive one-command transition systems:', count)

nodes = (0, 1, 2)
commands = ('a', 'b')
count = 0
for endpoints in itertools.product(nodes, repeat=6):
    transitions = {s: {command: ('ok', endpoints[2 * s + i])
                       for i, command in enumerate(commands)} for s in nodes}
    edges = {s: [(command, transitions[s][command][1]) for command in commands] for s in nodes}
    shortest = algorithms.all_pairs_shortest(nodes, edges)
    for source in nodes:
        expected = {}
        for length in range(3):
            for word in itertools.product(commands, repeat=length):
                cursor = source
                for command in word:
                    cursor = transitions[cursor][command][1]
                expected.setdefault(cursor, word)
        if expected != shortest[source]:
            raise RuntimeError(('two-command reachability', endpoints, source))
    for bits in itertools.product((0, 1), repeat=3):
        outputs = {s: (str(bits[s]),) for s in nodes}
        partition = algorithms.refine_trace_partition(nodes, outputs, transitions, commands)
        blocks = {s: i for i, group in enumerate(partition) for s in group}
        for a, b in itertools.combinations(nodes, 2):
            expected = direct_min_word(outputs, transitions, commands, a, b, 3)
            actual = algorithms.distinguishing_word(nodes, outputs, transitions, commands, a, b)
            if actual != expected or (blocks[a] == blocks[b]) != (expected is None):
                raise RuntimeError(('two-command trace', endpoints, bits, a, b, expected, actual))
        count += 1
print('exhaustive two-command three-state systems:', count)


# All three-state / three-cue / binary-task truth assignments,
# crossed with all five equivalence partitions of the three observations.
engine_specification = importlib.util.spec_from_file_location(
    'q100_engine_under_test', Path(__file__).with_name('engine.py'))
engine = importlib.util.module_from_spec(engine_specification)
engine_specification.loader.exec_module(engine)
checker = module
count = 0
for bits in itertools.product((0, 1), repeat=3):
    candidate = {
        'schema': 'q100.candidate/1', 'id': 'cue-algorithm-test',
        'contract': 'three-state-binary-task',
        'space': {'axes': [['0', '1', '2']], 'ambient': True, 'legal': True},
        'universe': [{'semantic': [str(i)], 'task': [str(bits[i])]} for i in range(3)],
        'semantic': [['x', 0]],
        'task': [['lookup', [['x', 0]], [[[str(i)], str(bits[i])] for i in range(3)], '0']],
        'laws': [], 'local': None, 'repair': None,
        'observation': [['x', 0]], 'geometry': [['x', 0]], 'base': ['0'],
        'grid': '1', 'viewport': ['0', '2'], 'modalities': [],
        'cues': [], 'gestures': [], 'views': [], 'coupled': [], 'symmetries': []
    }
    for masks in itertools.product(range(8), repeat=3):
        candidate['cues'] = []
        for k, mask in enumerate(masks):
            clauses = [['eq', ['x', 0], str(i)] for i in range(3) if mask & (1 << i)]
            predicate = False if not clauses else clauses[0] if len(clauses) == 1 else ['or'] + clauses
            candidate['cues'].append({'id': str(k), 'test': predicate, 'meaning': True})
        for observations in ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (0, 1, 2)):
            candidate['observation'] = [['lookup', [['x', 0]],
                                         [[[str(i)], str(observations[i])] for i in range(3)], '0']]
            produced = engine.analyse(candidate)
            checked = checker.analyse(candidate)
            for field in ('minimal_cue_certificates', 'raw_minimal_cue_certificates'):
                if produced['epistemic'][field] != checked['epistemic'][field]:
                    raise RuntimeError((field, bits, masks, observations))
            if produced['cues'] != checked['cues']:
                raise RuntimeError(('cue report mismatch', bits, masks, observations))
            expected_access = all(
                observations[i] != observations[j] or bool(mask & (1 << i)) == bool(mask & (1 << j))
                for mask in masks for i in range(3) for j in range(3))
            for report in (produced, checked):
                if report['quality']['cue_access_sound'] != expected_access:
                    raise RuntimeError(('cue access mismatch', bits, masks, observations))
                raw_by_state = {r['state']: r['certificates']
                                for r in report['epistemic']['raw_minimal_cue_certificates']}
                for record in report['epistemic']['minimal_cue_certificates']:
                    i = record['state']
                    available = {str(k) for k, mask in enumerate(masks)
                                 if mask & (1 << i) and all(observations[j] != observations[i]
                                                           or mask & (1 << j) for j in range(3))}
                    expected_raw = [subset for subset in record['certificates'] if set(subset) <= available]
                    if raw_by_state[i] != expected_raw:
                        raise RuntimeError(('raw certificate availability mismatch', bits, masks, observations, i))
                for cue in report['cues']:
                    k = int(cue['id'])
                    expected_pairs = [[i, j] for i in range(3) for j in range(i + 1, 3)
                                      if observations[i] == observations[j]
                                      and bool(masks[k] & (1 << i)) != bool(masks[k] & (1 << j))]
                    if cue['observation_bad_pairs'] != expected_pairs or cue['observable'] != (not expected_pairs):
                        raise RuntimeError(('cue observation factorization mismatch', bits, masks, observations, k))
                    expected_classes = []
                    for i in range(3):
                        if not masks[k] & (1 << i):
                            continue
                        available = all(observations[j] != observations[i] or masks[k] & (1 << j)
                                        for j in range(3))
                        if not available:
                            classification = 'Unavailable'
                        elif masks[k] == 7:
                            classification = 'Universal'
                        elif any(str(k) in subset for subset in raw_by_state[i]):
                            classification = 'Discriminative'
                        else:
                            classification = 'Incidental'
                        expected_classes.append({'state': i, 'class': classification})
                    if cue['raw_classification'] != expected_classes:
                        raise RuntimeError(('raw cue classification mismatch', bits, masks, observations, k))
            count += 1
print('exhaustive three-state, three-cue task/observation declarations:', count)
