#!/usr/bin/env python3
"""Independent native check for Q196's held-out fixture; does not import engine."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
fixture_path = ROOT / 'inputs' / 'heldout.json'
result_path = ROOT / 'results' / 'heldout.json'
fixture = json.loads(fixture_path.read_text())
result = json.loads(result_path.read_text())


def compose(first, second):
    return tuple(second[x] for x in first)


def generated(n, generators):
    generators = tuple(generators)
    identity = tuple(range(n))
    effects = {identity}
    frontier = [identity]
    while frontier:
        first = frontier.pop()
        for second in generators:
            effect = compose(first, second)
            if effect not in effects:
                effects.add(effect)
                frontier.append(effect)
    return effects


def execute(effects, native_word):
    current = effects[0]
    for effect_index in native_word:
        current = compose(current, effects[effect_index])
    return current


assert sha256((ROOT / 'PROTOCOL.md').read_bytes()).hexdigest() == result['protocol_sha256']
assert result['protocol_sha256'] == '4b045f1592de16a24bfaf079276d657cfab120d7b4b8e89c7f574cc89955b362'
assert sha256(json.dumps(fixture, sort_keys=True).encode()).hexdigest() == result['input_sha256']

for side in ('left', 'right'):
    source = fixture[side]
    derived = result[side]
    assert source == derived['source']
    n = len(source['states'])
    primitives = {name: tuple(values) for name, values in source['primitives'].items()}
    effects = list(map(tuple, derived['effects']))
    assert derived['size'] == len(effects)
    assert derived['unit'] == 0 and effects[0] == tuple(range(n))
    assert len(set(effects)) == len(effects)
    assert generated(n, primitives.values()) == set(effects)
    for i, first in enumerate(effects):
        for j, second in enumerate(effects):
            assert effects[derived['table'][i][j]] == compose(first, second)
    for i, recipe in enumerate(derived['recipes']):
        actual = tuple(range(n))
        for native_name in recipe:
            actual = compose(actual, primitives[native_name])
        assert actual == effects[i]
    for name, index in derived['primitive_effects'].items():
        assert effects[index] == primitives[name]

L = list(map(tuple, result['left']['effects']))
R = list(map(tuple, result['right']['effects']))
assert set(L) == {(0, 1, 2), (1, 2, 2), (0, 0, 0), (1, 1, 1), (2, 2, 2)}
assert set(R) == {(0, 1), (0, 0), (1, 1)}
assert (len(L), len(R)) == (5, 3)
li = {f: i for i, f in enumerate(L)}
ri = {f: i for i, f in enumerate(R)}

# Independently enumerate all surjective unital homomorphisms M_L -> M_R.
# Since |M_R|=3, these are precisely the maximum common bridges up to target relabeling.
homomorphisms = set()
for images in product(range(len(R)), repeat=len(L) - 1):
    h = (0,) + images
    if set(h) != set(range(len(R))):
        continue
    if all(h[li[compose(a, b)]] == ri[compose(R[h[i]], R[h[j]])]
           for i, a in enumerate(L) for j, b in enumerate(L)):
        homomorphisms.add(h)
assert len(homomorphisms) == 2
assert result['bridge_search']['maximum_common_size'] == 3
assert result['bridge_search']['retained_bridges'] == 2
assert len(result['bridges']) == 2
reported_homomorphisms = set()

for bridge in result['bridges']:
    left_map = bridge['left_map']
    right_map = bridge['right_map']
    target = bridge['target_table']
    assert bridge['size'] == 3
    assert set(left_map) == {0, 1, 2}
    assert set(right_map) == {0, 1, 2}
    inverse_right = {target_index: native_index for native_index, target_index in enumerate(right_map)}
    h = tuple(inverse_right[x] for x in left_map)
    reported_homomorphisms.add(h)
    for i, a in enumerate(R):
        for j, b in enumerate(R):
            assert target[right_map[i]][right_map[j]] == right_map[ri[compose(a, b)]]

    def quotient_execute(word):
        value = right_map[0]
        for letter in word:
            value = target[value][letter]
        return value

    def answers(side, word, cut):
        effects = L if side == 'left' else R
        quotient_map = bridge['left_map'] if side == 'left' else bridge['right_map']
        primitives = set(result[side]['primitive_effects'].values())
        letters = sorted(set(word))
        choices = [[p for p in primitives if quotient_map[p] == letter] for letter in letters]
        values = set()
        for assignment in product(*choices):
            lifted = dict(zip(letters, assignment))
            native_word = [lifted[letter] for letter in word]
            values.add(execute(effects, native_word[:cut]) == execute(effects, native_word))
        return frozenset(values)

    left_letters = {left_map[x] for x in result['left']['primitive_effects'].values()}
    right_letters = {right_map[x] for x in result['right']['primitive_effects'].values()}
    letters = sorted(left_letters & right_letters)
    assert letters == bridge['eligible_letters']
    shortest = None
    witnesses = set()
    for length in (1, 2):
        for word in product(letters, repeat=length):
            for cut in range(length):
                if quotient_execute(word) != quotient_execute(word[:cut]):
                    continue
                left_answers = answers('left', word, cut)
                right_answers = answers('right', word, cut)
                if left_answers != right_answers:
                    shortest = length
                    witnesses.add((word, cut, left_answers, right_answers))
        if witnesses:
            break
    reported = {(tuple(p['word']), p['cut'], frozenset(p['left_answers']), frozenset(p['right_answers']))
                for p in bridge['probes']}
    assert shortest == bridge['shortest_length'] == 2
    assert len(witnesses) == 1 and reported == witnesses
    for probe in bridge['probes']:
        assert probe['left_answers'] == [False]
        assert probe['right_answers'] == [True]
        for side in ('left', 'right'):
            effects = L if side == 'left' else R
            states = fixture[side]['states']
            for lifted in probe[side + '_lifts']:
                prefix = execute(effects, lifted['native_word'][:probe['cut']])
                full = execute(effects, lifted['native_word'])
                assert prefix == effects[lifted['prefix_effect']]
                assert full == effects[lifted['full_effect']]
                assert (prefix == full) == lifted['equal']
                certificate = lifted['certificate']
                if lifted['equal']:
                    assert certificate['kind'] == 'exact_equality'
                    assert tuple(certificate['vector']) == prefix
                else:
                    assert certificate['kind'] == 'distinguishing_state'
                    x = certificate['input_index']
                    assert prefix[x] != full[x]
                    assert certificate['input'] == states[x]
                    assert certificate['prefix_output'] == states[prefix[x]]
                    assert certificate['full_output'] == states[full[x]]
assert reported_homomorphisms == homomorphisms

# Coordinate recoding q -> 2-q preserves every native composition and equality.
reverse = (2, 1, 0)
def conjugate(effect):
    return tuple(reverse[effect[reverse[x]]] for x in range(3))
assert conjugate((1, 2, 2)) == (0, 0, 1)
assert conjugate((0, 0, 0)) == (2, 2, 2)
assert len({conjugate(effect) for effect in L}) == len(L)
for a in L:
    for b in L:
        assert conjugate(compose(a, b)) == compose(conjugate(a), conjugate(b))

# Lowering charge capacity to one produces exactly the right effect monoid.
capacity_one = generated(2, [(1, 1), (0, 0)])
assert capacity_one == set(R)

# Function inequality is not pointwise disagreement at all starting charges.
pulse = (1, 2, 2)
twice = compose(pulse, pulse)
assert [i for i in range(3) if pulse[i] != twice[i]] == [0]


# Check executed native-description and capacity mutations, independently of the engine.
represented_fixture = json.loads((ROOT / 'inputs' / 'heldout_represented.json').read_text())
represented_result = json.loads((ROOT / 'results' / 'heldout_represented.json').read_text())
dissolved_fixture = json.loads((ROOT / 'inputs' / 'heldout_dissolved.json').read_text())
dissolved_result = json.loads((ROOT / 'results' / 'heldout_dissolved.json').read_text())
provenance = json.loads((ROOT / 'heldout-provenance.json').read_text())
assert provenance['protocol_sha256'] == result['protocol_sha256']
assert provenance['original_input_sha256'] == result['input_sha256']
assert provenance['protocol_read_before_fixture_creation'] is True
assert provenance['expected_bridge_and_probe_disclosed_before_original_engine_run'] is False
assert provenance['expected_bridge_and_probe_disclosed_after_original_engine_run'] is True

for mutation_fixture, mutation_result in (
        (represented_fixture, represented_result), (dissolved_fixture, dissolved_result)):
    assert mutation_result['protocol_sha256'] == result['protocol_sha256']
    assert mutation_result['input_sha256'] == sha256(json.dumps(mutation_fixture, sort_keys=True).encode()).hexdigest()
    assert mutation_result['probe_bound'] == result['probe_bound']
    assert mutation_result['effect_budget'] == result['effect_budget']
    for side in ('left', 'right'):
        source = mutation_fixture[side]
        derived = mutation_result[side]
        assert source == derived['source']
        effects = list(map(tuple, derived['effects']))
        n = len(source['states'])
        assert effects[0] == tuple(range(n))
        assert generated(n, map(tuple, source['primitives'].values())) == set(effects)
        for i, a in enumerate(effects):
            for j, b in enumerate(effects):
                assert effects[derived['table'][i][j]] == compose(a, b)

# Explicit native effect transport, with changed primitive enumeration order.
state_permutations = {'left': (2, 1, 0), 'right': (1, 0)}
primitive_names = {
    'left': {'pulse': 'lower_gap', 'discharge': 'restore_gap'},
    'right': {'orient_north': 'write_alpha', 'orient_south': 'write_beta'}
}
def transport(effect, permutation):
    inverse = {new: old for old, new in enumerate(permutation)}
    return tuple(permutation[effect[inverse[x]]] for x in range(len(permutation)))

effect_transport_indices = {}
for side in ('left', 'right'):
    old_effects = list(map(tuple, result[side]['effects']))
    new_effects = list(map(tuple, represented_result[side]['effects']))
    new_indices = {f: i for i, f in enumerate(new_effects)}
    permutation = state_permutations[side]
    index_map = {i: new_indices[transport(f, permutation)] for i, f in enumerate(old_effects)}
    assert set(index_map.values()) == set(range(len(new_effects)))
    effect_transport_indices[side] = index_map
    for old_name, new_name in primitive_names[side].items():
        old_primitive = tuple(fixture[side]['primitives'][old_name])
        new_primitive = tuple(represented_fixture[side]['primitives'][new_name])
        assert transport(old_primitive, permutation) == new_primitive
    for a in old_effects:
        for b in old_effects:
            assert transport(compose(a, b), permutation) == compose(transport(a, permutation), transport(b, permutation))

def cross_relation(bridge):
    return frozenset((i, j)
                     for i, x in enumerate(bridge['left_map'])
                     for j, y in enumerate(bridge['right_map']) if x == y)

new_by_relation = {cross_relation(b): b for b in represented_result['bridges']}
assert len(new_by_relation) == len(result['bridges']) == 2
assert represented_result['bridge_search']['maximum_common_size'] == 3
for old_bridge in result['bridges']:
    transported_relation = frozenset(
        (effect_transport_indices['left'][i], effect_transport_indices['right'][j])
        for i, j in cross_relation(old_bridge))
    new_bridge = new_by_relation[transported_relation]
    assert old_bridge['shortest_length'] == new_bridge['shortest_length'] == 2
    target_transport = {}
    for i, old_class in enumerate(old_bridge['left_map']):
        new_class = new_bridge['left_map'][effect_transport_indices['left'][i]]
        if old_class in target_transport:
            assert target_transport[old_class] == new_class
        target_transport[old_class] = new_class
    assert set(target_transport) == set(range(3))
    assert set(target_transport.values()) == set(range(3))
    new_probes = {(tuple(p['word']), p['cut']): p for p in new_bridge['probes']}
    assert len(new_probes) == len(old_bridge['probes']) == 1
    for old_probe in old_bridge['probes']:
        key = (tuple(target_transport[x] for x in old_probe['word']), old_probe['cut'])
        new_probe = new_probes[key]
        for side in ('left', 'right'):
            assert new_probe[side + '_answers'] == old_probe[side + '_answers']
            index_map = effect_transport_indices[side]
            transported_lifts = {
                (tuple(index_map[x] for x in lift['native_word']),
                 index_map[lift['prefix_effect']], index_map[lift['full_effect']], lift['equal'])
                for lift in old_probe[side + '_lifts']}
            new_lifts = {
                (tuple(lift['native_word']), lift['prefix_effect'], lift['full_effect'], lift['equal'])
                for lift in new_probe[side + '_lifts']}
            assert transported_lifts == new_lifts

# The capacity change has two complete bijective bridges and an all-length theorem.
DL = list(map(tuple, dissolved_result['left']['effects']))
DR = list(map(tuple, dissolved_result['right']['effects']))
assert set(DL) == set(DR) == set(R)
assert dissolved_fixture['left']['primitives'] == {'pulse': [1, 1], 'discharge': [0, 0]}
assert dissolved_fixture['right'] == fixture['right']
assert dissolved_result['bridge_search']['maximum_common_size'] == 3
assert len(dissolved_result['bridges']) == 2
actual_dissolved_homomorphisms = set()
for b in dissolved_result['bridges']:
    assert len(set(b['left_map'])) == len(DL) == 3
    assert len(set(b['right_map'])) == len(DR) == 3
    assert b['shortest_length'] is None and b['probes'] == []
    assert b['all_lengths_agree'] is True
    inverse = {x: i for i, x in enumerate(b['right_map'])}
    h = tuple(inverse[x] for x in b['left_map'])
    assert set(h) == {0, 1, 2}
    for i, a in enumerate(DL):
        for j, c in enumerate(DL):
            assert DR[h[DL.index(compose(a, c))]] == compose(DR[h[i]], DR[h[j]])
    actual_dissolved_homomorphisms.add(h)
assert len(actual_dissolved_homomorphisms) == 2

print(json.dumps({
    'passed': True,
    'effect_sizes': [len(L), len(R)],
    'maximum_common_quotient': 3,
    'all_maximum_bridges': len(homomorphisms),
    'shortest_probe_each_bridge': 2,
    'presentation_recoding': 'composition and equality preserved',
    'capacity_one_mutation': 'executed result proves agreement at every length',
    'represented_mutation': 'full bridge and shortest-probe families transported bijectively',
    'provenance_record': 'hashes and declared source sequence checked',
    'audit_did_not_import_engine': True
}, indent=2))
