"""Synthesis on declared exact continuous proof languages (stdlib only)."""
import copy
import re
from fractions import Fraction as F
from itertools import combinations, product
import polynomial as P


def rational(value):
    if not isinstance(value,str) or not re.fullmatch(r'[+-]?[0-9]+(?:/[1-9][0-9]*)?',value.strip(' \t\r\n\v\f')):
        raise ValueError('rational must be an integer/fraction string')
    try: result=F(value)
    except (ValueError,ZeroDivisionError) as e: raise ValueError('invalid rational') from e
    return result


def validate(spec):
    if not isinstance(spec,dict) or not isinstance(spec.get('id'),str) or not spec['id'] or not isinstance(spec.get('title'),str) or not spec['title']:
        raise ValueError('id and title are required nonempty strings')
    if not isinstance(spec.get('layout_enabled'),bool): raise ValueError('layout_enabled must be Boolean')
    kind=spec.get('kind')
    common={'id','title','kind','layout_enabled'}
    if kind=='probability': allowed=common
    elif kind=='mechanical':
        allowed=common|{'a','b'}
        if rational(spec['a'])<=0 or rational(spec['b'])<=0: raise ValueError('a and b must be positive')
    elif kind=='polynomial_path':
        allowed=common|{'domain','initial','points','predicates','task'}
        if spec['layout_enabled']: raise ValueError('polynomial paths use their declared parameter only')
        if not isinstance(spec['domain'],list) or len(spec['domain'])!=2: raise ValueError('domain requires two rational endpoints')
        lo,hi=map(rational,spec['domain'])
        if not lo<=rational(spec['initial'])<=hi: raise ValueError('initial outside domain')
        if not isinstance(spec['points'],list) or not isinstance(spec['predicates'],list) or not 1<=len(spec['points'])<=16 or not 1<=len(spec['predicates'])<=12:
            raise ValueError('supported resource bounds: 1..16 points, 1..12 predicates')
        if any(not isinstance(p,dict) or set(p)!={'id','x','y'} for p in spec['points']): raise ValueError('point schema')
        ids=[p['id'] for p in spec['points']]
        if any(not isinstance(x,str) or not x for x in ids) or len(set(ids))!=len(ids): raise ValueError('point IDs must be unique nonempty strings')
        for point in spec['points']:
            if set(point)!={'id','x','y'}: raise ValueError('point schema')
            for coord in ('x','y'):
                if not isinstance(point[coord],list) or not 1<=len(point[coord])<=7: raise ValueError('coordinate polynomial degree must be <=6')
                for c in point[coord]: rational(c)
        cue_ids=[]
        for p in spec['predicates']:
            if not isinstance(p,dict) or 'id' not in p or 'type' not in p: raise ValueError('predicate schema')
            cue_ids.append(p['id']); kindp=p['type']
            base={'id','type'}
            if kindp in ('collinear','orientation'):
                keys=base|{'points'}|({'relation'} if kindp=='orientation' else set())
                if not isinstance(p['points'],list) or len(p['points'])!=3: raise ValueError('three point selectors required')
                selected=p['points']
                if kindp=='orientation' and p['relation'] not in ('zero','positive','negative'): raise ValueError('orientation relation')
            elif kindp=='coincident':
                keys=base|{'points'}; selected=p['points']
                if not isinstance(selected,list) or len(selected)!=2: raise ValueError('two point selectors required')
            elif kindp=='parallel':
                keys=base|{'segments'}
                if not isinstance(p['segments'],list) or len(p['segments'])!=2 or any(not isinstance(s,list) or len(s)!=2 for s in p['segments']): raise ValueError('two segments required')
                selected=sum(p['segments'],[])
            elif kindp=='reflection':
                keys=base|{'pairs','axis'}
                if p['axis']!='vertical' or not isinstance(p['pairs'],list) or any(not isinstance(s,list) or len(s)!=2 for s in p['pairs']): raise ValueError('vertical reflection pairs required')
                selected=sum(p['pairs'],[])
                flat=[x for a,b in p['pairs'] for x in ([a] if a==b else [a,b])]
                if sorted(flat)!=sorted(ids): raise ValueError('reflection pairs must be an involution on all point IDs')
            else: raise ValueError('unsupported primitive: '+str(kindp))
            if set(p)!=keys or any(x not in ids for x in selected): raise ValueError('predicate schema or unknown selector')
        if any(not isinstance(x,str) or not x for x in cue_ids) or len(set(cue_ids))!=len(cue_ids): raise ValueError('predicate IDs must be unique nonempty strings')
        if not isinstance(spec['task'],dict) or set(spec['task'])!={'predicate'} or spec['task']['predicate'] not in cue_ids: raise ValueError('task requires a declared predicate')
    else: raise ValueError('unsupported continuous schema: '+str(kind))
    if set(spec)!=allowed: raise ValueError('unknown or missing source fields: '+str(sorted(set(spec)^allowed)))


def initial(spec):
    validate(spec)
    if spec['kind']=='probability': return dict(arm='fiber',u='1',layout='0')
    if spec['kind']=='mechanical':
        a,b=F(spec['a']),F(spec['b'])
        return dict(energy=str(b/4-a/2+a*a/(8*b)),gamma='0',q='1',sheet=1,layout='0')
    return dict(t=str(F(spec['initial'])))


def _potential(spec,q): return F(spec['b'])*q**4/4-F(spec['a'])*q*q/2


def _validate_state(spec,state):
    kind=spec['kind']
    keys={'arm','u','layout'} if kind=='probability' else {'energy','gamma','q','sheet','layout'} if kind=='mechanical' else {'t'}
    if not isinstance(state,dict) or set(state)!=keys: raise ValueError('state fields do not match schema')
    scalar_keys=keys-{'arm','sheet'}
    for name in scalar_keys:
        if str(rational(state[name]))!=state[name]: raise ValueError('state rational is not canonical')
    if kind=='probability':
        if state['arm'] not in ('fiber','copy'): raise ValueError('unknown probability arm')
        if not (-1 if state['arm']=='fiber' else 0)<=F(state['u'])<=1: raise ValueError('probability state outside domain')
    elif kind=='mechanical':
        if F(state['gamma'])<0 or type(state['sheet'])!=int or state['sheet'] not in (-1,1): raise ValueError('invalid mechanical state')
    else:
        lo,hi=map(F,spec['domain'])
        if not lo<=F(state['t'])<=hi: raise ValueError('state parameter outside domain')
    if 'layout' in state and not -1<=F(state['layout'])<=1: raise ValueError('layout outside domain')


def step(spec,state,action):
    validate(spec); _validate_state(spec,state)
    if not isinstance(action,dict): raise ValueError('action must be a record')
    typ=action.get('type')
    required={'reset':{'type'},'phase':{'type','q','sheet'},'layout':{'type','value'},
              'fiber':{'type','value'},'copy':{'type','value'},'energy':{'type','value'},
              'damping':{'type','value'},'parameter':{'type','value'}}
    if typ not in required or set(action)!=required[typ]: raise ValueError('action fields do not match schema')
    result=copy.deepcopy(state)
    if typ=='reset': return initial(spec)
    if typ=='layout':
        if spec['kind']=='polynomial_path' or not spec['layout_enabled']: raise ValueError('layout gesture is disabled')
        value=rational(action['value'])
        if not -1<=value<=1: raise ValueError('layout outside [-1,1]')
        result['layout']=str(value); return result
    if spec['kind']=='probability':
        if typ not in ('fiber','copy'): raise ValueError('unknown probability gesture')
        value=rational(action['value'])
        if not (-1 if typ=='fiber' else 0)<=value<=1: raise ValueError('probability parameter outside domain')
        result.update(arm=typ,u=str(value))
    elif spec['kind']=='mechanical':
        if typ=='energy': result['energy']=str(rational(action['value']))
        elif typ=='damping':
            gamma=rational(action['value'])
            if gamma<0: raise ValueError('negative damping outside declared family')
            result['gamma']=str(gamma)
        elif typ=='phase':
            q=rational(action['q']); oldq=F(state['q']); energy=F(state['energy']); sheet=action['sheet']
            if type(sheet)!=int or sheet not in (-1,1): raise ValueError('phase sheet must be +/-1')
            if _potential(spec,oldq)>energy or _potential(spec,q)>energy: raise ValueError('no phase lift: point is outside energy contour')
            if energy<0 and oldq*q<0: raise ValueError('no phase lift: forbidden interval separates wells')
            if sheet!=state['sheet'] and _potential(spec,oldq)!=energy:
                raise ValueError('sheet change requires a turning point at the start')
            result.update(q=str(q),sheet=sheet)
        else: raise ValueError('unknown mechanical gesture')
    else:
        if typ!='parameter': raise ValueError('unknown polynomial gesture')
        value=rational(action['value']); lo,hi=map(F,spec['domain'])
        if not lo<=value<=hi: raise ValueError('parameter outside domain')
        result['t']=str(value)
    return result


def _project(prob,indices):
    out=[F(0)]*(2**len(indices))
    for i,value in enumerate(prob):
        bits=((i>>2)&1,(i>>1)&1,i&1); target=0
        for j in indices: target=2*target+bits[j]
        out[target]+=value
    return out


def observe(spec,state):
    validate(spec); _validate_state(spec,state)
    kind=spec['kind']
    if kind=='probability':
        u=F(state['u'])
        prob=[(1+u*((-1)**i.bit_count()))/8 for i in range(8)] if state['arm']=='fiber' else [(1+3*u)/8 if i in (0,7) else (1-u)/8 for i in range(8)]
        pairs=[_project(prob,indices) for indices in ((0,1),(0,2),(1,2))]
        singles=[_project(prob,(j,)) for j in range(3)]
        markov=all(prob[i]*singles[2][i&1]==pairs[1][2*((i>>2)&1)+(i&1)]*pairs[2][2*((i>>1)&1)+(i&1)] for i in range(8))
        reference=[F(1,4) if i.bit_count()%2==0 else F(0) for i in range(8)]
        return dict(probabilities=list(map(str,prob)),pairs=[list(map(str,v)) for v in pairs],
                    singletons=[list(map(str,v)) for v in singles],joint_equal_reference=prob==reference,
                    interaction_sign=0 if u==0 else (-1 if state['arm']=='fiber' else 1),
                    markov=markov,arm=state['arm'],u=str(u),layout=str(F(state['layout'])))
    if kind=='mechanical':
        a,b=F(spec['a']),F(spec['b']); energy,gamma,q=map(F,(state['energy'],state['gamma'],state['q']))
        minimum=-a*a/(4*b); p2=2*(energy-_potential(spec,q)); valid=p2>=0
        level='empty' if energy<minimum else 'two_points' if energy==minimum else 'two_loops' if energy<0 else 'figure_eight' if energy==0 else 'one_loop'
        disc=gamma*gamma-8*a
        well='center' if gamma==0 else 'focus' if disc<0 else 'critical_node' if disc==0 else 'node'
        return dict(energy=str(energy),gamma=str(gamma),q=str(q),sheet=state['sheet'],p_squared=str(p2),
                    marker_valid=valid,level_type=level,well_type=well,flow_conserves=gamma==0,
                    energy_derivative=str(-gamma*p2) if valid else None,layout=str(F(state['layout'])))
    t=F(state['t']); atoms,formulas=P.compile_predicates(spec)
    signs=[P.sign(P.evaluate(p,t)) for p in atoms]
    values={p['id']:P.truth(f,signs) for p,f in zip(spec['predicates'],formulas)}
    return dict(t=str(t),points=[dict(id=p['id'],x=str(P.evaluate(p['x'],t)),y=str(P.evaluate(p['y'],t))) for p in spec['points']],
                predicates=values,task=values[spec['task']['predicate']])


def _minimal_certificates(ids,rows,initial_values,initial_task):
    bad=[row['truth'] for row in rows if row['task']!=initial_task]; minimal=[]
    for size in range(len(ids)+1):
        for subset in combinations(range(len(ids)),size):
            if any(set(previous).issubset(subset) for previous in minimal): continue
            if all(any(row[j]!=initial_values[j] for j in subset) for row in bad): minimal.append(subset)
    return [[ids[j] for j in subset] for subset in minimal]


def _ledger(ids,rows,initial_values,initial_task,witnesses,task,primitives=None):
    minimal=_minimal_certificates(ids,rows,initial_values,initial_task)
    catalogue=[]
    for j,cue in enumerate(ids):
        true=initial_values[j]; warrant=None; exposed=None; witness=None; missing=None
        if true:
            if all(row['truth'][j] for row in rows): warrant='Universal'
            elif any(cue in c for c in minimal): warrant='Discriminative'
            else: warrant='Incidental'
            if warrant!='Universal':
                witness=witnesses.get(cue); exposed=witness is not None
                if not exposed: missing={'type':'layout','value':'1'} if cue=='label_collinearity' else {'type':'parameter','reason':'no admitted trajectory reaches a false cell'}
        record=dict(id=cue,initial_truth=true,warrant=warrant,exposed=exposed,witness=witness,missing_gesture=missing)
        if primitives: record['primitive']=primitives[j]
        catalogue.append(record)
    return dict(task=task,certificate_convention='agreement_with_initial_truth_values',
                observations=ids,minimal_certificates=minimal,catalogue=catalogue,
                complete=all(x['warrant']!='Incidental' or x['exposed'] for x in catalogue))


def _rref(matrix):
    a=[[F(x) for x in row] for row in matrix]; pivots=[]; row=0
    for col in range(len(a[0])):
        pivot=next((i for i in range(row,len(a)) if a[i][col]),None)
        if pivot is None: continue
        a[row],a[pivot]=a[pivot],a[row]; factor=a[row][col]; a[row]=[x/factor for x in a[row]]
        for i in range(len(a)):
            if i!=row and a[i][col]:
                factor=a[i][col]; a[i]=[x-factor*y for x,y in zip(a[i],a[row])]
        pivots.append(col); row+=1
        if row==len(a): break
    return a,pivots


def _probability_analysis(spec):
    incidence=[]
    for indices in ((0,1),(0,2),(1,2)):
        for target in range(4):
            incidence.append([(((i>>(2-indices[0]))&1)*2+((i>>(2-indices[1]))&1))==target for i in range(8)])
    incidence=[[int(x) for x in row] for row in incidence]
    rref,pivots=_rref(incidence); free=[j for j in range(8) if j not in pivots]
    null=[F(0)]*8; null[free[0]]=1
    for i,j in enumerate(pivots): null[j]=-rref[i][free[0]]
    null=[x/null[0] for x in null]
    ids=['information_square','pairwise_axis','joint_reference_reflection','label_collinearity']
    cells=[]; rows=[]
    for arm,regions in [('fiber',[('-1','-1'),('(-1,0)','-1/2'),('0','0'),('(0,1)','1/2'),('1','1')]),('copy',[('0','0'),('(0,1)','1/2'),('1','1')])]:
        for region,u in regions:
            obs=observe(spec,dict(arm=arm,u=u,layout='0'))
            uniform=all(x=='1/4' for pair in obs['pairs'] for x in pair)
            cells.append(dict(arm=arm,region=region,sample=u,pairwise_uniform=uniform,
                              interaction_sign=obs['interaction_sign'],markov=obs['markov'],joint_equal_reference=obs['joint_equal_reference']))
            for layout in (True,False): rows.append(dict(truth=[True,uniform,obs['joint_equal_reference'],layout],task=uniform))
    witnesses={'pairwise_axis':[{'type':'copy','value':'1/2'}],
               'joint_reference_reflection':[{'type':'fiber','value':'-1'}]}
    if spec['layout_enabled']: witnesses['label_collinearity']=[{'type':'layout','value':'1'}]
    exposure=_ledger(ids,rows,[True,True,True,True],True,witnesses,'pairwise_uniform',
                     ['enclosure','collinearity','specified_reflection','collinearity'])
    plus=observe(spec,dict(arm='fiber',u='1',layout='0')); minus=observe(spec,dict(arm='fiber',u='-1',layout='0'))
    return dict(derived=dict(incidence=incidence,rank=len(pivots),nullity=len(free),
                            rref=[[str(x) for x in row] for row in rref],nullspace=[list(map(str,null))],
                            origin=['1/8']*8,direction=[str(x/8) for x in null],parameter_domain=['-1','1'],
                            fiber_zero='0',fiber_sign='nonpositive',copy_zero='0',copy_sign='nonnegative',
                            copy_derivative_ratio=dict(numerator=['1','2','1'],denominator=['1','2','-3'],difference=['0','0','4']),
                            countermodel=dict(left=plus['probabilities'],right=minus['probabilities'],pairs=plus['pairs'],different_cell=0),
                            cells=cells),
                laws=[dict(id='simplex',native_tier='A',native_protocol='nonnegative normalized affine mixtures',gestures=dict(fiber='preserves',copy='preserves',layout='preserves')),
                      dict(id='pairwise_uniform',native_tier='A',native_protocol='fiber kernel',stratum='fiber',gestures=dict(fiber='preserves',copy='crosses',layout='preserves')),
                      dict(id='conditional_independence',native_tier='E',native_protocol='division-free p_xyz*p_z=p_xz*p_yz diagnostic',gestures=dict(fiber='crosses',copy='crosses',layout='preserves'))],
                strata=dict(kind='relative_path_tree',qualitative_labels=['support','interaction_sign','markov','pairwise_uniform'],
                            fiber=['-1','0','1'],copy=['0','1'],layout=['0'] if spec['layout_enabled'] else [],
                            dimension=dict(coordinate_gesture_leaf=1,coordinate_jump_set=0,
                                           accessibility_dimension=2 if spec['layout_enabled'] else 1,
                                           accessibility_jump_dimension=1 if spec['layout_enabled'] else 0),
                            glued_vertices=[dict(fiber='0',copy='0')]),
                exposure=exposure,
                synchronization=dict(state_fields=['arm','u','layout'],panes=['joint_simplex_slice','pairwise_marginals','information_plane'],
                                     rule='all panes are recomputed from one canonical state',
                                     fiber_lift='marginal projection has a one-dimensional kernel; retain u',
                                     arm_switch='concatenate old-arm segment to 0 and new-arm segment from 0'),
                scope=dict(language='binary uniform pairwise fiber plus uniform-to-Copy arm',arbitrary_distributions=False,
                           entropy_display='floating approximation; signs and equality loci are exact',proof_kernels=['rational_rref','binary_entropy','log_ratio_positive','conditional_independence_minors']))


def _mechanical_analysis(spec):
    a,b=F(spec['a']),F(spec['b']); minimum=-a*a/(4*b)
    disc=[-8*a,F(0),F(1)]; bound=F(1)
    while bound*bound<=8*a: bound*=2
    root=P.isolate(disc,F(0),bound)[0]
    ids=['damping_zero','potential_reflection','label_collinearity']
    rows=[dict(truth=[d,True,l],task=d) for d,l in product((True,False),repeat=2)]
    witnesses={'damping_zero':[dict(type='damping',value='1')]}
    if spec['layout_enabled']: witnesses['label_collinearity']=[dict(type='layout',value='1')]
    exposure=_ledger(ids,rows,[True,True,True],True,witnesses,'flow_conservation',
                     ['raw_scalar','reflection','collinearity'])
    return dict(derived=dict(a=str(a),b=str(b),potential_coefficients=['0','0',str(-a/2),'0',str(b/4)],
                            equilibrium_polynomial=['0',str(-a),'0',str(b)],
                            well_q_squared=str(a/b),critical_energies=[str(minimum),'0'],
                            well_curvature=str(2*a),saddle_curvature=str(-a),
                            damping_discriminant=P.encode(disc),positive_damping_root=root,
                            lie_derivative=[dict(coefficient='-1',q=0,p=2,gamma=1)],
                            turning_equation=dict(variable='q_squared',coefficients=['-4E',str(-2*a),str(b)])),
                laws=[dict(id='energy_under_contour_drag',native_tier='A',native_protocol='p=sheet*sqrt(2(E-V(q)))',
                           gestures=dict(phase='preserves',energy='crosses',damping='preserves',layout='preserves')),
                      dict(id='energy_under_timed_flow',native_tier='E',native_protocol='Lie derivative -gamma*p^2',
                           gestures=dict(phase='not_a_timed_flow',energy='family_change',damping='crosses',layout='preserves')),
                      dict(id='even_potential',native_tier='A',native_protocol='even-polynomial grammar',
                           gestures=dict(phase='preserves',energy='preserves',damping='preserves',layout='preserves'))],
                strata=dict(kind='product_of_relative_parameter_partitions',energy=[str(minimum),'0'],
                            energy_types=['empty','two_points','two_loops','figure_eight','one_loop'],
                            damping=[dict(rational='0'),dict(polynomial=P.encode(disc),root=root)],
                            damping_types=['center','focus','critical_node','node'],
                            layout=['0'] if spec['layout_enabled'] else [],
                            parameter_coordinates=['energy','gamma']+(['layout'] if spec['layout_enabled'] else []),
                            dimension=dict(parameter_space=3 if spec['layout_enabled'] else 2,
                                           jump_union=2 if spec['layout_enabled'] else 1),
                            distinction='energy topology and equilibrium spectral classification are different labels'),
                exposure=exposure,
                synchronization=dict(state_fields=['energy','gamma','q','sheet','layout'],panes=['potential','phase','linearization'],
                                     rule='all panes are recomputed from one canonical state',
                                     phase_lift='fixed sheet; V(q)<=E; same allowed q interval; flip only at an initial turning point',
                                     energy_lift='family parameter only; no physical point below the minimum',
                                     obstruction='marker invalid if V(q)>E; rejected phase gesture retains all state'),
                scope=dict(language='even coercive quartic with a,b>0 and linear damping gamma>=0',
                           trajectory='contour dragging is not integration of the ODE',
                           numeric_geometry='SVG roots are approximate; validity and regimes use rational signs',
                           proof_kernels=['polynomial_identity','quadratic_turning_roots','linearization_discriminant']))


def _polynomial_analysis(spec):
    decomposition=P.decompose(spec); ids=[p['id'] for p in spec['predicates']]
    init=observe(spec,initial(spec)); initial_values=[init['predicates'][i] for i in ids]
    rows=[dict(truth=c['truth'],task=c['task']) for c in decomposition['cells']]
    witnesses={}
    for j,cue in enumerate(ids):
        false=next((c for c in decomposition['cells'] if not c['truth'][j]),None)
        if false is None: continue
        if false['sample'] is not None:
            witnesses[cue]=dict(actions=[dict(type='parameter',value=false['sample'])],at=dict(rational=false['sample']))
        else:
            # A continuous rational-endpoint drag can pass an algebraic event.
            root=false['location']; t0=F(spec['initial']); lo,hi=map(F,root['interval'])
            if t0<=lo: endpoint=hi
            elif t0>=hi: endpoint=lo
            else:
                sequence=[[F(x) for x in row] for row in decomposition['sturm']]
                endpoint=hi if P.count(sequence,lo,t0)==0 else lo
            witnesses[cue]=dict(actions=[dict(type='parameter',value=str(endpoint))],
                                at=dict(polynomial=decomposition['polynomial'],root=root))
    exposure=_ledger(ids,rows,initial_values,init['task'],witnesses,spec['task']['predicate'],[p['type'] for p in spec['predicates']])
    laws=[]
    for j,cue in enumerate(ids):
        truths={c['truth'][j] for c in decomposition['cells']}
        laws.append(dict(id=cue,native_tier='E',native_protocol='polynomial geometric predicate',
                         family_holds=truths=={True},initial_holds=initial_values[j],
                         gestures=dict(parameter='crosses' if len(truths)>1 else 'preserves')))
    lo,hi=map(F,spec['domain']); dimension=int(lo<hi)
    return dict(derived=decomposition,laws=laws,
                strata=dict(kind='exact_relative_boolean_boundaries',jumps=decomposition['jumps'],
                            leaf_dimension=dimension,jump_dimension=0 if decomposition['jumps'] else -1,
                            discarded_algebraic_events=len(decomposition['roots'])-len(decomposition['jumps'])),
                exposure=exposure,
                synchronization=dict(state_fields=['t'],panes=['polynomial_geometry','parameter','predicates'],
                                     rule='all panes are recomputed from one canonical state',
                                     lift='parameter handle is the declared lift; image-only inverse not assumed'),
                scope=dict(language='rational univariate polynomial point trajectories and supported grounded predicates',
                           semantics='full real interval; snapshots are rational; witnesses may pass algebraic events',
                           reflection='prescribed involution, not arbitrary unlabelled set symmetry',
                           proof_kernels=['polynomial_arithmetic','Sturm','gcd_at_algebraic_root','finite_truth_quotient']))


def analyze(spec):
    validate(spec)
    if spec['kind']=='probability': result=_probability_analysis(spec)
    elif spec['kind']=='mechanical': result=_mechanical_analysis(spec)
    else: result=_polynomial_analysis(spec)
    if not spec['layout_enabled']:
        for law in result['laws']: law['gestures'].pop('layout',None)
    for law in result['laws']:
        if spec['kind']=='probability': reset='preserves' if law['id']=='simplex' else 'crosses'
        elif spec['kind']=='mechanical': reset='preserves' if law['id']=='even_potential' else 'crosses'
        else: reset=law['gestures']['parameter']
        law['gestures']['reset']=reset
    return result


def replay_actions(spec):
    validate(spec); kind=spec['kind']; actions=[]
    if kind=='probability':
        actions=[dict(type='fiber',value=x) for x in ('1','1/2','0','-1/2','-1')]
        actions += [dict(type='copy',value=x) for x in ('0','1/4','1/2','3/4','1')]
        actions += [dict(type='fiber',value='1')]
    elif kind=='mechanical':
        a,b=F(spec['a']),F(spec['b']); m=-a*a/(4*b)
        actions=[dict(type='energy',value=str(e)) for e in (2*m,m,m/2,F(0),-m,F(1))]
        # Re-enter a guaranteed valid marked chart, then drag inside its well.
        actions.append(dict(type='energy',value=str(_potential(spec,F(1))+a*a/(8*b))))
        q=F(1); eps=F(1,16)
        while _potential(spec,q+eps)>F(actions[-1]['value']): eps/=2
        actions.append(dict(type='phase',q=str(q+eps),sheet=1))
        bound=1
        while F(bound*bound)<=8*a: bound*=2
        actions += [dict(type='damping',value=str(g)) for g in (F(0),F(1,4),F(bound),F(0))]
    else:
        decomposition=P.decompose(spec)
        values=[c['sample'] for c in decomposition['cells'] if c['sample'] is not None]
        actions=[dict(type='parameter',value=v) for v in values]
    if spec['layout_enabled']: actions += [dict(type='layout',value=x) for x in ('1','-1','0')]
    actions.append(dict(type='reset'))
    return actions
