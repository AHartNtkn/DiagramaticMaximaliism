"""Exhaustive exact finite interactive synthesis under the declared Q103 contract."""
import itertools
import json
from fractions import Fraction
from finite_input import normalize, rational, scalar


def key(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def ordered_set(values):
    return [v for _, v in sorted({key(v): v for v in values}.items())]


def snap(x, h):
    return (x / h + Fraction(1, 2)).numerator // (x / h + Fraction(1, 2)).denominator


def partition(domain, labels):
    classes = {}
    answer = {}
    for state in domain:
        label = key(labels[state])
        if label not in classes:
            classes[label] = str(len(classes))
        answer[state] = classes[label]
    return answer


def blocks(domain, labels):
    result = {}
    for state in domain:
        result.setdefault(labels[state], []).append(state)
    return list(result.values())


def partitions(items):
    """Each set partition once, in restricted-growth order."""
    if not items:
        yield []
        return
    current = []

    def step(i):
        if i == len(items):
            yield [b[:] for b in current]
            return
        for block in current:
            block.append(items[i])
            yield from step(i + 1)
            block.pop()
        current.append([items[i]])
        yield from step(i + 1)
        current.pop()

    yield from step(0)


def retractions(s):
    mode = s['design']['repairs']
    M, C = s['states'], s['legal']
    if mode == 'fixed':
        yield dict(s['baseline']['repair'])
    elif isinstance(mode, list):
        yield from mode
    else:
        free = [m for m in M if m not in C]
        for targets in itertools.product(C, repeat=len(free)):
            r = {c: c for c in C}
            r.update(zip(free, targets))
            yield {m: r[m] for m in M}


def observation_options(s):
    C, observation = s['legal'], s['observation']
    if s['design']['observations'] == 'fixed':
        yield partition(C, observation)
        return
    families = [list(partitions(group)) for group in blocks(C, observation)]
    for chosen in itertools.product(*families):
        labels = {}
        for i, block in enumerate(itertools.chain.from_iterable(chosen)):
            for c in block:
                labels[c] = str(i)
        yield partition(C, labels)


def is_retraction(s, r):
    return all(r.get(m) in s['legal'] for m in s['states']) and all(r.get(c) == c for c in s['legal'])


def canonical_view_repair(s, projection):
    legal_values = {projection[c] for c in s['legal']}
    first = projection[s['legal'][0]]
    return {v: v if v in legal_values else first for v in dict.fromkeys(projection.values())}


def induced_repair(s, r, projection):
    result = {}
    if not is_retraction(s, r):
        return canonical_view_repair(s, projection)
    for m in s['states']:
        a, b = projection[m], projection[r[m]]
        if a in result and result[a] != b:
            return canonical_view_repair(s, projection)
        result[a] = b
    return result


def view_options(s, r, view):
    p = partition(s['states'], view['projection'])
    choices = [p]
    if view['enrich'] and is_retraction(s, r):
        enriched = partition(s['states'], {m: [p[m], p[r[m]]] for m in s['states']})
        if enriched != p:
            choices.append(enriched)
    for project in choices:
        yield {'id': view['id'], 'projection': project, 'repair': induced_repair(s, r, project)}


def cue_options(s, observation, cue):
    C = s['legal']
    allowed = set(cue['meaning'])
    if cue['mode'] == 'strengthen':
        allowed &= set(cue['test'])
    atoms = [a for a in blocks(C, observation) if set(a) <= allowed]
    required = set(cue['required_true'])
    for bits in itertools.product([False, True], repeat=len(atoms)):
        selected = set(itertools.chain.from_iterable(a for a, yes in zip(atoms, bits) if yes))
        if not required <= selected:
            continue
        if cue['mode'] == 'exact' and selected != set(cue['meaning']):
            continue
        if cue['task_pure'] and (not selected or len({s['task'][c] for c in selected}) != 1):
            continue
        yield [c for c in C if c in selected]


def grid_sites(s):
    h = rational(s['grid'])
    low, high = map(rational, s['viewport'])
    sites = []
    for k in range(snap(low, h), snap(high, h) + 1):
        center = k * h
        if low <= center <= high:
            sites.append(center)
        else:
            left, right = max(low, center - h / 2), min(high, center + h / 2)
            sites.append((left + right) / 2)
    return sites


def chart_options(s):
    C = s['legal']
    if s['design']['geometry'] == 'affine':
        source = {c: list(map(rational, s['geometry'][c])) for c in C}
        charts = s['design']['charts']
        if charts == 'grid_extrema':
            dim = len(source[C[0]])
            yield {c: [scalar(x) for x in source[c]] for c in C}
            row_options = []
            sites = grid_sites(s)
            for j in range(dim):
                low = min(source[c][j] for c in C)
                high = max(source[c][j] for c in C)
                if low == high:
                    row_options.append([(Fraction(1), site - low) for site in sites])
                else:
                    row_options.append([((b - a) / (high - low), a - low * (b - a) / (high - low))
                                        for a, b in itertools.combinations(sites, 2)])
            for rows in itertools.product(*row_options):
                yield {c: [scalar(scale * x + offset) for x, (scale, offset) in zip(source[c], rows)] for c in C}
            return
        for chart in charts:
            a = [list(map(rational, row)) for row in chart['matrix']]
            b = list(map(rational, chart['offset']))
            yield {c: [scalar(sum((x * y for x, y in zip(row, source[c])), start=Fraction(0)) + offset)
                       for row, offset in zip(a, b)] for c in C}
        return
    sites = grid_sites(s)
    tasks = list(dict.fromkeys(s['task'][c] for c in C))
    for dim in range(1, s['design']['max_dimension'] + 1):
        cells = list(itertools.product(sites, repeat=dim))
        for assignment in itertools.permutations(cells, len(tasks)):
            positions = dict(zip(tasks, assignment))
            yield {c: [scalar(x) for x in positions[s['task'][c]]] for c in C}


def commands(s, r):
    if s['design']['gestures'] == 'fixed':
        return s['gestures'], s['coupled']
    output = []
    for alphabet in ['gestures', 'coupled']:
        output.append([{'id': cmd['id'], 'transition':
                        {c: None if cmd['transition'][c] is None else r.get(cmd['transition'][c])
                         for c in s['legal']}} for cmd in s[alphabet]])
    if s['design']['gestures'] == 'complete':
        output[0].extend({'id': '@target:' + target,
                          'transition': {c: target for c in s['legal']}} for target in s['legal'])
    return output[0], output[1]


def candidates(s):
    seen = set()
    charts = list(chart_options(s))
    observations = list(observation_options(s))
    for r in retractions(s):
        view_families = [list(view_options(s, r, v)) for v in s['views']]
        ordinary, coupled = commands(s, r)
        for obs in observations:
            cues = [list(cue_options(s, obs, cue)) for cue in s['cues']]
            for view_tuple, cue_tuple, geometry in itertools.product(
                    itertools.product(*view_families), itertools.product(*cues), charts):
                cand = {'repair': r, 'observation': obs, 'views': list(view_tuple),
                        'cue_tests': {cue['id']: truth for cue, truth in zip(s['cues'], cue_tuple)},
                        'geometry': geometry, 'gestures': ordinary, 'coupled': coupled}
                signature = key(cand)
                if signature not in seen:
                    seen.add(signature)
                    yield cand


def baseline_candidate(s):
    if s['baseline'] is None:
        return None
    base = s['baseline']
    return {'repair': base['repair'], 'observation': s['observation'],
            'views': [{'id': view['id'], 'projection': view['projection'],
                       'repair': base['view_repairs'].get(view['id'], canonical_view_repair(s, view['projection']))}
                      for view in s['views']],
            'cue_tests': {cue['id']: [c for c in s['legal'] if c in cue['test']] for cue in s['cues']},
            'geometry': s['geometry'], 'gestures': s['gestures'], 'coupled': s['coupled']}


def transition(C, command, state):
    target = command['transition'][state]
    if target is None:
        return 'refuse', state
    if target not in C:
        return 'error', state
    return 'ok', target


def epistemic(s, candidate):
    C, obs = s['legal'], candidate['observation']
    ordinary, coupled = candidate['gestures'], candidate['coupled']
    labels = {'E0': partition(C, obs)}
    reachable_signatures = {}
    for start in C:
        visited, queue = {start}, [start]
        for state in queue:
            for cmd in ordinary:
                status, nxt = transition(C, cmd, state)
                if status == 'ok' and nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        reachable_signatures[start] = [obs[start], sorted({obs[x] for x in visited})]
    labels['E1'] = partition(C, reachable_signatures)
    for name, alphabet in [('E2', ordinary), ('E3', ordinary + coupled)]:
        current = labels['E0']
        while True:
            signatures = {}
            for c in C:
                response = []
                for cmd in alphabet:
                    status, nxt = transition(C, cmd, c)
                    response.append([status, current[nxt]])
                signatures[c] = [obs[c], response]
            refined = partition(C, signatures)
            if refined == current:
                break
            current = refined
        labels[name] = current
    return {name: ordered_set([[a, b] for a, b in itertools.combinations(C, 2) if lab[a] != lab[b]])
            for name, lab in labels.items()}


def audit(s, cand):
    M, C, task = s['states'], s['legal'], s['task']
    r, obs, tests = cand['repair'], cand['observation'], cand['cue_tests']
    failures, hard = [], []

    def fail(record, required=True):
        failures.append(record)
        if required:
            hard.append(record)

    valid = is_retraction(s, r)
    for m in M:
        if r.get(m) not in C:
            fail({'kind': 'repair_range', 'state': m, 'target': r.get(m)})
    for c in C:
        if r.get(c) != c:
            fail({'kind': 'repair_fixed', 'state': c, 'target': r.get(c)})
    law_sets = {'laws_A': [], 'laws_AL': [], 'laws_ALE': []}
    local_valid = s['local_repair'] is not None and is_retraction(s, s['local_repair'])
    for law in s['laws']:
        truth = set(law['truth'])
        for c in C:
            if c not in truth:
                fail({'kind': 'law', 'id': law['id'], 'state': c}, law['required'])
        if set(C) <= truth:
            if set(M) <= truth:
                tier = 0
            elif local_valid:
                tier = 1
            elif valid:
                tier = 2
            else:
                tier = 3
            for i, field in enumerate(['laws_A', 'laws_AL', 'laws_ALE']):
                if tier <= i:
                    law_sets[field].append(law['id'])
    constraints = []
    for constraint in s['repair_constraints']:
        targets = [r.get(m) for m in constraint['sources']]
        if targets in constraint['allowed']:
            constraints.append(constraint['id'])
        else:
            fail({'kind': 'constraint', 'id': constraint['id'], 'targets': targets}, constraint['required'])
    commuting = []
    for declaration, view in zip(s['views'], cand['views']):
        project, rv = view['projection'], view['repair']
        before = len(failures)
        domain = list(dict.fromkeys(project[m] for m in M))
        legal_values = {project[c] for c in C}
        for value in domain:
            if rv.get(value) not in legal_values:
                fail({'kind': 'view_range', 'id': view['id'], 'value': value, 'target': rv.get(value)}, declaration['required'])
            if value in legal_values and rv.get(value) != value:
                fail({'kind': 'view_fixed', 'id': view['id'], 'value': value, 'target': rv.get(value)}, declaration['required'])
        for m in M:
            left, right = project.get(r.get(m)), rv.get(project[m])
            if left is None or right is None or left != right:
                fail({'kind': 'view_commutation', 'id': view['id'], 'state': m,
                      'left': left, 'right': right}, declaration['required'])
        if len(failures) == before:
            commuting.append(view['id'])
    evidence, unwarranted = [], []
    cue_sound = True
    for cue in s['cues']:
        name, truth, meaning = cue['id'], set(tests[cue['id']]), set(cue['meaning'])
        before = len(failures)
        for c in C:
            if c in truth:
                if c in meaning:
                    evidence.append([name, c])
                else:
                    unwarranted.append([name, c])
                    fail({'kind': 'cue_warrant', 'id': name, 'state': c})
        for a, b in itertools.combinations(C, 2):
            if obs[a] == obs[b] and ((a in truth) != (b in truth)):
                fail({'kind': 'cue_observable', 'id': name, 'pair': [a, b]})
        if ((cue['mode'] == 'strengthen' and not truth <= set(cue['test'])) or
                (cue['mode'] == 'exact' and truth != meaning)):
            fail({'kind': 'cue_mode', 'id': name})
        for c in cue['required_true']:
            if c not in truth:
                fail({'kind': 'cue_required', 'id': name, 'state': c})
        if cue['task_pure'] and (not truth or len({task[c] for c in truth}) != 1):
            fail({'kind': 'cue_task_pure', 'id': name})
        cue_sound &= before == len(failures)
    certified = []
    for c in C:
        consistent = set(C)
        for name, truth in tests.items():
            if c in truth:
                consistent &= set(truth)
        if len({task[d] for d in consistent}) == 1:
            certified.append(c)
        else:
            fail({'kind': 'cue_task', 'state': c}, s['design']['require_cue_task'])
    capabilities = []
    for alphabet, commands_ in [('ordinary', cand['gestures']), ('coupled', cand['coupled'])]:
        for command in commands_:
            for c in C:
                status, nxt = transition(C, command, c)
                if status == 'ok':
                    capabilities.append([alphabet, command['id'], c])
                elif status == 'error':
                    fail({'kind': 'gesture_illegal', 'alphabet': alphabet, 'id': command['id'],
                          'state': c, 'target': command['transition'][c]})
    geometry = {c: list(map(rational, cand['geometry'][c])) for c in C}
    lo, hi = map(rational, s['viewport'])
    h = rational(s['grid'])
    viewport_ok = True
    for c in C:
        for j, value in enumerate(geometry[c]):
            if value < lo or value > hi:
                viewport_ok = False
                fail({'kind': 'viewport', 'state': c, 'coordinate': j, 'value': scalar(value)})
    snapped = {c: [snap(x, h) for x in geometry[c]] for c in C}
    grid_ok, obs_ok = True, True
    distances = []
    for a, b in itertools.combinations(C, 2):
        if task[a] != task[b]:
            distances.append(max(abs(x - y) for x, y in zip(geometry[a], geometry[b])) / 2)
            if snapped[a] == snapped[b]:
                grid_ok = False
                fail({'kind': 'grid_collision', 'pair': [a, b], 'value': snapped[a]}, s['design']['require_grid'])
            if obs[a] == obs[b]:
                obs_ok = False
                fail({'kind': 'observation_collision', 'pair': [a, b]}, s['design']['require_observation_task'])
    margins = [h / 2 - abs(value - h * snap(value, h)) for point in geometry.values() for value in point]
    quality = {
        'contract_satisfied': not hard, 'valid_retraction': valid, 'cue_sound': cue_sound,
        'viewport_ok': viewport_ok, 'grid_adequate': grid_ok, 'observation_adequate': obs_ok,
        **{name: ordered_set(values) for name, values in law_sets.items()},
        'constraints': ordered_set(constraints), 'commuting_views': ordered_set(commuting),
        **epistemic(s, cand), 'capabilities': ordered_set(capabilities),
        'cue_evidence': ordered_set(evidence), 'cue_certified': ordered_set(certified),
        'unwarranted': ordered_set(unwarranted),
        'repair_fidelity': ordered_set([m for m in s['preserve_repair']
                                       if s['baseline']['repair'].get(m) in C
                                       and r.get(m) == s['baseline']['repair'].get(m)]),
        'view_size': sum(len(set(v['projection'].values())) for v in cand['views']),
        'observation_size': len(set(obs.values())), 'dimension': len(geometry[C[0]]),
        'grid_margin': scalar(min(margins)),
        'task_radius': scalar(min(distances)) if distances else 'inf'}
    if s['points'] is not None:
        if not valid:
            quality['voronoi_margin'] = None
        else:
            pts = {m: list(map(rational, s['points'][m])) for m in M}
            values = []
            for m in M:
                y = r[m]
                for z in C:
                    if z == y:
                        continue
                    sq_z = sum((x - w) ** 2 for x, w in zip(pts[m], pts[z]))
                    sq_y = sum((x - w) ** 2 for x, w in zip(pts[m], pts[y]))
                    denom = 2 * sum(abs(x - w) for x, w in zip(pts[z], pts[y]))
                    values.append((sq_z - sq_y) / denom)
            quality['voronoi_margin'] = scalar(min(values)) if values else 'inf'
    return {'failures': ordered_set(failures), 'hard_failures': ordered_set(hard), 'quality': quality}


SET_FIELDS = {'laws_A', 'laws_AL', 'laws_ALE', 'constraints', 'commuting_views',
              'E0', 'E1', 'E2', 'E3', 'capabilities', 'cue_evidence', 'cue_certified',
              'unwarranted', 'repair_fidelity'}
REVERSED = {'unwarranted', 'view_size', 'observation_size', 'dimension'}


def compare(after, before):
    coordinates = {}
    changes = {}
    for field in sorted(after):
        left, right = after[field], before[field]
        if field in SET_FIELDS:
            a, b = {key(x) for x in left}, {key(x) for x in right}
            gains = ordered_set([x for x in left if key(x) not in b])
            losses = ordered_set([x for x in right if key(x) not in a])
            if field in REVERSED:
                gains, losses = losses, gains
            improvement = {'gained': gains, 'lost': losses}
            if a == b:
                order = 'equal'
            elif a > b:
                order = 'better'
            elif a < b:
                order = 'worse'
            else:
                order = 'incomparable'
        elif left == right:
            order = 'equal'
            improvement = '0'
        elif left is None or right is None:
            order = 'incomparable'
            improvement = None
        else:
            if left == 'inf':
                greater = True
                improvement = 'inf'
            elif right == 'inf':
                greater = False
                improvement = '-inf'
            else:
                a = rational(left) if isinstance(left, str) else left
                b = rational(right) if isinstance(right, str) else right
                greater = a > b
                improvement = scalar(Fraction(a) - Fraction(b))
                if field in REVERSED:
                    improvement = scalar(-(Fraction(a) - Fraction(b)))
            order = 'better' if greater else 'worse'
        if field in REVERSED:
            order = {'better': 'worse', 'worse': 'better'}.get(order, order)
        coordinates[field] = order
        changes[field] = {'before': right, 'after': left, 'improvement': improvement}
    orders = set(coordinates.values())
    if orders <= {'equal'}:
        relation = 'equivalent'
    elif orders <= {'better', 'equal'}:
        relation = 'dominates'
    elif orders <= {'worse', 'equal'}:
        relation = 'dominated'
    else:
        relation = 'incomparable'
    return {'relation': relation, 'coordinates': coordinates, 'changes': changes}


def obstructions(s, baseline, generated, admissible, dominators):
    result = []
    for law in s['laws']:
        if law['required']:
            for c in s['legal']:
                if c not in law['truth']:
                    result.append({'kind': 'legal_law_counterexample', 'law': law['id'], 'state': c})
    for m in s['states']:
        requirements = []
        compatible = set(s['legal'])
        for view in s['views']:
            p = view['projection']
            if view['required'] and not view['enrich'] and p[m] in {p[c] for c in s['legal']}:
                targets = [c for c in s['legal'] if p[c] == p[m]]
                requirements.append({'view': view['id'], 'value': p[m], 'targets': targets})
                compatible &= set(targets)
        if requirements and not compatible:
            result.append({'kind': 'coupled_view_conflict', 'state': m, 'requirements': requirements})
    if baseline is not None and is_retraction(s, baseline['repair']):
        r = baseline['repair']
        for view in s['views']:
            p = view['projection']
            for a, b in itertools.combinations(s['states'], 2):
                if p[a] == p[b] and p[r[a]] != p[r[b]]:
                    result.append({'kind': 'fixed_repair_fiber', 'view': view['id'], 'pair': [a, b],
                                   'projected': p[a], 'repaired': [p[r[a]], p[r[b]]]})
    for cue in s['cues']:
        if cue['mode'] == 'exact':
            for a, b in itertools.combinations(s['legal'], 2):
                if s['observation'][a] == s['observation'][b] and ((a in cue['meaning']) != (b in cue['meaning'])):
                    result.append({'kind': 'observation_kernel', 'cue': cue['id'], 'pair': [a, b]})
    low, high = map(rational, s['viewport'])
    h = rational(s['grid'])
    cells = snap(high, h) - snap(low, h) + 1
    k = len(set(s['task'].values()))
    if s['design']['geometry'] == 'affine':
        dimensions = ([len(s['geometry'][s['legal'][0]])] if s['design']['charts'] == 'grid_extrema'
                      else sorted({len(chart['matrix']) for chart in s['design']['charts']}))
        for a, b in itertools.combinations(s['legal'], 2):
            if s['task'][a] != s['task'][b] and list(map(rational, s['geometry'][a])) == list(map(rational, s['geometry'][b])):
                result.append({'kind': 'affine_kernel', 'pair': [a, b]})
    else:
        dimensions = range(1, s['design']['max_dimension'] + 1)
    for dim in dimensions:
        if k > cells ** dim:
            result.append({'kind': 'packing', 'dimension': dim, 'task_classes': k, 'cells': cells ** dim})
    if admissible == 0:
        result.append({'kind': 'finite_exhaustion', 'generated': generated, 'admissible': 0})
    if baseline is not None and dominators == 0:
        result.append({'kind': 'no_cost_free', 'generated': generated,
                       'admissible': admissible, 'dominators': 0})
    return ordered_set(result)


def solve(raw_spec):
    s = normalize(raw_spec)
    base = baseline_candidate(s)
    base_audit = audit(s, base) if base is not None else None
    generated = 0
    valid = []
    for candidate in candidates(s):
        generated += 1
        checked = audit(s, candidate)
        if not checked['hard_failures']:
            comparison = compare(checked['quality'], base_audit['quality']) if base_audit else None
            valid.append({'candidate': candidate, 'audit': checked, 'comparison': comparison})
    frontier = []
    for row in valid:
        quality = row['audit']['quality']
        if not any(compare(other['audit']['quality'], quality)['relation'] == 'dominates' for other in frontier):
            frontier = [other for other in frontier
                        if compare(quality, other['audit']['quality'])['relation'] != 'dominates']
            frontier.append(row)
    frontier.sort(key=lambda row: key(row['candidate']))
    dominators = sum(row['comparison'] is not None and row['comparison']['relation'] == 'dominates' for row in valid)
    if not valid:
        status = 'infeasible'
    elif base is None:
        status = 'synthesized'
    elif dominators:
        status = 'strict_repair'
    elif not base_audit['hard_failures']:
        status = 'already_pareto'
    else:
        status = 'tradeoff_only'
    return {'schema': 'q103.finite.result/1', 'id': s['id'],
            'scope': 'exhaustive declared finite design contract',
            'baseline': {'candidate': base, 'audit': base_audit} if base is not None else None,
            'counts': {'generated': generated, 'admissible': len(valid), 'frontier': len(frontier)},
            'frontier': frontier,
            'obstructions': obstructions(s, base, generated, len(valid), dominators), 'status': status}
