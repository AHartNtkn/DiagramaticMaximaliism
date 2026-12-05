#!/usr/bin/env python3
"""Finite native semantics. No drawing or geometric operations occur here."""
from __future__ import annotations
from itertools import product, combinations
import json
from pathlib import Path

OPS = {"var","add","sub","mul","mod","pow","sum","tuple","eq","ne","lt","le","gt","ge","and","or","not","implies","xor","all_distinct","in"}


def evaluate(expr, assignment):
    if isinstance(expr, (int, bool)):
        return expr
    if not isinstance(expr, list) or not expr or expr[0] not in OPS:
        raise ValueError("Invalid native expression")
    op, *args = expr
    if op == "var":
        if len(args) != 1 or not isinstance(args[0],str): raise ValueError("Invalid variable")
        return assignment[args[0]]
    if op == "in":
        if len(args)!=2 or not isinstance(args[1],list): raise ValueError("Invalid native finite set")
        return evaluate(args[0],assignment) in args[1]
    values = [evaluate(a,assignment) for a in args]
    if op == "add": return sum(values)
    if op == "sum": return sum(values)
    if op == "sub":
        if len(values)!=2: raise ValueError("sub arity")
        return values[0]-values[1]
    if op == "mul":
        result=1
        for value in values: result*=value
        return result
    if op == "mod":
        if len(values)!=2 or values[1]<=0: raise ValueError("mod requires positive modulus")
        return values[0]%values[1]
    if op == "pow":
        if len(values)!=2 or not 0<=values[1]<=8: raise ValueError("power outside finite budget")
        return values[0]**values[1]
    if op == "tuple": return tuple(values)
    if op == "all_distinct": return len(values)==len(set(values))
    if op == "and": return all(values)
    if op == "or": return any(values)
    if op == "not":
        if len(values)!=1: raise ValueError("not arity")
        return not values[0]
    if op == "xor": return sum(bool(v) for v in values)%2==1
    if op == "implies":
        if len(values)!=2: raise ValueError("implies arity")
        return not values[0] or bool(values[1])
    if len(values)!=2: raise ValueError("comparison arity")
    a,b=values
    return {"eq":lambda:a==b,"ne":lambda:a!=b,"lt":lambda:a<b,"le":lambda:a<=b,
            "gt":lambda:a>b,"ge":lambda:a>=b}[op]()


class Native:
    def __init__(self, packet):
        self.packet=packet
        self.variables=tuple(packet["variables"])
        domains=[packet["variables"][name] for name in self.variables]
        if not 1<=len(self.variables)<=4: raise ValueError("One to four native variables required")
        if any(not d or len(d)!=len(set(d)) or not all(type(x) is int for x in d) for d in domains):
            raise ValueError("Native domains must be nonempty lists of distinct integers")
        self.assignments=tuple(dict(zip(self.variables,values)) for values in product(*domains))
        if not 1<=len(self.assignments)<=16: raise ValueError("Native assignment budget is 16")
        self.items=tuple(item["id"] for item in packet["items"])
        if not 2<=len(self.items)<=4 or len(set(self.items))!=len(self.items):
            raise ValueError("Two to four uniquely named native items required")
        if any(not isinstance(name,str) or (not name.isidentifier() or not name.isascii() or len(name)>16) for name in self.items):
            raise ValueError("Native item IDs must be identifiers")
        self.formula={item["id"]:item["formula"] for item in packet["items"]}
        self.satisfaction={name:tuple(bool(evaluate(self.formula[name],a)) for a in self.assignments) for name in self.items}
        self.queries=tuple(query for size in range(1,len(self.items)+1) for query in combinations(self.items,size))
        self.goal=tuple(packet.get("goal",self.items))
        if not self.goal or not set(self.goal)<=set(self.items): raise ValueError("Invalid native goal")

    def witnesses(self, query):
        if not set(query)<=set(self.items): raise ValueError("Unknown native query argument")
        return tuple(a for i,a in enumerate(self.assignments) if all(self.satisfaction[name][i] for name in query))

    def answer(self,query): return bool(self.witnesses(query))

    def facts(self):
        return [{"query":list(q),"answer":self.answer(q),"witnesses":self.witnesses(q)} for q in self.queries]

    def eligibility(self):
        true_sets=[frozenset(q) for q in self.queries if self.answer(q)]
        maximal=[q for q in true_sets if not any(q<r for r in true_sets)]
        return {"finite_domain":True,"assignment_count":len(self.assignments),"item_count":len(self.items),
                "all_singletons_satisfiable":all(self.answer((name,)) for name in self.items),
                "distinct_native_truth_sets":len(set(self.satisfaction.values()))==len(self.items),
                "maximal_satisfiable_sets":[sorted(q) for q in maximal],
                "maximal_set_incidences":sum(map(len,maximal))}


def load(path): return Native(json.loads(Path(path).read_text()))


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("packet",type=Path)
    args=parser.parse_args()
    model=load(args.packet)
    print(json.dumps({"eligibility":model.eligibility(),"facts":model.facts()},indent=2))
