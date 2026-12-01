#!/usr/bin/env python3
"""Produce the three disclosed calculus specifications; no holdout is selected here."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def op(name, *args): return {"op": name, "args": list(args)}
def it(name, values, var, body): return {"op": name, "args": [values], "bind": var, "body": body}
def get(x, i): return op("get", x, i)
def q(n, d=1):
    from fractions import Fraction
    a = Fraction(n, d)
    return ["q", str(a.numerator), str(a.denominator)]
def const(name): return ["v", name]
def param(name, values): return {"name": name, "values": values}
def rule(name, lhs, rhs, *, handle=(), guards=(), params=(), semantic="equivalence", search="invertible", inverse=None, evidence=None, label=None):
    r = dict(id=name, lhs=lhs, rhs=rhs, handle=list(handle) if isinstance(handle,tuple) else handle, guards=list(guards), params=list(params), semantic=semantic, search=search, inverse=inverse, label=label or name.replace("-", " "))
    if evidence is not None: r["evidence"] = evidence
    return r
def sig(result, *args): return dict(result=result, args=list(args))
def select(name, **kwargs): return dict(rule=name, **kwargs)
def write(name, spec):
    (ROOT / "worlds" / name).write_text(json.dumps(spec, indent=2, ensure_ascii=False)+"\n")

def algebra():
    signature = {"q":sig("E","$z","$z"), "v":sig("E","$text")}
    signature.update({t:sig("E","E","E") for t in ["add","sub","mul","div"]})
    signature.update({t:sig("S","E","E") for t in ["eq","le","ge"]})
    def sign(a, s):
        return op("if",op("isq",a),op("eq",op("qcmp",a,q(0)),1 if s=="pos" else -1),op("contains","?facts",[s,a]))
    def nz(a):
        return op("if",op("isq",a),op("ne",op("qcmp",a,q(0)),0),op("or",op("contains","?facts",["nz",a]),sign(a,"pos"),sign(a,"neg")))
    rules=[]
    for tag in ["add","mul"]:
        rules.extend([
            rule(tag+"-commute",[tag,"?a","?b"],[tag,"?b","?a"],inverse=tag+"-commute"),
            rule(tag+"-associate-right",[tag,[tag,"?a","?b"],"?c"],[tag,"?a",[tag,"?b","?c"]],inverse=tag+"-associate-left"),
            rule(tag+"-associate-left",[tag,"?a",[tag,"?b","?c"]],[tag,[tag,"?a","?b"],"?c"],inverse=tag+"-associate-right")])
    rules += [rule("distribute",["mul","?a",["add","?b","?c"]],["add",["mul","?a","?b"],["mul","?a","?c"]],handle=[1],inverse="factor"),
              rule("factor",["add",["mul","?a","?b"],["mul","?a","?c"]],["mul","?a",["add","?b","?c"]],handle=[1,1],inverse="distribute")]
    for rel in ["eq","le","ge"]:
        rules += [rule(rel+"-subtract",[rel,["add","?x","?a"],"?b"],[rel,"?x",["sub","?b","?a"]],handle=[1,2],inverse=rel+"-add-back"),
                  rule(rel+"-add-back",[rel,"?x",["sub","?b","?a"]],[rel,["add","?x","?a"],"?b"],handle=[2,2],inverse=rel+"-subtract")]
        for s in (["nz"] if rel=="eq" else ["pos","neg"]):
            dest=rel if s!="neg" or rel=="eq" else {"le":"ge","ge":"le"}[rel]
            name=rel+"-divide-"+s
            guard=nz("?a") if s=="nz" else sign("?a",s)
            rules += [rule(name,[rel,["mul","?a","?x"],"?b"],[dest,"?x",["div","?b","?a"]],handle=[1,1],guards=[guard],inverse=name+"-back",evidence=[s,"?a"]),
                      rule(name+"-back",[dest,"?x",["div","?b","?a"]],[rel,["mul","?a","?x"],"?b"],handle=[2,2],guards=[guard],inverse=name,evidence=[s,"?a"])]
    for rel in ["eq","le","ge"]:
        for polarity in (["nz"] if rel=="eq" else ["pos","neg"]):
            dest=rel if polarity!="neg" or rel=="eq" else {"le":"ge","ge":"le"}[rel]
            name=rel+"-clear-denominator-"+polarity
            guard=nz("?a") if polarity=="nz" else sign("?a",polarity)
            rules += [rule(name,[rel,["div","?x","?a"],"?b"],[dest,"?x",["mul","?a","?b"]],handle=[1,2],guards=[guard],inverse=name+"-back",evidence=[polarity,"?a"]),
                      rule(name+"-back",[dest,"?x",["mul","?a","?b"]],[rel,["div","?x","?a"],"?b"],handle=[2,1],guards=[guard],inverse=name,evidence=[polarity,"?a"])]
    rules += [rule("cancel-factor",["div",["mul","?a","?x"],"?a"],"?x",handle=[1,1],guards=[nz("?a"),op("contains",get("?config",0),"?a")],inverse="insert-cancel"),
              rule("insert-cancel","?x",["div",["mul","?a","?x"],"?a"],params=[param("?a",get("?config",0))],guards=[nz("?a")],inverse="cancel-factor")]
    for tag,f in [("add","qadd"),("sub","qsub"),("mul","qmul"),("div","qdiv")]:
        src=[tag,"?a","?b"]
        rules += [rule("evaluate-"+tag,src,op(f,"?a","?b"),guards=[op("isq","?a"),op("isq","?b"),op("contains","?palette",src)],inverse="expand-"+tag),
                  rule("expand-"+tag,"?q","?expression",params=[param("?expression","?palette")],guards=[op("isq","?q"),op("eq",op("tag","?expression"),tag),op("eq",op(f,get("?expression",1),get("?expression",2)),"?q")],inverse="evaluate-"+tag)]
    x=const("x"); a=const("a")
    problems=[
      dict(id="linear-equation",name="Solve 3x + 3 = 15",initial=["eq",["add",["mul",q(3),x],q(3)],q(15)],goal=["eq",x,q(4)],facts=[],palette=[["sub",q(15),q(3)],["div",q(12),q(3)]],config=[[]],replay=[select("eq-subtract"),select("evaluate-sub"),select("eq-divide-nz"),select("evaluate-div")]),
      dict(id="negative-inequality",name="Solve -3x + 6 <= 0",initial=["le",["add",["mul",q(-3),x],q(6)],q(0)],goal=["ge",x,q(2)],facts=[],palette=[["sub",q(0),q(6)],["div",q(-6),q(-3)]],config=[[]],replay=[select("le-subtract"),select("evaluate-sub"),select("le-divide-neg"),select("evaluate-div")]),
      dict(id="positive-inequality",name="Divide a positive factor",initial=["le",["mul",q(2),x],q(8)],goal=["le",x,q(4)],facts=[],palette=[["div",q(8),q(2)]],config=[[]],replay=[select("le-divide-pos"),select("evaluate-div")]),
      dict(id="unknown-sign",name="Unknown sign: transport unavailable",initial=["le",["mul",a,x],q(8)],goal=["le",x,["div",q(8),a]],facts=[],palette=[],config=[[]],replay=[]),
      dict(id="zero-divisor",name="Zero divisor: cancellation unavailable",initial=["eq",["mul",q(0),x],q(0)],goal=["eq",x,q(0)],facts=[],palette=[],config=[[]],replay=[]),
      dict(id="symbolic-positive",name="Certified positive symbolic factor",initial=["le",["mul",a,x],q(8)],goal=["le",x,["div",q(8),a]],facts=[["pos",a]],palette=[],config=[[]],replay=[select("le-divide-pos")]),
      dict(id="guarded-fraction",name="Cancel a certified nonzero denominator",initial=["eq",["div",["mul",q(5),x],q(5)],q(9)],goal=["eq",x,q(9)],facts=[],palette=[],config=[[q(5)]],replay=[select("cancel-factor")]),
      dict(id="distributivity",name="Distribute then collect equal coefficients",initial=["eq",["mul",q(2),["add",x,q(1)]],q(6)],goal=["eq",["add",["mul",q(2),x],["mul",q(2),q(1)]],q(6)],facts=[],palette=[],config=[[]],replay=[select("distribute")])
    ]
    denominator=["add",x,q(2)]
    numerator=["add",["mul",q(2),x],q(1)]
    problems += [
      dict(id="linear-fractional-equation",name="Clear a certified nonzero linear denominator",initial=["eq",["div",numerator,denominator],q(3)],goal=["eq",numerator,["mul",denominator,q(3)]],facts=[["nz",denominator]],palette=[],config=[[]],replay=[select("eq-clear-denominator-nz")]),
      dict(id="linear-fractional-negative",name="A negative denominator reverses the inequality",initial=["le",["div",numerator,denominator],q(3)],goal=["ge",numerator,["mul",denominator,q(3)]],facts=[["neg",denominator]],palette=[],config=[[]],replay=[select("le-clear-denominator-neg")]),
      dict(id="linear-fractional-unknown",name="An uncertified denominator has no clearing target",initial=["le",["div",numerator,denominator],q(3)],goal=["le",numerator,["mul",denominator,q(3)]],facts=[],palette=[],config=[[]],replay=[])
    ]
    return dict(format="q71-calculus-v1",id="w1",name="Guarded rational algebra",root_sort="S",signature=signature,rules=rules,problems=problems,view={"kind":"tree","labels":{"q":op("if",op("eq",get("?term",2),"1"),get("?term",1),op("strcat",get("?term",1),"/",get("?term",2))),"v":get("?term",1),"add":"+","sub":"−","mul":"×","div":"÷","eq":"=","le":"≤","ge":"≥"}},notes="Partial real expressions; every equivalence preserves definedness and value. Palette-limited literal evaluation has explicit inverse witnesses. Unknown sign is not inferred from appearance.")

def logic():
    sigs={"atom":sig("F","$text"),"and":sig("F","F","F"),"or":sig("F","F","F"),"imp":sig("F","F","F"),"ctx":dict(result="G",variadic="F"),"seq":sig("S","G","F"),"all":sig("S","S","S"),"done":sig("S")}
    def ctx(*xs):return op("concat",["ctx"],op("unique",op("concat",*xs)))
    def delete(G,H):return it("filter",op("slice",G,1),"?f",op("ne","?f",H))
    def add(G,*F):return ctx(op("slice",G,1),list(F))
    def replace_context(G,H,*F):return ctx(delete(G,H),list(F))
    G="?G";C="?C";H="?H"
    hp=[1,op("indexOf",G,H)]
    hp_params=[param(H,op("slice",G,1))]
    kind=lambda t:op("eq",op("tag",H),t)
    rules=[
        rule("identity",["seq",G,C],["done"],handle=[1,op("indexOf",G,C)],guards=[op("contains",G,C)],semantic="refinement",search="invertible"),
        rule("and-right",["seq",G,["and","?A","?B"]],["all",["seq",G,"?A"],["seq",G,"?B"]],handle=[2],semantic="refinement",search="invertible"),
        rule("or-right-left",["seq",G,["or","?A","?B"]],["seq",G,"?A"],handle=[2,1],semantic="refinement",search="choice"),
        rule("or-right-right",["seq",G,["or","?A","?B"]],["seq",G,"?B"],handle=[2,2],semantic="refinement",search="choice"),
        rule("imp-right",["seq",G,["imp","?A","?B"]],["seq",add(G,"?A"),"?B"],handle=[2,1],semantic="refinement",search="invertible"),
        rule("and-left",["seq",G,C],["seq",replace_context(G,H,get(H,1),get(H,2)),C],handle=hp,params=hp_params,guards=[kind("and")],semantic="refinement",search="invertible"),
        rule("or-left",["seq",G,C],["all",["seq",replace_context(G,H,get(H,1)),C],["seq",replace_context(G,H,get(H,2)),C]],handle=hp,params=hp_params,guards=[kind("or")],semantic="refinement",search="invertible"),
        rule("imp-left",["seq",G,C],["all",["seq",G,get(H,1)],["seq",replace_context(G,H,get(H,2)),C]],handle=hp,params=hp_params,guards=[kind("imp")],semantic="refinement",search="choice"),
        rule("weaken-backward",["seq",G,C],["seq",ctx(delete(G,H)),C],handle=hp,params=hp_params,semantic="refinement",search="choice"),
        rule("close-pair",["all",["done"],["done"]],["done"],semantic="refinement",search="invertible"),
        rule("swap-goals",["all","?A","?B"],["all","?B","?A"],inverse="swap-goals")]
    p=["atom","p"];qv=["atom","q"];r=["atom","r"]
    def prob(id,name,initial,replay):return dict(id=id,name=name,initial=initial,goal=["done"],facts=[],palette=[],config=[],replay=replay)
    problems=[
      prob("modus-ponens","Combine a hypothesis with an implication",["seq",["ctx",p,["imp",p,qv]],qv],[select("imp-left"),select("identity",path=[1]),select("identity",path=[2]),select("close-pair")]),
      prob("implication-introduction","Discharge a hypothesis: p -> (q -> p)",["seq",["ctx"],["imp",p,["imp",qv,p]]],[select("imp-right"),select("imp-right"),select("identity")]),
      prob("conjunction-symmetry","Prove (p & q) -> (q & p)",["seq",["ctx"],["imp",["and",p,qv],["and",qv,p]]],[select("imp-right"),select("and-left"),select("and-right"),select("identity",path=[1]),select("identity",path=[2]),select("close-pair")]),
      prob("choose-disjunct","A valid choice and a dead alternative",["seq",["ctx",p],["or",p,qv]],[select("or-right-left"),select("identity")]),
      prob("distinct-proofs","Distinct injections prove the same goal",["seq",["ctx"],["imp",p,["or",p,p]]],[select("imp-right"),select("or-right-left"),select("identity")]),
      prob("order-transitivity","Implication composition",["seq",["ctx",["imp",p,qv],["imp",qv,r]],["imp",p,r]],[select("imp-right"),select("imp-left",params={"?H":["imp",qv,r]}),select("imp-left",path=[1],params={"?H":["imp",p,qv]}),select("identity",path=[1,1]),select("identity",path=[1,2]),select("close-pair",path=[1]),select("identity",path=[2]),select("close-pair")])]
    return dict(format="q71-calculus-v1",id="w2",name="Positive intuitionistic sequents",root_sort="S",signature=sigs,rules=rules,problems=problems,view={"kind":"tree","labels":{"atom":get("?term",1),"and":"∧","or":"∨","imp":"→","ctx":"hypotheses","seq":"⊢","all":"all goals","done":"✓"}},analysis={"mode":"obligations","atom_tag":"seq","and_tag":"all","closed":["done"]},notes="Backward proof search. A refinement is justified when its successor obligations imply its source obligation. Invertibility, reverse drags and Undo are distinct. Propositional formulas have no variable binders.")

def geometry():
    sigs={"id":sig("N","$text"),"L":sig("N","N"),"R":sig("N","N"),"tile":sig("T","N","$int","$int","$int","$int","$int"),"tiles":dict(result="TS",variadic="T"),"scene":sig("S","TS")}
    P="?P";T="?T";U="?U";V="?V"
    def tiles(p):return op("slice",p,1)
    def cells(t):return op("flatten",it("map",op("range",get(t,4)),"?u",it("map",op("range",get(t,5)),"?v",[op("add",get(t,2),"?u"),op("add",get(t,3),"?v")])))
    def footprint(p):return op("flatten",it("map",tiles(p),"?tile",cells("?tile")))
    def valid(p):
        return op("and",op("gt",op("len",p),1),it("all",tiles(p),"?tile",op("and",op("gt",get("?tile",4),0),op("gt",get("?tile",5),0),op("contains",[0,1],get("?tile",6)),op("ge",get("?tile",2),0),op("ge",get("?tile",3),0),op("le",op("add",get("?tile",2),get("?tile",4)),get("?config",0)),op("le",op("add",get("?tile",3),get("?tile",5)),get("?config",1)))),op("eq",op("len",op("unique",footprint(p))),op("len",footprint(p))),op("eq",op("len",op("unique",it("map",tiles(p),"?tile",get("?tile",1)))),op("len",tiles(p))))
    ti=op("indexOf",P,T); ui=op("indexOf",P,U);vi=op("indexOf",P,V)
    hp=[1,ti]
    params=[param(T,tiles(P))]
    move=["tile",get(T,1),op("add",get(T,2),get("?d",0)),op("add",get(T,3),get("?d",1)),get(T,4),get(T,5),get(T,6)]
    newmove=op("set",P,ti,move)
    trans=["tile",get(T,1),get(T,2),get(T,3),get(T,5),get(T,4),op("sub",1,get(T,6))]
    newtrans=op("set",P,ti,trans)
    left=["tile",["L",get(T,1)],get(T,2),get(T,3),"?k",get(T,5),get(T,6)]
    right=["tile",["R",get(T,1)],op("add",get(T,2),"?k"),get(T,3),op("sub",get(T,4),"?k"),get(T,5),get(T,6)]
    newcut=op("concat",op("slice",P,0,ti),[left,right],op("slice",P,op("add",ti,1)))
    joined=["tile",get(get(U,1),1),get(U,2),get(U,3),op("add",get(U,4),get(V,4)),get(U,5),get(U,6)]
    newjoin=op("removeAt",op("set",P,ui,joined),vi)
    rules=[
      rule("translate",["scene",P],["scene",newmove],params=params+[param("?d",[[1,0],[-1,0],[0,1],[0,-1]])],handle=hp,guards=[valid(P),valid(newmove)],inverse="translate",evidence=["translation",get(T,1),"?d",cells(T),cells(move)]),
      rule("transpose-tile",["scene",P],["scene",newtrans],params=params,handle=hp,guards=[valid(P),valid(newtrans)],inverse="transpose-tile",evidence=["coordinate-transposition",get(T,1),get(T,2),get(T,3),cells(T),cells(trans)]),
      rule("cut-vertical",["scene",P],["scene",newcut],params=params+[param("?k",op("range",get(T,4)))],handle=hp,guards=[op("gt","?k",0),valid(P),valid(newcut)],inverse="join-horizontal",evidence=["half-open-partition",get(T,1),"?k",cells(T),cells(left),cells(right)]),
      rule("join-horizontal",["scene",P],["scene",newjoin],params=[param(U,tiles(P)),param(V,tiles(P))],handle=[1,ui],guards=[op("lt",ui,vi),op("eq",op("tag",get(U,1)),"L"),op("eq",op("tag",get(V,1)),"R"),op("eq",get(get(U,1),1),get(get(V,1),1)),op("eq",get(U,3),get(V,3)),op("eq",get(U,5),get(V,5)),op("eq",get(U,6),get(V,6)),op("eq",op("add",get(U,2),get(U,4)),get(V,2)),valid(P),valid(newjoin)],inverse="cut-vertical",evidence=["half-open-join",get(U,1),get(V,1),cells(U),cells(V),cells(joined)])]
    base=["id","P"];l=["L",base];r=["R",base]
    tile=lambda name,x,y,w,h,o=0:["tile",name,x,y,w,h,o]
    replay=[select("cut-vertical",params={"?k":1})]
    # The left column moves into a staging row, is transposed, then fills the lower target row.
    for y in range(3):replay.append(select("translate",params={"?T":tile(l,0,y,1,3),"?d":[0,1]}))
    replay.append(select("transpose-tile",params={"?T":tile(l,0,3,1,3)}))
    for x in range(5):replay.append(select("translate",params={"?T":tile(l,x,3,3,1,1),"?d":[1,0]}))
    for y in [3,2]:replay.append(select("translate",params={"?T":tile(l,5,y,3,1,1),"?d":[0,-1]}))
    replay.append(select("transpose-tile",params={"?T":tile(r,1,0,1,3)}))
    for x in range(1,5):replay.append(select("translate",params={"?T":tile(r,x,0,3,1,1),"?d":[1,0]}))
    targetcells=[[x,y] for x in range(5,8) for y in range(2)]
    problem=dict(id="rectangle-dissection",name="Cut a 2 by 3 rectangle and assemble a 3 by 2 rectangle",initial=["scene",["tiles",tile(base,0,0,2,3)]],goal_test=op("eq",op("unique",footprint(get("?state",1))),op("unique",targetcells)),facts=[],palette=[],config=[10,7],replay=replay,goal_description="Occupy exactly the dashed 3 × 2 rectangle [5,8) × [0,2), with no overlapping tile interiors.",goal_regions=[[5,0,3,2]])
    problem2=dict(id="blocked-overlap",name="Occupied cells exclude overlapping drops",initial=["scene",["tiles",tile(["id","A"],0,0,1,2),tile(["id","B"],1,0,1,2)]],goal=["scene",["tiles",tile(["id","A"],0,0,1,2),tile(["id","B"],1,0,1,2)]],facts=[],palette=[],config=[6,5],replay=[],goal_description="Keep the two disjoint 1 × 2 tiles. Drops that overlap their interiors are unavailable.")
    viewitems=it("map",tiles(get("?state",1)),"?tile",[get("?tile",2),get("?tile",3),get("?tile",4),get("?tile",5),op("if",op("eq",get("?tile",6),1),["turned",get("?tile",1)],get("?tile",1)),[1,op("indexOf",get("?state",1),"?tile")]])
    return dict(format="q71-calculus-v1",id="w3",name="Exact rectangle dissection",root_sort="S",signature=sigs,rules=rules,problems=[problem,problem2,dict(id="square-transposition",name="A square reflection retains its nonidentity witness",initial=["scene",["tiles",tile(["id","S"],0,0,2,2)]],goal=["scene",["tiles",tile(["id","S"],0,0,2,2,1)]],facts=[],palette=[],config=[5,5],replay=[select("transpose-tile")],goal_description="Reflect the square by swapping its local coordinates. The turned label records the transformation even though its outline is unchanged.")],view=dict(kind="rectangles",items=viewitems,width=10,height=7),notes="Half-open rectangles on an integer grid. Source and destination footprints are exactly nonoverlapping. Translation, coordinate transposition, and a cut partition give explicit pointwise bijections. Empty staging space is part of the stated interface.")

def main():
    (ROOT/"worlds").mkdir(exist_ok=True)
    for filename,spec in [("w1.json",algebra()),("w2.json",logic()),("w3.json",geometry())]:write(filename,spec)
    print("Created the three disclosed calculi only.")

if __name__ == "__main__": main()
