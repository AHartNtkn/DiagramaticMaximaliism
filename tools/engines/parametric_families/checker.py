"""Independent verifier of Q113 certificates. Only Python standard library imports."""
import argparse
import ast
import itertools
import json
import math
import operator
import sys
from fractions import Fraction


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integer(x, minimum=None):
    require(type(x) is int and (minimum is None or x >= minimum), "invalid integer")
    return x


# Sparse monomials are sorted tuples of variable names, including repetitions.
def constant(value):
    return {(): Fraction(value)} if value else {}


def plus(a, b, factor=1):
    result = dict(a)
    for monomial, coefficient in b.items():
        value = result.get(monomial, 0) + factor * coefficient
        if value:
            result[monomial] = value
        else:
            result.pop(monomial, None)
    return result


def times(a, b):
    result = {}
    for m, c in a.items():
        for k, d in b.items():
            term = tuple(sorted(m + k))
            result[term] = result.get(term, 0) + c * d
    return {m: c for m, c in result.items() if c}


def power(a, k):
    result = constant(1)
    while k:
        if k % 2:
            result = times(result, a)
        k //= 2
        if k:
            a = times(a, a)
    return result


def value_at(p, env):
    return sum((c * math.prod(env[v] for v in m) for m, c in p.items()), Fraction())


def degree(p, variable):
    return max((m.count(variable) for m in p), default=0)


def polynomial_quotient(a, b):
    """Exact multivariate division by one divisor in graded lexicographic order."""
    require(b, "zero polynomial divisor")
    order = lambda m: (len(m), m)
    lead = max(b, key=order)
    quotient = {}
    while a:
        monomial = max(a, key=order)
        difference = list(monomial)
        for v in lead:
            if v not in difference:
                return None
            difference.remove(v)
        term = {tuple(difference): a[monomial] / b[lead]}
        quotient.update(term)
        a = plus(a, times(b, term), -1)
    return quotient


class Rational:
    def __init__(self, p, q=None, guards=()):
        self.p = p
        self.q = constant(1) if q is None else q
        # A zero divisor makes the expression nowhere defined, even after cancellation.
        kept = []
        for g in guards:
            if (not g or any(g)) and g not in kept:
                kept.append(g)
        self.guards = tuple(kept)
        if self.q and len(self.q) == 1 and () in self.q:
            scale = 1 / self.q[()]
            self.p = {m: c * scale for m, c in p.items()}
            self.q = constant(1)

    def __add__(self, other):
        return Rational(plus(times(self.p, other.q), times(other.p, self.q)),
                        times(self.q, other.q), self.guards + other.guards)

    def __neg__(self):
        return Rational({m: -c for m, c in self.p.items()}, self.q, self.guards)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        return Rational(times(self.p, other.p), times(self.q, other.q),
                        self.guards + other.guards)

    def __truediv__(self, other):
        return Rational(times(self.p, other.q), times(self.q, other.p),
                        self.guards + other.guards + (other.p,))

    def __pow__(self, k):
        return Rational(power(self.p, k), power(self.q, k), self.guards)

    def evaluate(self, n, **variables):
        env = dict(variables, n=n)
        q = value_at(self.q, env)
        if not q or any(not value_at(g, env) for g in self.guards):
            return None
        return value_at(self.p, env) / q

    def as_poly(self):
        if self.q:
            return polynomial_quotient(self.p, self.q)
        return None


def rat(c):
    return Rational(constant(c))


def var(name):
    return Rational({(name,): Fraction(1)})


N = var("n")
ONE = rat(1)
ZERO = rat(0)


def parse(source, env=None, calls=None, polynomial=False):
    """Interpret a restricted AST in Q[variables], its fraction field, or Q."""
    require(type(source) is str, "expression must be a string")
    if env is None:
        env = {"n": N}
    arithmetic = {ast.Add:operator.add, ast.Sub:operator.sub,
                  ast.Mult:operator.mul, ast.Div:operator.truediv}
    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return rat(node.value)
        if isinstance(node, ast.Name) and node.id in env:
            return env[node.id]
        if isinstance(node, ast.UnaryOp) and type(node.op) in (ast.UAdd, ast.USub):
            v = visit(node.operand)
            return v if isinstance(node.op, ast.UAdd) else -v
        if isinstance(node, ast.BinOp):
            a = visit(node.left)
            if isinstance(node.op, ast.Pow):
                require(isinstance(node.right, ast.Constant), "nonliteral power")
                return a ** integer(node.right.value, 0)
            require(type(node.op) in arithmetic, "invalid binary operation")
            b = visit(node.right)
            if polynomial and isinstance(node.op, ast.Div):
                bpoly = b.as_poly()
                require(bpoly and set(bpoly) == {()} and not b.guards,
                        "polynomial division requires a nonzero constant")
            return arithmetic[type(node.op)](a, b)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and calls:
            require(not node.keywords and node.func.id in calls, "unknown operation")
            return calls[node.func.id](*[visit(x) for x in node.args])
        raise ValueError("invalid expression")
    return visit(ast.parse(source.strip(), mode="eval").body)


def shifted_coefficients(p, h):
    coefficients = [Fraction()] * (degree(p, "n") + 1)
    for monomial, c in p.items():
        d = len(monomial)
        require(all(v == "n" for v in monomial), "unbound variable")
        for j in range(d + 1):
            coefficients[j] += c * math.comb(d, j) * h**(d-j)
    return coefficients


def stable(p, h):
    """Certify no zeros for n>=h by a same-sign expansion in n-h."""
    if not p:
        return True
    c = shifted_coefficients(p, h)
    return c[0] != 0 and all(t * c[0] >= 0 for t in c)


def automatic_cutoff(a, start):
    h = start
    while not all(stable(p, h) for p in (a.p, a.q, *a.guards)):
        h *= 2
    return h


def signed(v):
    return None if v is None else int(v > 0) - int(v < 0)


def check_tail(a, h):
    require(all(stable(p, h) for p in (a.p, a.q, *a.guards)),
            "unproved polynomial sign on the infinite tail")
    return signed(a.evaluate(h))


def truth(s, op):
    tests = {"eq":operator.eq,"ne":operator.ne,"le":operator.le,
             "ge":operator.ge,"lt":operator.lt,"gt":operator.gt}
    require(op in tests, "invalid relation")
    return None if s is None else tests[op](s, 0)


def compress(prefix_and_tail, start, label):
    rows = []
    for n, value in enumerate(prefix_and_tail, start):
        if not rows or rows[-1][label] != value:
            if rows:
                rows[-1]["hi"] = n-1
            rows.append({"lo": n, "hi": None, label: value})
    return rows


def relation(a, op, start, proof):
    require(set(proof) == {"cutoff","signs","tail_sign"}, "unexpected relation proof")
    h = integer(proof["cutoff"], start)
    tail = check_tail(a, h)
    require(type(proof["signs"]) is list and len(proof["signs"]) == h-start,
            "incorrect prefix length")
    signs = [signed(a.evaluate(n)) for n in range(start, h)]
    match(proof["signs"], signs, start)
    match(proof["tail_sign"], tail, start)
    rows = compress([truth(x,op) for x in signs+[tail]], start, "value")
    first = next((r for r in rows if r["value"] is not True), None)
    return {"status": "proved" if not first else
            ("undefined" if first["value"] is None else "refuted"),
            "least_failure":first["lo"] if first else None, "intervals":rows,
            "eventual_from":rows[-1]["lo"], "eventual_value":rows[-1]["value"]}


def defined_on_tail(a, start):
    if not a.q or any(not g for g in a.guards):
        return False
    h = start
    while not all(stable(g,h) for g in (a.q,*a.guards)):
        h *= 2
    return all(a.evaluate(n) is not None for n in range(start,h))


def match(actual, expected, start):
    if isinstance(expected, Rational):
        supplied = parse(actual)
        require(defined_on_tail(supplied,start) and
                times(supplied.p,expected.q) == times(expected.p,supplied.q),
                "incorrect rational formula or domain")
        return
    require(type(actual) is type(expected), "incorrect field type")
    if isinstance(expected, dict):
        require(actual.keys() == expected.keys(),
                f"incorrect fields: expected {sorted(expected)}, received {sorted(actual)}")
        for k,v in expected.items():
            try:
                match(actual[k], v, start)
            except ValueError as e:
                raise ValueError(f"{k}: {e}") from e
    elif isinstance(expected,list):
        require(len(actual) == len(expected), "incorrect array length")
        for a,b in zip(actual,expected):
            match(a,b,start)
    else:
        require(actual == expected, f"incorrect value, expected {expected!r}")


def verify(spec, certificate):
    try:
        return verify_all(spec, certificate)
    except (TypeError, KeyError, IndexError, SyntaxError, ArithmeticError,
            AttributeError) as e:
        raise ValueError(f"invalid specification or certificate: {e}") from e


def verify_all(spec, certificate):
    check_json_types(spec)
    check_json_types(certificate)
    start = integer(spec.get("start",1),1)
    require(integer(spec["version"]) == 1, "unsupported specification version")
    fields(certificate,"version","start","claims","comparisons")
    match(certificate["version"],1,start)
    match(certificate["start"],start,start)
    claims, records = spec["claims"],certificate["claims"]
    require(type(claims) is list and type(records) is list and
            len(claims)==len(records),"incorrect claim list")
    by_id = {}
    for c, record in zip(claims,records):
        cid = c["id"]
        require(type(cid) is str and cid and cid not in by_id and type(c["kind"]) is str,
                "duplicate or invalid claim identity")
        by_id[cid] = c
        fields(record,"id","kind","proof","result")
        match(record["id"],cid,start)
        match(record["kind"],c["kind"],start)
        require(type(record["result"]) is dict and type(record["proof"]) is dict,
                "invalid claim certificate")
    # Local algebra tables do not depend on any other claim.
    algebras, registry = {}, {}
    for c,record in zip(claims,records):
        if c["kind"]=="local_algebra":
            expected = algebra_result(c,start,record["proof"])
            match(record["result"],expected,start)
            algebras[c["id"]] = c["alphabet"],expected
    for c,record in zip(claims,records):
        k,proof,result = c["kind"],record["proof"],record["result"]
        try:
            if k=="local_algebra":
                expected = algebras[c["id"]][1]
            elif k=="relation":
                expected = relation(parse(c["lhs"])-parse(c["rhs"]),c["op"],start,proof)
            elif k=="recurrence":
                expected = recurrence_result(c,start,None if result["status"]=="unsupported" else proof)
            elif k=="left_inverse":
                expected = inverse_result(c,start,proof,result)
            else:
                expected = construction(c,start,None if result["status"]=="unsupported" else proof,algebras)
        except OutsideClass:
            fields(result,"status","reason")
            require(result["status"]=="unsupported" and type(result["reason"]) is str and
                    result["reason"] and proof=={},"invalid unsupported verdict")
            expected = result
        else:
            match(result,expected,start)
        registry[c["id"]]=expected
    comparisons = spec.get("comparisons",[])
    certificates = certificate["comparisons"]
    require(type(comparisons) is list and type(certificates) is list and
            len(comparisons)==len(certificates),"incorrect comparison list")
    ids = set()
    for request,record in zip(comparisons,certificates):
        cid = request["id"]
        require(type(cid) is str and cid and cid not in ids,"invalid comparison identity")
        ids.add(cid)
        check_comparison(request,record,registry,start)
    return True


def check_json_types(x):
    if isinstance(x,dict):
        for k,v in x.items():
            require(type(k) is str,"expected JSON key")
            check_json_types(v)
    elif isinstance(x,list):
        for v in x:
            check_json_types(v)
    else:
        require(type(x) in (int,str,bool,type(None)),"unsupported JSON type")


def inverse_result(claim, start, proof, result):
    forward, inverse = claim["forward"], claim["inverse"]
    require(type(forward) is list and type(inverse) is list, "invalid polynomial maps")
    xs = [f"x{i}" for i in range(len(inverse))]
    ys = [f"y{i}" for i in range(len(forward))]
    source = {name:var(name) for name in ["n",*xs]}
    target = {name:var(name) for name in ["n",*ys]}
    images = [parse(f,source,polynomial=True) for f in forward]
    substituted = dict(zip(ys,images),n=N)
    residuals = []
    require(set(proof)=={"residuals"} and type(proof["residuals"]) is list and
            len(proof["residuals"])==len(xs),"wrong residual list")
    for i, (name,f) in enumerate(zip(xs,inverse)):
        parse(f,target,polynomial=True)
        residual = (parse(f,substituted,polynomial=True)-source[name]).as_poly()
        require(residual is not None, "non-polynomial composition")
        residuals.append(residual)
        presented = {}
        for term in proof["residuals"][i]:
            require(set(term)=={"coefficient","powers"}, "incorrect term")
            monomial = []
            for v, e in term["powers"].items():
                require(v in source,"unknown monomial variable")
                monomial.extend([v]*integer(e,1))
            key = tuple(sorted(monomial))
            require(key not in presented,"duplicate residual term")
            c = Fraction(term["coefficient"])
            require(type(term["coefficient"]) is str and c,"invalid coefficient")
            presented[key]=c
        require(presented==residual,"incorrect polynomial residual")
    if not any(residuals):
        return {"status":"proved","faithful":True,"least_failure":None,"witness":None}
    # Specialization leaves a polynomial in x. A nonzero coefficient polynomial
    # of degree d in n cannot vanish on d+1 consecutive integers.
    max_degree = max(degree(p,"n") for p in residuals)
    for n in range(start,start+max_degree+1):
        specialized = []
        for p in residuals:
            fixed = {}
            for monomial,c in p.items():
                xterm = tuple(v for v in monomial if v != "n")
                fixed = plus(fixed,{xterm:c*n**monomial.count("n")})
            specialized.append(fixed)
        if any(specialized):
            break
    witness = result["witness"]
    point = witness["x"]
    require(type(point) is list and len(point)==len(xs),"wrong witness dimension")
    for x in point:
        integer(x)
    i = integer(witness["coordinate"],0)
    require(i<len(xs),"witness coordinate out of range")
    residual_value = value_at(specialized[i],dict(zip(xs,point)))
    require(residual_value!=0,"point does not refute the inverse")
    return {"status":"refuted","faithful":None,"least_failure":n,
            "witness":{"n":n,"x":point,"coordinate":i,"residual":rat(residual_value)}}


def valid_name(x):
    return type(x) is str and x.isidentifier()


def algebra_result(claim, start, proof):
    q = integer(claim["alphabet"],2)
    calls, table, law_table, laws = {}, {}, {}, []
    closed = True
    for name, op in claim["operations"].items():
        require(valid_name(name), "invalid operation name")
        arity = integer(op["arity"],1)
        variables = [f"x{i}" for i in range(arity)]
        formula = parse(op["expr"],{v:var(v) for v in variables},polynomial=True).as_poly()
        def call(*args, variables=variables, formula=formula):
            require(len(args)==len(variables), "incorrect operation arity")
            env = dict(zip(variables,args))
            result = ZERO
            for m,c in formula.items():
                term = rat(c)
                for v in m:
                    term = term * env[v]
                result = result + term
            return result
        calls[name] = call
        values = [value_at(formula,dict(zip(variables,letters)))
                  for letters in itertools.product(range(q),repeat=arity)]
        closed &= all(x.denominator==1 and 0<=x<q for x in values)
        table[name]=[rat(v) for v in values]
    for law in claim["laws"]:
        law_id, variables = law["id"],law["variables"]
        require(type(law_id) is str and law_id not in law_table and type(variables) is list and
                all(valid_name(x) for x in variables) and len(set(variables))==len(variables),
                "invalid law identifier or variable list")
        env = {v:var(v) for v in variables}
        for expression in (law["lhs"],law["rhs"]):
            for node in ast.walk(ast.parse(expression.strip(),mode="eval")):
                require(isinstance(node,(ast.Expression,ast.Name,ast.Load,ast.Call,ast.Constant)),
                        "law terms require native operations")
                if isinstance(node,ast.Constant):
                    require(type(node.value) is int and 0<=node.value<q,
                            "law constant outside alphabet")
        lhs = parse(law["lhs"],env,calls,polynomial=True).as_poly()
        rhs = parse(law["rhs"],env,calls,polynomial=True).as_poly()
        values, witness = [], None
        for letters in itertools.product(range(q),repeat=len(variables)):
            assignment = dict(zip(variables,letters))
            l,r = value_at(lhs,assignment),value_at(rhs,assignment)
            values.append(rat(l-r))
            if l!=r and witness is None:
                witness = {"arguments":assignment,"lhs":rat(l),"rhs":rat(r)}
        laws.append({"id":law_id,"holds":witness is None,"witness":witness})
        law_table[law_id]=values
    match(proof,{"operation_values":table,"law_values":law_table},start)
    valid = closed and all(law["holds"] for law in laws)
    return {"status":"proved" if valid else "refuted","closed":closed,"laws":laws,
            "induction":{"base_dimension":0,"step":"append_coordinate","all_dimensions":valid}}


class OutsideClass(ValueError):
    """The input does not satisfy a construction's mathematical hypotheses."""


def admitted(test, message):
    if not test:
        raise OutsideClass(message)


def decide(a, op, start, proof=None):
    if proof is None:
        h = automatic_cutoff(a,start)
        proof = {"cutoff":h,"signs":[signed(a.evaluate(n)) for n in range(start,h)],
                 "tail_sign":signed(a.evaluate(h))}
    return relation(a,op,start,proof)


def fields(proof, *keys):
    if proof is not None:
        require(type(proof) is dict and set(proof)==set(keys),
                f"incorrect proof fields, expected {sorted(keys)}")


def part(proof, key):
    if proof is None:
        return None
    require(type(proof[key]) is dict,"expected proof dictionary")
    return proof[key]


def range_proof(a,op,start,pack):
    fields(pack,"result","proof")
    verdict = decide(a,op,start,part(pack,"proof"))
    admitted(verdict["status"]=="proved","range condition fails")
    if pack is not None:
        match(pack["result"],verdict,start)


def poly_admission(a, minimum, start, proof):
    p = a.as_poly()
    admitted(p is not None and not a.guards,"expected polynomial with constant divisors")
    d = degree(p,"n")
    line = [value_at(p,{"n":i}) for i in range(start,start+d+1)]
    differences = []
    while line:
        differences.append(line[0])
        line = [y-x for x,y in zip(line,line[1:])]
    admitted(all(v.denominator==1 for v in differences),"nonintegral dimension")
    fields(proof,"kind","minimum","forward_differences","range")
    if proof is not None:
        match(proof["kind"],"polynomial",start)
        match(proof["minimum"],minimum,start)
        match(proof["forward_differences"],[rat(v) for v in differences],start)
    range_proof(a-rat(minimum),"ge",start,part(proof,"range"))
    return a


def input_polynomial(expr,minimum,start,proof):
    return poly_admission(parse(expr),minimum,start,proof)


def length_admission(expr,start,proof):
    if type(expr) is str:
        return input_polynomial(expr,1,start,proof)
    admitted(type(expr) is dict and len(expr)==1,"unknown dimension language")
    if "exp" in expr:
        base = integer(expr["exp"],2)
        if proof is not None:
            match(proof,{"kind":"exp","base":base},start)
        return {"exp":base}
    admitted("ceil_log" in expr,"unsupported dimension operator")
    base, argument = expr["ceil_log"]
    base = integer(base,2)
    fields(proof,"kind","base","argument")
    if proof is not None:
        match(proof["kind"],"ceil_log",start)
        match(proof["base"],base,start)
    p = input_polynomial(argument,2,start,part(proof,"argument"))
    return {"ceil_log":[base,p]}


def growth(a):
    if isinstance(a,Rational):
        if not a.p:
            return {"kind":"zero"}
        dp,dq = degree(a.p,"n"), degree(a.q,"n")
        ratio = a.p[("n",)*dp]/a.q[("n",)*dq]
        g = {"kind":"power","degree":dp-dq}
        if ratio<0:
            g["sign"]=-1
        return g
    if "ceil_div" in a:
        return growth(a["ceil_div"][0])
    if "exp" in a:
        return {"kind":"exp","base":a["exp"]}
    b,argument = a["ceil_log"]
    g = growth(argument)
    if g["kind"]=="power" and g["degree"]>0:
        return {"kind":"log"}
    return {"kind":"zero"} if argument.evaluate(1)<=1 else {"kind":"power","degree":0}


def with_profile(d,cost,rounds,margin,viewport):
    profile = {"d":d,"cost":cost,"B":ZERO,"C_P":rounds,"margin":margin,"viewport_min":viewport}
    return {"profile":profile,"growth":{name:growth(v) for name,v in profile.items()}}


def recurrence_result(c,start,proof):
    form = parse(c["closed"])
    shifted = parse(c["closed"],{"n":N+ONE})
    m,b = parse(c["multiplier"]),parse(c["increment"])
    initial = parse(c["initial"]).evaluate(start)
    base = form.evaluate(start)
    fields(proof,"step")
    steps = decide(shifted-(m*form+b),"eq",start,part(proof,"step"))
    if initial is None or base is None:
        status,least = "undefined",start
    elif initial!=base:
        status,least = "refuted",start
    else:
        status = steps["status"]
        least = steps["least_failure"]
        if least is not None:
            least += 1
    return {"status":status,"least_failure":least,"base_value":None if base is None else rat(base),
            "base_expected":None if initial is None else rat(initial),"step":steps}


def rule(proof, name, *keys):
    fields(proof,"rule","admission",*keys)
    if proof is not None:
        require(proof["rule"]==name,"incorrect proof rule")
    return part(proof,"admission")


def construction(c,start,proof,algebras):
    k = c["kind"]
    half = rat(Fraction(1,2))
    success = {"status":"proved","faithful":True}
    if k=="word":
        admission = rule(proof,"alphabet_capacity","induction","algebra")
        if proof is not None:
            match(proof["induction"],"append_coordinate",start)
            match(proof["algebra"],c.get("algebra"),start)
        fields(admission,"length")
        q,b = integer(c["alphabet"],2),integer(c["parallel"],1)
        length = length_admission(c["length"],start,part(admission,"length"))
        laws, rejected = [], []
        law_status = "not_requested"
        if "algebra" in c:
            name = c["algebra"]
            admitted(name in algebras, "missing local algebra")
            alph, outcome = algebras[name]
            admitted(q==alph and outcome["closed"],"invalid local algebra for word")
            laws = [law["id"] for law in outcome["laws"] if law["holds"]]
            # For each failed equation the checked local assignment, repeated at
            # every coordinate, separates its terms at the first admitted index.
            rejected = [{"id":law["id"], "least_failure":start,
                         "constant_letters":law["witness"]["arguments"]}
                        for law in outcome["laws"] if not law["holds"]]
            law_status = "partial" if rejected else "proved"
        rounds = {"ceil_div":[length,b]}
        return dict(success, **with_profile(length,length,rounds,half,rat(q-1)),
                    absorbed_laws=laws,rejected_laws=rejected,law_status=law_status,lower_bounds={"dimension":length,"rounds":rounds})
    if k=="residue_code":
        admission = rule(proof,"pigeonhole_residue","capacity")
        fields(admission,"count")
        count = input_polynomial(c["count"],1,start,part(admission,"count"))
        slots = integer(c["slots"],1)
        cap = decide(count-rat(slots),"le",start,part(proof,"capacity"))
        f = cap["least_failure"]
        witness = None if f is None else {"n":f,"i":0,"j":slots,"image":0}
        return dict(status=cap["status"],faithful=cap,least_failure=f,witness=witness,
                    profile_scope="faithful_indices",
                    growth_scope=("eventually_faithful_scheme" if cap["eventual_value"]
                                  else "nominal_formulas_only"),**with_profile(ONE,count,ONE,half,rat(slots-1)))
    if k=="simplex":
        admission = rule(proof,"affine_rank","dimension")
        fields(admission,"vertices")
        v = input_polynomial(c["vertices"],2,start,part(admission,"vertices"))
        d,a = v-ONE,integer(c["ambient"],0)
        feasible = decide(d-rat(a),"le",start,part(proof,"dimension"))
        f = feasible["least_failure"]
        obs = None if f is None else {"n":f,"required":int(d.evaluate(f)),"available":a}
        return dict(status=feasible["status"],minimum_dimension=d,feasible=feasible,
                    least_failure=f,obstruction=obs)
    if k=="grid":
        admission = rule(proof,"linfinity_grid_packing","checks","clearance")
        fields(admission,"side")
        side = input_polynomial(c["side"],2,start,part(admission,"side"))
        axes,b = integer(c["axes"],1),integer(c["parallel"],1)
        width,error = parse(c["width"]),parse(c["error"])
        checks = part(proof,"checks")
        fields(checks,"width","error")
        range_proof(width,"gt",start,part(checks,"width"))
        range_proof(error,"ge",start,part(checks,"error"))
        delta = width/(side-ONE)
        radius = half*delta
        margin = radius-error
        infimum = rat(2)*error*(side-ONE)
        points = side**axes
        clearance = decide(margin,"gt",start,part(proof,"clearance"))
        f = clearance["least_failure"]
        witness = None
        if f is not None:
            gap = delta.evaluate(f)
            precision = error.evaluate(f)
            require(gap>0 and 0<gap/2<=precision,"invalid packing obstruction")
            zeros = [ZERO]*(axes-1)
            witness = {"n":f,"first":[ZERO,*zeros],"second":[rat(gap),*zeros],
                       "midpoint":[rat(gap/2),*zeros],"error":rat(precision)}
        return dict(success,**with_profile(rat(axes),rat(axes)*points,rat((axes+b-1)//b),margin,infimum),
                    delta=delta,task_radius=radius,grid_margin=margin,clearance=clearance,
                    viewport_bound_kind="strict_infimum",count=points,packing_witness=witness,
                    lower_bounds={"separation":delta,"viewport_infimum":infimum})
    if k=="reversal_wiring":
        admission = rule(proof,"pairwise_order_reversal","zero_crossings")
        fields(admission,"wires")
        wires = input_polynomial(c["wires"],1,start,part(admission,"wires"))
        pairs = half*wires*(wires-ONE)
        planar = decide(pairs,"eq",start,part(proof,"zero_crossings"))
        return dict(status="proved",crossings=pairs,zero_crossings=planar,
                    growth=growth(pairs),lower_bound=pairs)
    if k=="zoom":
        admission = rule(proof,"branching_capacity_induction","base_capacity","branching")
        fields(admission,"count")
        count = input_polynomial(c["count"],1,start,part(admission,"count"))
        b,p = integer(c["branching"],2),integer(c["leaf_capacity"],1)
        if proof is not None:
            match(proof["base_capacity"],p,start)
            match(proof["branching"],b,start)
        depth = {"ceil_log":[b,count/rat(p)]}
        return dict(status="proved",depth=depth,growth=growth(depth),
                    capacity_rule="P*F**h",lower_bound=depth)
    if k=="product_code":
        admission = rule(proof,"one_hot_pair_query","nontrivial","mode")
        fields(admission,"left","right")
        l = input_polynomial(c["left"],1,start,part(admission,"left"))
        r = input_polynomial(c["right"],1,start,part(admission,"right"))
        range_proof(l*r-rat(2),"ge",start,part(proof,"nontrivial"))
        mode = c["mode"]
        require(mode in ("split","flat"),"invalid product-code mode")
        if proof is not None:
            match(proof["mode"],mode,start)
        d = l*r if mode=="flat" else l+r
        task = {"kind":"pair_equality","left":l,"right":r,"parallel":2}
        return dict(success,**with_profile(d,d,ONE,half,ONE),task=task,
                    lower_bounds={"format_dimension":d,"rounds":ONE})
    raise OutsideClass("unknown mathematical construction")


def check_comparison(c, record, registry, start):
    fields(record,"id","result","proof")
    match(record["id"],c["id"],start)
    names,metrics = c["schemes"],c["metrics"]
    require(type(names) is list and len(names)>=2 and len(set(names))==len(names),
            "comparison requires distinct schemes")
    require(type(metrics) is dict and metrics and all(v in ("min","max") for v in metrics.values()),
            "invalid comparison metrics")
    require(all(name in registry for name in names),"unknown comparison candidate")
    candidates = [registry[name] for name in names]
    eligible_tasks = all(row["status"]=="proved" and
                         row.get("task",{}).get("kind")=="pair_equality" for row in candidates)
    eligible_metrics = eligible_tasks and all(
        isinstance(row["profile"].get(metric),Rational)
        for row in candidates for metric in metrics
    )
    if not eligible_tasks or not eligible_metrics:
        fields(record["result"],"status","reason")
        require(record["proof"]=={} and record["result"]["status"]=="unsupported" and
                type(record["result"]["reason"]) is str and record["result"]["reason"],
                "comparison lacks a common supported task or rational metrics")
        return
    for k in ("left","right"):
        first = candidates[0]["task"][k]
        require(all(not (first-row["task"][k]).p for row in candidates),
                "candidates have different source families")
    fields(record["proof"],"cutoff")
    h = integer(record["proof"]["cutoff"],start)
    differences = {}
    for i,j in itertools.combinations(range(len(names)),2):
        ds = []
        for k,direction in metrics.items():
            a,b = candidates[i]["profile"][k],candidates[j]["profile"][k]
            difference = (a-b) if direction=="max" else (b-a)
            require(check_tail(difference,h) is not None,"undefined comparison on the tail")
            ds.append(difference)
        differences[i,j]=ds
    def frontier(n):
        eliminated = set()
        for (i,j),ds in differences.items():
            values = [p.evaluate(n) for p in ds]
            require(None not in values,"undefined comparison")
            if min(values)>=0 and max(values)>0:
                eliminated.add(j)
            if max(values)<=0 and min(values)<0:
                eliminated.add(i)
        return [name for i,name in enumerate(names) if i not in eliminated]
    rows = compress((frontier(n) for n in range(start,h+1)),start,"frontier")
    crossover = None
    if len(rows)==2 and all(len(r["frontier"])==1 for r in rows):
        crossover = {"index":rows[1]["lo"],"before":rows[0]["frontier"][0],
                     "after":rows[1]["frontier"][0]}
    match(record["result"],{"intervals":rows,"eventual_from":rows[-1]["lo"],
                            "eventual_frontier":rows[-1]["frontier"],"crossover":crossover},start)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification")
    parser.add_argument("certificate")
    args = parser.parse_args()
    try:
        with open(args.specification,encoding="utf-8") as file:
            specification = json.load(file)
        with open(args.certificate,encoding="utf-8") as file:
            certificate = json.load(file)
        verify(specification,certificate)
    except (ValueError,OSError) as e:
        print(f"rejected: {e}",file=sys.stderr)
        return 1
    print("verified")
    return 0


if __name__=="__main__":
    sys.exit(main())
