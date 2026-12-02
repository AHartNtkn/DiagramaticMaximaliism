"""Exact synthesis in the finite, typed Q106 coupling catalogue.

Evaluation never branches on a source element identifier. Matrix coefficients,
coordinate maps and geometric frames are fixed parameters of the witness.
"""
from fractions import Fraction
from itertools import combinations, permutations, product


KINDS = ('affine','lattice','permute','simplex','matrix_action','projective')


def number(x):
    return Fraction(*x) if type(x) is list else x


def vector(row):
    return [number(x) for x in row]


def enc(x, field='Q'):
    if field != 'Q':
        return int(x) % field
    x = Fraction(x)
    return [x.numerator,x.denominator]


def encvec(row,field='Q'):
    return [enc(x,field) for x in row]


def norm(x,field):
    return x % field if field != 'Q' else Fraction(x)


def linear_solve(matrix, rhs, field='Q', variables=None):
    """A solution with free variables zero, or None; all arithmetic exact."""
    width = variables if variables is not None else (len(matrix[0]) if matrix else 0)
    rows = [[norm(x,field) for x in row]+[norm(y,field)] for row,y in zip(matrix,rhs)]
    pivotrow, pivots = 0, []
    for col in range(width):
        at = next((i for i in range(pivotrow,len(rows)) if rows[i][col]),None)
        if at is None:
            continue
        rows[pivotrow],rows[at]=rows[at],rows[pivotrow]
        lead = rows[pivotrow][col]
        inv = 1/lead if field=='Q' else pow(lead,-1,field)
        rows[pivotrow]=[norm(x*inv,field) for x in rows[pivotrow]]
        for i,row in enumerate(rows):
            if i!=pivotrow and row[col]:
                coeff=row[col]
                rows[i]=[norm(a-coeff*b,field) for a,b in zip(row,rows[pivotrow])]
        pivots.append(col)
        pivotrow+=1
        if pivotrow==len(rows):
            break
    if any(not any(row[:width]) and row[width] for row in rows):
        return None
    answer=[norm(0,field)]*width
    for i,col in enumerate(pivots):
        answer[col]=rows[i][width]
    return answer


def inverse(matrix,field='Q'):
    n=len(matrix)
    columns=[]
    for j in range(n):
        col=linear_solve(matrix,[int(i==j) for i in range(n)],field,n)
        if col is None:
            return None
        columns.append(col)
    return [[columns[j][i] for j in range(n)] for i in range(n)]


def matvec(matrix, row, field='Q'):
    return [norm(sum(a*b for a,b in zip(r,row)),field) for r in matrix]


def field_of(c):
    d=c['domain']
    if d['kind']=='Q':
        return 'Q'
    if d['kind']=='Fp':
        return d['p']
    return None


def numeric_in(c,field):
    kind=c['domain']['kind']
    if kind in ('chain_product','singleton'):
        return True
    if field=='Q':
        return kind in ('Q','orthogonal_blocks')
    return kind=='Fp' and c['domain']['p']==field


def all_refs(op,selected):
    return [({'argument':a,'factor':j}, factor['candidate'])
            for a,s in enumerate(op['inputs']) for j,factor in enumerate(selected[s])]


def _row(inputs,ref):
    return inputs[ref['argument']][ref['factor']]


def _prepare(desc,output):
    kind=desc['kind']
    if kind=='constant':
        value=vector(desc['value'])
        return lambda rows:value
    if kind=='projection':
        return lambda rows:_row(rows,desc['input'])
    if kind=='affine':
        field=desc['field']
        matrices=[[vector(r) for r in m] for m in desc['matrices']]
        offset=vector(desc['offset'])
        def evaluate(rows):
            answer=offset[:]
            for ref,matrix in zip(desc['inputs'],matrices):
                part=matvec(matrix,_row(rows,ref),field)
                answer=[norm(a+b,field) for a,b in zip(answer,part)]
            return answer
        return evaluate
    if kind=='lattice':
        def evaluate(rows):
            values=[v for ref in desc['inputs'] for v in _row(rows,ref)]
            output=[]
            for r in desc['rows']:
                if r['op']=='constant':output.append(r['value'])
                elif r['op']=='coordinate':output.append(values[r['index']])
                elif r['op']=='min':output.append(min(values[i] for i in r['indices']))
                else:output.append(max(values[i] for i in r['indices']))
            return output
        return evaluate
    if kind=='permute':
        ports=desc['ports']
        def evaluate(rows):
            g,x=_row(rows,desc['group']),_row(rows,desc['target'])
            y=x[:]
            for i in range(len(g)):
                y[ports[g[i]]]=x[ports[i]]
            return y
        return evaluate
    if kind=='simplex':
        field=field_of(output)
        vertices=[vector(v) for v in desc['vertices']]
        d=len(vertices)-1
        basis=[[norm(vertices[j][i]-vertices[-1][i],field) for j in range(d)] for i in range(d)]
        inv=inverse(basis,field)
        if inv is None:raise ValueError('singular simplex frame')
        def evaluate(rows):
            g,x=_row(rows,desc['group']),_row(rows,desc['target'])
            bary=matvec(inv,[norm(a-b,field) for a,b in zip(x,vertices[-1])],field)
            bary.append(norm(1-sum(bary),field))
            moved=[0]*len(g)
            for i in range(len(g)):
                moved[g[i]]=bary[i]
            return [norm(sum(moved[j]*vertices[j][i] for j in range(len(g))),field) for i in range(d)]
        return evaluate
    if kind=='matrix_action':
        change=[vector(r) for r in desc['change']]
        inv=inverse(change)
        if inv is None:raise ValueError('singular matrix-action frame')
        offset=vector(desc['offset'])
        ranks=desc['blocks']
        def evaluate(rows):
            data,x=_row(rows,desc['group']),_row(rows,desc['target'])
            source=matvec(inv,[a-b for a,b in zip(x,offset)])
            moved=[]
            a=b=0
            for rank in ranks:
                matrix=[data[a+i*rank:a+(i+1)*rank] for i in range(rank)]
                moved.extend(matvec(matrix,source[b:b+rank]))
                a+=rank*rank;b+=rank
            return [a+b for a,b in zip(matvec(change,moved),offset)]
        return evaluate
    if kind=='projective':
        p=desc['prime'];matrix=desc['matrix']
        def evaluate(rows):
            y=matvec(matrix,_row(rows,desc['input']),p)
            lead=next((x for x in y if x),None)
            if lead is None:raise ValueError('zero projective vector')
            return [x*pow(lead,-1,p)%p for x in y]
        return evaluate
    raise ValueError('unknown coupling primitive '+str(kind))


def _data(spec,op,selected):
    sizes={s['id']:len(s['elements']) for s in spec['sorts']}
    rows=[]
    for args,value in zip(product(*(range(sizes[s]) for s in op['inputs'])),op['table']):
        inputs=[[vector(f['candidate']['coordinates'][f['partition'][a]]) for f in selected[s]]
                for s,a in zip(op['inputs'],args)]
        targets=[vector(f['candidate']['coordinates'][f['partition'][value]]) for f in selected[op['output']]]
        rows.append((args,inputs,targets))
    return rows


def component_matches(desc,output,index,data):
    try:
        evaluate=_prepare(desc,output)
        return all(evaluate(inputs)==targets[index] for _,inputs,targets in data)
    except (ValueError,ZeroDivisionError,IndexError):
        return False


def plan_matches(spec,op,selected,plan):
    data=_data(spec,op,selected)
    output=selected[op['output']]
    return len(plan['components'])==len(output) and all(
        component_matches(desc,f['candidate'],i,data) for i,(desc,f) in enumerate(zip(plan['components'],output)))


def support(plan):
    return {d['kind'] for d in plan['components'] if d['kind'] not in ('constant','projection')}


def _affine(output,index,refs,data):
    field=field_of(output)
    if field is None:return None
    eligible=[(r,c) for r,c in refs if numeric_in(c,field)]
    rows=[[norm(1,field)]+[norm(v,field) for r,_ in eligible for v in _row(inputs,r)]
          for _,inputs,_ in data]
    width=len(rows[0])
    solutions=[]
    for j in range(output['dimension']):
        solution=linear_solve(rows,[targets[index][j] for _,_,targets in data],field,width)
        if solution is None:return None
        solutions.append(solution)
    matrices=[];start=1
    for _,c in eligible:
        matrices.append([encvec(s[start:start+c['dimension']],field) for s in solutions])
        start+=c['dimension']
    return {'kind':'affine','field':field,'inputs':[r for r,_ in eligible],
            'matrices':matrices,'offset':encvec([s[0] for s in solutions],field)}


def _lattice(output,index,refs,data):
    if output['domain']['kind']!='chain_product':return None
    eligible=[(r,c) for r,c in refs if c['domain']['kind']=='chain_product']
    lengths=[length for _,c in eligible for length in c['domain']['lengths']]
    rows=[[v for r,_ in eligible for v in _row(inputs,r)] for _,inputs,_ in data]
    out=[]
    for j,bound in enumerate(output['domain']['lengths']):
        expected=[targets[index][j] for _,_,targets in data]
        options=[({'op':'constant','value':v},[v]*len(data)) for v in range(bound)]
        options.extend(({'op':'coordinate','index':i},[row[i] for row in rows])
                       for i,length in enumerate(lengths) if length<=bound)
        for a,b in combinations(range(len(lengths)),2):
            if min(lengths[a],lengths[b])<=bound:
                options.append(({'op':'min','indices':[a,b]},[min(row[a],row[b]) for row in rows]))
            if max(lengths[a],lengths[b])<=bound:
                options.append(({'op':'max','indices':[a,b]},[max(row[a],row[b]) for row in rows]))
        found=next((desc for desc,values in options if values==expected),None)
        if found is None:return None
        out.append(found)
    return {'kind':'lattice','inputs':[r for r,_ in eligible],'rows':out}


def _permute(output,index,refs,data,target_refs):
    kind=output['domain']['kind']
    if kind!='chain_product':return None
    if kind=='chain_product' and len(set(output['domain']['lengths']))>1:return None
    for gr,g in refs:
        if g['domain']['kind']!='permutation' or g['dimension']!=output['dimension']:continue
        for tr,t in refs:
            if (tr['argument'],tr['factor']) not in target_refs:continue
            if gr['argument']==tr['argument'] or t['domain']!=output['domain'] or t['dimension']!=output['dimension']:continue
            for ports in permutations(range(g['dimension'])):
                desc={'kind':'permute','group':gr,'target':tr,'ports':list(ports)}
                if component_matches(desc,output,index,data):return desc
    return None


def _simplex(output,index,refs,data,target_refs):
    field=field_of(output)
    if field is None:return None
    for gr,g in refs:
        if g['domain']['kind']!='permutation' or g['dimension']!=output['dimension']+1:continue
        for tr,t in refs:
            if (tr['argument'],tr['factor']) not in target_refs:continue
            if gr['argument']==tr['argument'] or t['domain']!=output['domain'] or t['dimension']!=output['dimension']:continue
            d=g['dimension']
            for indices in permutations(range(len(t['coordinates'])),d):
                desc={'kind':'simplex','group':gr,'target':tr,
                      'vertices':[t['coordinates'][i] for i in indices]}
                if component_matches(desc,output,index,data):return desc
    return None


def _matrix_action(output,index,refs,data,target_refs):
    if output['domain']['kind']!='Q':return None
    for gr,g in refs:
        if g['domain']['kind']!='orthogonal_blocks':continue
        ranks=[b['size'] for b in g['domain']['blocks']]
        if sum(ranks)!=output['dimension']:continue
        for tr,t in refs:
            if (tr['argument'],tr['factor']) not in target_refs:continue
            if gr['argument']==tr['argument'] or t['domain']!=output['domain'] or t['dimension']!=output['dimension']:continue
            points=[vector(x) for x in t['coordinates']]
            n=len(points);dim=output['dimension']
            center=[sum(v[j] for v in points)/n for j in range(dim)]
            frames=[]
            for rank in ranks:
                blocks=[]
                for indices in permutations(range(n),rank+1):
                    columns=[[points[i][j]-points[indices[-1]][j] for j in range(dim)] for i in indices[:-1]]
                    blocks.append(columns)
                frames.append(blocks)
            for blocks in product(*frames):
                columns=[column for block in blocks for column in block]
                change=[[columns[j][i] for j in range(dim)] for i in range(dim)]
                if inverse(change) is None:continue
                desc={'kind':'matrix_action','group':gr,'target':tr,'blocks':ranks,
                      'change':[encvec(row) for row in change],'offset':encvec(center)}
                if component_matches(desc,output,index,data):return desc
    return None


def _projective(output,index,refs,data):
    if output['domain']['kind']!='projective':return None
    p=output['domain']['characteristic']
    for ref,c in refs:
        if c['domain']['kind']!='projective' or c['domain']['characteristic']!=p:continue
        mapping={};compatible=True
        for _,inputs,targets in data:
            key=tuple(_row(inputs,ref));value=targets[index]
            if key in mapping and mapping[key]!=value:
                compatible=False;break
            mapping[key]=value
        frame=[(1,0,0),(0,1,0),(0,0,1),(1,1,1)]
        if not compatible or any(x not in mapping for x in frame):continue
        columns=[mapping[x] for x in frame[:3]]
        matrix=[[columns[j][i] for j in range(3)] for i in range(3)]
        inv=inverse(matrix,p)
        if inv is None:continue
        scales=matvec(inv,mapping[frame[-1]],p)
        if not all(scales):continue
        matrix=[[matrix[i][j]*scales[j]%p for j in range(3)] for i in range(3)]
        desc={'kind':'projective','input':ref,'matrix':matrix,'prime':p}
        if component_matches(desc,output,index,data):return desc
    return None


def _cycle_obstructions(spec,op,selected):
    if len(op['inputs'])!=2:return []
    sizes={s['id']:len(s['elements']) for s in spec['sorts']}
    answer=[]
    for argument,sid in enumerate(op['inputs']):
        if sid!=op['output'] or len(selected[sid])!=1:continue
        other=1-argument
        for factor,f in enumerate(selected[sid]):
            c=f['candidate']
            if c['domain']['kind']!='Q' or c['dimension']!=1:continue
            for fixed in range(sizes[op['inputs'][other]]):
                mapping=[]
                for x in range(sizes[sid]):
                    args=[fixed,x] if argument==1 else [x,fixed]
                    index=args[0]*sizes[op['inputs'][1]]+args[1]
                    mapping.append(op['table'][index])
                for x in range(sizes[sid]):
                    cycle=[];at=x
                    while at not in cycle:
                        cycle.append(at);at=mapping[at]
                    if at==x and len(cycle)>=3 and len({f['partition'][a] for a in cycle})==len(cycle):
                        answer.append({'kind':'rational_line_cycle','output_factor':factor,
                                       'target_argument':argument,'fixed':fixed,'cycle':cycle,
                                       'scope':'affine maps over Q on a one-dimensional target'})
                        break
                if answer and answer[-1]['output_factor']==factor:break
    return answer


def discover(spec,op,selected):
    data=_data(spec,op,selected)
    refs=all_refs(op,selected)
    enabled=set(spec.get('policy',{}).get('coupling',KINDS))
    constructors={'affine':_affine,'lattice':_lattice,'permute':_permute,'simplex':_simplex,
                  'matrix_action':_matrix_action,'projective':_projective}
    possibilities=[];failed=[]
    for i,factor in enumerate(selected[op['output']]):
        output=factor['candidate'];options=[]
        target_refs={(a,i) for a,sid in enumerate(op['inputs']) if sid==op['output']}
        values=[targets[i] for _,_,targets in data]
        if all(v==values[0] for v in values):
            options.append({'kind':'constant','value':output['coordinates'][factor['partition'][op['table'][0]]]})
        for ref,c in refs:
            if (ref['argument'],ref['factor']) in target_refs:
                desc={'kind':'projection','input':ref}
                if component_matches(desc,output,i,data):
                    options.append(desc);break
        if options:
            possibilities.append(options[:1]);continue
        for kind in KINDS:
            if kind in enabled:
                if kind in ('permute','simplex','matrix_action'):
                    desc=constructors[kind](output,i,refs,data,target_refs)
                else:
                    desc=constructors[kind](output,i,refs,data)
                if desc is not None:options.append(desc)
        possibilities.append(options)
        if not options:failed.append(i)
    bysupport={}
    if not failed:
        for components in product(*possibilities):
            plan={'components':list(components)}
            bysupport.setdefault(tuple(sorted(support(plan))),plan)
    minimal=[key for key in sorted(bysupport) if not any(set(other)<set(key) for other in bysupport)]
    obstructions=[]
    if failed:
        obstructions.append({'kind':'coupling_catalogue_empty','output_factors':failed,
                             'scope':'the declared finite typed primitive catalogue'})
        obstructions.extend(_cycle_obstructions(spec,op,selected))
    return {'plans':[bysupport[key] for key in minimal],'obstructions':obstructions}
