"""Table-derived exact ruler coordinates and a dynamic cut index.

Recognition rules inspect relations, never test node/variable names. The rules
are exact total-order conjunction, exact affine definition of one other variable,
and reversible elimination from the join of two adjacent bags of union arity 4.
Failure to find a ruler is an ordinary result: use engine.Solver.

A ruler with states s[0..h-1] has h+1 cut positions t=0..h:
 s[j] = [j<t],  flag = rhs XOR [t=position].
The immutable proof lists source groups; verify_ruler checks each group's entire
truth set independently against this language. No witness is used as a proof of
completeness. Counter units are logical scalar marks, not Python heap bytes.
"""
from __future__ import annotations
from dataclasses import dataclass
from itertools import permutations, product, combinations
from math import inf
from typing import Any
from engine import Instance

@dataclass
class Ruler:
    states: tuple[str,...]
    flags: dict[str,dict[str,Any]]
    proof: dict[str,Any]
    stats: dict[str,int]

    @property
    def cut_count(self):
        return len(self.states)+1

    @property
    def variables(self):
        return self.states+tuple(self.flags)

    def value(self,var,t):
        if not 0 <= t < self.cut_count:
            raise ValueError('cut outside ruler')
        if var in self.flags:
            f=self.flags[var]
            return f['rhs'] ^ int(t==f['position'])
        return int(self.states.index(var)<t)

    def assignment(self,t):
        result={v:int(j<t) for j,v in enumerate(self.states)}
        result.update({v:f['rhs'] ^ int(t==f['position']) for v,f in self.flags.items()})
        return result

    def to_dict(self):
        return {'states':list(self.states),'flags':self.flags,'cut_count':self.cut_count,
                'proof':self.proof,'stats':self.stats}


def _order(variables,rows,stats):
    if len(variables)!=3 or len(rows)!=4:
        return None
    actual=set(rows)
    pos={v:j for j,v in enumerate(variables)}
    for order in permutations(variables):
        expected=set()
        for row in product((0,1),repeat=3):
            stats['mark_inspections']+=3
            if row[pos[order[0]]]>=row[pos[order[1]]]>=row[pos[order[2]]]:
                expected.add(row)
        if actual==expected:
            return tuple(order)
    return None


def _affine_triple(variables,rows,stats):
    if len(variables)!=3 or len(rows)!=4:
        return None
    values=set()
    for row in rows:
        stats['mark_inspections']+=3
        values.add(row[0]^row[1]^row[2])
    return next(iter(values)) if len(values)==1 else None


def _chain(orders):
    after,before,states={}, {},set()
    for order in orders:
        states.update(order)
        for a,b in zip(order,order[1:]):
            if (a in after and after[a]!=b) or (b in before and before[b]!=a):
                return None
            after[a]=b;before[b]=a
    starts=states-set(before)
    if len(starts)!=1:
        return None
    cur=next(iter(starts));out=[];seen=set()
    while cur not in seen:
        seen.add(cur);out.append(cur)
        if cur not in after:
            break
        cur=after[cur]
    return tuple(out) if len(out)==len(states) and out[-1] not in after else None


def _finish(instance,groups,stats):
    states=_chain([g['order'] for g in groups if g.get('order')])
    if states is None:
        return None
    position={v:j for j,v in enumerate(states)}
    flags={}
    for g in groups:
        if 'equation' not in g:
            continue
        eq=g['equation'];names=eq['variables']
        unknown=[v for v in names if v not in position]
        if len(unknown)!=1:
            return None
        var=unknown[0]
        endpoints=[v for v in names if v!=var]
        if len(endpoints)!=2 or any(v not in position for v in endpoints):
            return None
        a,b=sorted(position[v] for v in endpoints)
        if b!=a+1 or var in flags:
            return None
        flags[var]={'position':b,'rhs':eq['rhs'],'sources':g['sources']}
    if set(states)|set(flags)!=set(instance.variables):
        return None
    model=Ruler(states,flags,{'groups':groups,'rule':'one_cut_exact'},dict(stats))
    audit = {}
    valid = verify_ruler(instance,model,audit)
    for key,value in audit.items():
        stats[key]=stats.get(key,0)+value
    model.stats.update(stats)
    return model if valid else None


def _join(instance,sources,stats=None):
    variables=tuple(dict.fromkeys(v for u in sources for v in instance.nodes[u].variables))
    rows=[{}]
    for u in sources:
        bag=instance.nodes[u];next_rows=[]
        for partial in rows:
            for row in bag.rows:
                if stats is not None:
                    stats['table_bit_inspections']+=len(row)
                    stats['row_pair_inspections']+=1
                assignment=dict(zip(bag.variables,row))
                if all(v not in partial or partial[v]==b for v,b in assignment.items()):
                    next_rows.append(partial|assignment)
        rows=next_rows
    return variables,{tuple(r[v] for v in variables) for r in rows}


def compile_ruler(instance:Instance,counters=None):
    """Try two reusable rewrite passes, then exact source checking.

    Pass 1: order triples plus affine triples defining adjacent differences.
    Pass 2: a disjoint cover of adjacent pairs; each join has four variables,
    one private variable is affine-defined and the other three form an order.
    These are syntax-free table tests. Unmatched or ambiguous inputs fall back.
    Optional counters report the work even when no exact ruler is recognized.
    """
    stats={'table_bit_inspections':0,'mark_inspections':0,'row_pair_inspections':0,
           'source_groups':0,'verification_assignment_records':0}
    def done(result):
        if counters is not None:
            counters.update(result.stats if result is not None else stats)
        return result
    groups=[];direct=True
    for u,bag in instance.nodes.items():
        stats['table_bit_inspections']+=len(bag.rows)*len(bag.variables)
        order=_order(bag.variables,bag.rows,stats)
        if order:
            groups.append({'sources':[u],'order':list(order)})
        else:
            rhs=_affine_triple(bag.variables,bag.rows,stats)
            if rhs is None:
                direct=False;break
            groups.append({'sources':[u],'equation':{'variables':list(bag.variables),'rhs':rhs}})
    if direct:
        result=_finish(instance,groups,stats)
        if result:
            result.stats['source_groups']=len(groups)
            result.stats['verification_assignment_records']=sum(1<<len(instance.nodes[g['sources'][0]].variables) for g in groups)
            return done(result)
    # Eligible pair joins are chosen only if they admit the exact rewrite.
    candidates={};by_node={u:[] for u in instance.nodes}
    for u,v in instance.edges:
        names=set(instance.nodes[u].variables)|set(instance.nodes[v].variables)
        if len(names)!=4:
            continue
        variables,rows=_join(instance,[u,v],stats)
        if len(rows)!=4:
            continue
        possible=[]
        for removed in variables:
            members=instance.members[removed]
            if len(members)>2 or any(node not in (u,v) for node in members):
                continue
            remaining=tuple(x for x in variables if x!=removed)
            js=[variables.index(x) for x in remaining]
            projection={tuple(row[j] for j in js) for row in rows}
            order=_order(remaining,projection,stats)
            if order is None or len(projection)!=len(rows):
                continue
            rj=variables.index(removed)
            for a,b in zip(order,order[1:]):
                aj,bj=variables.index(a),variables.index(b)
                values={row[rj]^row[aj]^row[bj] for row in rows}
                stats['mark_inspections']+=3*len(rows)
                if len(values)==1:
                    possible.append({'sources':[u,v],'order':list(order),
                                     'equation':{'variables':[removed,a,b],'rhs':next(iter(values))},
                                     'eliminated':removed})
        if possible:
            # Prefer removing a variable incident to both joined factors.
            # Ties may follow table column order; exact guarantees do not.
            possible.sort(key=lambda g:-len(instance.members[g['eliminated']]))
            candidates[u,v]=possible[0]
            by_node[u].append((u,v));by_node[v].append((u,v))
    if any(len(edges)!=1 for edges in by_node.values()):
        return done(None)
    groups=list(candidates.values())
    result=_finish(instance,groups,stats)
    if result:
        result.stats['source_groups']=len(groups)
        result.stats['verification_assignment_records']=16*len(groups)
    return done(result)


def verify_ruler(instance:Instance,model:Ruler,counters=None)->bool:
    """Independent truth-set equality plus global incidence/path verification.

    Checks each source group on ALL assignments, not only source rows. Every
    source node belongs to exactly one group. Every order edge joins consecutive
    state positions; their union covers the chain. Every other variable has one
    exact affine definition. This proves both directions of the global bijection.
    """
    counts={'audit_table_bit_inspections':0,'audit_mark_inspections':0,'audit_assignment_records':0}
    try:
        states=model.states;flags=model.flags
        if not states or len(set(states))!=len(states) or set(states)&set(flags):
            return False
        if set(states)|set(flags)!=set(instance.variables):
            return False
        pos={v:i for i,v in enumerate(states)}
        used=[];covered=set();defs=set()
        for g in model.proof['groups']:
            sources=g['sources'];used.extend(sources)
            if len(sources) not in (1,2) or len(set(sources))!=len(sources):
                return False
            if len(sources)==2 and sources[1] not in instance.adjacency[sources[0]]:
                return False
            names=tuple(dict.fromkeys(v for u in sources for v in instance.nodes[u].variables))
            if len(names)>4:
                return False
            order=g.get('order',[]);eq=g.get('equation')
            if 'eliminated' in g and (len(sources)!=2 or not eq):
                return False
            if order:
                if len(order)!=3 or len(set(order))!=3 or any(v not in pos for v in order):
                    return False
                for a,b in zip(order,order[1:]):
                    if pos[b]!=pos[a]+1:
                        return False
                    covered.add(pos[b])
            if eq:
                eqvars=eq['variables']
                outside=[v for v in eqvars if v in flags]
                if len(eqvars)!=3 or len(set(eqvars))!=3 or len(outside)!=1 or eq['rhs'] not in (0,1):
                    return False
                flag=outside[0];f=flags[flag]
                if 'eliminated' in g:
                    members=instance.members[flag]
                    if (g['eliminated']!=flag or len(members)>2 or
                            any(node not in sources for node in members)):
                        return False
                if flag in defs or f['rhs']!=eq['rhs'] or f['sources']!=sources:
                    return False
                defs.add(flag)
                endpoints=[pos[v] for v in eqvars if v!=flag]
                if sorted(endpoints)!=[f['position']-1,f['position']]:
                    return False
            truth={}
            for u in sources:
                bag=instance.nodes[u]
                counts['audit_table_bit_inspections']+=len(bag.rows)*len(bag.variables)
                truth[u]=set(bag.rows)
            for bits in product((0,1),repeat=len(names)):
                counts['audit_assignment_records']+=1
                a=dict(zip(names,bits))
                # A membership mark in each at-most-16-row local truth set.
                counts['audit_mark_inspections']+=len(sources)+2*max(0,len(order)-1)+(4 if eq else 0)
                source=all(tuple(a[v] for v in instance.nodes[u].variables) in truth[u] for u in sources)
                formula=all(a[x]>=a[y] for x,y in zip(order,order[1:]))
                if eq:
                    formula &= (a[eq['variables'][0]]^a[eq['variables'][1]]^a[eq['variables'][2]])==eq['rhs']
                if source!=formula:
                    return False
        return (len(used)==len(set(used)) and set(used)==set(instance.nodes)
                and covered==set(range(1,len(states))) and defs==set(flags))
    except (KeyError,TypeError,IndexError,ValueError):
        return False
    finally:
        if counters is not None:
            counters.update(counts)


class CutIndex:
    """Range additions count commitments excluding each cut.

    Segment records store (minimum exclusion count, lazy addition, multiplicity
    of minimum). Reading any one record charges three scalar mark inspections.
    One update changes O(log h) records. Query counters are separate. Source
    tables are not read during these operations. Full witness/output is O(h).
    """
    def __init__(self,model:Ruler):
        self.model=model;self.n=model.cut_count
        self.position={v:i for i,v in enumerate(model.states)}
        self.commitments={}
        self.tree=[(0,0,0)]*(4*self.n)
        self._build(1,0,self.n-1)
        self._reads=0;self._changed=set()
        self.last_update_stats={'table_bit_inspections':0,'mark_inspections':0,'affected_records':0}
        self.last_query_stats=dict(self.last_update_stats)

    def _build(self,i,lo,hi):
        self.tree[i]=(0,0,hi-lo+1)
        if lo<hi:
            mid=(lo+hi)//2
            self._build(2*i,lo,mid);self._build(2*i+1,mid+1,hi)

    def _read(self,i):
        self._reads+=3
        return self.tree[i]

    def _write(self,i,value):
        if self._read(i)!=value:
            self.tree[i]=value;self._changed.add(('segment',i))

    def _add(self,i,lo,hi,left,right,delta):
        if right<lo or hi<left:
            return
        mn,lazy,count=self._read(i)
        if left<=lo and hi<=right:
            self._write(i,(mn+delta,lazy+delta,count));return
        mid=(lo+hi)//2
        self._add(2*i,lo,mid,left,right,delta)
        self._add(2*i+1,mid+1,hi,left,right,delta)
        am,_,ac=self._read(2*i);bm,_,bc=self._read(2*i+1)
        minimum=min(am,bm)
        self._write(i,(lazy+minimum,lazy,(ac if am==minimum else 0)+(bc if bm==minimum else 0)))

    def _ranges(self,var,bit):
        if var in self.position:
            self._reads+=1
            j=self.position[var]
            return [(0,j)] if bit else [(j+1,self.n-1)]
        if var not in self.model.flags:
            raise KeyError(var)
        f=self.model.flags[var];p=f['position']
        self._reads+=2
        return [(p,p)] if bit==f['rhs'] else [(0,p-1),(p+1,self.n-1)]

    def set_commitment(self,var,bit):
        if var not in self.position and var not in self.model.flags:
            raise KeyError(var)
        if bit is not None and (type(bit) is not int or bit not in (0,1)):
            raise ValueError('commitment must be 0, 1, or None')
        self._reads=0;self._changed=set()
        self._reads+=2  # presence and old bit, if present
        old=self.commitments.get(var)
        if old!=bit:
            if old is not None:
                for lo,hi in self._ranges(var,old):
                    if lo<=hi:self._add(1,0,self.n-1,lo,hi,-1)
                del self.commitments[var]
            if bit is not None:
                self.commitments[var]=bit
                for lo,hi in self._ranges(var,bit):
                    if lo<=hi:self._add(1,0,self.n-1,lo,hi,1)
            self._changed.add(('commitment',var))
        self.last_update_stats={'table_bit_inspections':0,'mark_inspections':self._reads,
                                'affected_records':len(self._changed)}

    def _query(self,i,lo,hi,left,right,carry=0):
        if right<lo or hi<left:return (inf,0)
        mn,lazy,count=self._read(i)
        if left<=lo and hi<=right:return (mn+carry,count)
        mid=(lo+hi)//2
        a,ac=self._query(2*i,lo,mid,left,right,carry+lazy)
        b,bc=self._query(2*i+1,mid+1,hi,left,right,carry+lazy)
        v=min(a,b)
        return v,(ac if a==v else 0)+(bc if b==v else 0)

    def _zeros(self,lo,hi):
        if lo>hi:return 0
        mn,count=self._query(1,0,self.n-1,lo,hi)
        return count if mn==0 else 0

    def _query_done(self):
        self.last_query_stats={'table_bit_inspections':0,'mark_inspections':self._reads,'affected_records':0}

    def count(self):
        self._reads=0
        mn,_,count=self._read(1)
        self._query_done()
        return count if mn==0 else 0

    def domain(self,var):
        self._reads=0
        if var in self.position:
            self._reads+=1
            j=self.position[var]
            ans=tuple(b for b,c in [(0,self._zeros(0,j)),(1,self._zeros(j+1,self.n-1))] if c)
        elif var in self.model.flags:
            f=self.model.flags[var];p=f['position'];rhs=f['rhs']
            self._reads+=2
            at=self._zeros(p,p);other=self._zeros(0,p-1)+self._zeros(p+1,self.n-1)
            ans=tuple(b for b in (0,1) if (other if b==rhs else at))
        else:raise KeyError(var)
        self._query_done();return ans

    def _extreme(self,right):
        self._reads=0
        mn,_,_=self._read(1)
        if mn!=0:self._query_done();return None
        i,lo,hi,carry=1,0,self.n-1,0
        while lo<hi:
            _,lazy,_=self._read(i);carry+=lazy;mid=(lo+hi)//2
            preferred=2*i+int(right)
            child_min,_,_=self._read(preferred)
            if child_min+carry==0:
                if right:lo=mid+1;i=2*i+1
                else:hi=mid;i=2*i
            else:
                if right:hi=mid;i=2*i
                else:lo=mid+1;i=2*i+1
        self._query_done();return lo

    def first(self):return self._extreme(False)
    def last(self):return self._extreme(True)

    def witness(self):
        t=self.first()
        result=self.model.assignment(t) if t is not None else None
        if result is not None:
            self.last_query_stats['mark_inspections']+=len(self.model.states)+2*len(self.model.flags)
            self.last_query_stats['assignment_bits_written']=len(result)
        return result

    def storage(self):
        # Counts/lazy magnitudes bounded by number of named variables; a signed
        # lazy field is allowed. Count multiplicity <=number of cut positions.
        used=2*self.n-1
        c=max(1,len(self.model.variables).bit_length())
        h=max(1,self.n.bit_length())
        return {'segment_records':used,'segment_value_bits':used*(2*c+1+h),
                'commitment_bits':2*len(self.model.variables),
                'state_and_flag_index_bits':(len(self.model.states)+len(self.model.flags))*h,
                'python_heap_bytes':'not measured','source_and_identifier_storage':'additional; see engine.storage and report'}
