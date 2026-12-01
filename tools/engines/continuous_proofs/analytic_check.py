"""Independent rational-log proof verification; no generator or renderer imports.

These functions are also embedded into checker.py for its one-file distribution.
"""
from fractions import Fraction as _AF
from functools import lru_cache as _acache
import sympy as _AS


def _an(condition,message):
    if not condition:raise ValueError('analytic certificate: '+message)


def _ak(value,required,optional=()):
    _an(isinstance(value,dict),'expected record')
    _an(set(required)<=set(value)<=set(required)|set(optional),'wrong fields')


def _aeq(a,b):
    return _AS.cancel(_AS.expand(a-b))==0 or _AS.simplify(a-b)==0


def _acontinuous_interior(expression):
    replacements={node:node.args[0]*_AS.log(node.args[0]) for node in
                  _AS.preorder_traversal(expression)
                  if getattr(node.func,'__name__','') in ('XLogX','xlogx')}
    return expression.xreplace(replacements)


@_acache(maxsize=8192)
def _aln(x):
    x=_AF(x);_an(x>0,'logarithm domain')
    exponent=0
    while x>=2:x/=2;exponent+=1
    while x<1:x*=2;exponent-=1
    def part(y):
        r=(y-1)/(y+1)
        a=sum((_AF(2)*r**(2*j+1)/(2*j+1) for j in range(40)),_AF(0))
        return a,a+_AF(2)*r**81/(_AF(81)*(1-r*r))
    lo,hi=part(x);a,b=part(_AF(2))
    return (lo+exponent*a,hi+exponent*b) if exponent>=0 else (lo+exponent*b,hi+exponent*a)


def _amul(x,y):
    products=[a*b for a in x for b in y]
    return min(products),max(products)


def _aval(expression):
    if expression.is_Rational:
        a=_AF(int(expression.p),int(expression.q));return a,a
    if expression.func is _AS.Add:
        pieces=[_aval(v) for v in expression.args]
        return sum((v[0] for v in pieces),_AF(0)),sum((v[1] for v in pieces),_AF(0))
    if expression.func is _AS.Mul:
        ans=(_AF(1),_AF(1))
        for v in expression.args:ans=_amul(ans,_aval(v))
        return ans
    if expression.func is _AS.Pow and expression.exp.is_Integer:
        n=int(expression.exp);ans=(_AF(1),_AF(1));base=_aval(expression.base)
        if n<0:
            _an(not(base[0]<=0<=base[1]),'interval denominator crosses zero')
            base=1/base[1],1/base[0];n=-n
        for _ in range(n):ans=_amul(ans,base)
        return ans
    if expression.func is _AS.log:
        a=expression.args[0];_an(a.is_Rational,'logarithm argument is not a positive rational')
        return _aln(_AF(int(a.p),int(a.q)))
    if getattr(expression.func,'__name__','') in ('XLogX','xlogx'):
        a=expression.args[0];_an(a.is_Rational,'closed entropy argument expected')
        if a==0:return _AF(0),_AF(0)
        v=_AF(int(a.p),int(a.q));return _amul((v,v),_aln(v))
    raise ValueError('analytic certificate: unsupported closed expression')


def _asign_chart(record,polynomial,variables,parse):
    _ak(record,{'variables','degree','polynomial','coefficients'})
    _an(record['variables']==[str(x) for x in variables],'chart variable mismatch')
    poly=_AS.Poly(polynomial,*variables)
    degree=max(0,poly.total_degree())
    _an(type(record['degree']) is int and record['degree']==degree,'homogenization degree mismatch')
    zs=[_AS.Symbol('z'+str(i),real=True) for i in range(len(variables))]
    total=1+sum(zs)
    expected=0
    for powers,coefficient in poly.terms():
        expected+=coefficient*total**(degree-sum(powers))*_AS.prod(z**p for z,p in zip(zs,powers))
    expected=_AS.Poly(_AS.expand(expected),*zs)
    env={str(z):z for z in zs}
    _an(_aeq(parse(record['polynomial'],env),expected.as_expr()),'wrong polynomial chart')
    _an(isinstance(record['coefficients'],list),'coefficient list required')
    supplied={}
    for c in record['coefficients']:
        _ak(c,{'powers','coefficient'})
        powers=c['powers'];_an(isinstance(powers,list) and len(powers)==len(zs)
                             and all(type(p) is int and p>=0 for p in powers),'invalid monomial')
        _an(tuple(powers) not in supplied,'duplicate monomial')
        value=parse(c['coefficient'],{})
        _an(value.is_Rational,'coefficient not rational')
        supplied[tuple(powers)]=value
    _an(supplied==dict(expected.terms()),'wrong coefficient enumeration')
    values=list(supplied.values())
    if all(c>=0 for c in values) and any(c>0 for c in values):return 1
    if all(c<=0 for c in values) and any(c<0 for c in values):return -1
    if all(c==0 for c in values):return 0
    return None


def _adirection(record,expression,variable,variables,parse):
    _ak(record,{'variable','multiple','factors','ratio','numerator','denominator','positive_chart'})
    _an(record['variable']==str(variable),'derivative variable mismatch')
    multiple=record['multiple'];_an(type(multiple) is int and 0<multiple<=10000,'invalid derivative multiplier')
    env={str(v):v for v in variables}
    derivative=_AS.expand(_AS.diff(_acontinuous_interior(expression),variable)*_AS.log(2))
    observed={};constant=derivative
    for term in derivative.atoms(_AS.log):
        coefficient=derivative.coeff(term)
        _an(coefficient.is_Rational,'derivative is outside constant-log-linear rule')
        base=_AS.expand(term.args[0]);observed[base]=observed.get(base,0)+coefficient
        constant-=coefficient*term
    _an(_AS.simplify(constant)==0,'unverified additive derivative term')
    asserted={};prod_num=_AS.S.One;prod_den=_AS.S.One
    for factor in record['factors']:
        _ak(factor,{'base','power'});power=factor['power']
        _an(type(power) is int and power!=0,'invalid logarithm factor power')
        base=_AS.expand(parse(factor['base'],env));poly=_AS.Poly(base,*variables)
        _an(poly.total_degree()<=1,'log argument must be affine on simplex')
        vertex_values=[base.subs(dict.fromkeys(variables,0))]
        for variable_at_one in variables:
            vertex_values.append(base.subs({v:int(v==variable_at_one) for v in variables}))
        _an(all(v.is_Rational and v>=0 for v in vertex_values) and any(v>0 for v in vertex_values),
            'log argument not positive on open simplex')
        asserted[base]=asserted.get(base,0)+_AS.Rational(power,multiple)
        if power>0:prod_num*=base**power
        else:prod_den*=base**(-power)
    observed={b:c for b,c in observed.items() if c};asserted={b:c for b,c in asserted.items() if c}
    _an(observed==asserted,'wrong logarithmic derivative identity')
    numerator=parse(record['numerator'],env);denominator=parse(record['denominator'],env)
    scale_num=_AS.cancel(numerator/prod_num);scale_den=_AS.cancel(denominator/prod_den)
    _an(scale_num.is_Rational and scale_num>0 and scale_num==scale_den,'numerator/denominator lost positive product meaning')
    _an(_aeq(parse(record['ratio'],env),numerator/denominator),'wrong log ratio')
    return _asign_chart(record['positive_chart'],numerator-denominator,variables,parse)


def verify_slice_analytic(record,expression,parameter_names,parse):
    """Verify algebraic derivative signs and isolated entropy roots independently.

    parse(source, extra_names_to_symbols) is the caller's isolated safe parser.
    No display title, sign assertion, or generator code is accepted as evidence.
    """
    _ak(record,{'directions','edges'})
    variables=[_AS.Symbol(n,real=True) for n in parameter_names]
    env=dict(zip(parameter_names,variables))
    _an(isinstance(record['directions'],list) and len(record['directions'])==len(variables),'directional coverage missing')
    direction_results=[]
    for rec,var in zip(record['directions'],variables):
        direction_results.append({'variable':str(var),'sign':_adirection(rec,expression,var,variables,parse)})
    if len(variables)==1:expected_edges=[(variables[0],{})]
    elif len(variables)==2:
        x,y=variables;expected_edges=[(y,{x:_AS.S.Zero}),(x,{y:_AS.S.Zero}),(y,{x:1-y})]
    else:raise ValueError('analytic certificate: at most two slice parameters are supported')
    _an(len(record['edges'])==len(expected_edges),'edge coverage missing')
    edge_results=[]
    for rec,(parameter,mapping) in zip(record['edges'],expected_edges):
        _ak(rec,{'parameter','map','interaction','direction','endpoint_values'}, {'root_bracket','endpoint_intervals'})
        _an(rec['parameter']==str(parameter) and set(rec['map'])=={str(v) for v in mapping},'invalid edge restriction')
        for v,value in mapping.items():_an(_aeq(parse(rec['map'][str(v)],env),value),'wrong edge map')
        restricted=_AS.expand(expression.subs(mapping,simultaneous=True))
        actual=parse(rec['interaction'],env)
        _an(_aeq(actual,restricted),'wrong restricted entropy')
        sign=_adirection(rec['direction'],restricted,parameter,[parameter],parse)
        _an(isinstance(rec['endpoint_values'],list) and len(rec['endpoint_values'])==2,'need both closed edge endpoints')
        endpoints=[]
        for src,x in zip(rec['endpoint_values'],[0,1]):
            value=_AS.expand_log(restricted.subs(parameter,x),force=True)
            _an(_aeq(parse(src,env),value),'wrong continuous endpoint value')
            endpoints.append(_aval(value))
        crosses=(endpoints[0][1]<0<endpoints[1][0]) or (endpoints[1][1]<0<endpoints[0][0])
        result={'parameter':str(parameter),'map':rec['map'],'derivative_sign':sign}
        if sign in (-1,1) and crosses:
            _an('root_bracket' in rec and 'endpoint_intervals' in rec,'unique root lacks a certified bracket')
        if 'root_bracket' in rec or 'endpoint_intervals' in rec:
            _an(sign in (-1,1) and crosses,'root uniqueness hypotheses missing')
            _an(len(rec.get('root_bracket',[]))==2 and len(rec.get('endpoint_intervals',[]))==2,'invalid root certificate')
            left,right=[parse(v,env) for v in rec['root_bracket']]
            _an(left.is_Rational and right.is_Rational and 0<left<right<1,'root bracket must be a proper interior rational interval')
            intervals=[]
            for q,bounds in zip([left,right],rec['endpoint_intervals']):
                value=_AS.expand_log(restricted.subs(parameter,q),force=True);computed=_aval(value)
                _an(isinstance(bounds,list) and len(bounds)==2,'interval endpoints required')
                lo,hi=map(_AF,bounds)
                _an(lo<=computed[0]<=computed[1]<=hi,'claimed logarithm enclosure is too narrow or incorrect')
                intervals.append((lo,hi))
            _an((intervals[0][1]<0<intervals[1][0] if sign==1 else intervals[1][1]<0<intervals[0][0]),'root bracket has no certified sign change')
            result['unique_root_bracket']=rec['root_bracket']
        edge_results.append(result)
    return {'directions':direction_results,'edges':edge_results}
