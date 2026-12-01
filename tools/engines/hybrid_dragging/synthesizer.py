#!/usr/bin/env python3
"""One world-independent exact hybrid D2 certificate synthesizer.

The source language is documented in SCHEMA.md. This producer deliberately
shares no arithmetic implementation with checker.py.
"""
import argparse
import hashlib
import json
import itertools
from pathlib import Path
from fractions import Fraction as F
import algebra as A


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def _multiplicity(p, root, lo, hi):
    if root is not None:
        count, q = 0, p
        while q and A.ueval(q, root) == 0:
            count += 1
            q = A.uderivative(q)
        return count
    count, q = 1, A.ugcd(p, A.uderivative(p))
    while len(q) > 1 and A.roots_open(q, lo, hi):
        count += 1
        q = A.ugcd(q, A.uderivative(q))
    return count


def analyze(coefficients):
    p = A.utrim([A.rational(c) for c in coefficients])
    if not p:
        return {'kind':'identically_zero', 'roots':[], 'signs':[0], 'endpoint_signs':[0,0]}
    q = A.squarefree(p)
    seq = A.sturm(q)
    roots = []

    def count(lo, hi):
        if len(q) < 2:
            return 0
        return A.variations(seq, lo) - A.variations(seq, hi) - int(A.ueval(q, hi) == 0)

    def save(exact, lo, hi):
        m = _multiplicity(p, exact, lo, hi)
        kind = 'endpoint' if exact in (F(0), F(1)) else ('crossing' if m % 2 else 'tangency')
        roots.append({'exact':None if exact is None else A.ratstr(exact),
                      'interval':[A.ratstr(lo), A.ratstr(hi)], 'multiplicity':m, 'event':kind})

    def isolate(lo, hi):
        # Explicit in-order traversal handles roots arbitrarily close to endpoints
        # without imposing the interpreter's unrelated recursion-depth bound.
        work=[('visit',lo,hi)]
        while work:
            operation,left,right=work.pop()
            if operation=='save':
                save(left,left,left)
                continue
            k=count(left,right)
            if not k:continue
            mid=(left+right)/2
            if A.ueval(q,mid)==0:
                work.extend([('visit',mid,right),('save',mid,mid),('visit',left,mid)])
            elif k==1 and A.ueval(p,left)!=0 and A.ueval(p,right)!=0:
                save(None,left,right)
            else:
                work.extend([('visit',mid,right),('visit',left,mid)])

    if A.ueval(p, F(0)) == 0:
        save(F(0), F(0), F(0))
    isolate(F(0), F(1))
    if A.ueval(p, F(1)) == 0:
        save(F(1), F(1), F(1))
    endpoints = [A.sign(A.ueval(p, F(0))), A.sign(A.ueval(p, F(1)))]
    signs = set(endpoints)
    if roots:
        signs.add(0)
    cursor = F(0)
    for root in roots:
        lo, hi = map(F, root['interval'])
        if cursor < lo:
            signs.add(A.sign(A.ueval(p, (cursor + lo) / 2)))
        signs.add(A.sign(A.ueval(p, lo)))
        signs.add(A.sign(A.ueval(p, hi)))
        cursor = hi
    if cursor < 1:
        signs.add(A.sign(A.ueval(p, (cursor + 1) / 2)))
    return {'kind':'nonzero', 'roots':roots, 'signs':sorted(signs), 'endpoint_signs':endpoints}


def guard_value(guard, signs):
    if type(guard) is bool:
        return guard
    if not isinstance(guard, dict):
        raise ValueError('invalid guard')
    if set(guard) == {'wall', 'in'}:
        if not isinstance(guard['in'], list) or any(type(v) is not int or v not in (-1,0,1) for v in guard['in']):
            raise ValueError('invalid guard signs')
        return signs[guard['wall']] in guard['in']
    if set(guard) == {'all'}:
        return all([guard_value(g, signs) for g in guard['all']])
    if set(guard) == {'any'}:
        return any([guard_value(g, signs) for g in guard['any']])
    if set(guard) == {'not'}:
        return not guard_value(guard['not'], signs)
    raise ValueError('invalid guard fields')


def validate_spec(spec):
    if not isinstance(spec, dict) or spec.get('schema') != 'q72-1':
        raise ValueError('unknown raw schema')
    variables = spec.get('variables')
    if not isinstance(variables, list) or not variables or any(not isinstance(v,str) or not v.isidentifier() for v in variables) or len(set(variables)) != len(variables):
        raise ValueError('variables must be distinct identifiers')
    bounds = [[A.rational(x) for x in pair] for pair in spec['bounds']]
    if len(bounds) != len(variables) or any(len(pair) != 2 or pair[0] >= pair[1] for pair in bounds):
        raise ValueError('invalid bounds')
    eta = A.rational(spec['eta'])
    if eta <= 0:
        raise ValueError('eta must be positive')
    for key in ('walls','facts','samples','paths','homotopies','traces','corners'):
        records = spec.get(key, [])
        if not isinstance(records, list) or any(not isinstance(r,dict) or not isinstance(r.get('id'),str) for r in records):
            raise ValueError('invalid records: ' + key)
        if len({r['id'] for r in records}) != len(records):
            raise ValueError('duplicate IDs: ' + key)
    return variables, bounds, eta


class Compiler:
    def __init__(self, spec):
        self.spec = spec
        self.variables, self.bounds, self.eta = validate_spec(spec)
        self.walls = spec.get('walls', [])
        self.wall_ids = [w['id'] for w in self.walls]
        self.polys = [A.parse(w['expr'],self.variables) for w in self.walls]
        self.scales = [A.rational(w.get('scale',1)) for w in self.walls]
        if any(s <= 0 for s in self.scales):
            raise ValueError('wall scales must be positive')
        self.facts = spec.get('facts', [])
        for fact in self.facts:
            guard_value(fact['guard'], dict.fromkeys(self.wall_ids,0))

    def point(self, raw):
        if not isinstance(raw,list) or len(raw) != len(self.variables):
            raise ValueError('point dimension differs from parameter dimension')
        point = [A.rational(x) for x in raw]
        if any(x < lo or x > hi for x,(lo,hi) in zip(point,self.bounds)):
            raise ValueError('point outside declared bounds')
        return point

    def states(self, signs):
        lookup = dict(zip(self.wall_ids, signs))
        return [f['id'] for f in self.facts if guard_value(f['guard'],lookup)]

    def values(self, point):
        return [A.evaluate(poly,point)/scale for poly,scale in zip(self.polys,self.scales)]

    def wall_certificates(self):
        certs=[]
        maxabs=[max(abs(lo),abs(hi)) for lo,hi in self.bounds]
        for wall,poly,scale in zip(self.walls,self.polys,self.scales):
            ds=[]
            for i in range(len(self.variables)):
                d=A.derivative(poly,i)
                ds.append(sum((abs(c)*A.product(x**k for x,k in zip(maxabs,e))/scale for e,c in d.items()),F(0)))
            certs.append({'id':wall['id'],'terms':A.terms(poly),'scale':A.ratstr(scale),
                          'derivative_bounds':[A.ratstr(x) for x in ds],'lipschitz':A.ratstr(sum(ds,F(0)))})
        return certs

    def sample(self, record, walls):
        point=self.point(record['point'])
        vals=self.values(point)
        sigs=[A.sign(x) for x in vals]
        distances=[min(x-lo,hi-x) for x,(lo,hi) in zip(point,self.bounds)]
        distances.extend(abs(value)/F(w['lipschitz']) for value,w in zip(vals,walls) if F(w['lipschitz']))
        radius=F(0) if 0 in sigs else min(distances)/2
        return {'id':record['id'],'point':[A.ratstr(x) for x in point],
                'values':[A.ratstr(x) for x in vals],'signs':sigs,'facts':self.states(sigs),'patch_radius':A.ratstr(radius)}

    def edges(self, vertices, invariants):
        if not isinstance(vertices,list) or len(vertices)<2:
            raise ValueError('a path needs at least two vertices')
        points=[self.point(p) for p in vertices]
        invs=[]
        for inv in invariants:
            if inv['relation'] not in ('>','>=','=','<=','<'):
                raise ValueError('unknown invariant relation')
            invs.append((inv,A.parse(inv['expr'],self.variables)))
        out=[]
        accepted={'>':{1},'>=':{0,1},'=':{0},'<=':{-1,0},'<':{-1}}
        for index,(a,b) in enumerate(zip(points,points[1:])):
            walls=[]
            for wall,p in zip(self.walls,self.polys):
                q=A.restrict(p,a,b); result=analyze(q)
                walls.append({'id':wall['id'],'polynomial':[A.ratstr(x) for x in q],
                              'stratum':'wall_following' if not q else 'finite_events','analysis':result})
            checks=[]
            for inv,p in invs:
                q=A.restrict(p,a,b);result=analyze(q)
                checks.append({'id':inv['id'],'polynomial':[A.ratstr(x) for x in q],
                               'relation':inv['relation'],'analysis':result,'holds':set(result['signs']) <= accepted[inv['relation']]})
            out.append({'index':index,'a':[A.ratstr(x) for x in a],'b':[A.ratstr(x) for x in b],
                        'walls':walls,'invariants':checks,'joint':self.joint_events(a,b)})
        return out

    def joint_events(self, a, b):
        restrictions=[A.restrict(p,a,b) for p in self.polys]
        product=[F(1)]
        for poly in restrictions:
            if len(poly)>1:
                # Form the lcm rather than inflating repeated polynomial factors.
                part=A.squarefree(poly)
                product=A.umul(product,A.udivmod(part,A.ugcd(product,part))[0])
        product=A.squarefree(product)
        product=[c/product[-1] for c in product]
        roots=analyze(product)['roots']
        following=[w['id'] for w,p in zip(self.walls,restrictions) if not p]
        def sigs(t):
            return [A.sign(A.ueval(poly,t)) for poly in restrictions]
        events=[]
        for index,root in enumerate(roots):
            lo,hi=map(F,root['interval'])
            exact=None if root['exact'] is None else F(root['exact'])
            if exact is None:
                before,after=sigs(lo),sigs(hi)
                at=sigs((lo+hi)/2)
                active=[i for i,p in enumerate(restrictions) if p and A.roots_open(p,lo,hi)]
            else:
                left=F(roots[index-1]['interval'][1]) if index else F(0)
                right=F(roots[index+1]['interval'][0]) if index+1<len(roots) else F(1)
                before=None if exact==0 else sigs((left+exact)/2)
                after=None if exact==1 else sigs((exact+right)/2)
                at=sigs(exact)
                active=[i for i,p in enumerate(restrictions) if p and A.ueval(p,exact)==0]
            for i in active:
                at[i]=0
            wall_ids=[self.wall_ids[i] for i in active]
            actions=[]; matched_walls=[]
            if before is not None and after is not None:
                for rule in self.spec.get('event_rules',[]):
                    if rule['wall'] in wall_ids and all(guard_value(rule.get(key,True),dict(zip(self.wall_ids,ss)))
                                                      for key,ss in [('before',before),('at',at),('after',after)]):
                        actions.append(rule['action'])
                        matched_walls.append(rule['wall'])
            action_status=('none' if not actions else 'ambiguous_simultaneous' if len(set(matched_walls))>1
                           else 'ambiguous_rules' if len(actions)>1 else 'ordered')
            events.append({'root':root,'walls':wall_ids,'before_signs':before,'at_signs':at,'after_signs':after,
                           'before_state':None if before is None else self.states(before),'at_state':self.states(at),
                           'after_state':None if after is None else self.states(after),'actions':actions,'action_status':action_status})
        return {'polynomial':[A.ratstr(x) for x in product],'events':events,'wall_following':following}

    def trace(self, raw_points):
        result=[];retained=None
        for raw in raw_points:
            point=self.point(raw);values=self.values(point);signs=[A.sign(v) for v in values]
            changed=retained is None
            if retained is None:
                retained=signs[:]
            else:
                diff=[i for i,(a,b) in enumerate(zip(signs,retained)) if a!=b]
                if diff and 0 not in signs and all(abs(values[i])>=self.eta for i in diff):
                    retained=signs[:];changed=True
            result.append({'point':[A.ratstr(x) for x in point],'actual_signs':signs,
                           'actual_state':self.states(signs),'retained_signs':retained[:],
                           'retained_state':self.states(retained),'updated':changed})
        return result


def reduce_word(word):
    out=[]
    for x in word:
        if out and out[-1]==-x:
            out.pop()
        else:
            out.append(x)
    return out


def compose_word(kind, degree, generators, word):
    current=list(range(degree)) if kind=='finite_action' else [[i+1] for i in range(degree)]
    for name in word:
        gen=generators[name]
        if kind=='finite_action':
            current=[gen[i] for i in current]
        else:
            new=[]
            for image in current:
                expanded=[]
                for letter in image:
                    term=gen[abs(letter)-1]
                    expanded.extend(term if letter>0 else [-x for x in reversed(term)])
                new.append(reduce_word(expanded))
            current=new
    return current


def corner_certificate(record):
    kind=record['kind'];degree=record['degree'];gens=record['generators']
    if kind not in ('finite_action','free_group_action') or type(degree) is not int or degree<1 or not isinstance(gens,dict):
        raise ValueError('invalid corner action')
    for action in gens.values():
        if not isinstance(action,list) or len(action)!=degree:
            raise ValueError('invalid action dimension')
        if kind=='finite_action':
            if any(type(x) is not int for x in action) or sorted(action)!=list(range(degree)):
                raise ValueError('finite action is not a permutation')
        else:
            for image in action:
                if not isinstance(image,list) or any(type(x) is not int or x==0 or abs(x)>degree for x in image) or reduce_word(image)!=image:
                    raise ValueError('invalid reduced free-group word')
    lhs=compose_word(kind,degree,gens,record['lhs']);rhs=compose_word(kind,degree,gens,record['rhs'])
    identity=compose_word(kind,degree,gens,[])
    inverse_checks=[]
    for pair in record.get('inverses',[]):
        if not isinstance(pair,list) or len(pair)!=2:
            raise ValueError('invalid inverse pair')
        left=compose_word(kind,degree,gens,pair);right=compose_word(kind,degree,gens,pair[::-1])
        inverse_checks.append({'pair':pair,'left':left,'right':right,'holds':left==identity and right==identity})
    expectation=record['expect']
    if expectation not in ('equal','different'):
        raise ValueError('unknown corner expectation')
    equal=lhs==rhs
    return {'id':record['id'],'kind':kind,'degree':degree,'lhs':lhs,'rhs':rhs,'equal':equal,
            'expect':expectation,'holds':equal==(expectation=='equal') and all(x['holds'] for x in inverse_checks),
            'inverse_checks':inverse_checks}


def compile_spec(spec):
    c=Compiler(spec)
    walls=c.wall_certificates()
    paths=[]
    for path in spec.get('paths',[]):
        edges=c.edges(path['vertices'],path.get('invariants',[]))
        paths.append({'id':path['id'],'edges':edges,'legal':all(inv['holds'] for e in edges for inv in e['invariants'])})
    homotopies=[]
    for h in spec.get('homotopies',[]):
        if ('candidates' in h)==('search' in h):
            raise ValueError('homotopy requires exactly one of candidates or search')
        if 'search' in h:
            search=h['search']; k=search['subdivisions']
            if set(search)!={'start','end','subdivisions'} or type(k) is not int or not 2<=k<=8:
                raise ValueError('invalid endpoint-search grid')
            start=c.point(search['start']);end=c.point(search['end'])
            axes=[[lo+(hi-lo)*i/k for i in range(1,k)] for lo,hi in c.bounds]
            raw_candidates=[{'vertices':[start,end]}]
            raw_candidates.extend({'vertices':[start,list(q),end]} for q in itertools.product(*axes)
                                  if list(q)!=start and list(q)!=end)
        else:
            raw_candidates=h['candidates']
        candidates=[]
        endpoints=None
        for index, candidate in enumerate(raw_candidates):
            vertices=candidate['vertices']
            if not isinstance(vertices,list) or len(vertices)<2:
                raise ValueError('a candidate needs at least two vertices')
            pair=(c.point(vertices[0]),c.point(vertices[-1]))
            if endpoints is None:endpoints=pair
            elif endpoints!=pair:raise ValueError('homotopy candidates have different transition endpoints')
            edges=c.edges(candidate['vertices'],h.get('invariants',[])+candidate.get('invariants',[]))
            candidates.append({'index':index,'vertices':[[A.ratstr(v) for v in c.point(p)] for p in candidate['vertices']],
                               'edges':edges,'legal':all(inv['holds'] for e in edges for inv in e['invariants'])})
        selected=next((r['index'] for r in candidates if r['legal']),None)
        homotopies.append({'id':h['id'],'candidates':candidates,'selected':selected,'status':'certified' if selected is not None else 'no_legal_candidate'})
    ids=lambda key:[r['id'] for r in spec.get(key,[])]
    behavior=[{'op':'chamber_leaf','variables':c.variables,'walls':ids('walls'),'facts':ids('facts')},
              {'op':'wall_transition','walls':ids('walls'),'paths':ids('paths')},
              {'op':'between_homotopy','homotopies':ids('homotopies')},
              {'op':'hysteresis_band','eta':A.ratstr(c.eta),'policy':'atomic_sign_vector','traces':ids('traces')},
              {'op':'branch_switch','corners':ids('corners')},
              {'op':'floating_anchor','variables':c.variables}]
    corners=[]
    path_lookup={p['id']:p for p in paths}
    raw_paths={p['id']:p for p in spec.get('paths',[])}
    for record in spec.get('corners',[]):
        corner=corner_certificate(record)
        if 'lhs_path' in record or 'rhs_path' in record:
            if 'lhs_path' not in record or 'rhs_path' not in record:
                raise ValueError('both corner path bindings are required')
            words=[]
            for key in ('lhs_path','rhs_path'):
                path_id=record[key]
                for vertex in raw_paths[path_id]['vertices']:
                    if any(v==0 for v in c.values(c.point(vertex))):
                        raise ValueError('bound path vertex lies on a wall')
                words.append([action for edge in path_lookup[path_id]['edges'] for event in edge['joint']['events'] for action in event['actions']])
            left_path=raw_paths[record['lhs_path']]['vertices'];right_path=raw_paths[record['rhs_path']]['vertices']
            if c.point(left_path[0])!=c.point(right_path[0]) or c.point(left_path[-1])!=c.point(right_path[-1]):
                raise ValueError('bound corner paths must have the same endpoints')
            unambiguous=all(not e['action_status'].startswith('ambiguous') for key in ('lhs_path','rhs_path')
                            for edge in path_lookup[record[key]]['edges'] for e in edge['joint']['events'])
            legal=all(path_lookup[record[key]]['legal'] for key in ('lhs_path','rhs_path'))
            holds=words[0]==record['lhs'] and words[1]==record['rhs'] and unambiguous and legal
            corner['path_binding']={'lhs_path':record['lhs_path'],'rhs_path':record['rhs_path'],
                                    'lhs_actions':words[0],'rhs_actions':words[1],'holds':holds}
            corner['holds']=corner['holds'] and holds
        corners.append(corner)
    return {'schema':'q72-cert-1','spec_sha256':hashlib.sha256(canonical(spec).encode()).hexdigest(),
            'walls':walls,'samples':[c.sample(p,walls) for p in spec.get('samples',[])],
            'paths':paths,'homotopies':homotopies,
            'traces':[{'id':t['id'],'states':c.trace(t['points'])} for t in spec.get('traces',[])],
            'corners':corners,'behavior':behavior}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec',nargs='?',type=Path)
    parser.add_argument('output',nargs='?',type=Path)
    parser.add_argument('--all',action='store_true')
    args=parser.parse_args()
    base=Path(__file__).resolve().parent
    if args.all or args.spec is None:
        pairs=[(p,base/'certificates'/p.name) for p in sorted((base/'worlds').glob('*.json'))]
    else:
        pairs=[(args.spec,args.output)]
    summaries=[]
    for source,dest in pairs:
        cert=compile_spec(json.loads(source.read_text()))
        if dest is None:
            print(json.dumps(cert,indent=2,ensure_ascii=False))
        else:
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text(json.dumps(cert,indent=2,ensure_ascii=False)+'\n')
            summaries.append({'source':str(source),'output':str(dest),'walls':len(cert['walls']),
                              'samples':len(cert['samples']),'paths':len(cert['paths']),'homotopies':len(cert['homotopies'])})
    if summaries:
        print(json.dumps({'compiled':summaries},indent=2))


if __name__=='__main__':
    main()
