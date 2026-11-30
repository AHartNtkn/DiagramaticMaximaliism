#!/usr/bin/env python3
"""Exact, independent verifier for q54-refine-1 certificates.

No generator, renderer, implication solver, eigenvalue routine or PSD oracle is
imported. The only numerical type used for mathematical verification is Fraction.
A successful report requires complete elementary geometric observations.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

# Mathematical input size is limited by available time and memory, not by the
# Python 3.11 decimal-conversion guard, which otherwise rejects exact rationals.
if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)

_VERSION = 'q54-refine-1'
_RATIONAL = re.compile(r'[+-]?[0-9]+(?:/[0-9]+)?\Z')
_TRACE_RULES = frozenset({
    'CHART',
    'COORDINATE',
    'EMBED',
    'NULL_COORDINATE',
    'QUOTIENT',
    'REALIZE_RAY',
    'REFINE',
    'SCALE_CANDIDATES',
    'SEARCH',
    'SUM',
    'TOTALIZE_COMPOSE',
    'ZERO_FACE',
})


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _dict(value, where):
    _require(type(value) is dict, f'{where}: expected a JSON object')
    _require(all(type(k) is str for k in value), f'{where}: keys must be strings')
    return value


def _list(value, where, length=None):
    _require(type(value) is list, f'{where}: expected a JSON array')
    if length is not None:
        _require(len(value) == length, f'{where}: expected length {length}')
    return value


def _str(value, where, nonempty=False):
    _require(type(value) is str, f'{where}: expected a string')
    _require(not nonempty or bool(value), f'{where}: empty identifier')
    return value


def _int(value, where, lower=0, upper=None):
    _require(type(value) is int, f'{where}: expected an integer, not a Boolean')
    _require(value >= lower and (upper is None or value < upper), f'{where}: out-of-range index')
    return value


def _names(value, where, nonempty=False):
    values = _list(value, where)
    for x in values:
        _str(x, where)
    _require(len(set(values)) == len(values), f'{where}: duplicate names')
    _require(not nonempty or bool(values), f'{where}: must be nonempty')
    return values


def _q(value, where):
    if type(value) is int:
        return Fraction(value)
    _require(type(value) is str and _RATIONAL.fullmatch(value) is not None,
             f'{where}: rational must be an integer or p/q string; floats and Booleans are forbidden')
    try:
        if '/' in value:
            a, b = value.split('/')
            den = int(b)
            _require(den > 0, f'{where}: rational denominator must be positive')
            return Fraction(int(a), den)
        return Fraction(int(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f'{where}: invalid rational') from exc


def _vec(value, where, length=None):
    return [_q(x, f'{where}[{i}]') for i, x in enumerate(_list(value, where, length))]


def _mat(value, where, rows=None, cols=None):
    raw = _list(value, where, rows)
    if cols is None:
        cols = len(_list(raw[0], f'{where}[0]')) if raw else 0
    return [_vec(row, f'{where}[{i}]', cols) for i, row in enumerate(raw)]


def _indices(value, where, upper):
    return [_int(i, where, upper=upper) for i in _list(value, where)]


def _transpose(a):
    return [list(row) for row in zip(*a)] if a else []


def _mul(a, b):
    _require(bool(a) and bool(b) and len(a[0]) == len(b), 'matrix multiplication: incompatible shapes')
    return [[sum((x * y for x, y in zip(row, col)), Fraction()) for col in _transpose(b)] for row in a]


def _identity(n):
    return [[Fraction(i == j) for j in range(n)] for i in range(n)]


def _diag(v):
    return [[x if i == j else Fraction() for j in range(len(v))] for i, x in enumerate(v)]


def _congruence(a, b):
    return _mul(_transpose(b), _mul(a, b))


def _invertible(a):
    # Input validation only: exact elimination verifies an optional coordinate
    # map is a bijection. No signs or definiteness are tested here.
    n = len(a)
    work = [row[:] for row in a]
    for k in range(n):
        pivot = next((i for i in range(k, n) if work[i][k]), None)
        if pivot is None:
            return False
        work[k], work[pivot] = work[pivot], work[k]
        d = work[k][k]
        for i in range(k + 1, n):
            c = work[i][k] / d
            work[i] = [u - c * v for u, v in zip(work[i], work[k])]
    return True


def _canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False)


def _input(data):
    data = _dict(data, 'input')
    kind = data.get('kind')
    _require(kind in ('finite', 'quadratic', 'system'), 'input.kind: unknown family')
    if kind == 'finite':
        objects = _names(data.get('objects'), 'input.objects', nonempty=True)
        predicates = _dict(data.get('predicates'), 'input.predicates')
        n = len(objects)
        parsed = {}
        for name, values in predicates.items():
            values = _list(values, f'input.predicates[{name!r}]', n)
            _require(all(type(x) in (int, bool) and x in (0, 1) for x in values), 'predicate values must be Boolean or integer 0/1')
            parsed[name] = [int(x) for x in values]
        queries = _list(data.get('queries'), 'input.queries')
        _require(bool(queries), 'input.queries must be nonempty')
        for q in queries:
            q = _dict(q, 'input.query')
            premises = _names(q.get('premises'), 'input.query.premises')
            conclusion = _str(q.get('conclusion'), 'input.query.conclusion')
            _require(all(p in parsed for p in premises) and conclusion in parsed, 'query refers to an unknown predicate')
        return {'kind': kind, 'n': n, 'objects': objects, 'predicates': parsed, 'queries': queries}
    if kind == 'quadratic':
        raw = _list(data.get('A'), 'input.A')
        n = len(raw)
        _require(n > 0, 'input.A must have positive order')
        a = _mat(raw, 'input.A', n, n)
        _require(a == _transpose(a), 'input.A must be symmetric')
        change = _mat(data['change'], 'input.change', n, n) if 'change' in data else _identity(n)
        _require(_invertible(change), 'input.change must be invertible')
        return {'kind': kind, 'n': n, 'A': a, 'change': change}
    source = _names(data.get('S'), 'input.S')
    target = _names(data.get('T'), 'input.T')
    raw_pi = _list(data.get('pi'), 'input.pi', len(source))
    for item in raw_pi:
        _str(item, 'input.pi')
    _require(all(t in target for t in raw_pi), 'input.pi has a target outside T')
    _require(set(raw_pi) == set(target), 'input.pi must be onto T')
    edits = _dict(data.get('edits'), 'input.edits')
    _require(bool(edits), 'input.edits must be nonempty')
    for name, edit in edits.items():
        edit = _dict(edit, f'input.edits[{name!r}]')
        for src, dst in edit.items():
            _str(dst, f'input.edits[{name!r}][{src!r}]')
            _require(src in source and dst in source, 'partial edit must map source names to source names')
    return {'kind': kind, 'n': len(source), 'S': source, 'T': target,
            'projection': [target.index(t) for t in raw_pi], 'edits': edits}


class _Certificate:
    def __init__(self, data, bundle, observations):
        self.input = _input(data)
        self.bundle = _dict(bundle, 'bundle')
        _require(bundle.get('version') == _VERSION, 'bundle.version: unsupported certificate version')
        _require(bundle.get('kind') == self.input['kind'], 'bundle.kind differs from the input')
        expected_digest = hashlib.sha256(_canonical(data).encode('utf-8')).hexdigest()
        _require(bundle.get('input_digest') == expected_digest, 'input binding digest mismatch')
        _str(bundle.get('title'), 'bundle.title')
        self.algebra = _dict(bundle.get('algebra'), 'bundle.algebra')
        self.traces = {}
        self.trace_order = []
        self.plots = {}
        self.views = {}
        self.observed = {}
        self.bound_plots = set()
        self._trace(_list(bundle.get('trace'), 'bundle.trace'))
        self._plots(_list(bundle.get('plots'), 'bundle.plots'))
        self._observations(observations)
        self._views(_list(bundle.get('views'), 'bundle.views'))
        _list(bundle.get('equations'), 'bundle.equations')

    def _trace(self, nodes):
        for node in nodes:
            node = _dict(node, 'trace node')
            ident = _str(node.get('id'), 'trace.id', nonempty=True)
            _require(ident not in self.traces, 'duplicate trace id')
            rule = _str(node.get('rule'), f'trace[{ident}].rule', nonempty=True)
            _require(rule in _TRACE_RULES, f'trace[{ident}].rule: unrecognized trace rule {rule!r}')
            parsed = {'raw': node, 'rule': rule}
            if rule == 'REFINE':
                sort = node.get('sort')
                _require(sort in ('vector', 'matrix'), 'REFINE sort must be vector or matrix')
                if sort == 'vector':
                    total = _vec(node.get('total'), 'REFINE.total')
                    part = _vec(node.get('part'), 'REFINE.part', len(total))
                    remainder = _vec(node.get('remainder'), 'REFINE.remainder', len(total))
                    _require(remainder == [a - b for a, b in zip(total, part)], 'REFINE subtraction identity is false')
                else:
                    total = _mat(node.get('total'), 'REFINE.total')
                    n = len(total)
                    _require(n > 0 and all(len(row) == n for row in total), 'REFINE matrix must be square of positive order')
                    part = _mat(node.get('part'), 'REFINE.part', n, n)
                    remainder = _mat(node.get('remainder'), 'REFINE.remainder', n, n)
                    _require(remainder == [[a - b for a, b in zip(ar, br)] for ar, br in zip(total, part)], 'REFINE matrix subtraction identity is false')
                    if any(k in node for k in ('pivot', 'd', 'ell')):
                        pivot = _int(node.get('pivot'), 'REFINE.pivot', upper=n)
                        d = _q(node.get('d'), 'REFINE.d')
                        ell = _vec(node.get('ell'), 'REFINE.ell', n)
                        _require(d != 0 and ell[pivot] == 1, 'REFINE square must have nonzero d and unit pivot coefficient')
                        _require(part == [[d * u * v for v in ell] for u in ell], 'REFINE part is not its claimed square')
                        parsed.update(pivot=pivot, d=d, ell=ell)
                parsed.update(sort=sort, total=total, part=part, remainder=remainder)
            elif rule == 'ZERO_FACE':
                coefficients = _vec(node.get('coefficients'), 'ZERO_FACE.coefficients')
                _require(all(c >= 0 for c in coefficients), 'ZERO_FACE requires nonnegative coefficients')
                zero = _indices(node.get('zero'), 'ZERO_FACE.zero', len(coefficients))
                positive = _indices(node.get('positive'), 'ZERO_FACE.positive', len(coefficients))
                _require(zero == [i for i, c in enumerate(coefficients) if c == 0], 'ZERO_FACE zero index list is false or incomplete')
                _require(positive == [i for i, c in enumerate(coefficients) if c > 0], 'ZERO_FACE positive index list is false or incomplete')
                parsed.update(coefficients=coefficients, zero=zero, positive=positive)
            elif rule == 'QUOTIENT':
                columns = _mat(node.get('columns'), 'QUOTIENT.columns')
                n = len(columns)
                dim = len(columns[0]) if columns else 0
                groups = []
                seen_indices = set()
                seen_coords = set()
                for group in _list(node.get('groups'), 'QUOTIENT.groups'):
                    group = _dict(group, 'QUOTIENT.group')
                    coords = tuple(_vec(group.get('coords'), 'QUOTIENT.group.coords', dim))
                    members = _indices(group.get('members'), 'QUOTIENT.group.members', n)
                    _require(bool(members) and members == sorted(set(members)), 'QUOTIENT group requires distinct ordered indices')
                    _require(coords not in seen_coords, 'QUOTIENT failed to identify equal coordinate columns')
                    _require(not seen_indices.intersection(members), 'QUOTIENT index appears in multiple groups')
                    _require(all(tuple(columns[i]) == coords for i in members), 'QUOTIENT member has different coordinates')
                    seen_coords.add(coords)
                    seen_indices.update(members)
                    groups.append({'coords': coords, 'members': members})
                _require(seen_indices == set(range(n)), 'QUOTIENT groups do not cover all columns')
                parsed.update(columns=columns, groups=groups)
            elif rule == 'CHART':
                basis = _mat(node.get('basis'), 'CHART.basis')
                n = len(basis)
                _require(n > 0 and all(len(row) == n for row in basis), 'CHART basis must be square of positive order')
                residual = _mat(node.get('residual'), 'CHART.residual', n, n)
                _require(_invertible(basis), 'CHART basis must be invertible')
                parsed.update(basis=basis, residual=residual)
            elif rule == 'COORDINATE':
                before = _mat(node.get('before'), 'COORDINATE.before')
                n = len(before)
                _require(n > 0 and all(len(row) == n for row in before), 'COORDINATE residual must be square of positive order')
                transform = _mat(node.get('transform'), 'COORDINATE.transform', n, n)
                after = _mat(node.get('after'), 'COORDINATE.after', n, n)
                basis_before = _mat(node.get('basis_before'), 'COORDINATE.basis_before', n, n)
                basis_after = _mat(node.get('basis_after'), 'COORDINATE.basis_after', n, n)
                _require(_invertible(transform), 'COORDINATE transform must be invertible')
                _require(after == _congruence(before, transform), 'COORDINATE congruence identity is false')
                _require(basis_after == _mul(basis_before, transform), 'COORDINATE basis update is false')
                parsed.update(before=before, transform=transform, after=after,
                              basis_before=basis_before, basis_after=basis_after)
            elif rule == 'NULL_COORDINATE':
                chart = _mat(node.get('chart'), 'NULL_COORDINATE.chart')
                n = len(chart)
                _require(n > 0 and all(len(row) == n for row in chart), 'NULL_COORDINATE chart must be square of positive order')
                coordinate = _int(node.get('coordinate'), 'NULL_COORDINATE.coordinate', upper=n)
                output_index = _int(node.get('output_index'), 'NULL_COORDINATE.output_index', upper=n)
                original_ell = _vec(node.get('original_ell'), 'NULL_COORDINATE.original_ell', n)
                _require(_mul([original_ell], chart)[0] == _identity(n)[coordinate], 'NULL_COORDINATE linear form is not the indicated chart coordinate')
                parsed.update(chart=chart, coordinate=coordinate,
                              output_index=output_index, original_ell=original_ell)
            self.traces[ident] = parsed
            self.trace_order.append(ident)

    def _node(self, ident, rule):
        _str(ident, f'{rule} reference', nonempty=True)
        _require(ident in self.traces and self.traces[ident]['rule'] == rule, f'missing {rule} node {ident!r}')
        return self.traces[ident]

    def _plots(self, plots):
        for plot in plots:
            plot = _dict(plot, 'plot')
            ident = _str(plot.get('id'), 'plot.id', nonempty=True)
            _require(ident not in self.plots, 'duplicate plot id')
            _str(plot.get('title'), 'plot.title')
            axes = _list(plot.get('axes'), 'plot.axes')
            _require(len(axes) in (1, 2), 'plot must have one or two axes')
            for axis in axes:
                _str(axis, 'plot axis label')
            quotient = self._node(plot.get('quotient_id'), 'QUOTIENT')
            raw_marks = _list(plot.get('marks'), 'plot.marks')
            _require(len(raw_marks) == len(quotient['groups']), 'plot mark count differs from its quotient')
            marks = {}
            members = {}
            for k, (raw, group) in enumerate(zip(raw_marks, quotient['groups'])):
                raw = _dict(raw, 'plot mark')
                mark_id = _str(raw.get('id'), 'mark.id', nonempty=True)
                _require(mark_id == ident + '-m' + str(k), 'mark id differs from its quotient group index')
                _require(mark_id not in marks, 'duplicate mark id')
                coords = tuple(_vec(raw.get('coords'), 'mark.coords', len(axes)))
                _require(coords == group['coords'], 'plot coordinates differ from quotient coordinates')
                atom_names = _names(raw.get('members'), 'mark.members', nonempty=True)
                _require(len(atom_names) == len(group['members']), 'plot membership count differs from quotient')
                for atom in atom_names:
                    _require(atom not in members, 'an atom belongs to multiple plot marks')
                    members[atom] = mark_id
                marks[mark_id] = {'coords': coords, 'members': atom_names}
            ticks = _list(plot.get('ticks'), 'plot.ticks', len(axes))
            for j, ticklist in enumerate(ticks):
                actual = _vec(ticklist, f'plot.ticks[{j}]')
                expected = sorted({Fraction()} | {m['coords'][j] for m in marks.values()})
                _require(actual == expected, 'ticks must be the ordered distinct coordinate values plus zero')
            _str(plot.get('explanation'), 'plot.explanation')
            self.plots[ident] = {'raw': plot, 'axes': axes, 'marks': marks, 'members': members, 'quotient': quotient}

    def _observations(self, observations):
        expected = {(p, m, j): ('lt' if x < 0 else 'gt' if x > 0 else 'eq')
                    for p, plot in self.plots.items()
                    for m, mark in plot['marks'].items()
                    for j, x in enumerate(mark['coords'])}
        for observation in _list(observations, 'observations'):
            observation = _dict(observation, 'observation')
            _require(set(observation) == {'plot', 'mark', 'axis', 'relation'}, 'observation must contain only plot, mark, axis, relation')
            p = _str(observation.get('plot'), 'observation.plot')
            m = _str(observation.get('mark'), 'observation.mark')
            j = _int(observation.get('axis'), 'observation.axis')
            relation = _str(observation.get('relation'), 'observation.relation')
            key = (p, m, j)
            _require(key in expected, 'observation refers to an absent plot, mark, or axis')
            _require(key not in self.observed, 'duplicate observation')
            _require(relation in ('lt', 'eq', 'gt') and relation == expected[key], 'false elementary geometric observation')
            self.observed[key] = relation
        _require(set(self.observed) == set(expected), 'missing elementary geometric observations')

    def _views(self, views):
        for view in views:
            view = _dict(view, 'view')
            ident = _str(view.get('id'), 'view.id', nonempty=True)
            _require(ident not in self.views, 'duplicate view id')
            _str(view.get('title'), 'view.title')
            groups = {}
            for group in _list(view.get('groups'), 'view.groups'):
                group = _dict(group, 'view group')
                gid = _str(group.get('id'), 'group.id', nonempty=True)
                _require(gid not in groups, 'duplicate view group id')
                _str(group.get('label'), 'group.label')
                groups[gid] = group
            nodes = {}
            for node in _list(view.get('nodes'), 'view.nodes'):
                node = _dict(node, 'view node')
                nid = _str(node.get('id'), 'view node.id', nonempty=True)
                _require(nid not in nodes, 'duplicate view node id')
                _str(node.get('label'), 'view node.label')
                group = _str(node.get('group'), 'view node.group')
                _require(group in groups, 'view node refers to an absent group')
                _str(node.get('meta'), 'view node.meta')
                nodes[nid] = node
            edges = _list(view.get('edges', []), 'view.edges')
            # The three certificate constructions infer edges from the checked
            # interaction data only. An additional static arrow would assert an
            # unbound relation even when its endpoints were legitimate states.
            _require(not edges, 'these certificates permit no unbound static scene edges')
            self.views[ident] = {'raw': view, 'groups': groups, 'nodes': nodes}

    def _bind_plot(self, ident, columns, prefix):
        _str(ident, 'algebra plot reference')
        _require(ident in self.plots, 'algebra refers to an absent plot')
        plot = self.plots[ident]
        _require(plot['quotient']['columns'] == columns, 'plot quotient columns differ from the bound algebra')
        for k, group in enumerate(plot['quotient']['groups']):
            mark = plot['marks'][ident + '-m' + str(k)]
            _require(mark['members'] == [prefix + str(i) for i in group['members']], 'plot members differ from the bound algebra indices')
        _require(set(plot['members']) == {prefix + str(i) for i in range(len(columns))}, 'plot does not cover exactly the bound atoms')
        self.bound_plots.add(ident)
        return plot

    def _relation(self, plot_id, atom, axis):
        plot = self.plots[plot_id]
        mark = plot['members'][atom]
        return self.observed[(plot_id, mark, axis)]

    def finite(self):
        inp, algebra = self.input, self.algebra
        n = inp['n']
        queries = _list(algebra.get('queries'), 'algebra.queries', len(inp['queries']))
        _require(set(self.views) == {'source'}, 'finite certificate needs exactly its bound source view')
        nodes = self.views['source']['nodes']
        _require(set(nodes) == {'s' + str(i) for i in range(n)}, 'finite source view must show every input object exactly once')
        for i, label in enumerate(inp['objects']):
            _require(nodes['s' + str(i)]['label'] == label, 'finite source label differs from the input')
        predicate_names = sorted(inp['predicates'])
        signatures = {}
        for i in range(n):
            signature = tuple(inp['predicates'][name][i] for name in predicate_names)
            signatures.setdefault(signature, []).append(i)
        view_groups = self.views['source']['groups']
        _require(set(view_groups) == {'sig' + str(k) for k in range(len(signatures))}, 'finite source groups must be exactly the distinct full predicate signatures')
        for k, (signature, members) in enumerate(signatures.items()):
            gid = 'sig' + str(k)
            label = ', '.join(name for name, value in zip(predicate_names, signature) if value) or 'No named predicates'
            _require(view_groups[gid]['label'] == label, 'finite signature group label differs from the true predicates')
            for i in members:
                node = nodes['s' + str(i)]
                _require(node['group'] == gid, 'finite source is assigned to the wrong full predicate signature')
                expected_meta = '; '.join(name + '=' + str(inp['predicates'][name][i]) for name in predicate_names)
                _require(node['meta'] == expected_meta, 'finite source metadata differs from its predicate table row')
        results = []
        for qi, (query, request) in enumerate(zip(queries, inp['queries'])):
            query = _dict(query, 'algebra.query')
            _require(query.get('premises') == request['premises'] and query.get('conclusion') == request['conclusion'], 'query certificate differs from the requested query')
            g = _vec(query.get('g'), 'query.g', n)
            h = _vec(query.get('h'), 'query.h', n)
            expected_g = [sum(1 - inp['predicates'][p][i] for p in request['premises']) for i in range(n)]
            expected_h = [1 - inp['predicates'][request['conclusion']][i] for i in range(n)]
            _require(g == expected_g and h == expected_h, 'premise or conclusion defect is not bound to the predicate tables')
            plans = _list(query.get('plans'), 'query.plans')
            _require(bool(plans), 'finite certificate requires at least one refinement plan')
            names = set()
            unit_plan = None
            for plan in plans:
                plan = _dict(plan, 'finite plan')
                name = _str(plan.get('name'), 'plan.name')
                _require(name not in names, 'duplicate finite plan name')
                names.add(name)
                scale = _q(plan.get('scale'), 'plan.scale')
                _require(scale > 0, 'finite refinement scale must be positive')
                r = _vec(plan.get('r'), 'plan.r', n)
                refine = self._node(plan.get('refine_id'), 'REFINE')
                _require(refine['sort'] == 'vector' and refine['total'] == [scale * x for x in g] and refine['part'] == h and refine['remainder'] == r, 'finite REFINE does not establish scale*g=h+r')
                zero = self._node(plan.get('zero_face_id'), 'ZERO_FACE')
                _require(zero['coefficients'] == g, 'finite ZERO_FACE does not select the premise fiber')
                plot_id = plan.get('plot_id')
                self._bind_plot(plot_id, [[x, y] for x, y in zip(r, h)], 's')
                h_signs = [self._relation(plot_id, 's' + str(i), 1) for i in range(n)]
                _require(all(s in ('eq', 'gt') for s in h_signs), 'conclusion defects need observed nonnegativity')
                if scale == 1:
                    _require(unit_plan is None, 'duplicate unit-scale plan')
                    unit_plan = plan
            _require(unit_plan is not None, 'finite certificate requires a unit-scale plan')
            pid = unit_plan['plot_id']
            negatives = [i for i in range(n) if self._relation(pid, 's' + str(i), 0) == 'lt']
            witness = query.get('witness')
            if not negatives:
                _require(witness is None, 'a proved finite implication must not provide a refuting witness')
                for plan in plans:
                    _require(all(self._relation(plan['plot_id'], 's' + str(i), 0) in ('eq', 'gt') for i in range(n)),
                             'every proposed positive finite construction needs an observed nonnegative residual')
                verdict = 'proved'
            else:
                witness = _int(witness, 'query.witness', upper=n)
                _require(witness in negatives and g[witness] == 0 and h[witness] == 1, 'finite counterexample is not established by the negative residual')
                _require(self._relation(pid, 's' + str(witness), 1) == 'gt', 'finite counterexample needs observed positive conclusion defect')
                verdict = 'refuted'
            result = {'claim': 'finite-query-' + str(qi), 'verdict': verdict, 'query': qi, 'witness': witness}
            if witness is not None:
                result['witness_object'] = inp['objects'][witness]
            results.append(result)
        _require(self.bundle.get('interaction') is None, 'finite certificate cannot carry a system interaction')
        return results

    def quadratic(self):
        inp, algebra = self.input, self.algebra
        n = inp['n']
        _require(set(self.views) == {'coordinates'}, 'quadratic certificate needs exactly its coordinate view')
        coordinate_nodes = self.views['coordinates']['nodes']
        _require(set(coordinate_nodes) == {'y' + str(i) for i in range(n)}, 'coordinate scene must show exactly the square amplitudes')
        _require(set(self.views['coordinates']['groups']) == {'square-terms'}, 'coordinate scene has an unbound group')
        for i in range(n):
            node = coordinate_nodes['y' + str(i)]
            _require(node['label'] == 'y' + str(i + 1) and node['group'] == 'square-terms', 'coordinate scene node differs from its bound amplitude')
        b = _mat(algebra.get('B'), 'algebra.B', n, n)
        l = _mat(algebra.get('L'), 'algebra.L', n, n)
        d = _vec(algebra.get('D'), 'algebra.D', n)
        identity = _identity(n)
        _require(_mul(b, l) == identity and _mul(l, b) == identity, 'quadratic charts B and L are not mutual inverses')
        _require(_congruence(inp['A'], b) == _diag(d), 'B^T A B does not equal diag(D)')
        _require(_congruence(_diag(d), l) == inp['A'], 'L^T diag(D) L does not equal A')
        self._quadratic_trace(l, d)
        pid = algebra.get('plot_id')
        self._bind_plot(pid, [[x] for x in d], 'y')
        signs = [self._relation(pid, 'y' + str(i), 0) for i in range(n)]
        negative = [i for i, s in enumerate(signs) if s == 'lt']
        if not negative:
            zf = self._node(algebra.get('zero_face_id'), 'ZERO_FACE')
            _require(zf['coefficients'] == d, 'quadratic ZERO_FACE is not bound to D')
            _require(zf['zero'] == [i for i, s in enumerate(signs) if s == 'eq'] and zf['positive'] == [i for i, s in enumerate(signs) if s == 'gt'], 'quadratic equality cases are not observed')
            kernel = _mat(algebra.get('kernel_basis'), 'algebra.kernel_basis', len(zf['zero']), n)
            expected = [[b[j][i] for j in range(n)] for i in zf['zero']]
            _require(kernel == expected, 'kernel basis must list exactly every zero-coefficient B column in order')
            for vector in kernel:
                _require(all(sum((x * y for x, y in zip(row, vector)), Fraction()) == 0 for row in inp['A']), 'kernel basis vector is not in ker(A)')
            _require(algebra.get('negative_index') is None and algebra.get('witness') is None, 'proved quadratic must not carry a negative witness')
            result = {'claim': 'quadratic-nonnegativity', 'verdict': 'proved', 'kernel_dimension': len(kernel), 'kernel_basis': [[str(x) for x in row] for row in kernel]}
        else:
            index = _int(algebra.get('negative_index'), 'algebra.negative_index', upper=n)
            _require(index in negative, 'negative direction must have an observed negative coefficient')
            witness = _vec(algebra.get('witness'), 'algebra.witness', n)
            _require(witness == [b[j][index] for j in range(n)], 'negative witness is not the indicated B column')
            value = sum((witness[i] * inp['A'][i][j] * witness[j] for i in range(n) for j in range(n)), Fraction())
            _require(value == d[index] and value < 0, 'quadratic counterexample has no negative value')
            _require(algebra.get('kernel_basis') is None and algebra.get('zero_face_id') is None, 'refuted quadratic cannot claim a nonnegative zero-face certificate')
            result = {'claim': 'quadratic-nonnegativity', 'verdict': 'refuted', 'negative_index': index, 'witness': [str(x) for x in witness], 'value': str(value)}
        _require(self.bundle.get('interaction') is None, 'quadratic certificate cannot carry a system interaction')
        return [result]

    def _quadratic_trace(self, l, d):
        """Replay cancellation and coordinate changes without diagonalizing A."""
        inp, algebra = self.input, self.algebra
        n = inp['n']
        initial = _mat(algebra.get('initial_change'), 'algebra.initial_change', n, n)
        _require(initial == inp['change'], 'initial quadratic chart differs from input.change')
        refinements = _names(algebra.get('refinement_ids'), 'algebra.refinement_ids')
        current_chart = None
        residual = None
        active = set(range(n))
        output_index = 0
        actual_refinements = []
        seen_null = False
        for ident in self.trace_order:
            node = self.traces[ident]
            rule, raw = node['rule'], node['raw']
            if rule == 'CHART':
                _require(current_chart is None, 'quadratic trace has more than one initial chart')
                _require(node['basis'] == initial, 'CHART basis differs from input.change')
                _require(node['residual'] == _congruence(inp['A'], initial), 'initial CHART residual is not change^T A change')
                current_chart, residual = node['basis'], node['residual']
            elif rule == 'COORDINATE':
                _require(current_chart is not None and not seen_null, 'COORDINATE is outside the cancellation phase')
                _require(node['before'] == residual and node['basis_before'] == current_chart, 'COORDINATE is disconnected from the previous residual or basis')
                _require(all(residual[j][j] == 0 for j in active), 'coordinate proposal must address zero active diagonals')
                changes = [(i, j, node['transform'][i][j]) for i in range(n) for j in range(n)
                           if node['transform'][i][j] != int(i == j)]
                _require(len(changes) == 1, 'coordinate proposal must be one elementary shear')
                row, col, value = changes[0]
                _require(row in active and col in active and row > col and value == 1 and residual[row][col] != 0,
                         'coordinate shear does not expose an active nonzero off-diagonal coefficient')
                current_chart, residual = node['basis_after'], node['after']
            elif rule == 'REFINE':
                _require(current_chart is not None and not seen_null, 'REFINE is outside the quadratic cancellation phase')
                _require(node['sort'] == 'matrix' and 'pivot' in node and len(node['total']) == n,
                         'quadratic REFINE needs a full-size pivot, d and ell')
                pivot = node['pivot']
                oi = _int(raw.get('output_index'), 'REFINE.output_index', upper=n)
                chart = _mat(raw.get('chart'), 'REFINE.chart', n, n)
                original_ell = _vec(raw.get('original_ell'), 'REFINE.original_ell', n)
                _require(pivot in active and oi == output_index, 'quadratic REFINE repeats a pivot or has a missing output index')
                _require(node['total'] == residual and chart == current_chart, 'REFINE is disconnected from the previous quadratic residual or chart')
                _require(node['d'] == residual[pivot][pivot], 'square weight is not the chosen diagonal coefficient')
                _require(node['ell'] == [x / node['d'] for x in residual[pivot]], 'square coefficients do not cancel the chosen residual row')
                _require(_mul([original_ell], chart)[0] == node['ell'], 'square linear form does not transform back to the original input coordinates')
                _require(l[oi] == original_ell and d[oi] == node['d'], 'square trace is not bound to L and D at its output index')
                _require(all(x == 0 for x in node['remainder'][pivot]), 'square refinement failed to cancel its pivot row')
                residual = node['remainder']
                active.remove(pivot)
                actual_refinements.append(ident)
                output_index += 1
            elif rule == 'NULL_COORDINATE':
                _require(current_chart is not None and residual is not None and all(x == 0 for row in residual for x in row),
                         'NULL_COORDINATE requires a completely zero residual')
                seen_null = True
                coord, oi = node['coordinate'], node['output_index']
                _require(coord in active and oi == output_index and node['chart'] == current_chart,
                         'NULL_COORDINATE is repeated, disconnected, or has a missing output index')
                _require(d[oi] == 0 and l[oi] == node['original_ell'], 'null coordinate does not account for its zero D entry and L row')
                active.remove(coord)
                output_index += 1
        _require(current_chart is not None and residual is not None, 'quadratic trace omits its initial chart')
        _require(not active and output_index == n and all(x == 0 for row in residual for x in row),
                 'quadratic trace does not exhaust the residual and all coordinates')
        _require(actual_refinements == refinements, 'algebra.refinement_ids differs from the actual square trace')

    def system(self):
        inp, algebra = self.input, self.algebra
        n, m = inp['n'], len(inp['T'])
        pi = [_int(x, 'algebra.projection', upper=m) for x in _list(algebra.get('projection'), 'algebra.projection', n)]
        _require(pi == inp['projection'], 'system projection differs from input pi')
        operations = _list(algebra.get('operations'), 'algebra.operations', len(inp['edits']))
        expected_interaction_operations = []
        operation_names = set()
        results = []
        for operation in operations:
            operation = _dict(operation, 'system operation')
            name = _str(operation.get('name'), 'operation.name')
            _require(name in inp['edits'] and name not in operation_names, 'system operation missing, duplicated, or unknown')
            operation_names.add(name)
            edit = inp['edits'][name]
            expected_steps = [inp['S'].index(edit[s]) if s in edit else None for s in inp['S']]
            steps = _list(operation.get('steps'), 'operation.steps', n)
            for step in steps:
                if step is not None:
                    _int(step, 'operation.step', upper=n)
            _require(steps == expected_steps, 'system edit steps differ from the supplied partial operation')
            codes = [_int(x, 'operation.outcome_code', upper=m + 1) for x in _list(operation.get('outcome_codes'), 'operation.outcome_codes', n)]
            expected_codes = [m if j is None else pi[j] for j in steps]
            _require(codes == expected_codes, 'system tagged outcomes differ from pi after the edit')
            fibers = _list(operation.get('fibers'), 'operation.fibers', m)
            seen_targets = set()
            outcomes = {}
            result_fibers = []
            for fiber in fibers:
                fiber = _dict(fiber, 'operation fiber')
                target = _int(fiber.get('target'), 'fiber.target', upper=m)
                _require(target not in seen_targets, 'duplicated system fiber')
                seen_targets.add(target)
                selection = _vec(fiber.get('selection'), 'fiber.selection', n)
                _require(selection == [int(p != target) for p in pi], 'fiber selection is not the complement indicator of pi inverse')
                zf = self._node(fiber.get('zero_face_id'), 'ZERO_FACE')
                _require(zf['coefficients'] == selection, 'fiber ZERO_FACE is not bound to its selector')
                indices = zf['zero']
                groups = _list(fiber.get('groups'), 'fiber.groups')
                expected_group_codes = sorted({codes[i] for i in indices})
                _require(len(groups) == len(expected_group_codes), 'fiber outcome partition has the wrong number of groups')
                splits = _list(fiber.get('splits'), 'fiber.splits', len(groups))
                remainder = [Fraction(int(i in indices)) for i in range(n)]
                witnesses = []
                outcomes['t' + str(target)] = []
                for group, code, split in zip(groups, expected_group_codes, splits):
                    group = _dict(group, 'outcome group')
                    group_code = _int(group.get('code'), 'outcome group.code', upper=m + 1)
                    _require(group_code == code, 'fiber outcome codes must be exact and sorted')
                    members = _indices(group.get('members'), 'outcome group.members', n)
                    expected_members = [i for i in indices if codes[i] == code]
                    _require(members == expected_members, 'outcome group is not the exact fiber of the tagged operation')
                    witness = _int(group.get('witness'), 'outcome group.witness', upper=n)
                    _require(witness in members, 'outcome witness is outside its exact group')
                    split = _dict(split, 'fiber split')
                    part = [Fraction(int(i in members)) for i in range(n)]
                    next_remainder = [a - b for a, b in zip(remainder, part)]
                    ref = self._node(split.get('refine_id'), 'REFINE')
                    _require(ref['sort'] == 'vector' and ref['total'] == remainder and ref['part'] == part and ref['remainder'] == next_remainder, 'system REFINE is not the sequential indicator partition')
                    pid = split.get('plot_id')
                    self._bind_plot(pid, [[r, p] for r, p in zip(next_remainder, part)], 's')
                    # Both observations are required for every mark: the remainder
                    # and chosen part are nonnegative, hence no signed cancellation.
                    for i in range(n):
                        rsign = self._relation(pid, 's' + str(i), 0)
                        psign = self._relation(pid, 's' + str(i), 1)
                        _require(rsign in ('eq', 'gt') and psign in ('eq', 'gt'), 'indicator partition needs observed nonnegative parts and remainder')
                        _require((psign == 'gt') == (i in members), 'observed positive part must select exactly the outcome group')
                    remainder = next_remainder
                    node = 'bottom' if code == m else 't' + str(code)
                    outcomes['t' + str(target)].append({'node': node, 'witness': 's' + str(witness)})
                    witnesses.append(witness)
                _require(all(x == 0 for x in remainder), 'indicator partition leaves an uncovered remainder')
                if splits:
                    final_pid = splits[-1]['plot_id']
                    _require(all(self._relation(final_pid, 's' + str(i), 0) == 'eq' for i in range(n)), 'last remainder must be observed zero')
                result_fibers.append({'target': target, 'outcome_codes': expected_group_codes, 'witnesses': witnesses})
            _require(seen_targets == set(range(m)), 'system fibers must cover every target')
            expected_interaction_operations.append({'name': name, 'steps': {'s' + str(i): None if j is None else 's' + str(j) for i, j in enumerate(steps)}, 'outcomes': outcomes})
            results.append({'claim': name, 'verdict': 'exact', 'fibers': sorted(result_fibers, key=lambda f: f['target'])})
        self._system_views(inp)
        if n:
            interaction = _dict(self.bundle.get('interaction'), 'bundle.interaction')
            expected = {'source_view': 'source', 'target_view': 'target',
                        'projection': {'s' + str(i): 't' + str(p) for i, p in enumerate(pi)},
                        'operations': expected_interaction_operations,
                        'initial_source': 's0', 'initial_target': 't' + str(pi[0])}
            _require(interaction == expected, 'interactive scene differs from the exact source edits or target outcome witnesses')
        else:
            _require(self.bundle.get('interaction') is None, 'empty source has no initial interactive selection')
        return results

    def _system_views(self, inp):
        _require(set(self.views) == {'source', 'target'}, 'system needs exactly its bound source and target views')
        source, target = self.views['source'], self.views['target']
        expected_source = {'s' + str(i) for i in range(inp['n'])}
        expected_target = {'t' + str(i) for i in range(len(inp['T']))} | {'bottom'}
        _require(set(source['nodes']) == expected_source, 'source scene must show exactly the input source states')
        _require(set(target['nodes']) == expected_target, 'target scene must show exactly T and the disjoint disabled tag')
        _require(set(target['groups']) == {'targets'}, 'target scene has an unbound group')
        _require(set(source['groups']) == {'t' + str(i) for i in range(len(inp['T']))}, 'source scene groups must be the exact target fibers')
        for i, label in enumerate(inp['T']):
            gid = 't' + str(i)
            _require(source['groups'][gid]['label'] == 'π = ' + label, 'source fiber group label differs from target name')
            node = target['nodes'][gid]
            _require(node['label'] == label and node['group'] == 'targets', 'target node label or group differs from its target')
        for i, label in enumerate(inp['S']):
            node = source['nodes']['s' + str(i)]
            _require(node['label'] == label and node['group'] == 't' + str(inp['projection'][i]), 'source node label or fiber differs from input')
        bottom = target['nodes']['bottom']
        _require(bottom['label'] == 'disabled (no edit)' and bottom['group'] == 'targets', 'disabled node must be a distinct tagged outcome')

    def run(self):
        results = getattr(self, self.input['kind'])()
        _require(self.bound_plots == set(self.plots), 'certificate has an unbound plot')
        return {'valid': True, 'results': results, 'observations_checked': len(self.observed), 'trace_nodes_checked': len(self.traces)}


def check(data, bundle, observations):
    """Verify a certificate and complete elementary observations, or ValueError.

    A result is computed from observed signs together with exact identities.
    ``answer_labels`` are never read. All input numbers are parsed exactly.
    """
    try:
        return _Certificate(data, bundle, observations).run()
    except ValueError:
        raise
    except (KeyError, TypeError, IndexError, AttributeError, OverflowError, ZeroDivisionError, RecursionError) as exc:
        raise ValueError('malformed input or certificate: ' + str(exc)) from exc


def _no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key: ' + key)
        result[key] = value
    return result


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 3:
        print(json.dumps({'valid': False, 'error': 'usage: checker.py INPUT BUNDLE OBSERVATIONS'}))
        return 2
    try:
        values = [json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=_no_duplicate_keys) for path in args]
        report = check(*values)
    except (ValueError, OSError) as exc:
        print(json.dumps({'valid': False, 'error': str(exc)}, ensure_ascii=True))
        return 1
    print(json.dumps(report, sort_keys=True, ensure_ascii=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
