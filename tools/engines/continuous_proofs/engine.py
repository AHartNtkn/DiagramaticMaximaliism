"""Derive exact continuous geometry by mathematical syntax, never by a world tag."""
from __future__ import annotations
import itertools
import sympy as sp
from symbolic import Language, Passes, Unsupported, digest, text, matrix_text, real_conditions, xlogx
from analytic import analyze_slice


def derive_quadratic(lang, task, task_index, passes):
    variables = [lang.symbols[x] for x in task['variables']]
    if len(variables) != 2: raise Unsupported('quadratic graph rule needs two base coordinates')
    a,b = variables
    height = lang.parse(task['lhs'])
    target = lang.parse(task['rhs'])
    if not height.is_Symbol: raise Unsupported('quadratic graph height must be one state coordinate')
    choices = []
    for raw in lang.spec.get('equations', []):
        equation = lang.parse(raw)
        try: poly=sp.Poly(equation,height)
        except sp.PolynomialError: continue
        if poly.degree()==2 and poly.nth(1)==0 and poly.nth(2)!=0:
            Q=sp.cancel(-poly.nth(0)/poly.nth(2))
            if not Q.has(height): choices.append(Q)
    if len(choices)!=1: raise Unsupported('need one unambiguous quadratic graph relation')
    Q=sp.expand(choices[0]);poly=sp.Poly(Q,a,b)
    if poly.total_degree()>2 or any(sum(m)!=2 for m,c in poly.terms() if c!=0):
        raise Unsupported('quadratic graph must be homogeneous in its base coordinates')
    _,hessian=passes.jet(Q,variables,'quadratic:'+str(task_index))
    exchange=passes.symmetry(Q,{a:b,b:a},'quadratic:'+str(task_index))
    comparison=sp.factor(Q-target**2)
    exchange_matrix=sp.Matrix([[0,1],[1,0]])
    eigenvectors=[]
    for eigenvalue in [1,-1]:
        eigenvector=(exchange_matrix-eigenvalue*sp.eye(2)).nullspace()[0]
        eigenvectors.append([int(x/eigenvector[0]) for x in eigenvector])
    result={'task':task_index,'variables':[str(a),str(b)],'height':str(height),
            'radicand':text(Q),'target':text(target), 'exchange_residual':text(exchange),
            'homogeneity_residual':text(sp.expand(a*sp.diff(Q,a)+b*sp.diff(Q,b)-2*Q)),
            'matrix':matrix_text(hessian/2),'exchange_matrix':[[0,1],[1,0]],
            'exchange_eigenvectors':eigenvectors,'comparison':text(comparison)}
    m,d,t=sp.symbols('m d t',real=True)
    mapping={a:m+d,b:m-d}
    reduced=passes.pullback(Q,mapping,'quadratic:'+str(task_index))
    target_reduced=passes.pullback(target,mapping,'target:'+str(task_index))
    if reduced is not None:
        result.update(pullback={str(k):text(v) for k,v in mapping.items()},reduced=text(reduced),
                      target_reduced=text(target_reduced),
                      coefficients=[text(sp.expand(reduced).coeff(m,2)),
                                    text(sp.expand(reduced).coeff(m,1).coeff(d,1)),
                                    text(sp.expand(reduced).coeff(d,2))],
                      domain_pullback=['m+d > 0','m-d > 0',str(height)+' >= 0'],
                      comparison_reduced=text(sp.factor(comparison.subs(mapping,simultaneous=True))))
    loci=passes.zero_locus([comparison,a,b,Q],variables,'quadratic:'+str(task_index))
    if loci is not None:
        result['equality']=text(loci[0])
        result['boundary']=[text(loci[1]),text(loci[2]),text(loci[3]),text(loci[0])]
    if reduced is not None and passes.enabled('levels'):
        level=passes.level(height**2,reduced,'quadratic:'+str(task_index))
        result['level_equation']=text(level)
        if exchange==0 and sp.expand(target-(a+b)/2)==0:
            A=-sp.expand(level).coeff(m,2);B=-sp.expand(level).coeff(d,2)
            ss={'A':text(A),'B':text(B),'normalized':text(A+B*t),'t_domain':['t >= 0','t < 1'],
                'global_real_conditions':[text(A)+' >= 0',text(A+B)+' >= 0'],
                'global_upper_conditions':[text(A)+' <= 1',text(A+B)+' <= 1'],
                'global_lower_conditions':[text(A)+' >= 1',text(A+B)+' >= 1']}
            if passes.enabled('critical'):
                ss.update(parameter_boundaries=[text(x) for x in [A,B,A+B,A-1,A+B-1]],
                          equality_polynomial=text(A+B*t-1))
            result['symmetric']=ss
        elif sp.Poly(target,a,b).total_degree()==1:
            u=sp.diff(target,a);v=sp.diff(target,b)
            K=sp.cancel(comparison/(a-b)**2)
            if sp.simplify(u+v-1)==0 and not K.has(a,b):
                s,r=sp.symbols('s r',real=True);weighted_map={a:s+v*r,b:s-u*r}
                rr=passes.pullback(Q,weighted_map,'weighted:'+str(task_index))
                result['variance']={'weights':[text(u),text(v)],'factor':text(K),
                                    'pullback':{str(k):text(z) for k,z in weighted_map.items()},
                                    'reduced':text(rr),'target':'s',
                                    'open_bounds':[text(r)+' > '+text(-s/v),text(r)+' < '+text(s/u)],
                                    'exchange_parameter_locus':text(sp.expand(exchange).coeff(a,2))}
    return result


def derive_probability(lang, passes):
    data=lang.probability
    if len(data['axes'])!=3 or data['shape']!=[2,2,2]:
        raise Unsupported('entropy geometric rules currently require three binary axes')
    axes=data['axes']; coords=data['coordinates'];p=[lang.symbols[n] for n in coords]
    subsets=[tuple(k.split(',')) for k in lang.marginal_indices]
    M=sp.Matrix([[int(bool(set(S)&set(T))) for T in subsets] for S in subsets])
    x,y,z=axes
    indices={outcome:i for i,outcome in enumerate(itertools.product(range(2),repeat=3))}
    pz=[sum(p[indices[i,j,k]] for i in range(2) for j in range(2)) for k in range(2)]
    pxz={(i,k):sum(p[indices[i,j,k]] for j in range(2)) for i in range(2) for k in range(2)}
    pyz={(j,k):sum(p[indices[i,j,k]] for i in range(2)) for j in range(2) for k in range(2)}
    numerators=[];denominators=[];eqs=[]
    for i,j,k in itertools.product(range(2),repeat=3):
        numerators.append(sp.expand(pxz[i,k]*pyz[j,k]));denominators.append(pz[k])
        eqs.append(sp.expand(p[indices[i,j,k]]*pz[k]-pxz[i,k]*pyz[j,k]))
    minors=[p[indices[0,0,k]]*p[indices[1,1,k]]-p[indices[0,1,k]]*p[indices[1,0,k]] for k in range(2)]
    xy=lang.marginal(','.join(sorted([x,y])));px=lang.marginal(x);py=lang.marginal(y)
    uq=[sp.expand(a*b) for a in px for b in py]
    out={'axes':axes,'coordinates':coords,'marginals':lang.marginal_indices,
         'entropy_incidence':[[int(v) for v in row] for row in M.tolist()],
         'atom_inverse':matrix_text(M.inv()),'interaction_coefficients':[(-1)**(len(S)+1) for S in subsets],
         'q_numerators':[text(v) for v in numerators],'q_denominators':[text(v) for v in denominators],
         'unconditional_q':[text(v) for v in uq], 'witnesses':[],'slices':[]}
    loci=passes.zero_locus(minors,p,'conditional-rank')
    if loci is not None:
        out['conditional_minors']=[text(v) for v in loci]
        out['independence_equations']=[text(v) for v in eqs]
    corner={}
    for point in lang.spec.get('points',[]):
        values=[lang.parse(point['values'][name]) for name in coords]
        if any(not v.is_Rational or v<0 for v in values) or sum(values)!=1:
            raise ValueError('probability witness must be a nonnegative normalized rational vector')
        corner[point['name']]=values
        entropies=[sp.simplify(sp.expand_log(lang.entropy(','.join(S),values),force=True)) for S in subsets]
        ed={','.join(S):v for S,v in zip(subsets,entropies)}
        key=lambda *a:','.join(sorted(a))
        mutual=sp.simplify(ed[x]+ed[y]-ed[key(x,y)])
        conditional=sp.simplify(ed[key(x,z)]+ed[key(y,z)]-ed[z]-ed[key(x,y,z)])
        atoms=M.inv()*sp.Matrix(entropies)
        out['witnesses'].append({'name':point['name'],'probabilities':[text(v) for v in values],
                                 'entropies':[text(sp.expand_log(v,force=True)) for v in entropies],
                                 'venn_atoms':[text(sp.expand_log(v,force=True)) for v in atoms],
                                 'mutual':text(sp.expand_log(mutual,force=True)),
                                 'conditional':text(sp.expand_log(conditional,force=True)),
                                 'interaction':text(sp.expand_log(mutual-conditional,force=True))})
    for sl in lang.spec.get('slices',[]):
        parameters=[sp.Symbol(n,real=True) for n in sl['parameters']]
        vertices=sl['vertices']
        if len(vertices)!=len(parameters)+1 or not all(n in corner for n in vertices):
            raise ValueError('affine simplex slice must have one more vertex than parameters')
        weights=[1-sum(parameters)]+parameters
        mapping={p[i]:sp.expand(sum(w*corner[v][i] for w,v in zip(weights,vertices))) for i in range(len(p))}
        if not passes.enabled('pullback'): continue
        mp={coord:text(passes.pullback(symbol,mapping,'simplex:'+sl['name'])) for coord,symbol in zip(coords,p)}
        values=[mapping[v] for v in p]
        args={','.join(S):[text(a) for a in lang.marginal(','.join(S),values)] for S in subsets}
        interaction=sum((-1)**(len(S)+1)*lang.entropy(','.join(S),values) for S in subsets)
        record={'name':sl['name'],'parameters':sl['parameters'],'map':mp,'entropy_arguments':args,
                'interaction':text(interaction)}
        if passes.enabled('critical'):
            record['analytic']=analyze_slice(interaction,sl['parameters'],passes.jet)
        if passes.enabled('critical'):
            record['conditional_minors']=[text(sp.factor(passes.pullback(v,mapping,'slice-rank:'+sl['name']))) for v in minors]
            record['pair_minor']=text(sp.factor(passes.pullback(xy[0]*xy[3]-xy[1]*xy[2],mapping,'slice-rank:'+sl['name'])))
        out['slices'].append(record)
    if passes.enabled('levels'):
        u,v=sp.symbols('u v',real=True)
        zero=passes.level(u,v,'entropy-cone')
        out['geometry']={'coordinates':[f'I({x};{y})',f'I({x};{y}|{z})'],'zero_polynomial':text(zero),
                         'sqrt_map':'componentwise sqrt','distance_factor':'1/log(2)'}
    return out


def finite_equilibria(vector,states):
    try:
        solutions=sp.solve(vector,states,dict=True)
    except (NotImplementedError,ValueError) as exc:
        raise Unsupported('finite exact equilibrium solve unavailable') from exc
    if not isinstance(solutions,list): raise Unsupported('equilibrium solution set not finite')
    values=[]
    for solution in solutions:
        if any(s not in solution for s in states): raise Unsupported('positive-dimensional equilibrium set')
        point=[sp.simplify(solution[s]) for s in states]
        if any(v.free_symbols & set(states) for v in point): raise Unsupported('incomplete state elimination')
        cond=real_conditions(point)
        if cond is not None:values.append((point,cond))
    return sorted(values,key=lambda pair:tuple(sp.default_sort_key(v) for v in pair[0]))


def derive_flow(lang,functional_id,field_id,passes):
    states=[lang.symbols[v] for v in lang.spec['states']]
    if len(states) not in (1,2): raise Unsupported('flow geometry currently has dimension one or two')
    scalar=lang.parse(lang.spec['functionals'][functional_id])
    field=lang.spec['fields'][field_id]
    if set(field)!=set(lang.spec['states']): raise ValueError('field needs every state derivative')
    vector=[lang.parse(field[str(s)]) for s in states]
    gradient,hessian=passes.jet(scalar,states,'scalar:'+functional_id)
    jacobian=sp.Matrix(vector).jacobian(states)
    lie=sp.factor(sum(g*f for g,f in zip(gradient,vector)))
    out={'functional':functional_id,'field':field_id,'states':[str(s) for s in states],
         'scalar':text(scalar),'vector':[text(v) for v in vector],
         'gradient':[text(v) for v in gradient],'hessian':matrix_text(hessian),
         'lie':text(lie),'divergence':text(sp.trace(jacobian)),'jacobian':matrix_text(jacobian)}
    loci=passes.zero_locus(vector,states,'equilibrium:'+field_id)
    if loci is not None:
        eq=[];lam=sp.Symbol('lambda',real=True)
        for point,conditions in finite_equilibria(loci,states):
            mapping=dict(zip(states,point));j=sp.simplify(jacobian.subs(mapping,simultaneous=True))
            trace=sp.simplify(sp.trace(j));det=sp.factor(j.det())
            eq.append({'point':[text(v) for v in point],'conditions':conditions,
                       'energy':text(sp.simplify(scalar.subs(mapping,simultaneous=True))),
                       'jacobian':matrix_text(j),'trace':text(trace),'determinant':text(det),
                       'discriminant':text(sp.factor(trace**2-4*det)),
                       'characteristic':text(sp.factor(j.charpoly(lam).as_expr()))})
        out['equilibria']=eq
        out['equilibrium_eliminant']=[text(v) for v in loci]
        singular=passes.zero_locus(vector+[jacobian.det()],states,'singular:'+field_id)
        elimination=[]
        if len(states)==2:
            for i,equation in enumerate(vector):
                for j,variable in enumerate(states):
                    coefficient=sp.diff(equation,variable)
                    if coefficient.free_symbols or coefficient==0:continue
                    root=sp.cancel(-equation.subs(variable,0)/coefficient)
                    if variable in root.free_symbols or sp.simplify(equation-coefficient*(variable-root))!=0:continue
                    remaining=states[1-j]
                    polynomial=sp.factor(vector[1-i].subs(variable,root))
                    if not polynomial.is_polynomial(remaining):continue
                    resultant=sp.factor(sp.resultant(polynomial,sp.diff(polynomial,remaining),remaining))
                    elimination.append({'solved':str(variable),'remaining':str(remaining),
                                        'coefficient':text(coefficient),'root':text(root),
                                        'polynomial':text(polynomial),'resultant':text(resultant)})
                    break
                if elimination:break
        out['singular']={'equations':[text(v) for v in singular],'elimination':elimination}
        if len(states)==1 and vector[0].is_polynomial(states[0]):
            out['singular']['univariate_resultant']=text(sp.factor(sp.resultant(
                vector[0],sp.diff(vector[0],states[0]),states[0])))
    if len(states)==2:
        E=sp.Symbol('E',real=True)
        for pi,p in enumerate(states):
            q=states[1-pi]; qi=1-pi
            if sp.simplify(sp.diff(scalar,p)-p)!=0: continue
            V=sp.expand(scalar-p**2/2)
            if V.has(p) or vector[qi]!=p: continue
            g=sp.cancel((-sp.diff(V,q)-vector[pi])/p)
            if g.has(*states) or sp.simplify(vector[pi]+sp.diff(V,q)+g*p)!=0: continue
            try:poly=sp.Poly(V,q)
            except sp.PolynomialError:continue
            if any(c.free_symbols for c in poly.all_coeffs()): continue
            degree=poly.degree();lead=poly.LC()
            if degree<2 or degree%2 or lead<=0: continue
            mech={'q':str(q),'p':str(p),'potential':text(V),'damping':text(g),
                  'potential_derivative':text(sp.factor(sp.diff(V,q))),
                  'coercive_degree':int(degree),'coercive_leading':text(lead)}
            if passes.enabled('critical'):
                roots=sp.polys.polytools.intervals(sp.Poly(sp.diff(V,q),q))
                critical=sorted(set(sp.real_roots(sp.Poly(sp.diff(V,q),q))),key=sp.default_sort_key)
                mech['critical_points']=[text(v) for v in critical]
                mech['critical_values']=[text(sp.simplify(V.subs(q,v))) for v in critical]
            if passes.enabled('levels'):
                level=passes.level(scalar,E,'energy:'+functional_id)
                mech['level_equation']=text(sp.expand(2*level))
                mech['turning_equation']=text(passes.level(V,E,'turning:'+functional_id))
                if degree==4 and poly.nth(3)==0 and poly.nth(1)==0:
                    c4,c2,c0=poly.nth(4),poly.nth(2),poly.nth(0)
                    disc=sp.expand(c2**2-4*c4*(c0-E))
                    mech['biquadratic']={'coefficients':[text(c4),text(c2),text(c0)],
                                         'discriminant':text(disc),
                                         'squared_roots':[text((-c2-sp.sqrt(disc))/(2*c4)),text((-c2+sp.sqrt(disc))/(2*c4))]}
                    if c2<0 and passes.enabled('critical'):
                        minimum=sp.cancel(c0-c2**2/(4*c4));well=sp.sqrt(-c2/(2*c4))
                        conditions=[[f'E < {text(minimum)}'],[f'E == {text(minimum)}'],
                                    [f'E > {text(minimum)}',f'E < {text(c0)}'],
                                    [f'E == {text(c0)}'],[f'E > {text(c0)}']]
                        counts=[(0,0,0,0),(2,0,2,0),(2,4,0,2),(1,2,1,0),(1,2,0,1)]
                        mech['topology']={'minimum_energy':text(minimum),'saddle_energy':text(c0),
                                          'well_positions':[text(-well),text(well)],
                                          'strata':[dict(conditions=c,level_components=n,regular_turns=t,
                                                         equilibria=e,regular_loops=l)
                                                    for c,(n,t,e,l) in zip(conditions,counts)]}
                        positive=(g.is_positive is True or any(
                            isinstance((condition:=lang.comparison(raw)),sp.StrictGreaterThan) and
                            sp.simplify(condition.lhs-condition.rhs-g)==0
                            for raw in lang.spec.get('domain',[])))
                        if positive:
                            aa=-2*c2;bb=4*c4
                            rate=(g+sp.sqrt(g**2+4*aa))/2
                            inner=(g+sp.sqrt(g**2+2*aa))/2
                            mech['basin_tube']={'a':text(aa),'b':text(bb),
                                                'radius_squared':text(aa/(2*bb)),
                                                'stable_rate':text(rate),'inner_rate':text(inner),
                                                'cubic_coefficient':text(-bb/(4*rate-g)),
                                                'upper_residual':text(bb*q**3),
                                                'lower_residual':text(sp.expand(q*(-aa/2+bb*q**2)))}
            out['mechanical']=mech
            break
    return out


def derive(spec,disabled=()):
    lang=Language(spec);passes=Passes(disabled)
    for raw in spec.get('domain',[]):lang.comparison(raw)
    for raw in spec.get('equations',[]):lang.parse(raw)
    for raw in spec.get('functionals',{}).values():lang.parse(raw)
    out={'schema':'cg-proof/1','spec_sha256':digest(spec),'quadratics':[],
         'probabilities':[],'flows':[],'algebraic':[]}
    probability_needed=False;seen=set()
    if not spec.get('tasks'):raise ValueError('at least one task is required')
    for i,task in enumerate(spec['tasks']):
        kind=task.get('kind')
        if kind=='inequality' and 'variables' in task:
            out['quadratics'].append(derive_quadratic(lang,task,i,passes))
        elif kind in ('inequality','obstruction') and lang.probability:
            probability_needed=True
        elif kind=='decompose' and lang.probability and not task.get('fields'):
            probability_needed=True
        elif kind=='decompose':
            for functional in task.get('functionals',[]):
                for field in task.get('fields',[]):
                    if (functional,field) not in seen:
                        out['flows'].append(derive_flow(lang,functional,field,passes));seen.add((functional,field))
        else:raise Unsupported('no registered mathematical rule for task')
    if probability_needed:out['probabilities'].append(derive_probability(lang,passes))
    out['stage_trace']=passes.trace
    return out
