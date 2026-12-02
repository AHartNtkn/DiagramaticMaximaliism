#!/usr/bin/env python3
"""Exact, proof-producing refinement search. Python 3.10+, standard library.

The mathematical proposal functions at the bottom never draw. Engine supplies
the same residual construction, zero-face inference, coefficient quotient,
and geometric embedding to all callers. render.py never receives input data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path

if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)


VERSION = 'q54-refine-1'
RULES = ('REFINE', 'ZERO_FACE', 'QUOTIENT', 'EMBED')
_RATIONAL = re.compile(r'[+-]?[0-9]+(?:/[0-9]+)?\Z')


class SearchExhausted(ValueError):
    """The selected vocabulary cannot construct the requested derivation."""


def rational(x):
    if type(x) is int:
        return F(x)
    if type(x) is not str or _RATIONAL.fullmatch(x) is None:
        raise ValueError('Invalid rational: ' + repr(x))
    try:
        if '/' in x:
            a, b = x.split('/')
            den = int(b)
            if den <= 0:
                raise ValueError('Invalid rational: ' + repr(x))
            return F(int(a), den)
        return F(int(x))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError('Invalid rational: ' + repr(x)) from exc


def encode(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, (tuple, list)):
        return [encode(x) for x in value]
    if isinstance(value, dict):
        return {k: encode(v) for k, v in value.items()}
    return value


def digest(data):
    raw = json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
    return hashlib.sha256(raw.encode()).hexdigest()


def eye(n):
    return [[F(i == j) for j in range(n)] for i in range(n)]


def tr(a):
    return [list(r) for r in zip(*a)]


def mm(a, b):
    if not a:
        return []
    bt = tr(b)
    return [[sum((x*y for x, y in zip(r, c)), F(0)) for c in bt] for r in a]


def inverse(a):
    n = len(a)
    w = [list(a[i]) + eye(n)[i] for i in range(n)]
    for j in range(n):
        p = next((i for i in range(j, n) if w[i][j]), None)
        if p is None:
            raise ValueError('The change of variables must be invertible')
        w[j], w[p] = w[p], w[j]
        d = w[j][j]
        w[j] = [x / d for x in w[j]]
        for i in range(n):
            if i != j:
                q = w[i][j]
                w[i] = [x-q*y for x, y in zip(w[i], w[j])]
    return [r[n:] for r in w]


def outer(v, d=F(1)):
    return [[d*x*y for y in v] for x in v]


def congruence(a, c):
    return mm(tr(c), mm(a, c))


def subtract(a, b):
    if len(a) != len(b):
        raise ValueError('Mismatched coefficient dimensions')
    if a and isinstance(a[0], list):
        return [subtract(x, y) for x, y in zip(a, b)]
    return [x-y for x, y in zip(a, b)]


def scalar(a, s):
    if a and isinstance(a[0], list):
        return [scalar(r, s) for r in a]
    return [s*x for x in a]


def nonzero(a):
    return any(nonzero(x) if isinstance(x, list) else bool(x) for x in a)


def unique_names(value, field, allow_empty=False):
    if (not isinstance(value, list) or
        any(not isinstance(x, str) for x in value) or
        len(set(value)) != len(value) or (not allow_empty and not value)):
        raise ValueError(field + ' must be a list of distinct strings' +
                         ('' if allow_empty else ' and must be nonempty'))
    return value


def square_matrix(value, field):
    if not isinstance(value, list) or not value:
        raise ValueError(field + ' must have positive order')
    n = len(value)
    if any(not isinstance(r, list) or len(r) != n for r in value):
        raise ValueError(field + ' must be square')
    return [[rational(x) for x in r] for r in value]


class Engine:
    """Shared construction search and geometric lowering; no subject tags."""
    def __init__(self, disabled=()):
        bad = set(disabled)-set(RULES)
        if bad:
            raise ValueError('Unknown disabled rules: ' + ', '.join(sorted(bad)))
        self.available = set(RULES)-set(disabled)
        self.trace = []
        self.plots = []

    def node(self, rule, **fields):
        idx = 'n' + str(len(self.trace))
        item = dict(rule=rule, id=idx, **fields)
        self.trace.append(encode(item))
        return idx

    def require(self, name):
        if name not in self.available:
            raise SearchExhausted('No derivation: rule ' + name + ' is absent')

    def split_search(self, total, proposals, sort):
        """Choose a finite proposal by stated cost, construct its residual.

        A proposal is mathematical data: a coefficient array, a cost tuple,
        and a reason. All three subjects use this exact operation. It accepts
        signed refinements; a separate observed-sign rule supplies positivity.
        """
        proposals = list(proposals)
        if not proposals:
            raise SearchExhausted('No algebraic refinement candidate')
        proposals.sort(key=lambda p: tuple(p.get('cost', ())))
        self.node('SEARCH', candidates=[{
            'reason': p['reason'], 'cost': list(p.get('cost', ())),
            'part': p['part']} for p in proposals], chosen=0)
        self.require('REFINE')
        p = proposals[0]
        remainder = subtract(total, p['part'])
        idx = self.node('REFINE', sort=sort, total=total, part=p['part'],
                        remainder=remainder, reason=p['reason'],
                        **p.get('metadata', {}))
        return remainder, idx, p

    def zero_face(self, coefficients):
        self.require('ZERO_FACE')
        if any(x < 0 for x in coefficients):
            raise ValueError('ZERO_FACE needs nonnegative coefficients')
        zero = [i for i, x in enumerate(coefficients) if x == 0]
        positive = [i for i, x in enumerate(coefficients) if x > 0]
        idx = self.node('ZERO_FACE', coefficients=coefficients,
                        zero=zero, positive=positive)
        return idx, zero, positive

    def quotient(self, columns):
        self.require('QUOTIENT')
        index = {}
        for i, c in enumerate(columns):
            index.setdefault(tuple(c), []).append(i)
        groups = [{'coords': list(c), 'members': index[c]} for c in sorted(index)]
        idx = self.node('QUOTIENT', columns=columns, groups=groups)
        return groups, idx

    def plot(self, columns, members, axes, title, explanation, plot_id):
        groups, qid = self.quotient(columns)
        self.require('EMBED')
        ticks = [sorted({F(0)} | {c[j] for c in columns}) for j in range(len(axes))]
        marks = [{'id': plot_id+'-m'+str(i), 'coords': g['coords'],
                  'members': [members[j] for j in g['members']]}
                 for i, g in enumerate(groups)]
        plot = encode(dict(id=plot_id, title=title, axes=axes, marks=marks,
                           ticks=ticks, explanation=explanation, quotient_id=qid))
        self.plots.append(plot)
        self.node('EMBED', plot=plot_id, quotient=qid,
                  convention='rational rank on each axis, zero included')
        return plot_id


def base(data, engine, title):
    return dict(version=VERSION, kind=data['kind'], input_digest=digest(data),
                title=title, algebra={}, plots=engine.plots, trace=engine.trace,
                equations=[], views=[])


def finite(data, e):
    objects = unique_names(data.get('objects'), 'objects')
    n = len(objects)
    pred = data.get('predicates')
    queries = data.get('queries')
    if not isinstance(pred, dict) or not all(isinstance(k, str) for k in pred):
        raise ValueError('predicates must map names to Boolean lists')
    for name, values in pred.items():
        if (not isinstance(values, list) or len(values) != n or
            any(not isinstance(x, (bool, int)) or x not in (0, 1) for x in values)):
            raise ValueError('Invalid Boolean table for ' + name)
    if not isinstance(queries, list) or not queries:
        raise ValueError('queries must be a nonempty list')
    result = base(data, e, 'Finite predicates: generated nonnegative refinements')
    names = sorted(pred)
    signatures = {}
    for i in range(n):
        sig = tuple(int(pred[k][i]) for k in names)
        signatures.setdefault(sig, []).append(i)
    # This stable view depends only on the mathematical table, never a query.
    groups = []
    nodes = []
    for k, (sig, indices) in enumerate(signatures.items()):
        gid = 'sig'+str(k)
        label = ', '.join(name for name, v in zip(names, sig) if v) or 'No named predicates'
        groups.append({'id':gid, 'label':label})
        for i in indices:
            nodes.append({'id':'s'+str(i), 'label':objects[i], 'group':gid,
                          'meta':'; '.join(name+'='+str(int(pred[name][i])) for name in names)})
    result['views'] = [dict(id='source', title='Stable source states (all queries)',
                           groups=groups, nodes=nodes)]
    result['algebra']['queries'] = []
    for qi, q in enumerate(queries):
        if not isinstance(q, dict):
            raise ValueError('Each query is a dictionary')
        premises = unique_names(q.get('premises'), 'premises', True)
        conclusion = q.get('conclusion')
        if any(p not in pred for p in premises) or conclusion not in pred:
            raise ValueError('Unknown predicate in query')
        g = [F(sum(1-int(pred[p][i]) for p in premises)) for i in range(n)]
        h = [F(1-int(pred[conclusion][i])) for i in range(n)]
        e.node('SUM', terms=[[F(1-int(pred[p][i])) for i in range(n)] for p in premises],
               result=g, purpose='zero exactly when every premise is true')
        zf, premise_support, _ = e.zero_face(g)
        witness = next((i for i in premise_support if h[i] != 0), None)
        plans = []
        scales = [('unit', F(1))]
        # Generic rational domination proposal. Its primitive information is
        # a pair of coefficient vectors, not predicate or diagram syntax.
        if witness is None:
            ratios = [h[i]/g[i] for i in range(n) if g[i] > 0]
            tight = max(ratios, default=F(0))
            if tight > 0 and tight != 1:
                scales.append(('tight', tight))
        e.node('SCALE_CANDIDATES', candidates=[s for _, s in scales],
               ratios=[h[i]/g[i] for i in range(n) if g[i] > 0])
        for label, scale in scales:
            r, rid, _ = e.split_search(scalar(g, scale), [dict(part=h,
                reason='requested scalar as a distinguished refinement term', cost=(0,))], 'vector')
            pid = 'query'+str(qi)+'-'+label
            e.plot([[r[i], h[i]] for i in range(n)], ['s'+str(i) for i in range(n)],
                   ['R = '+str(scale)+' G − H', 'H = 1 − '+conclusion],
                   'Query '+str(qi+1)+': '+(' and '.join(premises) or 'true')+' ⇒ '+conclusion,
                   'Each mark groups objects with the same residual R and conclusion defect H. '
                   'An object at (−1, 1) satisfies every premise and fails the conclusion. '
                   'If this position is empty, the implication holds for all listed objects.', pid)
            plans.append(encode(dict(name=label, scale=scale, r=r, plot_id=pid,
                                      refine_id=rid, zero_face_id=zf)))
            result['equations'].append('Query '+str(qi+1)+': '+str(scale)+' G = H + R; '
                'G = '+(' + '.join('(1−'+p+')' for p in premises) or '0')+
                '; H = 1−'+conclusion+'.')
        result['algebra']['queries'].append(encode(dict(premises=premises,
            conclusion=conclusion, g=g, h=h, plans=plans, witness=witness)))
        if witness is not None:
            e.node('REALIZE_RAY', atom=witness, source=objects[witness],
                   reason='unit indicator of this source state')
    return result


def form_text(row, variables='x'):
    terms = []
    for j, c in enumerate(row):
        if c:
            terms.append(str(c)+'·'+variables+str(j+1))
    return ' + '.join(terms).replace('+ -', '− ') or '0'


def quadratic(data, e):
    a = square_matrix(data.get('A'), 'A')
    n = len(a)
    if a != tr(a):
        raise ValueError('A must be symmetric')
    c = square_matrix(data['change'], 'change') if 'change' in data else eye(n)
    if len(c) != n:
        raise ValueError('change must have the same order as A')
    inverse(c)
    residual = congruence(a, c)
    initial = [list(r) for r in c]
    e.node('CHART', basis=c, residual=residual,
           meaning='original x = basis times current z')
    active = list(range(n))
    rows = []
    ds = []
    refinements = []
    while nonzero(residual):
        if not any(residual[j][j] for j in active):
            pair = next(((i,j) for i in active for j in active if i < j and residual[i][j]), None)
            if pair is None:
                raise RuntimeError('A nonzero symmetric residual has a nonzero entry')
            i,j = pair
            change = eye(n)
            change[j][i] = F(1)
            new_residual = congruence(residual, change)
            new_c = mm(c, change)
            e.node('COORDINATE', before=residual, transform=change, after=new_residual,
                   basis_before=c, basis_after=new_c,
                   reason='zero-diagonal residual: add one active coordinate to another')
            c, residual = new_c, new_residual
        cinv = inverse(c)
        proposals = []
        for j in active:
            d = residual[j][j]
            if not d:
                continue
            ell = [v/d for v in residual[j]]
            original_ell = mm([ell], cinv)[0]
            cost = (sum(bool(v) for v in ell),
                    sum(abs(v.numerator).bit_length()+v.denominator.bit_length() for v in ell), j)
            proposals.append(dict(part=outer(ell, d), reason='cancel one coefficient row with one square',
                cost=cost, metadata=dict(pivot=j, d=d, ell=ell,
                    original_ell=original_ell, chart=c, output_index=len(ds))))
        remainder, rid, proposal = e.split_search(residual, proposals, 'matrix')
        m = proposal['metadata']
        if any(remainder[m['pivot']]):
            raise RuntimeError('Coefficient cancellation failed')
        ds.append(m['d'])
        rows.append(m['original_ell'])
        refinements.append(rid)
        active.remove(m['pivot'])
        residual = remainder
    cinv = inverse(c)
    for j in active:
        rows.append(cinv[j])
        ds.append(F(0))
        e.node('NULL_COORDINATE', chart=c, coordinate=j,
               original_ell=cinv[j], output_index=len(ds)-1)
    l = rows
    b = inverse(l)
    negative = next((i for i, d in enumerate(ds) if d < 0), None)
    zf, zero_indices, _ = e.zero_face(ds) if negative is None else (None, [], [])
    witness = [b[j][negative] for j in range(n)] if negative is not None else None
    kernel = [[b[j][i] for j in range(n)] for i in zero_indices] if negative is None else None
    if negative is not None:
        e.node('REALIZE_RAY', atom=negative, source=witness,
               reason='L x is the indicated unit coordinate, so its squared amplitudes form a unit ray')
    result = base(data, e, 'Quadratic form: generated square refinements')
    pid = e.plot([[d] for d in ds], ['y'+str(i) for i in range(n)], ['square coefficient d'],
                 'Coefficient rail after exact refinement',
                 'Every y_i² is nonnegative. A pin above zero contributes a nonnegative extent; '
                 'a pin on zero contributes nothing. A pin below zero has a realizable negative direction.',
                 'quadratic-coefficients')
    result['algebra'] = encode(dict(B=b, L=l, D=ds, plot_id=pid, zero_face_id=zf,
          negative_index=negative, witness=witness, kernel_basis=kernel,
          refinement_ids=refinements, initial_change=initial))
    result['equations'] = ['x = B y; y = L x; B L = L B = I; A = Lᵀ diag(d) L.']
    for i, row in enumerate(l):
        result['equations'].append('y'+str(i+1)+' = '+form_text(row)+'; d'+str(i+1)+' = '+str(ds[i])+'.')
    result['equations'].append('xᵀ A x = '+(' + '.join(str(d)+'·y'+str(i+1)+'²' for i,d in enumerate(ds)))+'.')
    if negative is None:
        positive = [i for i,d in enumerate(ds) if d > 0]
        result['equations'].append('Equality holds exactly when '+
            (' and '.join('y'+str(i+1)+' = 0' for i in positive) or 'x is any real vector')+'.')
        result['equations'].append('Kernel basis (columns of B at zero coefficients): '+
            (str(encode(kernel)) if kernel else 'empty; equality only at x = 0')+'.')
    else:
        result['equations'].append('The negative pin has the exact witness x = '+str(encode(witness))+
                                   '; xᵀ A x = '+str(ds[negative])+'.')
    result['views'] = [dict(id='coordinates', title='Retained coordinate distinctions',
        groups=[{'id':'square-terms','label':'Independent square amplitudes'}],
        nodes=[{'id':'y'+str(i),'label':'y'+str(i+1),'group':'square-terms',
                'meta':'('+form_text(row)+')², coefficient '+str(ds[i])}
               for i,row in enumerate(l)])]
    return result


def system(data, e):
    sources = unique_names(data.get('S'), 'S', True)
    targets = unique_names(data.get('T'), 'T', True)
    n, m = len(sources), len(targets)
    pi_labels = data.get('pi')
    edits = data.get('edits')
    if (not isinstance(pi_labels, list) or len(pi_labels) != n or
        any(not isinstance(t, str) or t not in targets for t in pi_labels)):
        raise ValueError('pi must give one target name per source')
    if set(pi_labels) != set(targets):
        raise ValueError('pi must be onto T')
    if not isinstance(edits, dict) or not edits or not all(isinstance(k, str) for k in edits):
        raise ValueError('edits must be a nonempty map of named partial operations')
    source_index = {s:i for i,s in enumerate(sources)}
    target_index = {t:i for i,t in enumerate(targets)}
    pi = [target_index[t] for t in pi_labels]
    for name, edit in edits.items():
        if (not isinstance(edit, dict) or any(s not in source_index or t not in source_index
                                             for s,t in edit.items())):
            raise ValueError('Invalid source/destination in edit '+name)
    result = base(data,e,'Finite maps: generated source and quotient edit views')
    result['algebra'] = dict(projection=pi, operations=[])
    result['views'] = [
        dict(id='source', title='Source: each distinct state',
             groups=[{'id':'t'+str(i),'label':'π = '+t} for i,t in enumerate(targets)],
             nodes=[{'id':'s'+str(i),'label':s,'group':'t'+str(pi[i]),
                     'meta':'π('+s+') = '+pi_labels[i]} for i,s in enumerate(sources)]),
        dict(id='target',title='Related view: exact alternatives',
             groups=[{'id':'targets','label':'Projected states and the separate disabled outcome'}],
             nodes=[{'id':'t'+str(i),'label':t,'group':'targets','meta':'projection fiber'}
                    for i,t in enumerate(targets)] +
                   [{'id':'bottom','label':'disabled (no edit)','group':'targets',
                     'meta':'Tagged outcome, never a member of T'}])]
    interaction = dict(source_view='source',target_view='target',
                       projection={'s'+str(i):'t'+str(t) for i,t in enumerate(pi)},
                       operations=[], initial_source='s0' if n else None,
                       initial_target='t'+str(pi[0]) if n else None)
    for oi,(name, edit) in enumerate(edits.items()):
        steps = [source_index[edit[s]] if s in edit else None for s in sources]
        outcomes = [pi[j] if j is not None else m for j in steps]
        e.node('TOTALIZE_COMPOSE', operation=name, steps=steps, projection=pi,
               outcomes=outcomes, disabled_tag=m,
               reason='apply the operation, then projection; undefined has a disjoint tag')
        operation = dict(name=name,steps=steps,outcome_codes=outcomes,fibers=[])
        iop = dict(name=name, steps={'s'+str(i):('s'+str(j) if j is not None else None)
                                    for i,j in enumerate(steps)},outcomes={})
        for t in range(m):
            selection = [F(p != t) for p in pi]
            zf, indices, _ = e.zero_face(selection)
            remaining = [F(i in indices) for i in range(n)]
            group_data = []
            splits = []
            choices = []
            # Candidate feature = equality to a value of a composed finite map.
            # Refine the current indicator by that candidate until it is zero.
            while nonzero(remaining):
                _, _, live = e.zero_face(remaining)
                candidate_codes = sorted({outcomes[i] for i in live})
                candidates = []
                for code in candidate_codes:
                    part = [remaining[i]*F(outcomes[i] == code) for i in range(n)]
                    candidates.append(dict(part=part,cost=(code,),
                        reason='intersection with an equality indicator of a finite-valued observable',
                        metadata=dict(feature_value=code)))
                remaining, rid, chosen = e.split_search(remaining,candidates,'vector')
                code = chosen['metadata']['feature_value']
                part = chosen['part']
                _, _, members = e.zero_face(part)
                group_data.append(dict(code=code,members=members,witness=members[0]))
                pid = 'operation'+str(oi)+'-fiber'+str(t)+'-part'+str(len(splits))
                label = targets[code] if code < m else 'disabled (tag)'
                e.plot([[remaining[i],part[i]] for i in range(n)],
                       ['s'+str(i) for i in range(n)],
                       ['remaining fiber indicator','selected outcome indicator'],
                       name+' at '+targets[t]+' / split '+label,
                       'Refining a fiber indicator partitions its source witnesses. '
                       'Only nonempty projected atom classes become outcomes; no interior point is an outcome.',pid)
                splits.append(dict(refine_id=rid,plot_id=pid))
                choices.append(dict(node='t'+str(code) if code < m else 'bottom',
                                    witness='s'+str(members[0])))
            operation['fibers'].append(encode(dict(target=t,selection=selection,
                  zero_face_id=zf,groups=group_data,splits=splits)))
            iop['outcomes']['t'+str(t)] = choices
        result['algebra']['operations'].append(operation)
        interaction['operations'].append(iop)
    if n:
        result['interaction'] = interaction
    result['equations'] = ['A target pin is a projection class. Distinct source pins remain distinct.',
        'An edit path starts at the selected source and ends at its exact successor.',
        'At a target, every displayed alternative has a source witness; selecting it reveals that witness.',
        'The disabled cross is a tagged outcome, not a target state and not an unchanged enabled edit.']
    return encode(result)


def compile_input(data, disabled=()):
    if not isinstance(data, dict):
        raise ValueError('Input must be a JSON dictionary')
    kind = data.get('kind')
    if kind not in ('finite','quadratic','system'):
        raise ValueError('kind must be finite, quadratic, or system')
    e = Engine(disabled)
    return {'finite':finite,'quadratic':quadratic,'system':system}[kind](data,e)


def observations(bundle):
    """Read only the geometry's rank positions, not a task or an answer."""
    out = []
    for plot in bundle['plots']:
        for mark in plot['marks']:
            for axis, coord in enumerate(mark['coords']):
                ticks = [rational(t) for t in plot['ticks'][axis]]
                rank, zero = ticks.index(rational(coord)), ticks.index(F(0))
                out.append(dict(plot=plot['id'],mark=mark['id'],axis=axis,
                                relation='lt' if rank < zero else 'gt' if rank > zero else 'eq'))
    return out


def write_artifacts(data, directory, disabled=()):
    from render import render_svg, render_html
    directory = Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    bundle = compile_input(data, disabled)
    obs = observations(bundle)
    for name,value in [('input.json',data),('construction.json',bundle),('observations.json',obs),
                       ('trace.json',bundle['trace'])]:
        (directory/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
    (directory/'diagram.svg').write_text(render_svg(bundle))
    (directory/'diagram.html').write_text(render_html(bundle))
    (directory/'evidence.svg').write_text(render_svg(bundle, evidence_only=True))
    return bundle,obs


def _no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key: ' + key)
        result[key] = value
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--disable',action='append',default=[],choices=RULES)
    args = p.parse_args(argv)
    try:
        data = json.loads(args.input.read_text(encoding='utf-8'), object_pairs_hook=_no_duplicate_keys)
        bundle, obs = write_artifacts(data,args.out,args.disable)
        print(json.dumps({'construction':str(args.out/'construction.json'),
                          'plots':len(bundle['plots']),'observations':len(obs)}))
    except (ValueError,TypeError,KeyError,OSError) as exc:
        print(json.dumps({'error':str(exc),'type':type(exc).__name__}))
        raise SystemExit(2)


if __name__ == '__main__':
    main()
