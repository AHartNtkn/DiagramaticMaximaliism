#!/usr/bin/env python3
"""Derive inspections from native affine laws and an existential purpose.

Input has exactly domain, quantities, constraints and purpose. domain is "real";
quantities is an ordered list of identifiers; constraints is a list of {id,
formula}; purpose is {vary:[identifiers],choose:[identifiers]}, a partition of
quantities. The applying designer must justify those quantifier roles from the
native purpose. They are not an observation family. Native formulas accept
rational arithmetic, exact decimal literals, <=, >= and =. No probe, coordinate,
latent feature, nonlinear term, strict inequality or integer domain is accepted.

The output is a complete Fourier--Motzkin projection certificate. Every row has
a nonnegative rational combination of normalized native inequalities. Equalities
produce their two inequalities. Only positive proportional duplicates are merged;
tautological and contradictory constant rows are retained. There is no search cap.
Independent stage reconstruction checks sufficiency, not merely the necessity of
the final inequalities. Reverse interval lifting constructs a native witness for
every accepted rational parameter point; real-valued sufficiency is proved by
the same finite maximum/minimum argument. Structural counts exclude parsing,
verification, bit complexity, drawing and human formalization work.

Python 3.10+, standard library only:
  python inspect_affine.py derive INPUT.json OUTPUT.json
  python inspect_affine.py query CERTIFICATE.json '{"demand":"3/2"}'
  python inspect_affine.py --self-test
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction as F
from functools import reduce
from itertools import combinations, product
import json
import keyword
import math
from pathlib import Path
import random
import re
import sys
from typing import Any

# Rational coefficient length is charged to resources, not silently bounded by
# Python's decimal-conversion policy. This is a local mathematical executable.
if hasattr(sys,"set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

SCHEMA = "affine-inspections.v1"
IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")


class InputError(ValueError):
    pass


class CertificateError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise CertificateError(message)


def no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError("Duplicate JSON key: " + key)
        result[key] = value
    return result


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=no_duplicates,
                      parse_constant=lambda x: (_ for _ in ()).throw(InputError("Nonfinite JSON number: " + x)))


def q(value):
    """Read an exact point/certificate rational; never interpret a Python float."""
    if isinstance(value, bool) or not isinstance(value, (str, int, F)):
        raise InputError("Exact rationals must be integers or strings such as '3/2' or '0.1'")
    try:
        return F(value)
    except (ValueError, ZeroDivisionError) as error:
        raise InputError("Invalid rational: " + repr(value)) from error


def qs(value):
    value = F(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def exact_same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(exact_same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(exact_same(x, y) for x, y in zip(a, b))
    return a == b


@dataclass(frozen=True)
class Affine:
    coefficients: tuple[F, ...]
    constant: F

    def add(self, other):
        return Affine(tuple(a+b for a,b in zip(self.coefficients,other.coefficients)), self.constant+other.constant)

    def scale(self, scalar):
        return Affine(tuple(scalar*a for a in self.coefficients), scalar*self.constant)

    def is_constant(self):
        return not any(self.coefficients)

    def value(self, point):
        return self.constant + sum((a*x for a,x in zip(self.coefficients,point)), F(0))


@dataclass(frozen=True)
class NativeConstraint:
    identifier: str
    formula: str
    left: Affine
    relation: str
    right: Affine


@dataclass(frozen=True)
class Model:
    data: dict
    quantities: tuple[str, ...]
    vary: tuple[str, ...]
    choose: tuple[str, ...]
    constraints: tuple[NativeConstraint, ...]
    base_rows: tuple[dict, ...]


def parse_affine(expression, quantities):
    # Python otherwise treats comments, Unicode-normalized identifiers and
    # backslash continuations as valid syntax. None belongs to this grammar.
    # Check before strip(), which also removes non-ASCII whitespace.
    if not re.fullmatch(r"[A-Za-z0-9_+\-*/(). \t\r\n]*",expression):
        raise InputError("Expression uses characters outside the declared ASCII affine grammar")
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except (SyntaxError, ValueError) as error:
        raise InputError("Invalid affine expression: " + expression) from error
    expression = expression.strip()
    n = len(quantities)
    zero = (F(0),)*n
    index = {name:i for i,name in enumerate(quantities)}

    def visit(node):
        if isinstance(node, ast.Name):
            if node.id not in index:
                raise InputError("Unknown quantity: " + node.id)
            coefficients = list(zero); coefficients[index[node.id]] = F(1)
            return Affine(tuple(coefficients),F(0))
        if isinstance(node, ast.Constant) and type(node.value) in (int,float):
            literal = ast.get_source_segment(expression,node)
            # Decimal text is converted directly; its binary AST float is unused.
            if literal is None or not re.fullmatch(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?",literal):
                raise InputError("Only decimal integer/rational number literals are accepted")
            try:
                value = F(literal)
            except ValueError as error:
                raise InputError("Invalid exact decimal literal") from error
            return Affine(zero,value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
            value = visit(node.operand)
            return value if isinstance(node.op,ast.UAdd) else value.scale(F(-1))
        if isinstance(node, ast.BinOp):
            left,right = visit(node.left),visit(node.right)
            if isinstance(node.op,ast.Add):
                return left.add(right)
            if isinstance(node.op,ast.Sub):
                return left.add(right.scale(F(-1)))
            if isinstance(node.op,ast.Mult):
                if left.is_constant():
                    return right.scale(left.constant)
                if right.is_constant():
                    return left.scale(right.constant)
                raise InputError("Nonlinear product is outside the affine scope")
            if isinstance(node.op,ast.Div):
                if not right.is_constant() or right.constant == 0:
                    raise InputError("Division requires a nonzero constant denominator")
                return left.scale(1/right.constant)
        raise InputError("Unsupported expression construct: " + type(node).__name__)

    return visit(tree.body)


def primitive(coefficients, bound):
    """Positive scaling to primitive integers, without reversing an inequality."""
    values = tuple(coefficients)+(bound,)
    denominator = math.lcm(*(v.denominator for v in values)) if values else 1
    integers = [v.numerator*(denominator//v.denominator) for v in values]
    divisor = reduce(math.gcd,(abs(v) for v in integers),0) or 1
    multiplier = F(denominator,divisor)
    return tuple(int(v//divisor) for v in integers),multiplier


def parse(data):
    if not isinstance(data,dict) or set(data) != {"domain","quantities","constraints","purpose"}:
        raise InputError("Input must have exactly domain, quantities, constraints and purpose")
    if data["domain"] != "real":
        raise InputError("The declared domain must be real; integer or other semantics are unsupported")
    quantities = data["quantities"]
    if not isinstance(quantities,list) or any(not isinstance(s,str) or not IDENTIFIER.fullmatch(s) or keyword.iskeyword(s) for s in quantities):
        raise InputError("quantities must be a list of distinct non-keyword identifiers")
    if len(set(quantities)) != len(quantities):
        raise InputError("Duplicate native quantity")
    purpose = data["purpose"]
    if not isinstance(purpose,dict) or set(purpose) != {"vary","choose"}:
        raise InputError("purpose must have exactly vary and choose")
    if any(not isinstance(purpose[k],list) or any(not isinstance(s,str) for s in purpose[k]) for k in purpose):
        raise InputError("Purpose roles must be lists of native quantity IDs")
    roles = purpose["vary"]+purpose["choose"]
    if len(roles) != len(set(roles)) or set(roles) != set(quantities):
        raise InputError("vary and choose must partition the native quantities")
    constraints = data["constraints"]
    if not isinstance(constraints,list):
        raise InputError("constraints must be a list")
    identifiers = set(); parsed=[]; base=[]
    for item in constraints:
        if not isinstance(item,dict) or set(item) != {"id","formula"}:
            raise InputError("Each constraint must have exactly id and formula")
        name,formula = item["id"],item["formula"]
        if not isinstance(name,str) or not name or name in identifiers or not isinstance(formula,str):
            raise InputError("Constraint IDs must be distinct nonempty strings; formulas must be strings")
        identifiers.add(name)
        matches = list(re.finditer(r"<=|>=|=|<|>",formula))
        if len(matches) != 1 or matches[0].group() not in ("<=",">=","="):
            raise InputError("A formula needs exactly one closed <=, >= or = relation")
        split = matches[0]; relation=split.group()
        left=parse_affine(formula[:split.start()],quantities)
        right=parse_affine(formula[split.end():],quantities)
        parsed.append(NativeConstraint(name,formula,left,relation,right))
        difference=left.add(right.scale(F(-1)))
        signs = (1,-1) if relation == "=" else ((1,) if relation == "<=" else (-1,))
        for sign in signs:
            raw = difference.scale(F(sign))
            key,multiplier=primitive(raw.coefficients,-raw.constant)
            base.append({"id":f"N{len(base)}","constraint_id":name,
                         "source_relation":relation,"source_direction":sign,
                         "source_positive_multiplier":qs(multiplier),
                         "coefficients":[qs(v) for v in key[:-1]],"bound":qs(key[-1])})
    choose_set=set(purpose["choose"])
    return Model(deepcopy(data),tuple(quantities),tuple(purpose["vary"]),
                 tuple(s for s in quantities if s in choose_set),tuple(parsed),tuple(base))


def row_numbers(row):
    return tuple(q(v) for v in row["coefficients"]),q(row["bound"])


def row_key(row):
    coefficients,bound=row_numbers(row)
    return tuple(coefficients)+(bound,)


def row_record(identifier,key,weights,origin):
    return {"id":identifier,"coefficients":[qs(v) for v in key[:-1]],"bound":qs(key[-1]),
            "native_multipliers":[qs(v) for v in weights],"origin":origin}


def derive(data,check_output=True):
    model=parse(data); n=len(model.quantities); m=len(model.base_rows)
    initial_keys={}
    for i,base in enumerate(model.base_rows):
        key=row_key(base)
        if key not in initial_keys:
            weights=[F(0)]*m;weights[i]=F(1)
            initial_keys[key]=(weights,{"kind":"native","native_row":base["id"]})
    rows=[row_record(f"S0R{i}",key,*initial_keys[key]) for i,key in enumerate(sorted(initial_keys))]
    initial=deepcopy(rows); stages=[]
    counters={"native_constraints":len(model.constraints),"normalized_native_inequalities":m,
              "initial_distinct_rows":len(rows),"initial_duplicate_rows":m-len(rows),
              "variable_eliminations":0,"independent_row_carries":0,"lower_upper_pairs":0,
              "generated_candidates":0,"generated_duplicate_rows":0,"largest_stage_rows":len(rows)}
    for stage_index,variable in enumerate(model.choose,start=1):
        j=model.quantities.index(variable)
        lower=[r for r in rows if q(r["coefficients"][j])<0]
        upper=[r for r in rows if q(r["coefficients"][j])>0]
        independent=[r for r in rows if q(r["coefficients"][j])==0]
        candidates=[]; keys={}
        for parent in independent:
            key=row_key(parent)
            weights=[q(v) for v in parent["native_multipliers"]]
            origin={"kind":"carry","parent":parent["id"],"normalization":"1"}
            candidates.append({**origin,"result_key":[qs(v) for v in key]})
            keys.setdefault(key,(weights,len(candidates)-1))
        for low in lower:
            for high in upper:
                lc,lb=row_numbers(low);uc,ub=row_numbers(high)
                lw,uw=-1/lc[j],1/uc[j]
                coefficients=tuple(lw*a+uw*b for a,b in zip(lc,uc));bound=lw*lb+uw*ub
                key,normalization=primitive(coefficients,bound)
                weights=[normalization*(lw*q(a)+uw*q(b)) for a,b in zip(low["native_multipliers"],high["native_multipliers"])]
                origin={"kind":"cancel","lower":low["id"],"upper":high["id"],
                        "lower_weight":qs(lw),"upper_weight":qs(uw),"normalization":qs(normalization)}
                candidates.append({**origin,"result_key":[qs(v) for v in key]})
                keys.setdefault(key,(weights,len(candidates)-1))
        keys_sorted=sorted(keys)
        ids={key:f"S{stage_index}R{i}" for i,key in enumerate(keys_sorted)}
        next_rows=[row_record(ids[key],key,keys[key][0],{"kind":"candidate","candidate_index":keys[key][1]}) for key in keys_sorted]
        for candidate in candidates:
            key=tuple(q(v) for v in candidate.pop("result_key"))
            candidate["result_row"]=ids[key]
        stages.append({"stage":stage_index,"variable":variable,"coefficient_index":j,
                       "before_row_count":len(rows),"lower_rows":[r["id"] for r in lower],
                       "upper_rows":[r["id"] for r in upper],"independent_rows":[r["id"] for r in independent],
                       "candidates":candidates,"rows":next_rows})
        counters["variable_eliminations"]+=1
        counters["independent_row_carries"]+=len(independent)
        counters["lower_upper_pairs"]+=len(lower)*len(upper)
        counters["generated_candidates"]+=len(candidates)
        counters["generated_duplicate_rows"]+=len(candidates)-len(next_rows)
        counters["largest_stage_rows"]=max(counters["largest_stage_rows"],len(next_rows))
        rows=next_rows
    inspections=[]
    for i,row in enumerate(rows):
        inspections.append({"id":f"I{i}","final_row":row["id"],
                            "coefficients":{s:row["coefficients"][model.quantities.index(s)] for s in model.vary},
                            "bound":row["bound"],"native_multipliers":row["native_multipliers"][:],
                            "reading":"bound minus the weighted native purpose quantities; require a nonnegative result"})
    counters["final_inspections"]=len(inspections)
    result={"schema":SCHEMA,"native":deepcopy(data),"quantities":list(model.quantities),
            "purpose":deepcopy(data["purpose"]),"elimination_order":list(model.choose),
            "base_rows":list(model.base_rows),"initial_rows":initial,"stages":stages,"inspections":inspections,
            "counts":counters,"count_scope":"Structural construction operations only; excludes parsing, verification, bit operations, human formalization and drawing.",
            "guarantee":"For every real assignment to vary, all generated inspections are nonnegative iff a real assignment to choose satisfies every native constraint. Query constructs rational witnesses for rational accepted points.",
            "advance_commitment":"Closed rational affine native laws, existential feasibility, positive combinations and variable elimination; no task-specific observation vocabulary is input."}
    if check_output:
        verify(data,result)
    return result


def verifier_key(values):
    """Independent canonicalization used only by stage reconstruction."""
    scale=1
    for value in values:
        scale=scale*value.denominator//math.gcd(scale,value.denominator)
    integers=[int(value*scale) for value in values]
    divisor=0
    for value in integers:
        divisor=math.gcd(divisor,abs(value))
    if divisor:
        integers=[value//divisor for value in integers]
    return tuple(F(value) for value in integers)


def verify(data,result):
    """Check native equations, every elimination stage, and complete projection."""
    try:
        model=parse(data)
        require(isinstance(result,dict) and result.get("schema")==SCHEMA,"Wrong certificate schema")
        require(exact_same(result["native"],data),"Certificate native input differs")
        require(result["quantities"]==list(model.quantities) and result["purpose"]==data["purpose"],"Purpose or quantity order differs")
        require(result["elimination_order"]==list(model.choose),"Elimination order differs from native quantity order")
        require(exact_same(result["base_rows"],list(model.base_rows)),"Native normalization or clause provenance differs")
        n=len(model.quantities);m=len(model.base_rows)
        base_vectors=[row_key(row) for row in model.base_rows]
        checked_rows=0

        def checked(row,expected_id):
            nonlocal checked_rows
            require(isinstance(row,dict) and set(row)=={"id","coefficients","bound","native_multipliers","origin"},"Malformed derived row")
            require(row["id"]==expected_id,"Noncanonical derived row ID")
            require(isinstance(row["coefficients"],list) and len(row["coefficients"])==n,"Wrong row dimension")
            require(isinstance(row["native_multipliers"],list) and len(row["native_multipliers"])==m,"Wrong certificate dimension")
            values=row_key(row);weights=tuple(q(v) for v in row["native_multipliers"])
            require(all(w>=0 for w in weights),"Negative native multiplier")
            require(all(isinstance(v,str) and qs(q(v))==v for v in row["coefficients"]+[row["bound"]]+row["native_multipliers"]),"Noncanonical rational spelling")
            require(values==verifier_key(values),"Row is not positive primitive normalization")
            for j in range(n+1):
                require(sum((weights[i]*base_vectors[i][j] for i in range(m)),F(0))==values[j],"Native weighted equation fails")
            checked_rows+=1
            return values,weights

        initial=result["initial_rows"]
        require(isinstance(initial,list),"Initial rows missing")
        expected_initial=sorted(set(base_vectors))
        require(len(initial)==len(expected_initial),"Missing or added initial row")
        for i,(row,key) in enumerate(zip(initial,expected_initial)):
            values,weights=checked(row,f"S0R{i}")
            require(values==key,"Initial row set differs")
            first=base_vectors.index(key)
            require(row["origin"]=={"kind":"native","native_row":f"N{first}"},"Initial derivation differs")
            require(weights==tuple(F(int(j==first)) for j in range(m)),"Initial weight differs")
        stages=result["stages"]
        require(isinstance(stages,list) and len(stages)==len(model.choose),"Missing or added elimination stage")
        rows=initial;zero_count=pair_count=candidate_count=duplicate_count=0;max_rows=len(rows)
        eliminated=[]
        for stage_index,(variable,stage) in enumerate(zip(model.choose,stages),start=1):
            j=model.quantities.index(variable)
            require(stage["stage"]==stage_index and type(stage["stage"]) is int and stage["variable"]==variable and stage["coefficient_index"]==j,"Wrong stage identity")
            require(type(stage["coefficient_index"]) is int and type(stage["before_row_count"]) is int and stage["before_row_count"]==len(rows),"Wrong stage row count or index")
            lower=[r for r in rows if q(r["coefficients"][j])<0]
            upper=[r for r in rows if q(r["coefficients"][j])>0]
            zeros=[r for r in rows if q(r["coefficients"][j])==0]
            require(stage["lower_rows"]==[r["id"] for r in lower] and stage["upper_rows"]==[r["id"] for r in upper] and stage["independent_rows"]==[r["id"] for r in zeros],"Sign partition differs")
            # Independently reconstruct projection rows by cross multiplication,
            # rather than the constructor's division to unit coefficients.
            expected_keys=set(row_key(r) for r in zeros)
            for low in lower:
                for high in upper:
                    lv,uv=row_key(low),row_key(high)
                    expected_keys.add(verifier_key(tuple(uv[j]*a-lv[j]*b for a,b in zip(lv,uv))))
            expected_keys=sorted(expected_keys)
            after=stage["rows"]
            require(isinstance(after,list) and len(after)==len(expected_keys),"Incomplete projection row set")
            after_ids={}
            for i,(row,key) in enumerate(zip(after,expected_keys)):
                values,weights=checked(row,f"S{stage_index}R{i}")
                require(values==key,"Projection row differs")
                require(all(values[k]==0 for k in eliminated+[j]),"An eliminated quantity survives")
                after_ids[row["id"]]=(values,weights,row)
            candidates=stage["candidates"]
            require(isinstance(candidates,list) and len(candidates)==len(zeros)+len(lower)*len(upper),"A required lower/upper comparison is missing")
            descriptors=[("carry",r,None) for r in zeros]+[("cancel",l,u) for l in lower for u in upper]
            first_origin={}
            for ci,(candidate,(kind,left,right)) in enumerate(zip(candidates,descriptors)):
                require(candidate["kind"]==kind,"Candidate order or kind differs")
                normalization=q(candidate["normalization"])
                require(normalization>0,"Nonpositive normalization")
                if kind=="carry":
                    require(set(candidate)=={"kind","parent","normalization","result_row"} and candidate["parent"]==left["id"] and normalization==1,"Invalid carry provenance")
                    generated=row_key(left);weights=tuple(q(w) for w in left["native_multipliers"])
                else:
                    require(set(candidate)=={"kind","lower","upper","lower_weight","upper_weight","normalization","result_row"},"Invalid cancellation fields")
                    require(candidate["lower"]==left["id"] and candidate["upper"]==right["id"],"Incorrect source rows")
                    lw,uw=q(candidate["lower_weight"]),q(candidate["upper_weight"])
                    lv,uv=row_key(left),row_key(right)
                    require(lw>0 and uw>0 and lw*lv[j]==-1 and uw*uv[j]==1,"Cancellation weights do not cancel the native quantity")
                    generated=tuple(normalization*(lw*a+uw*b) for a,b in zip(lv,uv))
                    weights=tuple(normalization*(lw*q(a)+uw*q(b)) for a,b in zip(left["native_multipliers"],right["native_multipliers"]))
                require(candidate["result_row"] in after_ids,"Candidate points to absent result")
                values,target_weights,target=after_ids[candidate["result_row"]]
                require(generated==values,"Candidate does not generate its result")
                if candidate["result_row"] not in first_origin:
                    first_origin[candidate["result_row"]]=ci
                    require(weights==target_weights,"Retained native certificate differs from first derivation")
            require(set(first_origin)==set(after_ids),"A result lacks a generating comparison")
            for rid,(_,_,row) in after_ids.items():
                require(exact_same(row["origin"],{"kind":"candidate","candidate_index":first_origin[rid]}),"Invalid result derivation reference")
            zero_count+=len(zeros);pair_count+=len(lower)*len(upper);candidate_count+=len(candidates)
            duplicate_count+=len(candidates)-len(after);max_rows=max(max_rows,len(after))
            rows=after;eliminated.append(j)
        expected_inspections=[]
        for i,row in enumerate(rows):
            expected_inspections.append({"id":f"I{i}","final_row":row["id"],
                                         "coefficients":{s:row["coefficients"][model.quantities.index(s)] for s in model.vary},
                                         "bound":row["bound"],"native_multipliers":row["native_multipliers"][:],
                                         "reading":"bound minus the weighted native purpose quantities; require a nonnegative result"})
        require(exact_same(result["inspections"],expected_inspections),"Final inspection dictionary differs")
        expected_counts={"native_constraints":len(model.constraints),"normalized_native_inequalities":m,
                         "initial_distinct_rows":len(initial),"initial_duplicate_rows":m-len(initial),
                         "variable_eliminations":len(model.choose),"independent_row_carries":zero_count,
                         "lower_upper_pairs":pair_count,"generated_candidates":candidate_count,
                         "generated_duplicate_rows":duplicate_count,"largest_stage_rows":max_rows,"final_inspections":len(rows)}
        require(exact_same(result["counts"],expected_counts),"Structural construction count differs")
        return {"status":"passed","native_inequalities":m,"derived_rows_checked":checked_rows,
                "elimination_stages":len(stages),"all_required_pair_comparisons":pair_count,
                "final_inspections":len(rows),"independent_reconstruction":"Cross-multiplied lower/upper comparisons and exact native weighted equations."}
    except (KeyError,TypeError,IndexError,InputError,ZeroDivisionError) as error:
        raise CertificateError("Malformed or invalid projection certificate: "+str(error)) from error


def query(certificate,point,check_certificate=True):
    if check_certificate:
        verify(certificate["native"],certificate)
    model=parse(certificate["native"])
    if not isinstance(point,dict) or set(point)!=set(model.vary):
        raise InputError("A point must assign exactly the native vary quantities")
    assignment={s:q(point[s]) for s in model.vary}
    readings=[]
    for inspection in certificate["inspections"]:
        residual=q(inspection["bound"])-sum((q(a)*assignment[s] for s,a in inspection["coefficients"].items()),F(0))
        readings.append({"inspection":inspection["id"],"residual":qs(residual),"passes":residual>=0})
    failed=next((item for item in readings if not item["passes"]),None)
    if failed:
        inspection=certificate["inspections"][int(failed["inspection"][1:])]
        return {"feasible":False,"point":{s:qs(assignment[s]) for s in model.vary},"readings":readings,
                "obstruction":{"inspection":inspection["id"],"native_multipliers":inspection["native_multipliers"],
                               "native_rows":[row for row,w in zip(certificate["base_rows"],inspection["native_multipliers"]) if q(w)!=0],
                               "contradiction":"0 <= "+failed["residual"],"negative_bound":failed["residual"]}}
    lifts=[]
    for stage_index in range(len(certificate["stages"])-1,-1,-1):
        stage=certificate["stages"][stage_index];variable=stage["variable"];j=model.quantities.index(variable)
        before=certificate["initial_rows"] if stage_index==0 else certificate["stages"][stage_index-1]["rows"]
        lower=[];upper=[]
        for row in before:
            coefficients,bound=row_numbers(row)
            other=F(0)
            for k,a in enumerate(coefficients):
                if k==j or a==0:
                    continue
                require(model.quantities[k] in assignment,"Lifting encountered an unassigned surviving quantity")
                other+=a*assignment[model.quantities[k]]
            if coefficients[j]<0:
                lower.append(((bound-other)/coefficients[j],row["id"]))
            elif coefficients[j]>0:
                upper.append(((bound-other)/coefficients[j],row["id"]))
            else:
                require(other<=bound,"Independent inequality failed during lifting")
        lo=max((v for v,_ in lower),default=None);hi=min((v for v,_ in upper),default=None)
        require(lo is None or hi is None or lo<=hi,"Projected point cannot be lifted")
        if lo is not None:
            chosen=lo
        elif hi is not None:
            chosen=hi
        else:
            chosen=F(0)
        assignment[variable]=chosen
        lifts.append({"variable":variable,"lower_bound":None if lo is None else qs(lo),
                      "upper_bound":None if hi is None else qs(hi),"chosen":qs(chosen),
                      "tight_lower_rows":[rid for v,rid in lower if v==lo],
                      "tight_upper_rows":[rid for v,rid in upper if v==hi]})
    vector=tuple(assignment[s] for s in model.quantities)
    checks=[]
    for constraint in model.constraints:
        left,right=constraint.left.value(vector),constraint.right.value(vector)
        passes={"<=":left<=right,">=":left>=right,"=":left==right}[constraint.relation]
        require(passes,"Constructed witness violates native formula")
        checks.append({"id":constraint.identifier,"left":qs(left),"relation":constraint.relation,"right":qs(right),"passes":passes})
    return {"feasible":True,"point":{s:qs(assignment[s]) for s in model.vary},"readings":readings,
            "witness":{s:qs(assignment[s]) for s in model.quantities},"lifting":lifts,"native_constraint_checks":checks}


def solve_square(matrix,rhs):
    """Independent rational Gaussian elimination for the bounded-vertex oracle."""
    n=len(rhs);a=[list(row)+[b] for row,b in zip(matrix,rhs)]
    for j in range(n):
        pivot=next((i for i in range(j,n) if a[i][j]),None)
        if pivot is None:
            return None
        a[j],a[pivot]=a[pivot],a[j]
        scale=a[j][j];a[j]=[v/scale for v in a[j]]
        for i in range(n):
            if i!=j:
                scale=a[i][j];a[i]=[v-scale*w for v,w in zip(a[i],a[j])]
    return [row[-1] for row in a]


def vertex_feasible(inequalities,dimension):
    if dimension==0:
        return all(F(0)<=b for _,b in inequalities)
    for selected in combinations(inequalities,dimension):
        point=solve_square([a for a,b in selected],[b for a,b in selected])
        if point is not None and all(sum((a*x for a,x in zip(row,point)),F(0))<=b for row,b in inequalities):
            return True
    return False


def self_test():
    counts=Counter();rng=random.Random(1870301)

    def native(quantities,formulas,vary,choose):
        return {"domain":"real","quantities":quantities,"constraints":[{"id":f"L{i}","formula":f} for i,f in enumerate(formulas)],"purpose":{"vary":vary,"choose":choose}}

    controls=[
        (native(["x","u"],[],["u"],["x"]),{"u":"-7/2"},True),
        (native(["x","u"],["x >= u"],["u"],["x"]),{"u":"5/3"},True),
        (native(["x","u"],["x <= u"],["u"],["x"]),{"u":"-5/3"},True),
        (native(["x","u"],["x >= u","x <= u-1"],["u"],["x"]),{"u":2},False),
        (native(["x","u"],["x >= 0","x <= u"],["u"],["x"]),{"u":-1},False),
        (native(["x","u"],["x >= 0","x <= u"],["u"],["x"]),{"u":0},True),
        (native(["x","y","u","v"],["2*x+y = u","y=v"],["u","v"],["x","y"]),{"u":"1/3","v":"2/7"},True),
        (native([], ["0 <= -1"],[],[]),{},False),
        (native([], ["0 = 0"],[],[]),{},True),
        (native(["u"],["0.1*u <= 0.3"],["u"],[]),{"u":3},True),
        (native(["u"],["0.1*u <= 0.3"],["u"],[]),{"u":"30000000000000001/10000000000000000"},False),
        (native(["x","u"],["x-x <= 1","(x-x)*u = 0"],["u"],["x"]),{"u":123},True),
        (native(["u"],["1e5000*u <= 1e5000"],["u"],[]),{"u":1},True),
    ]
    for data,point,expected in controls:
        result=derive(data);answer=query(result,point)
        require(answer["feasible"]==expected,"Fixed semantic control failed")
        counts["fixed_semantic_controls"]+=1
    for test in range(24):
        d=1+test%3;names=[f"x{i}" for i in range(d)]+["u","v"]
        raw=[]
        for j in range(d):
            for sign in (-1,1):
                a=[0]*(d+2);a[j]=sign;raw.append((a,3))
        for i in range(4):
            a=[rng.randint(-3,3) for _ in range(d+2)];b=rng.randint(-4,6);raw.append((a,b))
        formulas=[" + ".join(f"({a})*{s}" for a,s in zip(row,names))+f" <= ({b})" for row,b in raw]
        data=native(names,formulas,["u","v"],names[:d]);cert=derive(data)
        parsed=parse(data)
        for c,(row,b) in zip(parsed.constraints,raw):
            require(c.left.coefficients==tuple(F(a) for a in row) and c.right.constant==b,"Native arithmetic parser differs from independent coefficients")
            counts["independent_parser_row_checks"]+=1
        for u,v in product((-2,0,2),repeat=2):
            expected=vertex_feasible([(tuple(F(a) for a in row[:d]),F(b-row[d]*u-row[d+1]*v)) for row,b in raw],d)
            answer=query(cert,{"u":u,"v":v},check_certificate=False)
            require(answer["feasible"]==expected,"Projection disagrees with independent bounded-vertex feasibility")
            counts["independent_feasibility_comparisons"]+=1
            counts["feasible_witnesses" if expected else "infeasible_certificates"]+=1
        counts["random_bounded_models"]+=1
    data=native(["x","y","u","v"],["x >= 0","y >= 0","x+y <= 4","u <= x+2*y","v <= 2*x+y"],["u","v"],["x","y"])
    cert=derive(data);mutations=[]

    def mutant(name,change):
        copy=deepcopy(cert);change(copy);mutations.append((name,copy))

    mutant("missing stage",lambda c:c["stages"].pop())
    mutant("missing pair comparison",lambda c:c["stages"][0]["candidates"].pop())
    mutant("missing final inspection",lambda c:c["inspections"].pop())
    mutant("wrong native multiplier",lambda c:c["stages"][0]["rows"][0]["native_multipliers"].__setitem__(0,"-1"))
    mutant("wrong result coefficient",lambda c:c["stages"][0]["rows"][0]["coefficients"].__setitem__(0,"8"))
    mutant("wrong source direction",lambda c:c["base_rows"][0].__setitem__("source_direction",1))
    mutant("wrong counter",lambda c:c["counts"].__setitem__("lower_upper_pairs",-1))
    mutant("wrong purpose",lambda c:c["purpose"]["vary"].reverse())
    mutant("wrong stage variable",lambda c:c["stages"][0].__setitem__("variable","u"))
    mutant("wrong result derivation",lambda c:c["stages"][0]["rows"][0]["origin"].__setitem__("candidate_index",999))
    for name,changed in mutations:
        require(not exact_same(changed,cert),"Mutation did not change data: "+name)
        try:
            verify(data,changed)
        except CertificateError:
            counts["rejected_certificate_mutations"]+=1
        else:
            raise CertificateError("Mutated certificate accepted: "+name)
    bad=[]
    for formula in ("x*u <= 3","x/u <= 3","x < 2","x == 2","x <= u <= 4","x**2 <= 1","abs(x)<=1","z<=1","x/0<=1"):
        bad.append(native(["x","u"],[formula],["u"],["x"]))
    altered=deepcopy(data);altered["domain"]="integer";bad.append(altered)
    altered=deepcopy(data);altered["probe"]="sum";bad.append(altered)
    altered=deepcopy(data);altered["purpose"]["choose"].append("u");bad.append(altered)
    altered=deepcopy(data);altered["constraints"][1]["id"]=altered["constraints"][0]["id"];bad.append(altered)
    for invalid in bad:
        try:
            derive(invalid)
        except InputError:
            counts["rejected_invalid_native_inputs"]+=1
        else:
            raise CertificateError("Invalid native input accepted")
    grammar_regressions=[
        ("comment on left",native(["x"],["x # + 1 <= 0"],[],["x"])),
        ("comment on right",native(["x"],["x <= 0 # + 1"],[],["x"])),
        ("fullwidth identifier",native(["x"],["\uff58 <= 0"],[],["x"])),
        ("Kelvin-sign identifier",native(["K"],["\u212a <= 0"],[],["K"])),
        ("mathematical-italic identifier",native(["x"],["\U0001d465 <= 0"],[],["x"])),
        ("backslash continuation",native(["x"],["x \\\n+ 1 <= 0"],[],["x"])),
        ("non-ASCII surrounding whitespace",native(["x"],["\u00a0x\u00a0 <= 0"],[],["x"])),
    ]
    for name,invalid in grammar_regressions:
        try:
            derive(invalid)
        except InputError:
            counts["rejected_invalid_native_inputs"]+=1
            counts["rejected_native_grammar_regressions"]+=1
        else:
            raise CertificateError("Out-of-grammar native text accepted: "+name)
    small=native(["x"],["x <= 1"],[],["x"])
    small_certificate=derive(small)
    for wrong_count in (True,1.0):
        changed=deepcopy(small_certificate);changed["stages"][0]["before_row_count"]=wrong_count
        try:
            verify(small,changed)
        except CertificateError:
            counts["rejected_noninteger_structural_fields"]+=1
        else:
            raise CertificateError("Noninteger before_row_count accepted")
    structural=deepcopy(cert)
    structural["stages"][0]["rows"][0]["origin"]["candidate_index"]=float(structural["stages"][0]["rows"][0]["origin"]["candidate_index"])
    try:
        verify(data,structural)
    except CertificateError:
        counts["rejected_noninteger_structural_fields"]+=1
    else:
        raise CertificateError("Noninteger candidate_index accepted")
    try:
        query(cert,{"u":0.1,"v":0})
    except InputError:
        counts["rejected_inexact_point_values"]+=1
    else:
        raise CertificateError("Binary floating point query accepted")
    return {"status":"passed","seed":1870301,"counts":dict(counts),
            "native_grammar_regressions_rejected":[name for name,_ in grammar_regressions],
            "independent_comparator":"Enumerate rational vertices of a bounded native feasibility polytope, using Gaussian elimination; no Fourier--Motzkin calls in the comparator.",
            "scope":"Synthetic generic algorithm tests only; none is selected as the independent application."}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--self-test",action="store_true")
    sub=parser.add_subparsers(dest="command")
    derive_parser=sub.add_parser("derive");derive_parser.add_argument("input",type=Path);derive_parser.add_argument("output",type=Path)
    query_parser=sub.add_parser("query");query_parser.add_argument("certificate",type=Path);query_parser.add_argument("point",help="JSON dictionary or @path to a JSON file");query_parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    try:
        if args.self_test:
            if args.command:
                parser.error("--self-test is a standalone command")
            print(json.dumps(self_test(),indent=2,sort_keys=True));return 0
        if args.command=="derive":
            result=derive(read_json(args.input));args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
            print(json.dumps({"status":"passed","output":str(args.output),"counts":result["counts"]},indent=2));return 0
        if args.command=="query":
            point=read_json(args.point[1:]) if args.point.startswith("@") else json.loads(args.point,object_pairs_hook=no_duplicates)
            result=query(read_json(args.certificate),point);text=json.dumps(result,indent=2,sort_keys=True)+"\n"
            if args.output:
                args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text,encoding="utf-8")
            else:
                print(text,end="")
            return 0
        parser.error("Use derive, query, or --self-test")
    except (InputError,CertificateError,OSError,json.JSONDecodeError) as error:
        print("error: "+str(error),file=sys.stderr);return 2


if __name__=="__main__":
    raise SystemExit(main())
