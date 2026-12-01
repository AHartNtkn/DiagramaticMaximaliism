"""Exact analysis of explicitly finite interfaces. Python standard library only."""
from collections import deque
from functools import lru_cache
from itertools import combinations
from fractions import Fraction
import json


def _demand(condition, message):
    if not condition:
        raise ValueError(message)


def reader_depth(answers, probes):
    """Optimal worst-case adaptive unit-call depth; None means unanswerable."""
    n = len(answers)
    _demand(n > 0, 'empty reader domain')
    _demand(all(len(p) == n for p in probes), 'probe length differs from domain')
    @lru_cache(None)
    def depth(indices):
        if len({_token(answers[i]) for i in indices}) == 1:
            return 0
        candidates = []
        for probe in probes:
            cells = {}
            for i in indices:
                cells.setdefault(_token(probe[i]), []).append(i)
            if len(cells) < 2:
                continue
            children = [depth(tuple(v)) for v in cells.values()]
            if all(v is not None for v in children):
                candidates.append(1 + max(children))
        return min(candidates) if candidates else None
    return depth(tuple(range(n)))


def analyze_protocol(model):
    states = model['states']
    _demand(isinstance(states, list) and len(states) > 0, 'nonempty state list required')
    ids = [s['id'] for s in states]
    _demand(all(isinstance(i, str) for i in ids), 'state ids must be strings')
    _demand(len(set(ids)) == len(ids), 'duplicate state id')
    by_id = dict(zip(ids, states))
    c = len(states[0]['cues'])
    for s in states:
        _demand(isinstance(s['semantic'], str), 'semantic id must be a string')
        _demand(type(s['burden']) is int and s['burden'] >= 0, 'burden must be natural')
        _demand(len(s['cues']) == c and all(type(x) is bool for x in s['cues']), 'Boolean cue vector required')
    adjacency = {i: [] for i in ids}
    for edge in model['moves']:
        _demand(len(edge) == 2 and all(i in by_id for i in edge), 'invalid move endpoints')
        a, b = edge
        _demand(by_id[a]['semantic'] == by_id[b]['semantic'], 'legal move changes semantics')
        adjacency[a].append(b)
    result = {}
    for s in states:
        start = s['id']
        parent = {start: None}
        todo = deque([start])
        while todo:
            a = todo.popleft()
            for b in adjacency[a]:
                if b not in parent:
                    parent[b] = a
                    todo.append(b)
        minimum = min(t['burden'] for t in states if t['semantic'] == s['semantic'])
        end = min(parent, key=lambda i: (by_id[i]['burden'], ids.index(i)))
        sector = by_id[end]['burden']
        path = [end]
        while parent[path[-1]] is not None:
            path.append(parent[path[-1]])
        result[start] = {'fiber_minimum': minimum, 'sector_minimum': sector,
                         'sector_gap': sector - minimum, 'removable_excess': s['burden'] - sector,
                         'path_to_minimum': list(reversed(path))}
    sensitive = []
    for edge in model['edits']:
        _demand(len(edge) == 2 and all(i in by_id for i in edge), 'invalid edit endpoints')
        a, b = edge
        sensitive.append(by_id[a]['semantic'] != by_id[b]['semantic'])
    _demand(model['target'] in by_id, 'unknown target')
    target = by_id[model['target']]
    positive = [j for j in range(c) if target['cues'][j]]
    wrong = [s for s in states if _token(s['answer']) != _token(target['answer'])]
    minimal = []
    for k in range(len(positive) + 1):
        for selected in combinations(positive, k):
            chosen = set(selected)
            if any(set(old) <= chosen for old in minimal):
                continue
            if all(any(not s['cues'][j] for j in selected) for s in wrong):
                minimal.append(list(selected))
    union = {j for selected in minimal for j in selected}
    warrant = []
    for j in range(c):
        if not target['cues'][j]:
            warrant.append('NotTrue')
        elif all(s['cues'][j] for s in states):
            warrant.append('Universal')
        elif j in union:
            warrant.append('Discriminative')
        else:
            warrant.append('Incidental')
    answers = [s['answer'] for s in states]
    scalar = model['scalar_probes']
    spatial = model['spatial_probes']
    return {'states': result, 'edits': sensitive, 'warrant': warrant,
            'minimal_certificates': minimal,
            'reader': {'scalar': reader_depth(answers, scalar),
                       'scalar_plus_spatial': reader_depth(answers, scalar + spatial)}}


def _candidate(c):
    costs = tuple(Fraction(x) for x in c['costs'])
    _demand(all(x >= 0 for x in costs), 'costs must be nonnegative')
    laws = frozenset(c['laws'])
    permutations = frozenset(tuple(p) for p in c['symmetries'])
    _demand(permutations, 'symmetry subgroup is empty')
    n = len(next(iter(permutations)))
    identity = tuple(range(n))
    _demand(identity in permutations, 'symmetry subgroup lacks identity')
    for p in permutations:
        _demand(len(p) == n and all(type(v) is int for v in p) and set(p) == set(range(n)), 'not a permutation')
        for q in permutations:
            _demand(tuple(p[q[i]] for i in range(n)) in permutations, 'symmetry set not a subgroup')
    return costs, laws, permutations


def pareto(candidates):
    _demand(candidates and len({c['id'] for c in candidates}) == len(candidates), 'candidate ids must be unique and nonempty')
    decoded = [_candidate(c) for c in candidates]
    _demand(len({len(x[0]) for x in decoded}) == 1, 'incompatible cost dimensions')
    _demand(len({len(next(iter(x[2]))) for x in decoded}) == 1, 'incompatible permutation actions')
    def dominates(a, b):
        ac, al, ag = a; bc, bl, bg = b
        weak = all(x <= y for x, y in zip(ac, bc)) and al >= bl and ag >= bg
        return weak and (ac != bc or al != bl or ag != bg)
    return [candidates[j]['id'] for j,b in enumerate(decoded)
            if not any(i != j and dominates(a,b) for i,a in enumerate(decoded))]


def incidence_readers(incidence, view_index=0):
    """All pointed (point,block) tasks; selectors expose numeric data, not IDs."""
    points=incidence['points'];blocks=incidence['blocks'];view=incidence['realizations'][view_index]
    coords={p:tuple(_qread(x) for x in view['points'][p]) for p in points}
    direct=[];star=[];answers=[];ids=[]
    width=max(len(b['points']) for b in blocks)
    for b in blocks:
        primitive=view['primitives'][b['id']]
        if primitive['kind']=='circle':
            coefficients=[_qread('1')]+[_qread(q) for q in primitive['equation']]
        else:
            a,z=[coords[p] for p in primitive['endpoints']]
            coefficients=[_qread('0'),_qsub(a[1],z[1]),_qsub(z[0],a[0]),_qsub(_qmul(a[0],z[1]),_qmul(z[0],a[1]))]
        endpoints=sorted(points.index(p) for p in b['points'])
        for i,p in enumerate(points):
            x,y=coords[p];q,a,c,d=coefficients
            geometric=_qevaluate(x,y,q,a,c,d)==_qread('0')
            truth=p in b['points']
            _demand(geometric==truth, 'geometric reader disagrees with incidence')
            direct.append([_qencode(x),_qencode(y)]+[_qencode(z) for z in coefficients])
            star.append([i]+endpoints+[None]*(width-len(endpoints)))
            answers.append(truth);ids.append(b['id']+':'+p)
    result=[]
    for name,rows in [('point_on_support',direct),('levi_marked_star_connectivity',star)]:
        outcomes=[]
        for row in rows:
            if name=='point_on_support':
                x,y,q,a,c,d=map(_qread,row)
                outcomes.append(_qevaluate(x,y,q,a,c,d)==_qread('0'))
            else:
                outcomes.append(row[0] in row[1:])
        _demand(outcomes==answers,'geometric primitive failed task')
        model={'states':[{'id':key,'semantic':key,'burden':0,'answer':answer,'cues':[answer]}
                         for key,answer in zip(ids,answers)],
               'moves':[],'edits':[],'scalar_probes':[list(c) for c in zip(*rows)],
               'spatial_probes':[outcomes],'target':ids[answers.index(True)]}
        result.append({'id':name,'model':model,'result':analyze_protocol(model),
                       'primitive':name,'selector_contract':'the chosen mark and chosen primitive/star are visibly highlighted; labels are opaque, not numeric probes'})
    return result


def _qread(v):
    return tuple(map(Fraction,v)) if isinstance(v,list) else (Fraction(v),Fraction(0))


def _qadd(x,y):
    return (x[0]+y[0],x[1]+y[1])


def _qsub(x,y):
    return (x[0]-y[0],x[1]-y[1])


def _qmul(x,y):
    return (x[0]*y[0]+3*x[1]*y[1],x[0]*y[1]+x[1]*y[0])


def _qencode(x):
    return str(x[0]) if x[1]==0 else [str(x[0]),str(x[1])]


def _qevaluate(x,y,q,a,b,c):
    return _qadd(_qadd(_qmul(q,_qadd(_qmul(x,x),_qmul(y,y))),_qmul(a,x)),_qadd(_qmul(b,y),c))


def _token(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)
