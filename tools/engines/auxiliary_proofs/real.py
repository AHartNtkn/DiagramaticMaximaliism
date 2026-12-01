"""Exact certificate proposals from real expressions; no benchmark identifiers.

SymPy is used only by this untrusted proposer. checker.py has a separate
standard-library arithmetic implementation and never imports this module.
"""
from fractions import Fraction
from itertools import product
import re
import sympy as s

RULES = ('R_NORMALIZE','R_LIFT','R_ORTHOGONAL','R_SYMMETRY','R_SHEAR','R_DUAL','R_PARTITION')
RATIONAL = re.compile(r'-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?\Z')
NAME = re.compile(r'[A-Za-z][A-Za-z0-9_]*\Z')


def rat(value):
    if type(value) is int:
        return s.Rational(value)
    if isinstance(value,str) and RATIONAL.fullmatch(value):
        return s.Rational(value)
    raise ValueError('expected integer or ASCII rational string')


def symbols_for(variables):
    if not isinstance(variables,dict) or not variables:
        raise ValueError('nonempty variable declaration required')
    symbols={}
    for name,domain in variables.items():
        if not isinstance(name,str) or not NAME.fullmatch(name):
            raise ValueError('invalid variable name')
        if domain not in ('real','nonnegative'):
            if not (isinstance(domain,list) and len(domain)==3 and domain[0]=='interval' and rat(domain[1])<=rat(domain[2])):
                raise ValueError('invalid real variable domain')
        symbols[name]=s.Symbol(name,real=True,nonnegative=(True if domain=='nonnegative' else None))
    return symbols


def parse(expr,symbols):
    if isinstance(expr,str) and expr in symbols:
        return symbols[expr]
    if type(expr) is int or isinstance(expr,str):
        return rat(expr)
    if not isinstance(expr,list) or not expr:
        raise ValueError('invalid expression')
    tag,*args=expr
    if tag=='add' and args:
        return s.Add(*(parse(x,symbols) for x in args))
    if tag=='mul' and args:
        return s.Mul(*(parse(x,symbols) for x in args))
    if tag=='pow' and len(args)==2:
        p=rat(args[1])
        if p<0:
            raise ValueError('negative exponents are not in this input grammar')
        return parse(args[0],symbols)**p
    if tag=='sqrt' and len(args)==1:
        return s.sqrt(parse(args[0],symbols))
    raise ValueError('unsupported expression constructor')


def ast(expr):
    expr=s.sympify(expr)
    if expr.is_Rational:
        return int(expr) if expr.q==1 else str(expr)
    if expr.is_Symbol:
        return str(expr)
    if expr.is_Add:
        return ['add',*(ast(x) for x in expr.args)]
    if expr.is_Mul:
        return ['mul',*(ast(x) for x in expr.args)]
    if expr.is_Pow:
        return ['pow',ast(expr.base),ast(expr.exp)]
    raise ValueError('expression cannot be serialized in the exact grammar')


def nonnegative(expr,variables,symbols,depth=0):
    """Small, disclosed positivity proposer; checker proves signs independently."""
    if depth>20:
        return False
    expr=s.factor(expr)
    if expr.is_Rational:
        return expr>=0
    if expr.is_Symbol:
        dom=variables.get(str(expr))
        return dom=='nonnegative' or (isinstance(dom,list) and rat(dom[1])>=0)
    if expr.is_Pow and expr.exp.is_Rational:
        if expr.exp.is_Integer and expr.exp%2==0:
            return True
        return nonnegative(expr.base,variables,symbols,depth+1)
    if expr.is_Add and all(nonnegative(x,variables,symbols,depth+1) for x in expr.args):
        return True
    if expr.is_Mul:
        sign=1
        for f in expr.args:
            if nonnegative(f,variables,symbols,depth+1):
                continue
            if nonnegative(-f,variables,symbols,depth+1):
                sign=-sign
            else:
                break
        else:
            return sign==1
    # An affine expression attains its extrema on endpoints of its interval.
    free=list(expr.free_symbols)
    if len(free)==1:
        v=free[0]; dom=variables.get(str(v))
        if isinstance(dom,list):
            try:
                p=s.Poly(expr,v)
                if p.degree()<=1:
                    return expr.subs(v,rat(dom[1]))>=0 and expr.subs(v,rat(dom[2]))>=0
            except s.PolynomialError:
                pass
    # Affine interval interpolation also works with other free coordinates.
    # P(w) = ((hi-w) P(lo) + (w-lo) P(hi)) / (hi-lo).
    for name,dom in variables.items():
        if isinstance(dom,list) and symbols[name] in expr.free_symbols:
            v=symbols[name]
            try:
                if s.Poly(expr,v).degree()<=1:
                    lo=expr.subs(v,rat(dom[1])); hi=expr.subs(v,rat(dom[2]))
                    if nonnegative(lo,variables,symbols,depth+1) and nonnegative(hi,variables,symbols,depth+1):
                        return True
            except s.PolynomialError:
                pass
    # Nonnegative coefficient monomials, with even powers of unrestricted reals.
    try:
        poly=s.Poly(s.expand(expr),*symbols.values())
        for powers,coef in poly.terms():
            if not coef.is_Rational or coef<0:
                return False
            for v,e in zip(symbols.values(),powers):
                if e%2 and not nonnegative(v,variables,symbols,depth+1):
                    return False
        return True
    except s.PolynomialError:
        return False


def piece(weight,length):
    return {'weight':ast(s.factor(weight)),'length':ast(s.expand(length))}


def factor_square(expr,variables,symbols):
    coefficient,factors=s.factor_list(expr,*symbols.values())
    length=s.Integer(1); weight=coefficient
    for base,power in factors:
        length*=base**(power//2)
        if power%2:
            weight*=base
    if length!=1 and nonnegative(weight,variables,symbols):
        return [piece(weight,length)]
    return None


def quadratic_squares(expr,variables,symbols):
    """Exact completion of squares, with a constant coordinate if necessary."""
    vs=list(symbols.values())
    poly=s.Poly(expr,*vs)
    if poly.total_degree()>2:
        return None
    basis=vs+[s.Integer(1)]
    Q=s.zeros(len(basis))
    for i,a in enumerate(vs):
        Q[i,i]=poly.coeff_monomial(a*a)
        Q[i,-1]=Q[-1,i]=poly.coeff_monomial(a)/2
        for j in range(i+1,len(vs)):
            Q[i,j]=Q[j,i]=poly.coeff_monomial(a*vs[j])/2
    Q[-1,-1]=poly.coeff_monomial(1)
    answer=[]
    for i in range(Q.rows):
        d=Q[i,i]
        if d<0:
            return None
        if d==0:
            if any(Q[i,j]!=0 for j in range(i+1,Q.cols)):
                return None
            continue
        linear=basis[i]+sum((Q[i,j]/d)*basis[j] for j in range(i+1,Q.cols))
        answer.append(piece(d,linear))
        for j in range(i+1,Q.rows):
            for k in range(i+1,Q.cols):
                Q[j,k]-=Q[i,j]*Q[i,k]/d
    return answer


def square_search(expr,variables,symbols):
    """Finite rank-one subtraction search on the residual's monomial support."""
    expr=s.expand(expr)
    if expr==0:
        return []
    simple=factor_square(expr,variables,symbols)
    if simple is not None:
        return simple
    quad=quadratic_squares(expr,variables,symbols)
    if quad is not None:
        return quad
    vs=list(symbols.values())
    visited=set()

    def visit(residual):
        residual=s.expand(residual)
        if residual==0:
            return []
        key=str(residual)
        if key in visited:
            return None
        visited.add(key)
        p=s.Poly(residual,*vs)
        terms=p.as_dict()
        # Terminal nonnegative monomials are exact product/square lengths.
        if all(c>0 and all(e%2==0 or nonnegative(v,variables,symbols) for v,e in zip(vs,ex)) for ex,c in terms.items()):
            result=[]
            for ex,c in sorted(terms.items()):
                z=s.prod(v**(e//2) for v,e in zip(vs,ex))
                w=c*s.prod(v for v,e in zip(vs,ex) if e%2)
                result.append(piece(w,z))
            return result
        diagonal=[(tuple(e//2 for e in ex),c) for ex,c in sorted(terms.items()) if c>0 and all(e%2==0 for e in ex)]
        for i,(u,cu) in enumerate(diagonal):
            for v,cv in diagonal[i+1:]:
                mixed=tuple(a+b for a,b in zip(u,v)); d=terms.get(mixed,0)
                if not d or d*d!=4*cu*cv:
                    continue
                pu=s.prod(x**e for x,e in zip(vs,u)); pv=s.prod(x**e for x,e in zip(vs,v))
                length=pu+d*pv/(2*cu)
                rem=s.expand(residual-cu*length**2)
                tail=visit(rem)
                if tail is not None:
                    return [piece(cu,length)]+tail
        return None
    return visit(expr)


def find_root(expr):
    if isinstance(expr,list) and len(expr)==3 and expr[0]=='pow' and rat(expr[2])==s.Rational(1,2):
        return expr[1]
    if isinstance(expr,list) and len(expr)==2 and expr[0]=='sqrt':
        return expr[1]
    return None


def conic_geometry(claim,symbols,pythagorean,disabled):
    conclusion=claim['conclusion']; left=conclusion['left']; right=conclusion['right']
    rl=find_root(left); rr=find_root(right)
    if (rl is None)==(rr is None):
        return None,[]
    root_ast=rl if rl is not None else rr
    other_ast=right if rl is not None else left
    rad=parse(root_ast,symbols); mean=parse(other_ast,symbols)
    candidates=[v for n,v in symbols.items() if claim['variables'][n]=='nonnegative' and v in rad.free_symbols]
    if len(candidates)!=2:
        return None,[]
    a,b=candidates
    alpha=s.diff(mean,a); beta=s.diff(mean,b)
    if s.expand(mean-alpha*a-beta*b)!=0 or s.expand(alpha+beta-1)!=0:
        return None,[]
    if a in alpha.free_symbols|beta.free_symbols or b in alpha.free_symbols|beta.free_symbols:
        return None,[]
    if not nonnegative(alpha,claim['variables'],symbols) or not nonnegative(beta,claim['variables'],symbols):
        return None,[]
    m=s.Symbol('@m',real=True); d=s.Symbol('@d',real=True)
    inv=[m+2*beta*d,m-2*alpha*d]
    transformed=s.expand(rad.subs({a:inv[0],b:inv[1]},simultaneous=True))
    symmetric=s.expand(rad.subs({a:b,b:a},simultaneous=True)-rad)==0 and alpha==beta
    if symmetric:
        if 'R_SYMMETRY' in disabled:
            return None,[]
        if s.expand(transformed-(m*m-d*d))==0:
            family='circle'
        elif s.expand(transformed-(m*m+d*d))==0:
            family='hyperbola'
        else:
            return None,[]
        rule='R_SYMMETRY'
    else:
        if 'R_SHEAR' in disabled or s.expand(transformed-m*m-4*alpha*beta*d*d)!=0:
            return None,[]
        family='weighted_hyperbola'; rule='R_SHEAR'
    geom={'kind':'conic','input_axes':[str(a),str(b)],'root_radicand':root_ast,
          'coordinate_map':[ast(mean),ast((a-b)/2)],'inverse_map':[ast(x) for x in inv],
          'transformed':ast(transformed),'family':family,'sheared':not symmetric,
          'pythagorean':pythagorean}
    trace=[{'rule':rule,'trigger':{'radicand':root_ast,'comparison':other_ast},
            'derived':{'coordinate_map':geom['coordinate_map'],'inverse_map':geom['inverse_map'],'transformed':geom['transformed']}}]
    return geom,trace


def power_partition(claim,symbols,left,right,disabled):
    if {'R_DUAL','R_PARTITION'} & set(disabled):
        return None
    if len(symbols)!=2:
        return None
    xs=list(symbols.values())
    if not all(claim['variables'][str(x)]=='nonnegative' for x in xs):
        return None
    residual=s.expand(left-right)
    for x,y in (xs,xs[::-1]):
        terms=list(s.Add.make_args(residual))
        ux=[t for t in terms if t.free_symbols=={x}]
        uy=[t for t in terms if t.free_symbols=={y}]
        mixed=[t for t in terms if t.free_symbols=={x,y}]
        if len(ux)!=1 or len(uy)!=1 or len(mixed)!=1:
            continue
        mc,mp=mixed[0].as_coeff_Mul()
        uexp=mp.as_powers_dict().get(x,s.Integer(0)); vexp=mp.as_powers_dict().get(y,s.Integer(0))
        if mc!=-1 or not uexp.is_Rational or not vexp.is_Rational or min(uexp,vexp)<=0 or s.expand(mp-x**uexp*y**vexp)!=0:
            continue
        coefficient, power=ux[0].as_coeff_Mul(); exponent=power.as_powers_dict().get(x,0)
        p=exponent/uexp
        if not p.is_Rational or p<=1 or coefficient!=1/p or s.simplify(power-x**exponent)!=0:
            continue
        q=p/(p-1)
        expected=x**(uexp*p)/p+y**(vexp*q)/q-x**uexp*y**vexp
        if s.expand(residual-expected)!=0:
            continue
        N=int(p.p); K=int(p.q)
        u=s.Symbol('@u'); v=s.Symbol('@v')
        lifted=K*u**N+(N-K)*v**N-N*u**K*v**(N-K)
        quotient,rem=s.div(lifted,(u-v)**2,u,v)
        if rem!=0 or any(c<0 for c in s.Poly(quotient,u,v).coeffs()):
            continue
        areas=[ast(x**(uexp*p)/p),ast(y**(vexp*q)/q)]
        rectangle=[ast(x**uexp),ast(y**vexp)]
        geom={'kind':'monotone_curve_partition','curve_exponent':ast(p-1),'inverse_exponent':ast(q-1),
              'rectangle':rectangle,'areas':areas,
              'partition':{'below':'y<=x^(p-1)','above':'y>=x^(p-1)'}}
        cert={'type':'power_partition','variables':[str(x),str(y)],'coordinate_exponents':[ast(uexp),ast(vexp)],'p':ast(p),'q':ast(q),'geometry':geom,
              'lift':{'powers':[K,N-K],'degree':N,'residual':ast(lifted),'quotient':ast(quotient)}}
        trace=[{'rule':'R_NORMALIZE','trigger':claim['conclusion'],'derived':{'residual':ast(residual)}},
               {'rule':'R_DUAL','trigger':{'negative_product':rectangle,'separable_terms':areas},
                'derived':{'p':ast(p),'q':ast(q),'curve_exponent':ast(p-1),'inverse_exponent':ast(q-1)}},
               {'rule':'R_PARTITION','trigger':{'rectangle':rectangle},'derived':geom},
               {'rule':'R_LIFT','trigger':{'rational_exponents':[ast(p),ast(q)]},'derived':cert['lift']}]
        if 'R_LIFT' in disabled:
            return None
        return {'status':'proved','certificate':cert,'trace':trace}
    return None


def nth_root(n,k):
    if n<0:
        return None
    lo=0; hi=1
    while hi**k<n:
        hi*=2
    while lo+1<hi:
        mid=(lo+hi)//2
        if mid**k<=n:
            lo=mid
        else:
            hi=mid
    if hi**k==n:
        return hi
    return lo if lo**k==n else None


def exact_value(expr,point):
    if isinstance(expr,str) and expr in point:
        return point[expr]
    if type(expr) is int or isinstance(expr,str):
        return Fraction(str(rat(expr)))
    tag,*args=expr
    if tag=='add':
        vals=[exact_value(x,point) for x in args]
        return sum(vals,Fraction(0)) if all(x is not None for x in vals) else None
    if tag=='mul':
        value=Fraction(1)
        for a in args:
            x=exact_value(a,point)
            if x is None:
                return None
            value*=x
        return value
    if tag in ('pow','sqrt'):
        value=exact_value(args[0],point)
        if value is None:
            return None
        p=Fraction(1,2) if tag=='sqrt' else Fraction(str(rat(args[1])))
        if p.denominator==1:
            return value**p.numerator
        if value<0:
            return None
        a=nth_root(value.numerator,p.denominator); b=nth_root(value.denominator,p.denominator)
        return None if a is None or b is None else Fraction(a,b)**p.numerator
    return None


def holds(rel,left,right):
    return {'ge':left>=right,'le':left<=right,'eq':left==right}[rel]


def find_counterexample(claim,disabled):
    variables=claim['variables']; options=[]
    for name,dom in variables.items():
        if dom=='real':
            options.append([Fraction(i) for i in (0,1,-1,2,-2,7)])
        elif dom=='nonnegative':
            options.append([Fraction(i) for i in (0,1,2,7)])
        else:
            lo=Fraction(str(rat(dom[1]))); hi=Fraction(str(rat(dom[2])))
            options.append(list(dict.fromkeys([lo,(lo+hi)/2,hi])))
    # This fixed rational grid is witness search, not a validity decision.
    for step,values in enumerate(product(*options)):
        if step>=20000:
            break
        point=dict(zip(variables,values))
        legal=True
        for hyp in claim.get('hypotheses',[]):
            l=exact_value(hyp['left'],point); r=exact_value(hyp['right'],point)
            if l is None or r is None or not holds(hyp['rel'],l,r):
                legal=False; break
        if not legal:
            continue
        c=claim['conclusion']; l=exact_value(c['left'],point); r=exact_value(c['right'],point)
        if l is None or r is None:
            if 'R_LIFT' in disabled:
                continue
            squares=[]
            for side,value in [(c['left'],l),(c['right'],r)]:
                root=find_root(side)
                if root is not None:
                    squared=exact_value(root,point)
                    squares.append(squared if squared is not None and squared>=0 else None)
                else:
                    squares.append(value*value if value is not None and value>=0 else None)
            if all(x is not None for x in squares) and not holds(c['rel'],*squares):
                cert={'type':'real_square_counterexample','point':{k:str(v) for k,v in point.items()},
                      'left_squared':str(squares[0]),'right_squared':str(squares[1]),
                      'geometry':{'kind':'ordered_square_roots','left_squared':str(squares[0]),'right_squared':str(squares[1])}}
                return {'status':'counterexample','certificate':cert,
                        'trace':[{'rule':'R_NORMALIZE','trigger':c,'derived':{'point':cert['point']}},
                                 {'rule':'R_LIFT','trigger':'both exact values are nonnegative',
                                  'derived':{'left_squared':str(squares[0]),'right_squared':str(squares[1])}}]}
            continue
        if holds(c['rel'],l,r):
            continue
        cert={'type':'real_counterexample','point':{k:str(v) for k,v in point.items()},'left':str(l),'right':str(r),
              'geometry':{'kind':'ordered_segments','left':[[0,0],[str(l),0]],'right':[[0,1],[str(r),1]]}}
        return {'status':'counterexample','certificate':cert,
                'trace':[{'rule':'R_NORMALIZE','trigger':c,'derived':{'point':cert['point'],'left':str(l),'right':str(r)}}]}
    return None


def discover(claim,disabled=frozenset()):
    if claim.get('kind')!='real':
        return {'status':'unknown','reason':'not a real-expression claim','trace':[]}
    symbols=symbols_for(claim['variables'])
    c=claim['conclusion']
    if c.get('rel') not in ('ge','le','eq'):
        raise ValueError('unsupported relation')
    raw_l=parse(c['left'],symbols); raw_r=parse(c['right'],symbols)
    for hyp in claim.get('hypotheses',[]):
        if hyp.get('rel') not in ('ge','le','eq'):
            raise ValueError('unsupported hypothesis relation')
        parse(hyp['left'],symbols); parse(hyp['right'],symbols)
    if 'R_NORMALIZE' in disabled:
        return {'status':'unknown','reason':'residual extraction disabled','trace':[]}
    left,right=(raw_r,raw_l) if c['rel']=='le' else (raw_l,raw_r)
    # Prefer a locus/projection construction when the input already asks for
    # the height of a square root. This is syntax/degree priority, never a name.
    root_comparison=find_root(c['left']) is not None or find_root(c['right']) is not None
    if c['rel']!='eq' and not root_comparison:
        dual=power_partition(claim,symbols,left,right,disabled)
        if dual is not None:
            return dual
    residual=s.expand(left-right); lifting='direct'; trace=[]
    try:
        polynomial=s.Poly(residual,*symbols.values())
        if not all(c.is_Rational for c in polynomial.coeffs()):
            raise s.PolynomialError('algebraic coefficient needs a root lift')
    except s.PolynomialError:
        if 'R_LIFT' not in disabled and nonnegative(left,claim['variables'],symbols) and nonnegative(right,claim['variables'],symbols):
            residual=s.expand(left**2-right**2); lifting='square'
        else:
            residual=None
    if residual is not None:
        try:
            polynomial=s.Poly(residual,*symbols.values())
            if not all(c.is_Rational for c in polynomial.coeffs()):
                raise s.PolynomialError('residual still has non-rational coefficients')
            if c['rel']=='eq' and residual!=0:
                pieces=None
            elif 'R_ORTHOGONAL' in disabled:
                pieces=None
            else:
                pieces=square_search(residual,claim['variables'],symbols)
            if pieces is not None and nonnegative(left,claim['variables'],symbols) and nonnegative(right,claim['variables'],symbols):
                long_squared=ast(s.expand(left**2) if lifting=='square' else left)
                leg_squared=ast(s.expand(right**2) if lifting=='square' else right)
                pg={'kind':'pythagorean','long_squared':long_squared,'leg_squared':leg_squared,
                    'altitude_squared':ast(residual),'legs':pieces}
                geometry,geometric_trace=conic_geometry(claim,symbols,pg,disabled)
                cert={'type':'real_sos','lifting':lifting,'residual':ast(residual),'pieces':pieces,'geometry':geometry or pg}
                trace=[{'rule':'R_NORMALIZE','trigger':c,'derived':{'residual':ast(residual),'lifting':lifting}}]
                if lifting=='square':
                    trace.append({'rule':'R_LIFT','trigger':{'left':c['left'],'right':c['right']},
                                  'derived':{'long_squared':long_squared,'leg_squared':leg_squared}})
                trace.extend(geometric_trace)
                trace.append({'rule':'R_ORTHOGONAL','trigger':{'residual':ast(residual)},'derived':{'pieces':pieces}})
                return {'status':'proved','certificate':cert,'trace':trace}
        except (s.PolynomialError,ValueError):
            pass
    if c['rel']!='eq' and root_comparison:
        dual=power_partition(claim,symbols,left,right,disabled)
        if dual is not None:
            return dual
    witness=find_counterexample(claim,disabled)
    if witness is not None:
        return witness
    return {'status':'unknown','reason':'no certificate in the completed finite proposal search; no general non-existence inferred',
            'trace':[], 'search':{'rational_grid_limit':20000,'completed_proposal_rules':[r for r in RULES if r not in disabled]}}
