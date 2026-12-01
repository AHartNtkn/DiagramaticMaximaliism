"""Exact finite bidirectional synthesis; no domain-name dispatch or link tags.

The mathematical input is a finite relation with pane observations, edit
transactions, a metric and a finite group action.  Everything returned here
is independently recomputed by checker.py.
"""
from fractions import Fraction
import hashlib
import json
import re


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                      allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def rational(value):
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError('Exact rationals must be integers or rational strings')
    if isinstance(value, int):
        if abs(value) > 9007199254740991:
            raise ValueError('Numeric literals must be safe integers; use a rational string')
        return Fraction(value)
    if not isinstance(value, str) or not value.isascii():
        raise ValueError('Invalid rational parameter')
    s = value.strip(' \t\n\r\f\v')
    if re.fullmatch(r'[+-]?[0-9]+[ \t\n\r\f\v]*/[ \t\n\r\f\v]*[+-]?[0-9]+', s):
        n, d = s.split('/')
        return Fraction(int(n), int(d))
    if not re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?', s):
        raise ValueError('Invalid rational parameter')
    return Fraction(s)


def semantic(value):
    """The exact JSON fragment whose meaning is identical in Python and JS."""
    if value is None or isinstance(value, (str, bool)):
        return
    if isinstance(value, int) and abs(value) <= 9007199254740991:
        return
    if isinstance(value, list):
        for item in value:
            semantic(item)
        return
    if isinstance(value, dict) and all(isinstance(k, str) and k.isascii() for k in value):
        for item in value.values():
            semantic(item)
        return
    raise ValueError('Semantic JSON uses safe integer literals, rational strings, and ASCII field names')


class Index:
    def __init__(self, world):
        self.world = world
        self.states = sorted(world['states'], key=lambda x: x['id'])
        self.byid = {s['id']: s for s in self.states}
        self.panes = world['panes']
        self.targets = [p['targets'] for p in self.panes]
        self.keys = [[canonical(v) for v in vs] for vs in self.targets]
        self.target_indices = [{v: k for k, v in enumerate(vs)} for vs in self.keys]
        self.view_indices = {s['id']: [self.target_indices[i][canonical(v)]
                             for i, v in enumerate(s['views'])] for s in self.states}
        self.fibers = [[sorted(s['id'] for s in self.states
                       if self.view_indices[s['id']][i] == t)
                       for t in range(len(p['targets']))]
                       for i, p in enumerate(self.panes)]
        self.metric_kind = world.get('distance', {'kind': 'discrete'})['kind']
        self.metrics = {s['id']: [rational(x) for x in s.get('metric', [])]
                        for s in self.states}
        self.distances = {(s['id'], t['id']): self._distance(s['id'], t['id'])
                          for s in self.states for t in self.states}
        self.group = world.get('group') or [{
            'id': 'identity', 'stateAction': {s['id']: s['id'] for s in self.states},
            'viewAction': [[[v, v] for v in p['targets']] for p in self.panes],
            'markAction': [{m: m for m in p['marks']} for p in self.panes]}]
        self.actions = []
        for g in self.group:
            maps = [{canonical(a): canonical(b) for a, b in pairs}
                    for pairs in g['viewAction']]
            self.actions.append((g, maps))
        self.allowed = None
        if 'edits' in world:
            self.allowed = [{(canonical(a), canonical(b)) for a, b in es}
                            for es in world['edits']]
        self.lift_edges = None
        if 'lift_transitions' in world:
            self.lift_edges = [{(a, b) for a, b in es}
                               for es in world['lift_transitions']]
        self.interventions = {}
        if 'interventions' in world:
            for e in world['interventions']:
                self.interventions.setdefault((e['from'], e['pane']), set()).add(e['to'])
        else:
            for s in self.states:
                for i in range(len(self.panes)):
                    self.interventions[(s['id'], i)] = {
                        t['id'] for t in self.states
                        if self.view_indices[s['id']][i] != self.view_indices[t['id']][i]
                        and self.legal(s['id'], i, self.view_indices[t['id']][i])
                        and (self.lift_edges is None or (s['id'], t['id']) in self.lift_edges[i])}
        self.updates = {}

    def _distance(self, a, b):
        if self.metric_kind == 'discrete':
            return Fraction(a != b)
        if self.metric_kind == 'l1':
            return sum((abs(x-y) for x, y in zip(self.metrics[a], self.metrics[b])), Fraction(0))
        if self.metric_kind == 'hamming':
            return Fraction(sum(x != y for x, y in zip(self.metrics[a], self.metrics[b])))
        raise ValueError('Unknown metric kind')

    def legal(self, sid, pane, ti):
        return self.allowed is None or (self.keys[pane][self.view_indices[sid][pane]],
                                        self.keys[pane][ti]) in self.allowed[pane]

    def changes(self, a, b, pane):
        fa, fb = self.byid[a]['features'][pane], self.byid[b]['features'][pane]
        return sorted(m for m in self.panes[pane]['marks']
                      if (m in fa) != (m in fb) or
                      (m in fa and canonical(fa[m]) != canonical(fb[m])))

    def update(self, sid, pane, ti):
        cache_key = (sid, pane, ti)
        if cache_key in self.updates:
            return self.updates[cache_key]
        if not self.legal(sid, pane, ti):
            raise ValueError('The requested target is not a legal local edit')
        raw = self.fibers[pane][ti]
        fiber = [t for t in raw if self.lift_edges is None or (sid, t) in self.lift_edges[pane]]
        stabilizer = [(g, maps) for g, maps in self.actions
                      if g['stateAction'][sid] == sid
                      and maps[pane][self.keys[pane][ti]] == self.keys[pane][ti]]
        minimum = min((self.distances[sid, t] for t in fiber), default=None)
        minimizers = [t for t in fiber if self.distances[sid, t] == minimum]
        fixed_fiber = [t for t in fiber if all(g['stateAction'][t] == t for g, _ in stabilizer)]
        fixed_min = [t for t in minimizers if t in fixed_fiber]
        selected = None
        if not fiber:
            kind, reason = 'coupled_infeasible', 'empty_admissible_fiber'
        elif len(fiber) == 1:
            kind, reason, selected = 'unique_sync', 'singleton_fiber', fiber[0]
        elif len(fixed_min) == 1:
            kind, reason, selected = 'canonical_equivariant_lift', 'unique_fixed_minimizer', fixed_min[0]
        elif not fixed_min:
            kind, reason = 'ambiguous_multi_lift', 'no_fixed_minimizer'
        else:
            kind, reason = 'ambiguous_multi_lift', 'multiple_fixed_minimizers'
        moved = []
        if fiber and not fixed_min:
            for t in minimizers:
                g = next(g for g, _ in stabilizer if g['stateAction'][t] != t)
                moved.append({'candidate': t, 'symmetry': g['id'], 'image': g['stateAction'][t]})
        witness = None
        if not fiber:
            diagnostic = next((d for d in self.world.get('diagnostics', [])
                               if d['pane'] == pane and canonical(d['target']) == self.keys[pane][ti]), None)
            witness = {'law': 'admissible_joint_state', 'raw_fiber_size': len(raw),
                       'excluded_states': [s['id'] for s in self.states]}
            if diagnostic is not None:
                witness['domain_diagnostic'] = diagnostic
        result = {'source': sid, 'pane': pane, 'target_index': ti,
                  'classification': kind, 'reason': reason,
                  'raw_fiber': raw, 'fiber': fiber, 'fiber_size': len(fiber),
                  'minimum_distance': None if minimum is None else str(minimum),
                  'minimizers': minimizers, 'stabilizer': [g['id'] for g, _ in stabilizer],
                  'fixed_fiber': fixed_fiber, 'fixed_minimizers': fixed_min,
                  'selected': selected, 'equivariant_minimum_obstructed': bool(fiber and not fixed_min),
                  'equivariant_any_lift_obstructed': bool(fiber and not fixed_fiber),
                  'obstruction': moved, 'infeasibility': witness}
        self.updates[cache_key] = result
        return result

    def dependency(self, sid, pane, mark, mode):
        if mode not in ('strict', 'anchored') or mark not in self.panes[pane]['marks']:
            raise ValueError('Unknown dependency mode or source mark')
        perturbations = []
        for tid in sorted(self.interventions.get((sid, pane), set())):
            changed = self.changes(sid, tid, pane)
            if (mode == 'strict' and changed == [mark]) or (mode == 'anchored' and mark in changed):
                perturbations.append((tid, changed))
        targets, witnesses = {}, {}
        for j, p in enumerate(self.panes):
            if j == pane:
                continue
            ws = {}
            for tid, support in perturbations:
                for n in self.changes(sid, tid, j):
                    if n not in ws:
                        ws[n] = {'from': sid, 'to': tid, 'source_support': support}
            targets[str(j)] = sorted(ws)
            witnesses[str(j)] = ws
        return {'source': sid, 'pane': pane, 'mark': mark, 'mode': mode,
                'perturbation_count': len(perturbations), 'vacuous': not perturbations,
                'targets': targets, 'witnesses': witnesses}


def validate_world(world):
    if not isinstance(world.get('id'), str) or not world.get('panes') or not world.get('states'):
        raise ValueError('A finite world needs an id, at least one pane and at least one state')
    states, panes = world['states'], world['panes']
    ids = [s['id'] for s in states]
    if any(not isinstance(x, str) or not x.isascii() for x in ids) or len(ids) != len(set(ids)):
        raise ValueError('State ids must be distinct strings')
    for p in panes:
        if not isinstance(p['id'], str) or not p['id'].isascii() or any(not isinstance(m, str) or not m.isascii() for m in p['marks']):
            raise ValueError('Pane and mark identifiers must be ASCII strings')
        semantic(p['targets'])
        if len(p['marks']) != len(set(p['marks'])):
            raise ValueError('Duplicate mark')
        ks = [canonical(v) for v in p['targets']]
        if len(ks) != len(set(ks)):
            raise ValueError('Duplicate pane target')
    observations = [dict() for _ in panes]
    for s in states:
        semantic(s['views'])
        semantic(s['features'])
        semantic(s.get('metric', []))
        if len(s['views']) != len(panes) or len(s['features']) != len(panes):
            raise ValueError('Pane arity mismatch')
        for i, p in enumerate(panes):
            k, f = canonical(s['views'][i]), s['features'][i]
            if k not in {canonical(x) for x in p['targets']} or not set(f) <= set(p['marks']):
                raise ValueError('Unknown target or mark')
            if k in observations[i] and observations[i][k] != canonical(f):
                raise ValueError('Feature observation is not a function of its pane view')
            observations[i][k] = canonical(f)
    x = Index(world)
    if x.metric_kind != 'discrete':
        lengths = {len(v) for v in x.metrics.values()}
        if len(lengths) != 1 or lengths == {0}:
            raise ValueError('Metric coordinates must have one positive arity')
        if any(x.distances[a, b] <= 0 for a in ids for b in ids if a != b):
            raise ValueError('Metric must separate distinct states')
    if len({g['id'] for g, _ in x.actions}) != len(x.actions):
        raise ValueError('Duplicate symmetry id')
    signatures = set()
    for g, maps in x.actions:
        if not isinstance(g['id'], str) or not g['id'].isascii():
            raise ValueError('Symmetry identifiers must be ASCII strings')
        sa = g['stateAction']
        if set(sa) != set(ids) or set(sa.values()) != set(ids):
            raise ValueError('Symmetry state action is not a permutation')
        if len(maps) != len(panes) or len(g['markAction']) != len(panes):
            raise ValueError('Symmetry pane arity mismatch')
        for i, p in enumerate(panes):
            if set(maps[i]) != set(x.keys[i]) or set(maps[i].values()) != set(x.keys[i]):
                raise ValueError('Symmetry view action is not a permutation')
            ma = g['markAction'][i]
            if set(ma) != set(p['marks']) or set(ma.values()) != set(p['marks']):
                raise ValueError('Symmetry mark action is not a permutation')
            for s in states:
                if canonical(x.byid[sa[s['id']]]['views'][i]) != maps[i][canonical(s['views'][i])]:
                    raise ValueError('Projection is not equivariant')
            for a in ids:
                for b in ids:
                    if sorted(ma[m] for m in x.changes(a, b, i)) != x.changes(sa[a], sa[b], i):
                        raise ValueError('Mark sensitivity is not equivariant')
            if x.allowed is not None:
                if {(maps[i][a], maps[i][b]) for a, b in x.allowed[i]} != x.allowed[i]:
                    raise ValueError('Local edit relation is not equivariant')
            if x.lift_edges is not None:
                if {(sa[a], sa[b]) for a, b in x.lift_edges[i]} != x.lift_edges[i]:
                    raise ValueError('Lift relation is not equivariant')
            its = {(a, b) for a in ids for b in x.interventions.get((a, i), set())}
            if {(sa[a], sa[b]) for a, b in its} != its:
                raise ValueError('Intervention relation is not equivariant')
        if any(x.distances[a, b] != x.distances[sa[a], sa[b]] for a in ids for b in ids):
            raise ValueError('Distance is not invariant')
        signatures.add(canonical([sa, maps, g['markAction']]))
    identity = [{a: a for a in ids}, [{k: k for k in ks} for ks in x.keys],
                [{m: m for m in p['marks']} for p in panes]]
    if canonical(identity) not in signatures:
        raise ValueError('Symmetries omit identity')
    for g, gm in x.actions:
        for h, hm in x.actions:
            comp = [{a: g['stateAction'][h['stateAction'][a]] for a in ids},
                    [{a: gm[i][hm[i][a]] for a in x.keys[i]} for i in range(len(panes))],
                    [{a: g['markAction'][i][h['markAction'][i][a]] for a in p['marks']}
                     for i, p in enumerate(panes)]]
            if canonical(comp) not in signatures:
                raise ValueError('Supplied symmetries are not a complete finite action group')
    for (a, i), bs in x.interventions.items():
        if a not in x.byid or not 0 <= i < len(panes):
            raise ValueError('Unknown intervention source')
        for b in bs:
            if b not in x.byid or not x.legal(a, i, x.view_indices[b][i]):
                raise ValueError('Intervention is not a legal coupled edit')
            if x.lift_edges is not None and (a, b) not in x.lift_edges[i]:
                raise ValueError('Intervention violates admissible transition')
    laws = world.get('laws', [])
    if len({l['id'] for l in laws}) != len(laws):
        raise ValueError('Duplicate law identifier')
    for law in laws:
        if not isinstance(law['id'], str) or not law['id'].isascii():
            raise ValueError('Law identifiers must be ASCII strings')
        if law['kind'] == 'pane_grammar':
            scope = [law['pane']]
        elif law['kind'] == 'projection_membership':
            scope = law['panes']
            if not scope or len(scope) != len(set(scope)):
                raise ValueError('A projection law needs distinct pane indices')
        else:
            raise ValueError('Unknown finite law predicate')
        if any(type(i) is not int or not 0 <= i < len(panes) for i in scope):
            raise ValueError('Invalid law pane index')
    return x


def law_ledger(x):
    laws = x.world.get('laws')
    if laws is None:
        laws = [{'id': 'pane_grammar_'+str(i), 'kind': 'pane_grammar', 'pane': i}
                for i in range(len(x.panes))]
        laws.append({'id':'joint_coupling', 'kind':'projection_membership',
                     'panes':list(range(len(x.panes)))})
    result = []
    for law in laws:
        scope = [law['pane']] if law['kind'] == 'pane_grammar' else law['panes']
        allowed = {canonical([s['views'][j] for j in scope]) for s in x.states}
        panes = []
        for i, p in enumerate(x.panes):
            violations = []
            for s in x.states:
                for ti, target in enumerate(p['targets']):
                    if not x.legal(s['id'], i, ti):
                        continue
                    v = list(s['views']); v[i] = target
                    holds = (law['kind'] == 'pane_grammar' or
                             canonical([v[j] for j in scope]) in allowed)
                    if not holds:
                        violations.append({'source':s['id'], 'target_index':ti})
            panes.append({'pane':i, 'raw_tier':'E' if violations else 'A',
                          'violations':len(violations),
                          'counterexample':violations[0] if violations else None})
        result.append({'id':law['id'], 'kind':law['kind'],
                       'description':law.get('description',law['id']), 'panes':panes,
                       'coupled_tier':'A' if law['kind']=='pane_grammar' else 'E'})
    return result


def classify(world, state, pane, target):
    x = validate_world(world)
    try:
        ti = x.target_indices[pane][canonical(target)]
    except (KeyError, IndexError) as e:
        raise ValueError('Unknown pane target') from e
    return x.update(state, pane, ti)


def dependency(world, state, pane, mark, mode='strict'):
    return validate_world(world).dependency(state, pane, mark, mode)


def compile_world(world):
    x = validate_world(world)
    updates = [x.update(s['id'], i, ti) for s in x.states
               for i, p in enumerate(x.panes) for ti in range(len(p['targets']))
               if x.legal(s['id'], i, ti)]
    lenses = []
    for i, p in enumerate(x.panes):
        table = {(u['source'], u['target_index']): u['selected']
                 for u in updates if u['pane'] == i}
        total = all(v is not None for v in table.values())
        getput = all(table.get((s['id'], x.view_indices[s['id']][i])) == s['id'] for s in x.states)
        putget = all(v is None or x.view_indices[v][i] == t for (s, t), v in table.items())
        checked, undefined, failure = 0, 0, None
        for s in x.states:
            for a in range(len(p['targets'])):
                for b in range(len(p['targets'])):
                    first, direct = table.get((s['id'], a)), table.get((s['id'], b))
                    sequential = table.get((first, b)) if first is not None else None
                    if first is None or direct is None or sequential is None:
                        undefined += 1
                        continue
                    checked += 1
                    if sequential != direct and failure is None:
                        failure = {'source': s['id'], 'first_target': a, 'last_target': b,
                                   'first_result': first, 'sequential_result': sequential,
                                   'direct_result': direct}
        sizes = [len(f) for f in x.fibers[i]]
        full_domain = x.allowed is None and x.lift_edges is None
        lens_exists = bool(sizes and min(sizes) > 0 and len(set(sizes)) == 1) if full_domain else None
        unequal = next(([a, b] for a in range(len(sizes)) for b in range(a+1, len(sizes))
                        if sizes[a] != sizes[b]), None)
        lenses.append({'pane': i, 'total': total, 'PutGet': putget, 'GetPut': getput,
                       'PutPut': failure is None, 'putput_checked': checked,
                       'putput_undefined': undefined, 'putput_counterexample': failure,
                       'fiber_sizes': sizes, 'total_set_lens_exists': lens_exists,
                       'unequal_fiber_witness': unequal,
                       'scope': 'full Cartesian update domain' if full_domain else 'partial edit domain'})
    relations = {canonical(s['views']) for s in x.states}
    ledger = []
    for i, p in enumerate(x.panes):
        bad = []
        missing = []
        legal_count = 0
        for s in x.states:
            for t, v in enumerate(p['targets']):
                if not x.legal(s['id'], i, t):
                    continue
                legal_count += 1
                views = list(s['views'])
                views[i] = v
                if canonical(views) not in relations:
                    bad.append({'source': s['id'], 'target_index': t})
                if not x.update(s['id'], i, t)['fiber']:
                    missing.append({'source': s['id'], 'target_index': t})
        ledger.append({'pane': i, 'raw_coupling_tier': 'E' if bad else 'A',
                       'legal_raw_edits': legal_count, 'raw_coupling_violations': len(bad),
                       'raw_counterexample': bad[0] if bad else None,
                       'every_target_liftable': not missing,
                       'infeasible_edits': len(missing),
                       'infeasible_counterexample': missing[0] if missing else None})
    deps = [x.dependency(s['id'], i, m, mode) for s in x.states
            for i, p in enumerate(x.panes) for m in sorted(p['marks'])
            for mode in ('strict', 'anchored')]
    counts = {k: sum(u['classification'] == k for u in updates) for k in
              ('unique_sync', 'canonical_equivariant_lift', 'ambiguous_multi_lift', 'coupled_infeasible')}
    return {'id': world['id'], 'source_sha256': digest(world), 'states': len(x.states),
            'classification_counts': counts, 'updates': updates, 'lenses': lenses,
            'absorption': {'law': 'joint_view_tuple_membership', 'panes': ledger,
                           'certified_update_tier': 'E',
                           'reason': 'This implementation uses an external finite relation guard.'},
            'dependencies': deps, 'law_ledger':law_ledger(x)}
