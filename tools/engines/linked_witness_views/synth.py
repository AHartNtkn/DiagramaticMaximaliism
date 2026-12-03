"""Finite linked-view synthesis and a uniform local-history quota compiler.

Python 3.12 standard library. No domain-specific state names are recognized.
The output is an explicit visual grammar plus independently checkable semantics.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import json
from math import comb, factorial
from pathlib import Path
from semantic_checker import QUOTIENT_SCOPE, conventions, uniform_conventions
import sys

# Exact finite counts have no mathematical decimal-length bound.
if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)


def key(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def names(xs, what):
    require(isinstance(xs, list) and bool(xs), what + ' must be a nonempty list')
    require(all(isinstance(x, str) and x for x in xs), what + ' must use nonempty names')
    require(len(xs) == len(set(xs)), what + ' has duplicate names')


def scalar(x):
    return x is None or type(x) in (str, int, bool)


def validate_finite(b):
    names(b['W'], 'W')
    names(b['V'], 'V')
    W, V = set(b['W']), set(b['V'])
    require(set(b['p']) == W and set(b['p'].values()) == V, 'p must be a surjection W -> V')
    for e, table in b.get('edits', {}).items():
        require(isinstance(e, str) and e and set(table) <= W and set(table.values()) <= W,
                'invalid partial edit ' + str(e))
    for field, domain in [('source_readings', W), ('target_readings', V)]:
        for r, table in b.get(field, {}).items():
            require(isinstance(r, str) and r and set(table) == domain and
                    all(scalar(x) for x in table.values()), 'invalid reading ' + str(r))
    tasks = b.get('tasks', {})
    for field in ['source', 'target', 'retain']:
        requested = tasks.get(field, [])
        require(isinstance(requested, list) and len(requested) == len(set(requested)) and
                set(requested) <= set(b.get('source_readings', {})), 'unknown task reading')
    require(type(tasks.get('exact', False)) is bool, 'exact must be Boolean')
    for label, pairs in b.get('lifts', {}).items():
        require(isinstance(label, str) and isinstance(pairs, list), 'invalid lift relation')
        require(all(isinstance(pair, list) and len(pair) == 2 and pair[0] in W and pair[1] in W
                    for pair in pairs), 'invalid authorized pair')
        require(len({tuple(p) for p in pairs}) == len(pairs), 'duplicate authorized pair')
    for policy, table in b.get('policies', {}).items():
        require(isinstance(policy, str) and isinstance(table, dict), 'invalid policy')
        for label, sources in table.items():
            require(label in b.get('lifts', {}), 'policy names an unknown lift')
            authorized = {tuple(pair) for pair in b['lifts'][label]}
            for w, targets in sources.items():
                require(w in W, 'policy names an unknown source')
                for v, z in targets.items():
                    require(v in V and z in W and (w, z) in authorized and b['p'][z] == v,
                            'policy chooses an unauthorized lift')
    for g in b.get('relabellings', []):
        validate_relabelling(b, g)
    return b


def permutation(g, field, xs):
    p = g.get(field, {x: x for x in xs})
    require(set(p) == set(xs) and set(p.values()) == set(xs), 'invalid permutation ' + field)
    return p


def reading_action(g, field, reading, values):
    declarations = g.get('values', {})
    table = declarations.get(field + ':' + reading, declarations.get(reading, {}))
    domain = {key(v): v for v in values}
    if isinstance(table, dict):
        # Legacy label maps are unambiguous on readings with distinct spellings.
        pairs = []
        for label, image in table.items():
            matching = [v for v in domain.values() if str(v) == label]
            require(len(matching) == 1, 'ambiguous or unknown reading value ' + label + ': use typed pairs')
            pairs.append([matching[0], image])
    else:
        require(isinstance(table, list), 'value relabelling must be a map or an array of typed pairs')
        pairs = table
    action = domain.copy()
    seen = set()
    for pair in pairs:
        require(isinstance(pair, list) and len(pair) == 2 and all(scalar(v) for v in pair),
                'expected a pair of scalar reading values')
        old, new = pair
        k = key(old)
        require(k in domain and k not in seen, 'unknown or repeated source reading value')
        action[k] = new
        seen.add(k)
    require(len({key(v) for v in action.values()}) == len(domain), 'reading-value relabelling is not injective')
    return action


def validate_relabelling(b, g):
    gw = permutation(g, 'W', b['W'])
    gv = permutation(g, 'V', b['V'])
    ge = permutation(g, 'edits', list(b.get('edits', {})))
    gl = permutation(g, 'lifts', list(b.get('lifts', {})))
    require(all(b['p'][gw[w]] == gv[b['p'][w]] for w in b['W']), 'projection is not equivariant')
    for e, table in b.get('edits', {}).items():
        transported = {gw[w]: gw[z] for w, z in table.items()}
        require(transported == b['edits'][ge[e]], 'edit is not equivariant')
    for field, domain, gp in [('source_readings', b['W'], gw), ('target_readings', b['V'], gv)]:
        gr = permutation(g, field, list(b.get(field, {})))
        for r, table in b.get(field, {}).items():
            action = reading_action(g, field, r, table.values())
            require(all(key(action[key(table[x])]) == key(b[field][gr[r]][gp[x]])
                        for x in domain), 'reading is not equivariant: ' + r)
        if field == 'source_readings':
            for task in ['source', 'target', 'retain']:
                rs = b.get('tasks', {}).get(task, [])
                require({gr[r] for r in rs} == set(rs), 'task is not invariant')
    for label, pairs in b.get('lifts', {}).items():
        require({(gw[x], gw[y]) for x, y in pairs} ==
                {tuple(p) for p in b['lifts'][gl[label]]}, 'lift relation is not equivariant')
    for table in b.get('policies', {}).values():
        flat = {(label, w, v): z for label, sources in table.items()
                for w, targets in sources.items() for v, z in targets.items()}
        transported = {(gl[label], gw[w], gv[v]): gw[z] for (label, w, v), z in flat.items()}
        require(flat == transported, 'explicit policy is not equivariant under this relabelling')
    return True


def stable_quotient(b):
    tasks = b.get('tasks', {})
    rs = sorted(set(tasks.get('source', []) + tasks.get('target', []) + tasks.get('retain', [])))
    def partition(signatures):
        groups = {}
        for w in b['W']:
            groups.setdefault(signatures[w], []).append(w)
        return list(groups.values())
    initial = {w: (b['p'][w], tuple(key(b['source_readings'][r][w]) for r in rs),
                   w if tasks.get('exact') else None) for w in b['W']}
    groups = partition(initial)
    while True:
        index = {w: i for i, group in enumerate(groups) for w in group}
        sig = {w: (index[w], tuple(index[t[w]] if w in t else -1
                                  for t in b.get('edits', {}).values())) for w in b['W']}
        finer = partition(sig)
        if len(finer) == len(groups):
            return finer
        groups = finer


def compile_finite(brief):
    b = deepcopy(validate_finite(brief))
    source = [{'w': w, 'target': b['p'][w],
               'readings': {r: table[w] for r, table in b.get('source_readings', {}).items()},
               'ports': {e: table.get(w) for e, table in b.get('edits', {}).items()}}
              for w in b['W']]
    target = []
    for v in b['V']:
        fibre = [w for w in b['W'] if b['p'][w] == v]
        possible, inference, edit_inference = {}, {}, {}
        for r, table in b.get('source_readings', {}).items():
            vals = {key(table[w]): table[w] for w in fibre}
            possible[r] = [vals[k] for k in sorted(vals)]
            pair = next(([x, y] for x in fibre for y in fibre if key(table[x]) != key(table[y])), None)
            inference[r] = {'descends': pair is None,
                            'value': table[fibre[0]] if pair is None else None,
                            'counterexample': pair}
        for e, table in b.get('edits', {}).items():
            outcomes = {w: ({'kind': 'target', 'target': b['p'][table[w]]} if w in table else
                            {'kind': 'disabled'}) for w in fibre}
            pair = next(([x, y] for x in fibre for y in fibre if outcomes[x] != outcomes[y]), None)
            edit_inference[e] = {'descends': pair is None,
                                 'outcomes': outcomes, 'counterexample': pair}
        target.append({'v': v, 'readings': {r: table[v] for r, table in b.get('target_readings', {}).items()},
                       'fibre': fibre, 'possible': possible, 'inference': inference,
                       'edit_inference': edit_inference})
    quotient = stable_quotient(b)
    widths = {v: sum(b['p'][block[0]] == v for block in quotient) for v in b['V']}
    return {'kind': 'finite', 'brief': b,
            'view': {'source_rows': source, 'target_rows': target, 'quotient': quotient,
                     'quotient_scope': QUOTIENT_SCOPE,
                     'task_class_counts': widths,
                     'minimum_fixed_task_bits': (max(widths.values()) - 1).bit_length(),
                     'conventions': conventions()}, 'previews': [], 'requests': []}


def mismatch_of(targets, requested):
    if requested is None:
        return None
    for t, actual in enumerate(targets):
        if actual != requested[t]:
            return {'step': t, 'expected': requested[t], 'actual': actual}
    return None


def run_finite(b, origin, script, requested=None):
    states, targets, failure = [origin], [b['p'][origin]], None
    w = origin
    for t, e in enumerate(script, 1):
        table = b['edits'][e]
        if w not in table:
            failure = {'step': t, 'edit': e, 'state': w}
            break
        w = table[w]
        states.append(w)
        targets.append(b['p'][w])
    return {'origin': origin, 'states': states, 'targets': targets, 'failure': failure,
            'mismatch': mismatch_of(targets, requested)}


def refusal_reason(execution):
    f, m = execution['failure'], execution['mismatch']
    if m is not None and (f is None or m['step'] <= f['step']):
        return {'kind': 'projection-mismatch', **m}
    require(f is not None, 'a compatible execution has no refusal reason')
    return {'kind': 'disabled', **f}


def preview_finite(brief, start, script, requested=None):
    b = validate_finite(brief)
    require(set(start) in ({'selected'}, {'target'}), 'start must select a witness or target')
    require(all(e in b.get('edits', {}) for e in script), 'unknown edit')
    if 'selected' in start:
        require(start['selected'] in b['W'], 'unknown selected witness')
        origins = [start['selected']]
    else:
        require(start['target'] in b['V'], 'unknown target')
        origins = [w for w in b['W'] if b['p'][w] == start['target']]
    if requested is not None:
        require(len(requested) == len(script) + 1 and all(v in b['V'] for v in requested),
                'requested trace must have one initial target and one target per edit')
    runs = [run_finite(b, w, script, requested) for w in origins]
    compatible = [r['origin'] for r in runs if r['failure'] is None and r['mismatch'] is None]
    certificate = None if compatible else {'kind': 'incompatible-trace',
                    'reasons': [{'origin': r['origin'], 'reason': refusal_reason(r)} for r in runs]}
    return {'executions': runs, 'compatible': compatible, 'certificate': certificate}


def generated_group(b):
    fields = [('W', b['W']), ('V', b['V']), ('lifts', list(b.get('lifts', {})))]
    identity = tuple(tuple(xs) for _, xs in fields)
    generators = [tuple(tuple(permutation(g, f, xs)[x] for x in xs) for f, xs in fields)
                  for g in b.get('relabellings', [])]
    seen, pending = {identity}, [identity]
    lookup = [{x: i for i, x in enumerate(xs)} for _, xs in fields]
    while pending:
        current = pending.pop()
        for g in generators:
            composite = tuple(tuple(g[j][lookup[j][x]] for x in current[j]) for j in range(len(fields)))
            if composite not in seen:
                seen.add(composite)
                pending.append(composite)
    return [{f: dict(zip(xs, perm)) for (f, xs), perm in zip(fields, g)} for g in sorted(seen)]


def lift_finite(brief, source, lift, target, choice=None, policy=None):
    b = validate_finite(brief)
    require(source in b['W'] and target in b['V'] and lift in b.get('lifts', {}), 'invalid lift request')
    require(choice is None or policy is None, 'supply a choice or a policy, not both')
    pairs = {tuple(x) for x in b['lifts'][lift]}
    eligible = [z for z in b['W'] if (source, z) in pairs and b['p'][z] == target]
    rs = b.get('tasks', {}).get('retain', [])
    rows = []
    for z in eligible:
        kept = [r for r in rs if key(b['source_readings'][r][source]) == key(b['source_readings'][r][z])]
        rows.append({'w': z, 'preserved': kept, 'lost': [r for r in rs if r not in kept]})
    forced = [r for r in rs if eligible and all(r in row['lost'] for row in rows)]
    joint = any(not row['lost'] for row in rows)
    if policy is not None:
        require(policy in b.get('policies', {}), 'policy is not explicitly in the brief')
        choice = b['policies'][policy].get(lift, {}).get(source, {}).get(target)
        require(choice is not None, 'explicit policy is undefined on this request')
    if choice is not None:
        require(choice in eligible, 'choice is not an authorized lift')
        status, selected = 'chosen', choice
    elif len(eligible) == 1:
        status, selected = 'unique', eligible[0]
    else:
        status, selected = ('ambiguous' if eligible else 'empty'), None
    group = generated_group(b)
    H = [g for g in group if g['W'][source] == source and g['V'][target] == target and g['lifts'][lift] == lift]
    fixed = [z for z in eligible if all(g['W'][z] == z for g in H)]
    obstruction = None
    if eligible and not fixed:
        obstruction = {'kind': 'no-equivariant-selector', 'scope': 'source, lift and target before any supplied choice',
                       'stabilizer': H,
                       'eligible': eligible, 'fixed': []}
    return {'eligible': eligible, 'status': status, 'selected': selected,
            'forced_loss': forced, 'joint_preservable': joint,
            'retention': rows, 'symmetry_obstruction': obstruction}


def preview_lift_finite(brief, start_target, lift, target):
    b = validate_finite(brief)
    require(start_target in b['V'], 'unknown initial target for lift preview')
    pairs, source_results = [], []
    for w in b['W']:
        if b['p'][w] != start_target:
            continue
        result = lift_finite(b, w, lift, target)
        pairs.extend([[w, z] for z in result['eligible']])
        source_results.append({'source': w, 'result': result})
    return {'pairs': pairs, 'source_results': source_results}


def validate_seed(seed):
    names(seed['A'], 'A')
    names(seed['B'], 'B')
    A, B = set(seed['A']), set(seed['B'])
    require(set(seed['q']) == A and set(seed['q'].values()) == B, 'q must be a surjection')
    for e, table in seed.get('edits', {}).items():
        require(isinstance(e, str) and e and set(table) <= A and set(table.values()) <= A,
                'invalid seed edit')
    for r, table in seed.get('readings', {}).items():
        require(isinstance(r, str) and set(table) == A and all(scalar(v) for v in table.values()),
                'invalid seed reading')
    return seed


def histogram(seed, word):
    out = dict.fromkeys(seed['B'], 0)
    for a in word:
        out[seed['q'][a]] += 1
    return [out[b] for b in seed['B']]


def fibre_size(seed, hist):
    n = sum(hist)
    value = factorial(n)
    for count in hist:
        value //= factorial(count)
    for b, count in zip(seed['B'], hist):
        value *= sum(seed['q'][a] == b for a in seed['A']) ** count
    return value


def run_word(seed, origin, script, requested=None):
    word = list(origin)
    states, targets, failure = [word.copy()], [histogram(seed, word)], None
    for t, (i, e) in enumerate(script, 1):
        before = word[i]
        table = seed['edits'][e]
        if before not in table:
            failure = {'step': t, 'edit': e, 'state': before, 'position': i}
            break
        word[i] = table[before]
        states.append(word.copy())
        targets.append(histogram(seed, word))
    return {'origin': list(origin), 'states': states, 'targets': targets, 'failure': failure,
            'mismatch': mismatch_of(targets, requested)}


def quota_family(seed, hist, allowed, script, requested=None):
    B = seed['B']
    index = {b: i for i, b in enumerate(B)}
    zero, goal = (0,) * len(B), tuple(hist)
    layers, parents = [{zero: 1}], [{}]
    for choices in allowed:
        next_layer, prev = {}, {}
        for counts, count in layers[-1].items():
            for a in choices:
                j = index[seed['q'][a]]
                if counts[j] >= hist[j]:
                    continue
                nxt = list(counts)
                nxt[j] += 1
                nxt = tuple(nxt)
                next_layer[nxt] = next_layer.get(nxt, 0) + count
                prev.setdefault(nxt, (counts, a))
        layers.append(next_layer)
        parents.append(prev)
    count = layers[-1].get(goal, 0)
    sample = None
    if count:
        word, c = [], goal
        for j in range(len(allowed), 0, -1):
            c, a = parents[j][c]
            word.append(a)
        word.reverse()
        sample = run_word(seed, word, script, requested)
    return {'allowed': [list(xs) for xs in allowed],
            'layers': [[[list(c), value] for c, value in sorted(layer.items())] for layer in layers],
            'count': count, 'sample': sample}


def preview_uniform(seed, n, start_hist, script, requested=None, selected=None):
    validate_seed(seed)
    require(type(n) is int and n >= 1, 'n must be a positive integer')
    require(len(start_hist) == len(seed['B']) and all(type(h) is int and h >= 0 for h in start_hist)
            and sum(start_hist) == n, 'invalid initial histogram')
    require(all(isinstance(cmd, (list, tuple)) and len(cmd) == 2 and type(cmd[0]) is int
                and 0 <= cmd[0] < n and cmd[1] in seed.get('edits', {}) for cmd in script),
            'invalid named-position command')
    if requested is not None:
        require(len(requested) == len(script) + 1 and
                all(len(h) == len(seed['B']) and all(type(x) is int and x >= 0 for x in h)
                    and sum(h) == n for h in requested), 'invalid requested histogram trace')
    if selected is not None:
        require(len(selected) == n and all(a in seed['A'] for a in selected) and
                histogram(seed, selected) == list(start_hist), 'selected word has wrong initial histogram')
    A, B = seed['A'], seed['B']
    bi = {b: j for j, b in enumerate(B)}
    alive = [list(A) for _ in range(n)]
    constrained = [list(A) for _ in range(n)]
    if requested is not None and requested[0] != list(start_hist):
        constrained = [[] for _ in range(n)]
    current = [{a: a for a in A} for _ in range(n)]
    histories = [[{'initial': a, 'changes': [[0, a]], 'failure': None} for a in A] for _ in range(n)]
    ai = {a: j for j, a in enumerate(A)}
    failures = []
    for t, (i, e) in enumerate(script, 1):
        table = seed['edits'][e]
        before = current[i]
        bad = [a for a in alive[i] if before[a] not in table]
        failure_allowed = [xs.copy() for xs in alive]
        failure_allowed[i] = bad
        family = quota_family(seed, start_hist, failure_allowed, script, requested)
        failures.append({'step': t, **family})
        next_alive = [a for a in alive[i] if before[a] in table]
        next_alive_set = set(next_alive)
        delta_signature = None
        if requested is not None:
            delta_signature = tuple((j, requested[t][j] - requested[t-1][j])
                                    for j in range(len(B)) if requested[t][j] != requested[t-1][j])
        for a in bad:
            histories[i][ai[a]]['failure'] = t
        for a in next_alive:
            histories[i][ai[a]]['changes'].append([t, table[before[a]]])
        allowed_now = []
        for a in constrained[i]:
            if a not in next_alive_set:
                continue
            if requested is not None:
                old_bin = bi[seed['q'][before[a]]]
                new_bin = bi[seed['q'][table[before[a]]]]
                actual_signature = (() if old_bin == new_bin else
                                    ((old_bin, -1), (new_bin, 1)) if old_bin < new_bin else
                                    ((new_bin, 1), (old_bin, -1)))
                if delta_signature != actual_signature:
                    continue
            allowed_now.append(a)
        constrained[i] = allowed_now
        current[i] = {a: table[before[a]] for a in next_alive}
        alive[i] = next_alive
    success = quota_family(seed, start_hist, constrained, script, requested)
    defined = success if requested is None else quota_family(seed, start_hist, alive, script)
    legend = [{'state': a, 'projected': seed['q'][a],
               'readings': {r: table[a] for r, table in seed.get('readings', {}).items()},
               'ports': {e: table.get(a) for e, table in seed.get('edits', {}).items()}} for a in A]
    positions = []
    for i in range(n):
        a = selected[i] if selected is not None else None
        positions.append({'position': i, 'state': a,
                          'readings': {} if a is None else {r: table[a] for r, table in seed.get('readings', {}).items()},
                          'ports': {} if a is None else {e: table.get(a) for e, table in seed.get('edits', {}).items()},
                          'possible_states': [x for x in A if start_hist[bi[seed['q'][x]]] > 0]})
    return {'kind': 'uniform', 'seed': deepcopy(seed), 'n': n, 'start_hist': list(start_hist),
            'script': [list(x) for x in script], 'requested': deepcopy(requested),
            'selected': deepcopy(selected),
            'view': {'positions': positions,
                     'bins': [{'label': b, 'count': count} for b, count in zip(B, start_hist)],
                     'local_legend': legend},
            'result': {'success': success, 'failures': failures,
                       'defined_count': defined['count'],
                       'projection_rejected': defined['count'] - success['count'],
                       'fibre_count': fibre_size(seed, start_hist),
                       'local_histories': histories,
                       'selected_trace': None if selected is None else run_word(seed, selected, script, requested)},
            'conventions': uniform_conventions()}


def rank_binary(word):
    require(all(type(x) is int and x in (0, 1) for x in word), 'not a binary word')
    left, rank, n = sum(word), 0, len(word)
    for i, bit in enumerate(word):
        if bit:
            if left <= n-i-1:
                rank += comb(n-i-1, left)
            left -= 1
    return rank


def unrank_binary(n, k, rank):
    require(type(n) is int and type(k) is int and type(rank) is int and
            n >= 0 and 0 <= k <= n and 0 <= rank < comb(n, k), 'invalid binary rank')
    word = []
    for i in range(n):
        zeros = comb(n-i-1, k) if k <= n-i-1 else 0
        if rank < zeros:
            word.append(0)
        else:
            word.append(1)
            rank -= zeros
            k -= 1
    return word


def rank_word(seed, word):
    validate_seed(seed)
    require(bool(word) and all(a in seed['A'] for a in word), 'invalid seed word')
    remain = histogram(seed, word)
    bi = {b: i for i, b in enumerate(seed['B'])}
    rank = 0
    for actual in word:
        for a in seed['A']:
            if a == actual:
                break
            j = bi[seed['q'][a]]
            if remain[j]:
                remain[j] -= 1
                rank += fibre_size(seed, remain)
                remain[j] += 1
        remain[bi[seed['q'][actual]]] -= 1
    return rank


def unrank_word(seed, hist, rank):
    validate_seed(seed)
    require(len(hist) == len(seed['B']) and all(type(x) is int and x >= 0 for x in hist), 'invalid histogram')
    require(type(rank) is int and 0 <= rank < fibre_size(seed, hist), 'invalid rank')
    remain, word = list(hist), []
    bi = {b: i for i, b in enumerate(seed['B'])}
    for _ in range(sum(hist)):
        for a in seed['A']:
            j = bi[seed['q'][a]]
            if not remain[j]:
                continue
            remain[j] -= 1
            count = fibre_size(seed, remain)
            if rank < count:
                word.append(a)
                break
            rank -= count
            remain[j] += 1
        else:
            raise ValueError('rank exhausted all branches')
    return word


def load_json(path):
    def distinct(pairs):
        result = {}
        for name, value in pairs:
            require(name not in result, 'duplicate JSON key ' + name)
            result[name] = value
        return result
    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=distinct)


def generate(spec):
    if spec.get('kind') == 'finite':
        b = spec.get('brief', spec)
        result = compile_finite(b)
        for p in spec.get('previews', []):
            result['previews'].append({**p, 'result': preview_finite(b, p['start'], p['script'], p.get('requested'))})
        for r in spec.get('requests', []):
            result['requests'].append({**r, 'result': lift_finite(b, r['source'], r['lift'], r['target'], r.get('choice'), r.get('policy'))})
        result['lift_previews'] = [
            {**r, 'result': preview_lift_finite(b, r['start_target'], r['lift'], r['target'])}
            for r in spec.get('lift_previews', [])]
        return result
    require(spec.get('kind') == 'uniform', 'kind must be finite or uniform')
    return preview_uniform(spec['seed'], spec['n'], spec['start_hist'], spec.get('script', []),
                           spec.get('requested'), spec.get('selected'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='finite brief or uniform seed-instance JSON')
    parser.add_argument('-o', '--output', required=True, help='generated certificate/view JSON')
    parser.add_argument('--html', type=Path, help='also write an interactive standalone HTML interface')
    args = parser.parse_args()
    try:
        path = Path(args.output)
        paths = [Path(args.input).resolve(), path.resolve()]
        if args.html is not None:
            paths.append(args.html.resolve())
        require(len(set(paths)) == len(paths), 'input, output and HTML need distinct paths')
        spec = load_json(args.input)
        result = generate(spec)
        from semantic_checker import check_artifact

        verdict = check_artifact(result, subject=spec)
        require(verdict['ok'], 'semantic checking failed: ' + '; '.join(verdict['errors']))
        summary = {'status': 'checked', 'output': str(path), 'kind': result['kind']}
        if args.html is not None:
            from render import render

            page = render(result)
            args.html.parent.mkdir(parents=True, exist_ok=True)
            args.html.write_text(page, encoding='utf-8')
            summary['html'] = str(args.html)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(json.dumps(summary))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        parser.exit(2, 'linked view: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
