"""Generic derivative and sign certificates for affine entropy slices."""
import math
import sympy as sp
from symbolic import text
from intervals import evaluate,interval_text


def positive_chart(polynomial,variables):
    polynomial=sp.Poly(sp.expand(polynomial),*variables)
    degree=max(0,polynomial.total_degree())
    z=sp.symbols(' '.join('z'+str(i) for i in range(len(variables))),seq=True,real=True)
    total=1+sum(z)
    mapped=sp.Poly(sp.expand(sum(coefficient*sp.prod(v**k for v,k in zip(z,powers))*
                               total**(degree-sum(powers))
                               for powers,coefficient in polynomial.terms())),*z)
    coefficients=[{'powers':list(powers),'coefficient':text(coefficient)} for powers,coefficient in mapped.terms()]
    return {'variables':[str(v) for v in variables],'degree':degree,'polynomial':text(mapped.as_expr()),
            'coefficients':coefficients}


def chart_sign(chart):
    coefficients=[sp.Rational(c['coefficient']) for c in chart['coefficients']]
    if all(c>=0 for c in coefficients) and any(c>0 for c in coefficients):return 1
    if all(c<=0 for c in coefficients) and any(c<0 for c in coefficients):return -1
    if all(c==0 for c in coefficients):return 0
    return None


def log_direction(expression,variable,variables,jet=None):
    if jet is None:
        raw_derivative=sp.diff(expression,variable)
    else:
        gradient,_=jet(expression,variables,'logarithmic-direction:'+str(variable))
        raw_derivative=gradient[variables.index(variable)]
    derivative=sp.expand(raw_derivative*sp.log(2))
    logs=sorted(derivative.atoms(sp.log),key=sp.default_sort_key)
    coefficients=[sp.expand(derivative).coeff(value) for value in logs]
    if any(not c.is_Rational for c in coefficients):return None
    rest=sp.simplify(derivative-sum(c*l for c,l in zip(coefficients,logs)))
    if rest!=0:return None
    multiplier=1
    for c in coefficients:multiplier=math.lcm(multiplier,int(c.q))
    factors=[];numerator=sp.S.One;denominator=sp.S.One
    for coefficient,logarithm in zip(coefficients,logs):
        power=int(multiplier*coefficient)
        if not power:continue
        base=sp.factor(logarithm.args[0]);factors.append({'base':text(base),'power':power})
        if power>0:numerator*=base**power
        else:denominator*=base**(-power)
    numerator=sp.expand(numerator);denominator=sp.expand(denominator)
    # Clear a common positive rational denominator; preserve the signs of both products.
    scale=sp.ilcm(*[c.q for p in [numerator,denominator] for c in sp.Poly(p,*variables).coeffs()])
    numerator=sp.expand(scale*numerator);denominator=sp.expand(scale*denominator)
    difference=sp.expand(numerator-denominator)
    return {'variable':str(variable),'multiple':multiplier,'factors':factors,
            'ratio':text(sp.factor(numerator/denominator)),
            'numerator':text(numerator),'denominator':text(denominator),
            'positive_chart':positive_chart(difference,variables)}


def edge_analysis(expression,parameter,mapping,jet=None):
    restricted=sp.expand(expression.subs(mapping,simultaneous=True))
    direction=log_direction(restricted,parameter,[parameter],jet)
    if direction is None:return None
    endpoints=[sp.expand_log(restricted.subs(parameter,v),force=True) for v in [0,1]]
    out={'parameter':str(parameter),'map':{str(k):text(v) for k,v in mapping.items()},
         'interaction':text(restricted),'direction':direction,
         'endpoint_values':[text(v) for v in endpoints]}
    sign=chart_sign(direction['positive_chart'])
    try:
        e0,e1=[evaluate(v) for v in endpoints]
    except ValueError:return out
    if sign not in (-1,1):return out
    if not ((e0[1]<0<e1[0]) or (e1[1]<0<e0[0])):return out
    left,right=sp.S.Zero,sp.S.One
    for _ in range(28):
        mid=(left+right)/2
        value=sp.expand_log(restricted.subs(parameter,mid),force=True);lo,hi=evaluate(value)
        if lo<=0<=hi:
            if value==0:left=right=mid;break
            raise ValueError('log interval precision insufficient for root isolation')
        if (hi<0 and sign==1) or (lo>0 and sign==-1):left=mid
        else:right=mid
    out['root_bracket']=[text(left),text(right)]
    out['endpoint_intervals']=[interval_text(evaluate(sp.expand_log(restricted.subs(parameter,x),force=True))) for x in [left,right]]
    return out


def analyze_slice(expression,parameters,jet=None):
    variables=[sp.Symbol(v,real=True) for v in parameters]
    directions=[]
    for variable in variables:
        record=log_direction(expression,variable,variables,jet)
        if record is not None:directions.append(record)
    edges=[]
    if len(variables)==1:
        record=edge_analysis(expression,variables[0],{},jet)
        if record is not None:edges.append(record)
    elif len(variables)==2:
        x,y=variables
        for parameter,mapping in [(y,{x:sp.S.Zero}),(x,{y:sp.S.Zero}),(y,{x:1-y})]:
            record=edge_analysis(expression,parameter,mapping,jet)
            if record is not None:edges.append(record)
    return {'directions':directions,'edges':edges}
