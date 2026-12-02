#!/usr/bin/env python3
"""Exact geometric grammar kernel; copied into the two standalone executables."""
import argparse
import hashlib
import itertools
import json
import math
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import sys

POLICY = 'q101.frozen-grammar/1'

class Rejected(ValueError):
    pass

def need(ok, message):
    if not ok:
        raise Rejected(message)

def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)

def sha(x):
    return hashlib.sha256(canon(x).encode()).hexdigest()

def pairs_unique(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, 'duplicate JSON key')
        out[k] = v
    return out

def bad_number(x):
    raise Rejected('noninteger JSON number')

def read_json(path):
    with open(path, encoding='utf-8') as stream:
        return json.load(stream, object_pairs_hook=pairs_unique,
                         parse_float=bad_number, parse_constant=bad_number)

def opaque_label(x):
    return type(x) is str and bool(x) and all(not 0xD800 <= ord(c) <= 0xDFFF for c in x)

def integer(x, lo, hi=None):
    return type(x) is int and lo <= x and (hi is None or x <= hi)

def address(xs, n):
    ans = 0
    for x in xs:
        ans = ans*n+x
    return ans

def decode_address(a, k, n):
    ans = [0]*k
    for i in range(k-1, -1, -1):
        ans[i] = a % n
        a //= n
    return tuple(ans)

def term_symbols(t):
    if t[0] == 'v':
        return set()
    ans = {t[1]}
    for q in t[2:]:
        ans.update(term_symbols(q))
    return ans

def source_eval(t, assignment, operations, n):
    if t[0] == 'v':
        return assignment[t[1]]
    op = operations[t[1]]
    args = [source_eval(q, assignment, operations, n) for q in t[2:]]
    return op['table'][address(args, n)]

def validate_source(s):
    need(type(s) is dict and set(s) == {'schema','elements','operations','relations','equations'},
         'source fields must be exactly schema/elements/operations/relations/equations')
    need(s['schema'] == 'q101.spec/1', 'wrong source schema')
    need(type(s['elements']) is list and len(s['elements']) >= 2, 'at least two elements required')
    need(all(opaque_label(v) for v in s['elements']), 'invalid element label')
    need(len(set(s['elements'])) == len(s['elements']), 'duplicate element label')
    n = len(s['elements'])
    names = set()
    for key in ('operations','relations'):
        need(type(s[key]) is list, 'signature must be arrays')
        for o in s[key]:
            need(type(o) is dict and set(o) == {'symbol','arity','table'}, 'invalid signature record')
            need(opaque_label(o['symbol']) and o['symbol'] not in names,
                 'invalid or duplicate symbol')
            names.add(o['symbol'])
            need(integer(o['arity'], 0 if key == 'operations' else 1, 2 if key == 'operations' else 3),
                 'arity outside declared grammar')
            need(type(o['table']) is list and len(o['table']) == n**o['arity'], 'wrong table length')
            need(all(integer(v,0,n-1 if key == 'operations' else 1) for v in o['table']), 'invalid table value')
    ops = {o['symbol']:o for o in s['operations']}
    need(type(s['equations']) is list, 'equations must be array')
    def checkterm(t, variables, depth=0):
        need(type(t) is list and 2 <= len(t) <= 4 and depth <= 8, 'malformed or overdeep term')
        if t[0] == 'v':
            need(len(t) == 2 and integer(t[1],0,variables-1), 'invalid variable')
            return 1
        need(t[0] == 'op' and type(t[1]) is str and t[1] in ops, 'unknown operation in term')
        need(len(t) == ops[t[1]]['arity']+2, 'term arity mismatch')
        return 1+sum(checkterm(q,variables,depth+1) for q in t[2:])
    for eq in s['equations']:
        need(type(eq) is dict and set(eq) == {'variables','left','right'}, 'invalid equation fields')
        need(integer(eq['variables'],1,4), 'equations allow one through four variables')
        need(checkterm(eq['left'],eq['variables'])+checkterm(eq['right'],eq['variables']) <= 128,
             'equation exceeds 128 term nodes')
        for xs in itertools.product(range(n),repeat=eq['variables']):
            need(source_eval(eq['left'],xs,ops,n) == source_eval(eq['right'],xs,ops,n),
                 'equation is false in supplied finite algebra')
    return n

def essential_positions(decl, n):
    """Input positions on which this finite table genuinely depends."""
    k=decl['arity']
    required=[]
    for position in range(k):
        step=n**(k-position-1)
        if any(decl['table'][a] != decl['table'][a+(v-(a//step)%n)*step]
               for a in range(n**k) for v in range(n)):
            required.append(position)
    return tuple(required)

def program_dependencies(desc,d,arity):
    kind=desc['kind']
    if kind in ('const','truth'):
        return set()
    if kind == 'arg':
        return {desc['index']}
    if kind in ('aff','iso'):
        return {j//d for row in desc['matrix'] for j,c in enumerate(row) if c}
    if kind == 'linear':
        return {j//d for j,c in enumerate(desc['coefficients']) if c}
    if kind == 'word':
        return {i for i,sign in desc['letters']}
    return set(range(arity))

def rank(rows, width=None):
    if not rows:
        return 0
    w = len(rows[0]) if width is None else width
    a = [[Fraction(x) for x in r] for r in rows]
    k = 0
    for j in range(w):
        p = next((i for i in range(k,len(a)) if a[i][j]), None)
        if p is None:
            continue
        a[k],a[p] = a[p],a[k]
        c = a[k][j]
        a[k] = [v/c for v in a[k]]
        for i in range(k+1,len(a)):
            c = a[i][j]
            if c:
                a[i] = [v-c*u for v,u in zip(a[i],a[k])]
        k += 1
        if k == len(a):
            break
    return k

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def line(v, prime=0):
    if prime:
        w = [int(x)%prime for x in v]
        j = next((i for i,x in enumerate(w) if x),None)
        if j is None:
            return None
        inv = pow(w[j],-1,prime)
        return tuple((x*inv)%prime for x in w)
    w = [Fraction(x) for x in v]
    j = next((i for i,x in enumerate(w) if x),None)
    if j is None:
        return None
    return tuple(x/w[j] for x in w)

def perm_product(a,b):
    return tuple(a[b[i]] for i in range(len(a)))

def perm_inverse(a):
    out = [0]*len(a)
    for i,j in enumerate(a):
        out[j] = i
    return tuple(out)

@lru_cache(maxsize=None)
def profiles():
    ps = []
    def add(f,d,m,prime=0):
        key = f+':'+str(d)+':'+str(m)
        if prime:
            key += ':'+str(prime)
        ps.append({'key':key,'family':f,'dimension':d,'alphabet':m,'prime':prime})
    for f in ('affine','euclidean','order','mixed'):
        for d in range(1,4 if f == 'euclidean' else 3):
            for m in (2,3):
                add(f,d,m)
    add('order',1,4)
    add('order',2,4)
    add('order',3,2)
    for m in (2,3):
        add('permutation',m,m)
    for d in (2,3):
        add('householder',d,3)
        add('projective_q',d,3)
        for p in (2,3):
            add('projective_fp',d,p,p)
    return tuple(ps)

def profile_by_key(key):
    for p in profiles():
        if p['key'] == key:
            return p
    raise Rejected('unknown profile')

@lru_cache(maxsize=None)
def points_for(key):
    p = profile_by_key(key)
    f,d,m = p['family'],p['dimension'],p['alphabet']
    if f == 'permutation':
        return tuple(itertools.permutations(range(d)))
    if f in ('householder','projective_q','projective_fp'):
        prime = p['prime']
        grid = range(prime) if prime else (-1,0,1)
        return tuple(sorted({line(v,prime) for v in itertools.product(grid,repeat=d) if any(v)}))
    grid = (0,1) if m == 2 else ((-1,0,1) if m == 3 else (0,1,2,3))
    return tuple(itertools.product(grid,repeat=d))

def eval_op(desc, args, p):
    kind = desc['kind']
    if kind == 'arg':
        return args[desc['index']]
    if kind == 'const':
        return tuple(desc['value'])
    if kind in ('aff','iso'):
        flat = tuple(x for a in args for x in a)
        return tuple(dot(row,flat)+b for row,b in zip(desc['matrix'],desc['offset']))
    if kind == 'min':
        return tuple(min(a,b) for a,b in zip(args[0],args[1]))
    if kind == 'max':
        return tuple(max(a,b) for a,b in zip(args[0],args[1]))
    if kind == 'mix':
        agg = tuple((max if j else min)(a,b) for j,a,b in zip(desc['joins'],args[0],args[1]))
        center = 1 if p['alphabet'] == 2 else 0
        return tuple(v if sign == 0 else (agg[v] if sign == 1 else center-agg[v])
                     for sign,v in desc['rows'])
    if kind == 'word':
        out = tuple(range(p['dimension']))
        for i,sign in desc['letters']:
            a = args[i] if sign == 1 else perm_inverse(args[i])
            out = perm_product(out,a)
        return out
    if kind == 'act':
        return perm_product(tuple(desc['left']),perm_product(args[0],tuple(desc['right'])))
    if kind == 'reflect':
        a,b = (args[1],args[0]) if desc.get('reverse',False) else (args[0],args[1])
        return line(tuple(dot(a,a)*y-2*dot(a,b)*x for x,y in zip(a,b)))
    raise Rejected('unknown primitive operation')

def arithmetic(desc):
    kind = desc['kind']
    if kind == 'aff':
        return sum(max(0,sum(x != 0 for x in row)-1)+sum(x < 0 for x in row)+(b != 0)
                   for row,b in zip(desc['matrix'],desc['offset']))
    if kind == 'mix':
        return sum(sign == -1 for sign,v in desc['rows'])
    return 0

@lru_cache(maxsize=None)
def operation_programs(key, arity, required=()):
    p = profile_by_key(key)
    f,d,m = p['family'],p['dimension'],p['alphabet']
    pts = points_for(key)
    ds = []
    for i in range(arity):
        ds.append({'kind':'arg','index':i})
    # Constants are fixed geometric parameters, never source indices.
    for v in pts:
        ds.append({'kind':'const','value':[int(x) for x in v]})
    if f == 'affine' and arity:
        width = arity*d
        rows = []
        for c in itertools.product((-1,0,1),repeat=width):
            if sum(x != 0 for x in c) <= 2:
                for b in (-1,0,1):
                    rows.append((c,b))
        for choices in itertools.product(rows,repeat=d):
            ds.append({'kind':'aff','matrix':[list(x[0]) for x in choices],
                       'offset':[x[1] for x in choices]})
    if f == 'euclidean' and arity == 1:
        center = 1 if m == 2 else 0
        for perm in itertools.permutations(range(d)):
            for signs in itertools.product((-1,1),repeat=d):
                ds.append({'kind':'iso','matrix':[[signs[i] if j == perm[i] else 0 for j in range(d)] for i in range(d)],
                           'offset':[center if s == -1 else 0 for s in signs]})
    if f == 'order' and arity == 2:
        ds.extend([{'kind':'min'},{'kind':'max'}])
    if f == 'mixed':
        grid = (0,1) if m == 2 else (-1,0,1)
        if arity == 1:
            choices = [(0,c) for c in grid]+[(s,i) for s in (-1,1) for i in range(d)]
            center = 1 if m == 2 else 0
            for rs in itertools.product(choices,repeat=d):
                ds.append({'kind':'aff','matrix':[[s if j == v else 0 for j in range(d)] if s else [0]*d for s,v in rs],
                           'offset':[v if s == 0 else (center if s == -1 else 0) for s,v in rs]})
        if arity == 2:
            choices = [(0,c) for c in grid]+[(s,i) for s in (-1,1) for i in range(d)]
            for joins in itertools.product((0,1),repeat=d):
                for rs in itertools.product(choices,repeat=d):
                    ds.append({'kind':'mix','joins':list(joins),'rows':[list(r) for r in rs]})
    if f == 'permutation':
        if arity:
            letters = tuple(itertools.product(range(arity),(-1,1)))
            for length in range(1,4):
                for word in itertools.product(letters,repeat=length):
                    ds.append({'kind':'word','letters':[list(x) for x in word]})
        if arity == 1:
            identity = list(range(d))
            for a in pts:
                ds.append({'kind':'act','left':list(a),'right':identity})
                ds.append({'kind':'act','left':identity,'right':list(a)})
    if f == 'householder' and arity == 2:
        ds.extend([{'kind':'reflect','reverse':False},{'kind':'reflect','reverse':True}])
    # A syntax-independent representative is selected for identical ambient functions.
    # On affine reservoirs equality determines an affine function; other finite
    # ambients are enumerated in full. The two rational-line primitives are distinct.
    index = {v:i for i,v in enumerate(pts)}
    argtuples = tuple(itertools.product(pts,repeat=arity))
    best = {}
    for desc in ds:
        if not set(required) <= program_dependencies(desc,d,arity):
            continue
        table = tuple(index.get(eval_op(desc,args,p),-1) for args in argtuples)
        identity_key = table
        if f == 'affine':
            if desc['kind'] == 'aff':
                identity_key = tuple(tuple(r)+ (b,) for r,b in zip(desc['matrix'],desc['offset']))
            elif desc['kind'] == 'const':
                identity_key = tuple((0,)*(arity*d)+(x,) for x in desc['value'])
            else:
                identity_key = tuple(tuple(int(j == desc['index']*d+i) for j in range(arity*d))+(0,) for i in range(d))
        if f in ('householder','projective_q'):
            identity_key = canon(desc)
        score = (arithmetic(desc),len(canon(desc)),canon(desc))
        old = best.get(identity_key)
        if old is None or score < old[0]:
            best[identity_key] = (score,desc,table)
    return tuple((v[1],v[2],v[0][0]) for v in sorted(best.values(),key=lambda t:t[0]))

def determinant3(rows):
    a,b,c = rows
    return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])

def eval_relation(desc,args,p):
    kind = desc['kind']
    if kind == 'truth':
        return desc['value'] == 1
    if kind == 'eq':
        return args[0] == args[1]
    if kind == 'le':
        return all(a <= b for a,b in zip(args[0],args[1]))
    if kind == 'linear':
        flat = tuple(x for a in args for x in a)
        value = dot(desc['coefficients'],flat)+desc['offset']
        return value == 0 if desc['comparison'] == 'eq' else value <= 0
    if kind == 'orthogonal':
        return dot(args[0],args[1]) == 0
    if kind == 'equidistant':
        a,b,c = args
        return sum((x-y)**2 for x,y in zip(a,b)) == sum((y-z)**2 for y,z in zip(b,c))
    if kind == 'collinear':
        if p['family'] in ('affine','euclidean','order','mixed'):
            a,b,c = args
            return rank([[x-y for x,y in zip(b,a)],[x-y for x,y in zip(c,a)]]) <= 1
        if p['dimension'] == 2:
            return True
        det = determinant3(args)
        return det % p['prime'] == 0 if p['prime'] else det == 0
    if kind == 'commutes':
        return perm_product(args[0],args[1]) == perm_product(args[1],args[0])
    raise Rejected('unknown relation primitive')

@lru_cache(maxsize=None)
def relation_programs(key, arity, required=()):
    p = profile_by_key(key)
    f,d = p['family'],p['dimension']
    ds = [{'kind':'truth','value':0},{'kind':'truth','value':1}]
    if arity == 2:
        ds.append({'kind':'eq'})
        if f in ('affine','euclidean','order','mixed'):
            ds.append({'kind':'le'})
        if f in ('euclidean','householder','projective_q'):
            ds.append({'kind':'orthogonal'})
        if f == 'permutation':
            ds.append({'kind':'commutes'})
    if arity == 3:
        if f != 'permutation':
            ds.append({'kind':'collinear'})
        if f == 'euclidean':
            ds.append({'kind':'equidistant'})
    if f in ('affine','euclidean','order','mixed'):
        width = arity*d
        for coeff in itertools.product((-1,0,1),repeat=width):
            if 1 <= sum(x != 0 for x in coeff) <= 2:
                for b in (-1,0,1):
                    for cmp in ('eq','le'):
                        ds.append({'kind':'linear','coefficients':list(coeff),'offset':b,'comparison':cmp})
    pts = points_for(key)
    xs = tuple(itertools.product(pts,repeat=arity))
    best = {}
    for desc in ds:
        if not set(required) <= program_dependencies(desc,d,arity):
            continue
        table = tuple(int(eval_relation(desc,a,p)) for a in xs)
        score = (len(canon(desc)),canon(desc))
        old = best.get(table)
        if old is None or score < old[0]:
            best[table] = (score,desc)
    return tuple((v[1],t) for t,v in sorted(best.items(),key=lambda kv:kv[1][0]))

def affine_normal_term(t,variables,d,ops):
    width = variables*d+1
    if t[0] == 'v':
        return [[int(j == t[1]*d+i) for j in range(width)] for i in range(d)]
    desc = ops[t[1]]
    args = [affine_normal_term(q,variables,d,ops) for q in t[2:]]
    if desc['kind'] == 'arg':
        return args[desc['index']]
    if desc['kind'] == 'const':
        return [[0]*(width-1)+[x] for x in desc['value']]
    need(desc['kind'] in ('aff','iso'), 'non-affine term in affine normalizer')
    flat = [r for a in args for r in a]
    out = []
    for row,b in zip(desc['matrix'],desc['offset']):
        r = [sum(c*v[j] for c,v in zip(row,flat)) for j in range(width)]
        r[-1] += b
        out.append(r)
    return out

def native_eval(t,assignment,ops,p):
    if t[0] == 'v':
        return assignment[t[1]]
    return eval_op(ops[t[1]],[native_eval(q,assignment,ops,p) for q in t[2:]],p)

@lru_cache(maxsize=32768)
def absorbs_cached(key, descriptions, eqtext):
    p = profile_by_key(key)
    ops = json.loads(descriptions)
    eq = json.loads(eqtext)
    if p['family'] in ('affine','euclidean'):
        return affine_normal_term(eq['left'],eq['variables'],p['dimension'],ops) == affine_normal_term(eq['right'],eq['variables'],p['dimension'],ops)
    if p['family'] in ('householder','projective_q'):
        ds = {}
        # The polynomial helper takes only H_first(second); reverse is
        # eliminated by swapping the two translated subterms.
        for symbol,desc in ops.items():
            ds[symbol] = dict(desc)
            if desc['kind'] == 'reflect':
                ds[symbol] = {'kind':'reflect'}
        def translated(t):
            if t[0] == 'v':
                return t
            args = [translated(q) for q in t[2:]]
            if ops[t[1]].get('reverse',False):
                args.reverse()
            return ['op',t[1]]+args
        return polynomial_line_equation(p['dimension'],ds,translated(eq['left']),translated(eq['right']),eq['variables'])
    for xs in itertools.product(points_for(key),repeat=eq['variables']):
        if native_eval(eq['left'],xs,ops,p) != native_eval(eq['right'],xs,ops,p):
            return False
    return True

def absorbs(key,ops,eq):
    used = term_symbols(eq['left'])|term_symbols(eq['right'])
    return absorbs_cached(key,canon({s:ops[s] for s in sorted(used)}),canon(eq))

def indicator_bank(points):
    """Reject a complete bank of distinct scalar ports isolating all n states.
    A port isolates a if an affine scalar rescaling gives delta_a on the image.
    Two-state ordinary scalar coordinates remain admissible: n ports are needed.
    """
    n = len(points)
    d = len(points[0])
    if d < n:
        return False
    choices = []
    for j in range(d):
        col = [v[j] for v in points]
        distinguished = []
        for a in range(n):
            others = {col[b] for b in range(n) if b != a}
            if len(others) == 1 and col[a] not in others:
                distinguished.append(a)
        choices.append(distinguished)
    reachable = {0}
    for qs in choices:
        reachable |= {mask | (1 << a) for mask in tuple(reachable) for a in qs if not mask & (1 << a)}
    return (1 << n)-1 in reachable

def admissible_embedding(p,embedding):
    pts = [points_for(p['key'])[i] for i in embedding]
    n = len(pts)
    if len(set(embedding)) != n:
        return False
    if p['family'] in ('affine','order','mixed') and p['dimension'] >= n:
        return False
    if p['family'] in ('affine','euclidean','order','mixed') and indicator_bank(pts):
        return False
    return True

def cost(p,ops):
    return [p['dimension'],p['alphabet'],sum(arithmetic(q) for q in ops),2 if p['family'] == 'mixed' else 1]

def dominates(a,b):
    return all(x <= y for x,y in zip(a,b)) and any(x < y for x,y in zip(a,b))

def frontier(ps):
    valid = [p for p in ps if p['status'] == 'realized']
    return sorted(p['key'] for p in valid if not any(dominates(q['cost'],p['cost']) for q in valid))

def prepared(s,p):
    key = p['key']
    opdata = []
    for o in s['operations']:
        one = []
        local = [eq for eq in s['equations'] if (term_symbols(eq['left'])|term_symbols(eq['right'])) <= {o['symbol']}]
        for desc,tab,c in operation_programs(key,o['arity'],essential_positions(o,len(s['elements']))):
            if all(absorbs(key,{o['symbol']:desc},eq) for eq in local):
                one.append((desc,tab,c))
        opdata.append(one)
    reldata = [list(relation_programs(key,r['arity'],essential_positions(r,len(s['elements'])))) for r in s['relations']]
    return opdata,reldata

def facts(s):
    n = len(s['elements'])
    fs = []
    for i,o in enumerate(s['operations']):
        for a,value in enumerate(o['table']):
            args = decode_address(a,o['arity'],n)
            fs.append(('o',i,args,value, frozenset(args+(value,))))
    for i,r in enumerate(s['relations']):
        for a,value in enumerate(r['table']):
            args = decode_address(a,r['arity'],n)
            fs.append(('r',i,args,value,frozenset(args)))
    return fs

# Engine search: source-variable degree ordering and bitset propagation.

# Checker search: independent fixed-order backtracking with direct program-index
# lists, checking all currently decided facts. No engine search or bitset oracle.
def checker_find(s,p,opdata,reldata,budget):
    n = len(s['elements'])
    N = len(points_for(p['key']))
    if n > N or any(not g for g in opdata+reldata):
        return None
    if p['family'] in ('affine','order','mixed') and p['dimension'] >= n:
        return None
    fs = facts(s)
    relevant = [[] for _ in range(n)]
    for f in fs:
        relevant[max(f[4])].append(f)
    assigned = []
    groups = opdata+reldata
    def visit(available):
        lower = sum(min(opdata[i][j][2] for j in available[i]) for i in range(len(opdata)))
        if lower > budget:
            return False
        depth = len(assigned)
        if depth == n:
            if not admissible_embedding(p,assigned):
                return False
            for choice in itertools.product(*available[:len(opdata)]):
                ds = [opdata[i][j][0] for i,j in enumerate(choice)]
                if sum(arithmetic(q) for q in ds) != budget:
                    continue
                named = {o['symbol']:d for o,d in zip(s['operations'],ds)}
                if all(absorbs(p['key'],named,e) for e in s['equations']):
                    return True
            return False
        for v in range(N):
            if v in assigned:
                continue
            assigned.append(v)
            nxt = [list(g) for g in available]
            for typ,i,args,value,unused in relevant[depth]:
                slot = i if typ == 'o' else len(opdata)+i
                at = address([assigned[x] for x in args],N)
                wanted = assigned[value] if typ == 'o' else value
                nxt[slot] = [j for j in nxt[slot] if groups[slot][j][1][at] == wanted]
                if not nxt[slot]:
                    break
            if all(nxt) and visit(nxt):
                assigned.pop()
                return True
            assigned.pop()
        return False
    return visit([list(range(len(g))) for g in groups])

def maximum_cost(opdata):
    return sum(max(q[2] for q in g) for g in opdata) if all(opdata) else 0


def verify_witness(s,p,record):
    need(set(record) == {'key','family','status','cost','witness','absorbed'},'unexpected realized-profile fields')
    w = record['witness']
    wkeys = {'embedding','operations','relations'} | ({'gram'} if p['family'] in ('euclidean','householder') else set())
    need(type(w) is dict and set(w) == wkeys,'bad witness fields')
    pts = points_for(p['key'])
    n,N = len(s['elements']),len(pts)
    e = w['embedding']
    need(type(e) is list and len(e) == n and all(integer(x,0,N-1) for x in e),'invalid coordinate indices')
    need(admissible_embedding(p,e),'collision or forbidden indicator bank/width')
    if 'gram' in w:
        chosen = [pts[i] for i in e]
        expected_gram = [[[Fraction(dot(a,b)).numerator,Fraction(dot(a,b)).denominator] for b in chosen] for a in chosen]
        need(canon(w['gram']) == canon(expected_gram),'false Gram matrix or rational factorization')
    need(type(w['operations']) is list and len(w['operations']) == len(s['operations']), 'dropped operations')
    need(type(w['relations']) is list and len(w['relations']) == len(s['relations']), 'dropped relations')
    for source,desc in zip(s['operations'],w['operations']):
        allowed = {canon(q[0]) for q in operation_programs(p['key'],source['arity'],essential_positions(source,n))}
        need(canon(desc) in allowed,'operation outside frozen semantic grammar')
        for a,want in enumerate(source['table']):
            args = [pts[e[x]] for x in decode_address(a,source['arity'],n)]
            need(eval_op(desc,args,p) == pts[e[want]],'operation preservation failure')
    for source,desc in zip(s['relations'],w['relations']):
        allowed = {canon(q[0]) for q in relation_programs(p['key'],source['arity'],essential_positions(source,n))}
        need(canon(desc) in allowed,'relation outside frozen grammar')
        for a,want in enumerate(source['table']):
            args = [pts[e[x]] for x in decode_address(a,source['arity'],n)]
            need(int(eval_relation(desc,args,p)) == want,'relation truth/reflection failure')
    named = {o['symbol']:d for o,d in zip(s['operations'],w['operations'])}
    for eq in s['equations']:
        need(absorbs(p['key'],named,eq),'equation does not hold on full ambient domain')
    need(canon(record['absorbed']) == canon(list(range(len(s['equations'])))),'dropped or forged absorbed laws')
    need(canon(record['cost']) == canon(cost(p,w['operations'])),'forged cost vector')

def verify(s,c):
    validate_source(s)
    need(type(c) is dict and set(c) == {'schema','source_sha256','policy','universal_affine','profiles','frontier'},'invalid certificate fields')
    need(c['schema'] == 'q101.certificate/1' and c['policy'] == POLICY,'wrong certificate schema/policy')
    need(c['source_sha256'] == sha(s),'source hash mismatch')
    verify_affine(s,c['universal_affine'])
    need(type(c['profiles']) is list and len(c['profiles']) == len(profiles()),'dropped/added profiles')
    for p,r in zip(profiles(),c['profiles']):
        need(type(r) is dict and r.get('key') == p['key'] and r.get('family') == p['family'], 'profile identity/order mismatch')
        if p['family'] in ('affine','euclidean') and c['universal_affine']['collapse_pairs']:
            need(canon(r) == canon({'key':p['key'],'family':p['family'],'status':'impossible',
                        'obstruction':{'kind':'universal-affine-collapse','pair':c['universal_affine']['collapse_pairs'][0]}}),
                 'false or missing universal affine-collapse obstruction')
            continue
        opdata,reldata = prepared(s,p)
        if r.get('status') == 'realized':
            verify_witness(s,p,r)
            for b in range(r['cost'][2]):
                need(not checker_find(s,p,opdata,reldata,b),'nonminimal profile arithmetic cost')
        else:
            need(r.get('status') == 'impossible' and set(r) == {'key','family','status','obstruction'},'invalid eliminated-profile fields')
            expected = {'kind':'exhausted-frozen-grammar','scope':POLICY,
                        'operation_candidates':[len(g) for g in opdata],
                        'relation_candidates':[len(g) for g in reldata]}
            need(canon(r['obstruction']) == canon(expected),'invalid grammar-exhaustion certificate')
            for b in range(maximum_cost(opdata)+1):
                need(not checker_find(s,p,opdata,reldata,b),'false impossibility claim')
    need(c['frontier'] == frontier(c['profiles']),'tampered or incomplete Pareto frontier')
    return {'valid':True,'policy':POLICY,'profiles':len(profiles()),'frontier':c['frontier']}

"""Exact universal equations for rational normal-line reflection programs.

The public function has no dependency on another source file. It uses
integer sparse polynomials, not numerical samples. Its successful result
means equality for every assignment of nonzero rational variable vectors.
"""

from fractions import Fraction
from functools import lru_cache
from math import gcd


def _hp_integer(value, label, lower=0):
    if type(value) is not int or value < lower:
        raise ValueError(label + " must be an integer at least " + str(lower))
    return value


def _hp_rational(value):
    if type(value) is int:
        return Fraction(value)
    if type(value) is Fraction:
        return value
    if (type(value) in (list, tuple) and len(value) == 2
            and type(value[0]) is int and type(value[1]) is int
            and value[1] != 0):
        return Fraction(value[0], value[1])
    raise ValueError("coordinate must be an exact integer or rational pair")


def _hp_constant(value, dimension):
    if type(value) not in (list, tuple) or len(value) != dimension:
        raise ValueError("constant vector has the wrong dimension")
    rational = tuple(_hp_rational(x) for x in value)
    denominator = 1
    for x in rational:
        denominator = denominator * x.denominator // gcd(denominator, x.denominator)
    integers = tuple(x.numerator * (denominator // x.denominator) for x in rational)
    divisor = 0
    for x in integers:
        divisor = gcd(divisor, x)
    if divisor == 0:
        raise ValueError("the zero vector is not a projective line")
    integers = tuple(x // divisor for x in integers)
    first = next(x for x in integers if x)
    return tuple(-x for x in integers) if first < 0 else integers


def _hp_programs(operations, dimension):
    if type(operations) is not dict:
        raise ValueError("operations must be a dictionary")
    result = []
    for name, descriptor in operations.items():
        if type(name) is not str or not name or type(descriptor) is not dict:
            raise ValueError("operation names and descriptors have invalid types")
        kind = descriptor.get("kind")
        arity = descriptor.get("arity")
        if "arity" in descriptor:
            _hp_integer(arity, "operation arity")
        if kind == "reflect":
            if set(descriptor) - {"kind", "arity"} or (arity is not None and arity != 2):
                raise ValueError("reflection descriptor must have arity two")
            normalized = (kind, 2, None)
        elif kind == "arg":
            if set(descriptor) - {"kind", "arity", "index"} or "index" not in descriptor:
                raise ValueError("invalid projection descriptor")
            index = _hp_integer(descriptor["index"], "projection index")
            if arity is not None and index >= arity:
                raise ValueError("projection index exceeds its declared arity")
            normalized = (kind, arity, index)
        elif kind == "const":
            if set(descriptor) - {"kind", "arity", "value"} or "value" not in descriptor:
                raise ValueError("invalid constant descriptor")
            normalized = (kind, arity, _hp_constant(descriptor["value"], dimension))
        else:
            raise ValueError("unknown normal-line operation kind")
        result.append((name, normalized))
    return tuple(sorted(result))


def _hp_term(term, programs, variables):
    if type(term) not in (list, tuple) or not term or type(term[0]) is not str:
        raise ValueError("invalid term")
    if term[0] == "v":
        if len(term) != 2:
            raise ValueError("a variable term must have two entries")
        index = _hp_integer(term[1], "variable index")
        if index >= variables:
            raise ValueError("variable index exceeds the declared variable count")
        return ("v", index)
    if term[0] != "op" or len(term) < 2 or type(term[1]) is not str:
        raise ValueError("invalid operation term")
    if term[1] not in programs:
        raise ValueError("unknown operation symbol")
    kind, arity, parameter = programs[term[1]]
    children = tuple(_hp_term(child, programs, variables) for child in term[2:])
    if arity is not None and len(children) != arity:
        raise ValueError("operation application has the wrong arity")
    if kind == "arg" and parameter >= len(children):
        raise ValueError("projection selects an absent argument")
    return ("op", term[1]) + children


@lru_cache(maxsize=128)
def _hp_identity(dimension, frozen_programs, left, right, variables):
    programs = dict(frozen_programs)

    @lru_cache(maxsize=None)
    def degree(term):
        if term[0] == "v":
            return 1
        kind, arity, parameter = programs[term[1]]
        if kind == "const":
            return 0
        if kind == "arg":
            return degree(term[2 + parameter])
        return 2 * degree(term[2]) + degree(term[3])

    # Packed exponents add without carrying: every exponent encountered
    # is smaller than radix, including the final cross products.
    radix = max(2, degree(left) + degree(right) + 1)
    powers = tuple(radix ** index for index in range(dimension * variables))
    zero = ()

    def add(*polynomials):
        coefficients = {}
        for polynomial in polynomials:
            for monomial, coefficient in polynomial:
                coefficients[monomial] = coefficients.get(monomial, 0) + coefficient
        return tuple(sorted((m, c) for m, c in coefficients.items() if c))

    @lru_cache(maxsize=2048)
    def multiply(first, second):
        if not first or not second:
            return zero
        coefficients = {}
        for m, c in first:
            for n, e in second:
                key = m + n
                coefficients[key] = coefficients.get(key, 0) + c * e
        return tuple(sorted((m, c) for m, c in coefficients.items() if c))

    def scale(polynomial, scalar):
        return tuple((m, c * scalar) for m, c in polynomial) if scalar else zero

    def primitive(vector):
        divisor = 0
        for polynomial in vector:
            for monomial, coefficient in polynomial:
                divisor = gcd(divisor, coefficient)
        if divisor == 0:
            raise ValueError("unexpected identically zero projective expression")
        first = next(c for polynomial in vector for m, c in polynomial)
        if first < 0:
            divisor = -divisor
        if divisor == 1:
            return vector
        return tuple(tuple((m, c // divisor) for m, c in polynomial)
                     for polynomial in vector)

    @lru_cache(maxsize=None)
    def vector(term):
        if term[0] == "v":
            offset = dimension * term[1]
            return tuple(((powers[offset + coordinate], 1),)
                         for coordinate in range(dimension))
        kind, arity, parameter = programs[term[1]]
        if kind == "const":
            return tuple(((0, c),) if c else zero for c in parameter)
        if kind == "arg":
            return vector(term[2 + parameter])
        normal, argument = vector(term[2]), vector(term[3])
        norm = add(*(multiply(x, x) for x in normal))
        dot = add(*(multiply(x, y) for x, y in zip(normal, argument)))
        return primitive(tuple(add(multiply(norm, y), scale(multiply(dot, x), -2))
                               for x, y in zip(normal, argument)))

    first, second = vector(left), vector(right)
    for i in range(dimension):
        for j in range(i + 1, dimension):
            if multiply(first[i], second[j]) != multiply(first[j], second[i]):
                return False
    return True


def polynomial_line_equation(d, operations, left, right, variables):
    """Decide an equation on all nonzero rational lines in Q**d.

    ``variables`` is the nonnegative integer number of vector variables.
    Terms are ["v", index] or ["op", opaque_symbol, *arguments].
    Reflection applies the Householder matrix of the FIRST argument to
    the SECOND argument. Operation descriptors support ``reflect``,
    ``arg`` with an integer ``index``, and ``const`` with a nonzero rational
    vector ``value``. Each descriptor may specify its exact ``arity``.
    Invalid input raises ValueError. All calculations use exact integers.
    """
    dimension = _hp_integer(d, "dimension", 1)
    count = _hp_integer(variables, "variable count")
    frozen = _hp_programs(operations, dimension)
    programs = dict(frozen)
    first = _hp_term(left, programs, count)
    second = _hp_term(right, programs, count)
    return _hp_identity(dimension, frozen, first, second, count)

"""Universal rational matrix-affine forcing, including exact relational witnesses.

All points are columns. Quotient coordinates use the nonpivot columns of the
reduced mixed-difference kernel. Relations use concatenated tuple coordinates.
A separator has value 1 at the indicated false tuple and is zero (affine) or
nonpositive (convex) at every true tuple. An inconsistent equality defines the
empty affine set. This module checks the operations/relations fragment only.
"""
from fractions import Fraction
from itertools import combinations, product


def _af_need(condition, message):
    if not condition:
        raise ValueError("affine certificate: " + message)


def _af_keys(value, keys):
    _af_need(type(value) is dict and set(value) == set(keys.split()), "unexpected record fields")


def _af_equal(actual, expected):
    """Compare JSON values without equating the booleans with 0 and 1."""
    if type(actual) is not type(expected):
        return False
    if type(expected) is list:
        return len(actual) == len(expected) and all(_af_equal(x, y) for x, y in zip(actual, expected))
    if type(expected) is dict:
        return actual.keys() == expected.keys() and all(_af_equal(actual[k], v) for k, v in expected.items())
    return actual == expected


def _af_validate(spec):
    _af_need(type(spec) is dict and type(spec.get("equations")) is list, "malformed source")
    labels = spec.get("elements")
    _af_need(type(labels) is list and labels and all(type(s) is str for s in labels)
             and len(set(labels)) == len(labels), "invalid element labels")
    n = len(labels)
    names = set()
    for group in ("operations", "relations"):
        _af_need(type(spec.get(group)) is list, "invalid signature")
        for decl in spec[group]:
            _af_keys(decl, "symbol arity table")
            s, arity, table = decl["symbol"], decl["arity"], decl["table"]
            _af_need(type(s) is str and s not in names, "invalid symbol")
            names.add(s)
            _af_need(type(arity) is int and arity >= 0 and type(table) is list, "invalid arity or table")
            _af_need(len(table) == n**arity, "wrong table length")
            limit = n if group == "operations" else 2
            _af_need(all(type(v) is int and 0 <= v < limit for v in table), "invalid table entry")
    return n


def _af_pack(v):
    q = Fraction(v)
    return [q.numerator, q.denominator]


def _af_vec(v):
    return [_af_pack(x) for x in v]


def _af_mat(a):
    return [_af_vec(row) for row in a]


def _af_rat(raw):
    _af_need(type(raw) is list and len(raw) == 2 and all(type(x) is int for x in raw)
             and raw[1] > 0, "invalid rational")
    value = Fraction(*raw)
    _af_need(_af_pack(value) == raw, "unreduced rational")
    return value


def _af_readvec(raw, n):
    _af_need(type(raw) is list and len(raw) == n, "wrong vector length")
    return [_af_rat(x) for x in raw]


def _af_dot(u, v):
    return sum((x*y for x, y in zip(u, v)), Fraction(0))


def _af_sub(u, c, v):
    return [x-c*y for x, y in zip(u, v)]


def _af_unit(n, i):
    return [Fraction(int(j == i)) for j in range(n)]


def _af_rref(rows, width):
    a = [list(map(Fraction, row)) for row in rows if any(row)]
    pivots = []
    for j in range(width):
        k = len(pivots)
        at = next((i for i in range(k, len(a)) if a[i][j]), None)
        if at is None:
            continue
        a[k], a[at] = a[at], a[k]
        scale = a[k][j]
        a[k] = [v/scale for v in a[k]]
        for i in range(len(a)):
            if i != k and a[i][j]:
                a[i] = _af_sub(a[i], a[i][j], a[k])
        pivots.append(j)
    return a[:len(pivots)], pivots


def _af_origins(spec, n):
    """Input slices are stored by columns. Address j increases the jth argument."""
    w = n-1
    points = [_af_unit(w, i-1) for i in range(n)]
    raw, residuals = [], []
    for op in spec["operations"]:
        k, table = op["arity"], op["table"]
        c = points[table[0]]
        slices = []
        for j in range(k):
            stride = n**(k-1-j)
            slices.append([_af_sub(points[table[i*stride]], 1, c) for i in range(1, n)])
        for address, args in enumerate(product(range(n), repeat=k)):
            row = _af_sub(points[table[address]], 1, c)
            for cols, i in zip(slices, args):
                if i:
                    row = _af_sub(row, 1, cols[i-1])
            if any(row):
                residuals.append(row)
        raw.append((c, slices))
    return points, raw, residuals


def _af_apply_columns(cols, vector):
    return [_af_dot(row, vector) for row in zip(*cols)]


def _af_close(raw, residuals, width):
    kernel, pivots = _af_rref(residuals, width)
    ranks = [len(kernel)]
    while len(kernel) < width:
        images = [_af_apply_columns(cols, row) for _, slices in raw for cols in slices for row in kernel]
        enlarged, new_pivots = _af_rref(kernel + images, width)
        if len(enlarged) == len(kernel):
            break
        kernel, pivots = enlarged, new_pivots
        ranks.append(len(kernel))
    return kernel, pivots, ranks


def _af_projection(kernel, pivots, width):
    free = [i for i in range(width) if i not in pivots]
    projection = []
    for i in free:
        row = _af_unit(width, i)
        for j, relation in zip(pivots, kernel):
            row[j] = -relation[i]
        projection.append(row)
    return free, projection


def _af_image(projection, point):
    return [_af_dot(row, point) for row in projection]


def _af_basis_reduce(basis, target):
    """Reduce a row, recording a sparse combination of original true rows."""
    row = list(target)
    coeff = {}
    for pivot, b, weights in basis:
        c = row[pivot]
        if c:
            row = _af_sub(row, c, b)
            for i, w in weights.items():
                coeff[i] = coeff.get(i, 0) + c*w
    return row, coeff


def _af_true_basis(vectors):
    basis = []
    for i, point in enumerate(vectors):
        residual, weights = _af_basis_reduce(basis, point)
        pivot = next((p for p, v in enumerate(residual) if v), None)
        if pivot is None:
            continue
        c = residual[pivot]
        weights = {j:-weight/c for j, weight in weights.items() if weight}
        weights[i] = Fraction(1)/c
        basis.append((pivot, [v/c for v in residual], weights))
        basis.sort(key=lambda entry:entry[0])
    return basis


def _af_combo(weights):
    return {"kind":"combination", "weights":_af_vec(weights)}


def _af_separator(form):
    return {"kind":"separator", "normal":_af_vec(form[:-1]), "offset":_af_pack(form[-1])}


def _af_affine_witness(basis, count, target):
    residual, sparse = _af_basis_reduce(basis, target)
    j = next((i for i, v in enumerate(residual) if v), None)
    if j is None:
        return _af_combo([sparse.get(i, 0) for i in range(count)])
    # The residual's jth coordinate is a linear functional vanishing on the row span.
    form = [_af_basis_reduce(basis, _af_unit(len(target), i))[0][j]/residual[j]
            for i in range(len(target))]
    return _af_separator(form)


def _af_convex_witness(points, target):
    """Exact phase I simplex. Bland's rule visits at most binom(m+d,d) bases.

    V has m homogenized true columns of length d. Start with artificial
    columns I and row signs D such that Dt >= 0. Minimize the sum of
    artificial variables in DV x + a = Dt, x,a >= 0. At optimality either
    x gives the convex witness, or the dual row, pulled back through D,
    separates the true columns from t. No epsilon, tolerance, or tie oracle.
    """
    m, d = len(points), len(target)
    signs = [1 if v >= 0 else -1 for v in target]
    rows = [[s*p[i] for p in points]+_af_unit(d, i)+[s*target[i]]
            for i, s in enumerate(signs)]
    basis = list(range(m, m+d))
    cost = [0]*m + [1]*d
    while True:
        basic_costs = [cost[i] for i in basis]
        reduced = [c-_af_dot(basic_costs, col) for c, col in zip(cost, zip(*rows))]
        entering = next((j for j, c in enumerate(reduced) if c < 0), None)
        if entering is None:
            optimum = _af_dot(basic_costs, [row[-1] for row in rows])
            if not optimum:
                weights = [0]*m
                for j, row in zip(basis, rows):
                    if j < m:
                        weights[j] = row[-1]
                return _af_combo(weights)
            dual = [s*(1-reduced[m+i])/optimum for i, s in enumerate(signs)]
            return _af_separator(dual)
        choices = [(row[-1]/row[entering], basic, i) for i, (basic, row) in enumerate(zip(basis, rows))
                   if row[entering] > 0]
        _af_need(choices, "phase I unexpectedly unbounded")
        leaving = min(choices)[2]
        pivot = rows[leaving][entering]
        rows[leaving] = [v/pivot for v in rows[leaving]]
        for i, row in enumerate(rows):
            if i != leaving and row[entering]:
                rows[i] = _af_sub(row, row[entering], rows[leaving])
        basis[leaving] = entering


def _af_tuples(decl, points):
    addresses = list(product(range(len(points)), repeat=decl["arity"]))
    return [[v for element in args for v in points[element]]+[Fraction(1)] for args in addresses]


def _af_relation(decl, points):
    tuples = _af_tuples(decl, points)
    true_ids = [i for i, v in enumerate(decl["table"]) if v]
    true = [tuples[i] for i in true_ids]
    basis = _af_true_basis(true)
    tests = []
    for addr, bit in enumerate(decl["table"]):
        if bit:
            continue
        affine = _af_affine_witness(basis, len(true), tuples[addr])
        if affine["kind"] == "separator" or all(n >= 0 for n, _ in affine["weights"]):
            convex = dict(affine)
        else:
            convex = _af_convex_witness(true, tuples[addr])
        tests.append({"address":addr, "affine":affine, "convex":convex})
    result = {"symbol":decl["symbol"], "arity":decl["arity"], "true_addresses":true_ids, "false_tests":tests}
    for mode in ("affine", "convex"):
        result[mode+"_status"] = "obstructed" if any(t[mode]["kind"] == "combination" for t in tests) else "feasible"
    return result


def universal_affine(spec):
    """Derive a deterministic, rational, operations-and-relations certificate."""
    n = _af_validate(spec)
    points, raw, residuals = _af_origins(spec, n)
    kernel, pivots, ranks = _af_close(raw, residuals, n-1)
    free, projection = _af_projection(kernel, pivots, n-1)
    quotient = [_af_image(projection, p) for p in points]
    ops = []
    for op, (constant, slices) in zip(spec["operations"], raw):
        matrices = []
        for original in slices:
            cols = [_af_image(projection, original[i]) for i in free]
            matrices.append(_af_mat(zip(*cols)))
        ops.append({"symbol":op["symbol"], "arity":op["arity"],
                    "constant":_af_vec(_af_image(projection, constant)), "matrices":matrices})
    return {"universal_dimension":len(free), "collapse_pairs":[[i,j] for i,j in combinations(range(n),2)
            if quotient[i] == quotient[j]], "coordinates":_af_mat(quotient), "native_operations":ops,
            "kernel_rref":_af_mat(kernel), "kernel_pivots":pivots, "quotient_matrix":_af_mat(projection),
            "closure_ranks":ranks, "relation_forcing":[_af_relation(r, quotient) for r in spec["relations"]]}


def _af_check_witness(proof, true, target, mode):
    _af_need(type(proof) is dict and "kind" in proof, "missing relation witness")
    if proof["kind"] == "combination":
        _af_keys(proof, "kind weights")
        weights = _af_readvec(proof["weights"], len(true))
        _af_need(mode == "affine" or all(x >= 0 for x in weights), "negative convex weight")
        _af_need(sum(weights) == 1, "affine weights must sum to one")
        _af_need(all(_af_dot(weights, [row[j] for row in true]) == t for j, t in enumerate(target)),
                 "relation witness misses false tuple")
        return True
    _af_keys(proof, "kind normal offset")
    _af_need(proof["kind"] == "separator", "unknown relation witness")
    form = _af_readvec(proof["normal"], len(target)-1) + [_af_rat(proof["offset"])]
    _af_need(_af_dot(form, target) == 1, "false tuple not strictly separated")
    for row in true:
        score = _af_dot(form, row)
        _af_need(score == 0 if mode == "affine" else score <= 0, "separator rejects a true tuple")
    return False


def _af_check_relation(decl, points, claim):
    _af_keys(claim, "arity symbol true_addresses false_tests affine_status convex_status")
    _af_need(_af_equal(claim["symbol"], decl["symbol"]) and _af_equal(claim["arity"], decl["arity"]),
             "relation signature mismatch")
    true_ids = [i for i, bit in enumerate(decl["table"]) if bit]
    false_ids = [i for i, bit in enumerate(decl["table"]) if not bit]
    _af_need(_af_equal(claim["true_addresses"], true_ids), "wrong true tuple indices")
    tests = claim["false_tests"]
    _af_need(type(tests) is list and len(tests) == len(false_ids), "false tuple coverage")
    tuples = _af_tuples(decl, points)
    true = [tuples[i] for i in true_ids]
    obstructed = set()
    for addr, test in zip(false_ids, tests):
        _af_keys(test, "address affine convex")
        _af_need(_af_equal(test["address"], addr), "wrong false tuple address")
        for mode in ("affine", "convex"):
            if _af_check_witness(test[mode], true, tuples[addr], mode):
                obstructed.add(mode)
    for mode in ("affine", "convex"):
        _af_need(claim[mode+"_status"] == ("obstructed" if mode in obstructed else "feasible"),
                 "incorrect family feasibility")


def verify_affine(spec, certificate):
    """Check quotient minimality and witnesses without invoking synthesis or LP.

    Reconstruct the source difference relations, compute their stable closure
    and verify the actual operation values on all source tuples. The indicated
    homogeneous forms and combinations are evaluated directly.
    """
    n = _af_validate(spec)
    w = n-1
    c = certificate
    _af_keys(c, "universal_dimension collapse_pairs coordinates native_operations kernel_rref "
                "kernel_pivots quotient_matrix closure_ranks relation_forcing")
    original, ops, residuals = _af_origins(spec, n)
    kernel, pivots = _af_rref(residuals, w)
    ranks = [len(kernel)]
    # Iterating up to w+1 times suffices: every strict inclusion gains rank.
    for _ in range(w+1):
        generated = list(kernel)
        for _, slices in ops:
            for cols in slices:
                generated.extend(_af_apply_columns(cols, row) for row in kernel)
        basis, pivot = _af_rref(generated, w)
        if basis == kernel:
            break
        kernel, pivots = basis, pivot
        ranks.append(len(kernel))
    else:
        raise ValueError("affine certificate: closure did not stabilize")
    _af_need(_af_equal(c["closure_ranks"], ranks) and _af_equal(c["kernel_rref"],_af_mat(kernel))
             and _af_equal(c["kernel_pivots"],pivots), "incorrect stable kernel")
    free, projection = _af_projection(kernel, pivots, w)
    dim = len(free)
    _af_need(_af_equal(c["universal_dimension"],dim) and _af_equal(c["quotient_matrix"],_af_mat(projection)),
             "incorrect quotient map")
    points = [_af_image(projection, row) for row in original]
    pairs = [[i,j] for i,j in combinations(range(n),2) if points[i] == points[j]]
    _af_need(_af_equal(c["coordinates"],_af_mat(points)) and _af_equal(c["collapse_pairs"],pairs),
             "incorrect coordinates or collapsed pairs")
    native = c["native_operations"]
    _af_need(type(native) is list and len(native) == len(ops), "incomplete operation signature")
    for op, claim in zip(spec["operations"], native):
        _af_keys(claim, "symbol arity constant matrices")
        k = op["arity"]
        _af_need(_af_equal(op["symbol"], claim["symbol"]) and _af_equal(k, claim["arity"]),
                 "affine operation signature")
        const = _af_readvec(claim["constant"],dim)
        matrices = claim["matrices"]
        _af_need(type(matrices) is list and len(matrices) == k, "missing slice matrices")
        maps = []
        for matrix in matrices:
            _af_need(type(matrix) is list and len(matrix) == dim, "wrong matrix height")
            maps.append([_af_readvec(row,dim) for row in matrix])
        for args, output in zip(product(range(n), repeat=k), op["table"]):
            val = list(const)
            for mat, a in zip(maps,args):
                val = [x + _af_dot(row, points[a]) for row, x in zip(mat,val)]
            _af_need(val == points[output], "incorrect operation at a source tuple")
    relations = c["relation_forcing"]
    _af_need(type(relations) is list and len(relations) == len(spec["relations"]), "incomplete relations")
    for decl, claim in zip(spec["relations"], relations):
        _af_check_relation(decl, points, claim)
    return True


def self_test():
    source={'schema':'q101.spec/1','elements':['r7','q3'],'operations':[{'symbol':'m8','arity':1,'table':[1,0]}],'relations':[], 'equations':[{'variables':1,'left':['op','m8',['op','m8',['v',0]]],'right':['v',0]}]}
    validate_source(source)
    verify_affine(source,universal_affine(source))
    p=profile_by_key('euclidean:1:2')
    w={'embedding':[0,1],'operations':[{'kind':'iso','matrix':[[-1]],'offset':[1]}], 'relations':[], 'gram':[[[0,1],[0,1]],[[0,1],[1,1]]]}
    record={'key':p['key'],'family':p['family'],'status':'realized','cost':cost(p,w['operations']),'witness':w,'absorbed':[0]}
    verify_witness(source,p,record)
    return {'valid':True,'self_test':'exact affine forcing and full-domain Euclidean involution','policy':POLICY}

def main():
    parser=argparse.ArgumentParser(description="Standalone exact Q101 certificate verifier")
    parser.add_argument('files',nargs='*')
    parser.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    try:
        if args.self_test or not args.files:
            need(not args.files,'self-test takes no files')
            result=self_test()
        else:
            need(len(args.files)==2,'pass source.json certificate.json')
            result=verify(read_json(args.files[0]),read_json(args.files[1]))
        print(canon(result))
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError) as error:
        print(canon({'valid':False,'error':str(error)}),file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    sys.dont_write_bytecode=True
    raise SystemExit(main())
