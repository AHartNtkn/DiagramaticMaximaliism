"""Envelope, source-binding, provenance and CLI for the isolated proof checker."""
import argparse as _qa
import hashlib as _qh
import json as _qj
import sys as _qs
from pathlib import Path as _QP
from fractions import Fraction as _QF

_Q_RULES=('R_NORMALIZE','R_LIFT','R_ORTHOGONAL','R_SYMMETRY','R_SHEAR','R_DUAL','R_PARTITION','R_INDUCTION')

def _qrequire(test,message):
    if not test: raise ValueError(message)

def _qcanonical(value):
    return _qj.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)

def _qhash(value):
    return _qh.sha256(_qcanonical(value).encode()).hexdigest()

def _qsame(left,right):
    return _qcanonical(left)==_qcanonical(right)

def _qsource_schema(claim):
    """Reject added mathematical constraints instead of silently weakening them."""
    fields={'real':{'kind','variables','hypotheses','conclusion'},
            'count':{'kind','variables','conclusion'},
            'tiling_recurrence':{'kind','variables','board','conclusion'},
            'linear':{'kind','A','b','conclusion'},
            'exposed_faces':{'kind','table','dimension','conclusion'}}
    kind=claim.get('kind'); _qrequire(kind in fields,'unsupported formal input kind')
    required=fields[kind]-({'hypotheses'} if kind=='real' else set())
    _qrequire(required.issubset(claim) and set(claim).issubset(fields[kind]),'unknown or missing semantic input field')
    conclusion=claim.get('conclusion'); _qrequire(isinstance(conclusion,dict),'invalid conclusion mapping')
    if kind in ('real','count'):
        _qrequire(set(conclusion)=={'rel','left','right'},'unknown or missing relation field')
    elif kind=='tiling_recurrence':
        _qrequire(set(conclusion)=={'coefficients','initial'},'unknown recurrence constraint')
        board=claim.get('board'); _qrequire(isinstance(board,dict) and {'height','length','tiles'}.issubset(board) and set(board).issubset({'height','length','tiles','coloring'}),'unknown or missing board field')
    else: _qrequire(set(conclusion)=={'rel'},'unknown or missing existence constraint')
    if kind=='real':
        hypotheses=claim.get('hypotheses',[]); _qrequire(isinstance(hypotheses,list),'invalid hypotheses')
        for h in hypotheses:
            _qrequire(isinstance(h,dict) and set(h)=={'rel','left','right'},'unknown or missing hypothesis field')
    if kind in ('real','count','tiling_recurrence'):
        variables=claim.get('variables'); _qrequire(isinstance(variables,dict),'invalid variable declaration')
        for name in variables:
            _qrequire(isinstance(name,str) and _rr.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',name,_rr.ASCII) is not None,'invalid source variable name')
    if kind in ('real','count'):
        def expression(e,names):
            if _risnum(e): return
            if isinstance(e,str):
                _qrequire(e in names,'unbound source variable'); return
            _qrequire(isinstance(e,list) and bool(e),'invalid source expression')
            op=e[0]
            if op in ('add','mul'):
                _qrequire(len(e)>=2,'empty source sum or product')
                for x in e[1:]: expression(x,names)
            elif op=='pow':
                _qrequire(len(e)==3,'invalid source power arity'); exponent=_rnum(e[2])
                _qrequire(exponent>=0,'negative power outside source grammar')
                if kind=='count': _qrequire(type(e[2]) is int and e[2]<=32,'count exponent outside source grammar')
                expression(e[1],names)
            elif op=='sqrt' and kind=='real':
                _qrequire(len(e)==2,'invalid source root arity'); expression(e[1],names)
            elif op=='sum' and kind=='count':
                _qrequire(len(e)==5 and isinstance(e[1],str) and _rr.fullmatch(r'[A-Za-z][A-Za-z0-9_]*',e[1],_rr.ASCII) is not None,'invalid finite-sum binder')
                expression(e[2],names); expression(e[3],names); expression(e[4],set(names)|{e[1]})
            else: raise ValueError('source operation outside declared grammar')
        for relation in [conclusion]+claim.get('hypotheses',[]):
            _qrequire(relation.get('rel') in ('ge','le','eq'),'relation outside source grammar')
            expression(relation['left'],set(variables)); expression(relation['right'],set(variables))

def _qexpected_conventions(cert):
    if cert is None: return {'primitive':'none','scope':'No mathematical conclusion certified.'}
    typ=cert.get('type',cert.get('kind'))
    rules={
      'real_sos':('orthogonal projection and Pythagoras','all real assignments in the declared domains; zero lengths and interval endpoints included'),
      'power_partition':('area partition by a monotone power graph and its inverse','all nonnegative inputs; zero-width rectangles included'),
      'real_counterexample':('order of signed endpoints on a common coordinate scale','one exact legal assignment refutes the universal claim'),
      'real_square_counterexample':('order of nonnegative lengths from their exact rational squares','one exact legal assignment refutes the universal claim; radicals are specified by their nonnegative squares'),
      'lattice_border':('one-to-one cell pairing of disjoint half-open border strips','all declared integer sizes, by an empty base rectangle and a uniform shell bijection'),
      'lattice_grid':('Cartesian cuts, translation and coordinate interchange','all declared nonnegative dimensions; zero-width intervals are empty'),
      'profile_recurrence':('unique local tiling choices and concatenation of profile paths','all board lengths, by a finite transfer-matrix identity and checked initial values'),
      'tile_leftover':('one-to-one pairing until one finite strip ends','one exact legal assignment with an explicit unmatched cell'),
      'profile_leftover':('complete finite tiling count versus the claimed count','one exact finite width refutes the asserted recurrence or initial value'),
      'linear':('nonnegative conic combination or separating hyperplane sign','all nonnegative solutions of the source equations, or one constructive solution'),
      'exposed_faces':('zero sets of nonnegative affine slacks, or rank of a forced diagonal slack minor','all rows and predicates; a rank obstruction quantifies over every possible layout'),
      'count_degree_obstruction':('degree invariant of the declared terminal construction grammar','no certificate using the two declared rectangle proof constructors; no claim about other geometry')}
    _qrequire(typ in rules,'no reader convention for this certificate')
    p,s=rules[typ]
    return {'primitive':p,'scope':s,'display_arithmetic':'SVG samples use floating point; mathematical verification uses exact certificates.'}

def _qinverse(matrix):
    """Independent Gauss–Jordan inverse, used only to audit a supplied trace."""
    n=len(matrix)
    rows=[list(row)+[_QF(i==j) for j in range(n)] for i,row in enumerate(matrix)]
    for j in range(n):
        pivot=next((i for i in range(j,n) if rows[i][j]),None)
        _qrequire(pivot is not None,'singular claimed search basis')
        rows[j],rows[pivot]=rows[pivot],rows[j]
        f=rows[j][j]; rows[j]=[v/f for v in rows[j]]
        for i in range(n):
            if i!=j:
                f=rows[i][j]
                rows[i]=[a-f*b for a,b in zip(rows[i],rows[j])]
    return [row[n:] for row in rows]

def _qlinear_trace(claim,cert,trace):
    A=[[_lc_number(v) for v in row] for row in claim['A']]; b=[_lc_number(v) for v in claim['b']]
    m=len(A); n=len(A[0]) if m else 0
    d=trace['R_NORMALIZE']['derived']
    _qrequire(d=={'A':[[str(v) for v in row] for row in A],'b':[str(v) for v in b]},'normalization trace is not source-bound')
    audit=trace['R_DUAL']; signs=[_QF(1 if x>=0 else -1) for x in b]
    _qrequire(audit.get('row_signs')==[str(v) for v in signs],'false row-sign trace')
    initial=list(range(n,n+m)); basis=initial[:]
    _qrequire(audit.get('initial_basis')==basis,'false artificial initial basis')
    C=[[signs[i]*A[i][j] for j in range(n)]+[_QF(i==j) for j in range(m)] for i in range(m)]
    rhs=[signs[i]*b[i] for i in range(m)]; cost=[_QF(0)]*n+[_QF(1)]*m
    def state():
        B=[[C[i][j] for j in basis] for i in range(m)]; inv=_qinverse(B)
        x=[sum((inv[i][k]*rhs[k] for k in range(m)),_QF(0)) for i in range(m)]
        _qrequire(all(t>=0 for t in x),'search basis is not feasible')
        dual=[sum((cost[basis[i]]*inv[i][k] for i in range(m)),_QF(0)) for k in range(m)]
        reduced=[cost[j]-sum((dual[i]*C[i][j] for i in range(m)),_QF(0)) for j in range(n+m)]
        return inv,x,dual,reduced
    pivots=audit.get('pivots'); _qrequire(isinstance(pivots,list),'missing pivot trace')
    for step in pivots:
        inv,x,dual,reduced=state()
        entering=next((j for j,t in enumerate(reduced) if t<0),None)
        _qrequire(entering is not None and step.get('enter')==entering,'pivot not caused by first negative reduced cost')
        column=[sum((inv[i][k]*C[k][entering] for k in range(m)),_QF(0)) for i in range(m)]
        candidates=[(x[i]/column[i],basis[i],i) for i in range(m) if column[i]>0]
        _qrequire(bool(candidates),'unbounded supplied phase-one pivot')
        ratio,leaving,index=min(candidates)
        _qrequire(step.get('leave')==leaving and _lc_number(step.get('step'))==ratio and _lc_number(step.get('reduced_cost'))==reduced[entering], 'pivot ratio or leaving index is false')
        basis[index]=entering
    inv,x,dual,reduced=state()
    _qrequire(all(t>=0 for t in reduced),'trace stopped before its terminal condition')
    objective=sum((cost[basis[i]]*x[i] for i in range(m)),_QF(0))
    _qrequire(audit.get('terminal_basis')==basis and _lc_number(audit.get('terminal_cost'))==objective,'false terminal search data')
    if cert['mode']=='primal':
        expected=[_QF(0)]*n
        for i,j in enumerate(basis):
            if j<n: expected[j]=x[i]
        _qrequire(objective==0 and [_lc_number(v) for v in cert['weights']]==expected,'primal construction not derived from trace')
    else:
        expected=[-dual[i]*signs[i] for i in range(m)]
        _qrequire(objective>0 and [_lc_number(v) for v in cert['normal']]==expected,'dual construction not derived from trace')

def verify_provenance(record):
    claim=record['claim']; cert=record.get('certificate'); status=record['status']
    steps=record.get('trace'); _qrequire(isinstance(steps,list),'missing provenance trace')
    trace={}
    for step in steps:
        _qrequire(isinstance(step,dict) and step.get('rule') in _Q_RULES and 'derived' in step and 'trigger' in step,'invalid discovery step')
        _qrequire(step['rule'] not in trace,'a terminal derivation has duplicate rule steps')
        trace[step['rule']]=step
    used=list(trace)
    _qrequire(record.get('rules_used')==used,'reported rule usage differs from trace')
    disabled=record.get('disabled_rules')
    _qrequire(isinstance(disabled,list) and set(disabled).issubset(_Q_RULES) and not set(disabled)&set(used),'disabled rule fired')
    if status=='unknown': return
    typ=cert.get('type',cert.get('kind'))
    def require(rules): _qrequire(list(trace)==rules,'trace order does not account for every construction step')
    def binds(rule,expected): _qrequire(_qsame(trace[rule]['derived'],expected),'derived coordinates differ from the checked construction: '+rule)
    triggers={}
    if typ=='real_sos':
        geom=cert['geometry']; pg=geom['pythagorean'] if geom['kind']=='conic' else geom
        rules=['R_NORMALIZE']
        if cert['lifting']=='square': rules.append('R_LIFT')
        if geom['kind']=='conic': rules.append('R_SHEAR' if geom['sheared'] else 'R_SYMMETRY')
        rules.append('R_ORTHOGONAL')
        require(rules)
        triggers={'R_NORMALIZE':claim['conclusion'],'R_ORTHOGONAL':{'residual':cert['residual']}}
        binds('R_NORMALIZE',{'residual':cert['residual'],'lifting':cert['lifting']})
        _qrequire(trace['R_NORMALIZE']['trigger']==claim['conclusion'],'residual trigger is not the input claim')
        binds('R_ORTHOGONAL',{'pieces':cert['pieces']})
        if cert['lifting']=='square':
            binds('R_LIFT',{'long_squared':pg['long_squared'],'leg_squared':pg['leg_squared']})
            triggers['R_LIFT']={k:claim['conclusion'][k] for k in ['left','right']}
        if geom['kind']=='conic':
            r='R_SHEAR' if geom['sheared'] else 'R_SYMMETRY'
            binds(r,{k:geom[k] for k in ['coordinate_map','inverse_map','transformed']})
            root=_rrootbase(claim['conclusion']['left']); other=claim['conclusion']['right']
            if root is None: root=_rrootbase(other); other=claim['conclusion']['left']
            _qrequire(trace[r]['trigger']=={'radicand':root,'comparison':other},'coordinate trigger is unbound')
            triggers[r]={'radicand':root,'comparison':other}
    elif typ=='power_partition':
        require(['R_NORMALIZE','R_DUAL','R_PARTITION','R_LIFT'])
        domains,_,c=_rread(claim,True); L,R=c['left'],c['right']
        if c['rel']=='le': L,R=R,L
        expected=_radd(_rpoly(L,domains),_rscale(_rpoly(R,domains),_RF(-1)))
        _qrequire(_rpoly(trace['R_NORMALIZE']['derived']['residual'],domains)==expected,'power residual trigger is false')
        g=cert['geometry']
        binds('R_DUAL',{'p':cert['p'],'q':cert['q'],'curve_exponent':g['curve_exponent'],'inverse_exponent':g['inverse_exponent']})
        _qrequire(trace['R_DUAL']['trigger']=={'negative_product':g['rectangle'],'separable_terms':g['areas']},'conjugate trigger is unbound')
        binds('R_PARTITION',g); binds('R_LIFT',cert['lift'])
        triggers={'R_NORMALIZE':claim['conclusion'],'R_DUAL':{'negative_product':g['rectangle'],'separable_terms':g['areas']},
                  'R_PARTITION':{'rectangle':g['rectangle']},'R_LIFT':{'rational_exponents':[cert['p'],cert['q']]}}
    elif typ=='real_counterexample':
        require(['R_NORMALIZE']); binds('R_NORMALIZE',{k:cert[k] for k in ['point','left','right']})
        triggers={'R_NORMALIZE':claim['conclusion']}
    elif typ=='real_square_counterexample':
        require(['R_NORMALIZE','R_LIFT']); binds('R_NORMALIZE',{'point':cert['point']})
        binds('R_LIFT',{k:cert[k] for k in ['left_squared','right_squared']})
        triggers={'R_NORMALIZE':claim['conclusion'],'R_LIFT':'both exact values are nonnegative'}
    elif typ=='lattice_border':
        require(['R_NORMALIZE','R_PARTITION','R_INDUCTION'])
        (a,b),(c,d)=cert['axes']; source=cert['source']; slope,intercept=_cc_affine(source['body'],source['index'])
        binds('R_NORMALIZE',{'row_coefficients':[int(slope),int(intercept)],'rectangle_axes':cert['axes'],'border_coefficients':[2*a*c,a*d+b*c-a*c]})
        binds('R_PARTITION',{k:cert[k] for k in ['cut','pieces','copy_flatten']})
        binds('R_INDUCTION',{'base_rectangle':[b,d],'uniform_parameter':cert['parameter']})
        triggers={'R_NORMALIZE':'Compare one indexed source row with the exact forward area difference.',
                  'R_PARTITION':'The border difference is the sum of two nonnegative strip areas.',
                  'R_INDUCTION':'The initial rectangle has zero area and each new row bijects to its new border.'}
    elif typ=='lattice_grid':
        require(['R_NORMALIZE','R_PARTITION'])
        binds('R_NORMALIZE',{k:cert[k] for k in ['axes','target_multiplicities']})
        binds('R_PARTITION',{k:cert[k] for k in ['cuts','pieces']})
        triggers={'R_NORMALIZE':'Two nonnegative linear factors determine two lists of axis intervals.',
                  'R_PARTITION':'Cartesian distributivity gives one rectangle for each pair of axis intervals.'}
    elif typ=='tile_leftover':
        require(['R_NORMALIZE','R_PARTITION'])
        binds('R_NORMALIZE',{k:cert[k] for k in ['assignment','left_count','right_count']})
        binds('R_PARTITION',cert['unmatched'])
        triggers={'R_NORMALIZE':'The exact two finite counts differ at a legal parameter assignment.',
                  'R_PARTITION':'Pair equal-position unit cells until the shorter strip ends.'}
    elif typ=='profile_recurrence':
        require(['R_PARTITION','R_NORMALIZE','R_INDUCTION'])
        binds('R_PARTITION',{k:cert[k] for k in ['states','edges','adjacency']})
        binds('R_NORMALIZE',{k:cert[k] for k in ['adjacency','matrix_powers']})
        binds('R_INDUCTION',{k:cert[k] for k in ['order','coefficients','matrix_linear_combination','initial']})
        triggers={'R_PARTITION':'The allowed local placements leave only a finite next-column occupancy mask.',
                  'R_NORMALIZE':'Count each distinct local filling as one transfer edge.',
                  'R_INDUCTION':'The exact transfer-matrix polynomial is zero and the initial entries agree.'}
    elif typ=='profile_leftover':
        require(['R_PARTITION','R_NORMALIZE'])
        binds('R_PARTITION',{k:cert[k] for k in ['n','actual_count']})
        binds('R_NORMALIZE',{k:cert[k] for k in ['claimed_count','unmatched']})
        triggers={'R_PARTITION':'Local exhaustive placements give a finite board count.',
                  'R_NORMALIZE':'The proposed initial value or recurrence gives a different exact count.'}
    elif typ=='linear':
        require(['R_NORMALIZE','R_DUAL']); _qlinear_trace(claim,cert,trace)
        triggers={'R_NORMALIZE':'nonnegative unknowns satisfy rational linear equalities',
                  'R_DUAL':'test target membership in the cone generated by the equation columns'}
        expected='nonnegative ray combination' if cert['mode']=='primal' else 'separating linear functional'
        _qrequire(trace['R_DUAL']['derived']==expected,'linear construction explanation is false')
    elif typ=='exposed_faces':
        classes=[]; unique=[]
        for i,row in enumerate(claim['table']):
            if row not in unique: unique.append(row); classes.append([])
            classes[unique.index(row)].append(i)
        binds('R_NORMALIZE',{'row_classes':classes,'representatives':[g[0] for g in classes]})
        triggers={'R_NORMALIZE':'equal predicate rows have identical incidence requirements'}
        if cert['mode']=='realization':
            require(['R_NORMALIZE','R_LIFT'])
            d=trace['R_LIFT']['derived']
            binds('R_LIFT',{'points':cert['points'],'functionals':cert['functionals'],'singleton_slack_identity':'j^2-2*i*j+i^2=(j-i)^2'})
            points=[None]*len(claim['table'])
            for i,group in enumerate(classes):
                for row in group: points[row]=[str(i),str(i*i)]
            functions=[]
            for j in range(len(unique[0])):
                support=[i for i,row in enumerate(unique) if row[j]]
                _qrequire(len(support) in (0,1,len(unique)),'parabola rule has a nonsingleton proper support')
                if not support: functions.append(['1','0','0'])
                elif len(support)==len(unique): functions.append(['0','0','0'])
                else:
                    i=support[0]; functions.append([str(i*i),str(-2*i),'1'])
            _qrequire(_qsame(cert['points'],points) and _qsame(cert['functionals'],functions),'claimed parabolic lift was not constructed')
            triggers['R_LIFT']='each nonconstant predicate selects one distinct row class'
        else:
            require(['R_NORMALIZE','R_DUAL'])
            binds('R_DUAL',{'rows':cert['rows'],'columns':cert['columns'],'slack_rank_lower_bound':len(cert['rows']),'affine_dimension_lower_bound':cert['dimension_lower_bound']})
            triggers['R_DUAL']='four strict slacks are isolated by off-diagonal face incidences'
    elif typ=='count_degree_obstruction':
        require(['R_NORMALIZE']); binds('R_NORMALIZE',cert)
        triggers={'R_NORMALIZE':'test the invariant of every terminal rectangle construction'}
    else: raise ValueError('unrecognized proof provenance')
    _qrequire(set(triggers)==set(trace),'trigger inventory is incomplete')
    for rule,expected in triggers.items():
        _qrequire(_qsame(trace[rule]['trigger'],expected),'discovery trigger is false or unbound: '+rule)

def _qgeometric_outcome(claim,cert):
    """Infer the outcome without using a supplied verdict or explanatory text."""
    if cert is None: return 'unknown'
    _qrequire(isinstance(cert,dict),'missing mathematical certificate')
    if claim['kind'] in ('linear','exposed_faces'):
        _qrequire('type' not in cert and cert.get('kind')==claim['kind'],'ambiguous certificate discriminator')
        alternatives={'linear':{'primal':'feasible','dual':'infeasible'},
                      'exposed_faces':{'realization':'feasible','rank_obstruction':'infeasible'}}
        actual=alternatives[claim['kind']].get(cert.get('mode'))
        _qrequire(actual is not None,'unrecognized geometric alternative')
        return 'proved' if claim['conclusion']['rel']==actual else 'counterexample'
    _qrequire('kind' not in cert,'ambiguous certificate discriminator')
    outcomes={'real_sos':'proved','power_partition':'proved',
              'real_counterexample':'counterexample','real_square_counterexample':'counterexample',
              'lattice_border':'proved','lattice_grid':'proved','profile_recurrence':'proved',
              'tile_leftover':'counterexample','profile_leftover':'counterexample',
              'count_degree_obstruction':'no_proof_in_grammar'}
    inferred=outcomes.get(cert.get('type'))
    _qrequire(inferred is not None,'unrecognized geometric constructor')
    return inferred

def verify_record(record,expected_claim=None,geometry_only=False):
    _qrequire(isinstance(record,dict),'proof record must be a mapping')
    claim=record.get('claim'); status=record.get('status'); cert=record.get('certificate')
    _qrequire(isinstance(claim,dict),'missing input claim')
    _qsource_schema(claim)
    if expected_claim is not None: _qrequire(_qsame(claim,expected_claim),'proof is for a different input claim')
    if geometry_only:
        inferred=_qgeometric_outcome(claim,cert)
        if 'status' in record: _qrequire(status==inferred,'supplied outcome differs from geometric inference')
        status=inferred
    _qrequire(status in ('proved','counterexample','no_proof_in_grammar','unknown'),'invalid result status')
    if status=='unknown':
        _qrequire(cert is None and isinstance(record.get('reason'),str) and bool(record['reason']),'unknown result cannot assert a certificate')
    else:
        _qrequire(isinstance(cert,dict),'missing mathematical certificate')
        if claim.get('kind') in ('linear','exposed_faces'):
            _qrequire('type' not in cert and cert.get('kind')==claim['kind'],'ambiguous certificate discriminator')
        else:
            _qrequire('kind' not in cert and isinstance(cert.get('type'),str),'ambiguous certificate discriminator')
    if status=='unknown': pass
    elif status=='no_proof_in_grammar': verify_count_obstruction(claim,cert,status)
    elif claim.get('kind')=='real': verify_real(claim,cert,status)
    elif claim.get('kind')=='count': verify_count(claim,cert,status)
    elif claim.get('kind')=='tiling_recurrence': verify_profile(claim,cert,status)
    elif claim.get('kind')=='linear': verify_linear(claim,cert,status)
    elif claim.get('kind')=='exposed_faces': verify_faces(claim,cert,status)
    else: raise ValueError('unsupported input claim')
    if not geometry_only:
        _qrequire(record.get('schema')=='q62.certificate.v1','unsupported certificate schema')
        _qrequire(record.get('claim_sha256')==_qhash(claim),'source digest mismatch')
        verify_provenance(record)
        expected={'supplied_by_claim':claim,
                  'derived_by_engine':{'certificate_sha256':_qhash(cert),'rules':record['rules_used']},
                  'supplied_by_medium':_qexpected_conventions(cert),
                  'scope_warrant':'uncertified search failure' if status=='unknown' else 'independent exact checker required'}
        _qrequire(_qsame(record.get('accounting'),expected),'method-discovery accounting is false or incomplete')
    return {'status':status,'mathematical_certificate_checked':status!='unknown','provenance_checked':not geometry_only,
            'claim_sha256':_qhash(claim)}

def _qmain():
    parser=_qa.ArgumentParser(description='Independent exact geometric proof and scope checker (stdlib only).')
    parser.add_argument('proof'); parser.add_argument('--claim'); parser.add_argument('--training'); parser.add_argument('--geometry-only',action='store_true')
    args=parser.parse_args()
    try:
        data=_qj.loads(_QP(args.proof).read_text())
        _qrequire(not (args.claim and args.training),'choose one source-binding option')
        if isinstance(data,dict) and 'items' in data:
            _qrequire(not args.claim,'--claim is for one record; use --training for a bundle')
            expected=None
            if args.training: expected=_qj.loads(_QP(args.training).read_text())['items']
            _qrequire(expected is None or len(data['items'])==len(expected),'bundle omits or adds claims')
            outcomes=[]
            for i,item in enumerate(data['items']):
                source=item['claim']
                if expected is not None:
                    _qrequire(item.get('id')==expected[i].get('id') and _qsame(source,expected[i]['claim']),'bundle source order or binding changed')
                receipt=verify_record(item['result'],source,args.geometry_only)
                outcomes.append({'id':item.get('id'),**receipt})
            result={'accepted':True,'items':outcomes,'certified':sum(x['mathematical_certificate_checked'] for x in outcomes),
                    'uncertified':sum(not x['mathematical_certificate_checked'] for x in outcomes)}
            code=0 if result['uncertified']==0 else 2
        else:
            _qrequire(not args.training,'--training is for a bundle; use --claim for one record')
            expected=_qj.loads(_QP(args.claim).read_text()) if args.claim else None
            result={'accepted':True,**verify_record(data,expected,args.geometry_only)}
            code=0 if result['mathematical_certificate_checked'] else 2
        print(_qj.dumps(result,sort_keys=True)); return code
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,OverflowError,RecursionError) as exc:
        print(_qj.dumps({'accepted':False,'error':str(exc)},sort_keys=True)); return 1

if __name__=='__main__':
    raise SystemExit(_qmain())
