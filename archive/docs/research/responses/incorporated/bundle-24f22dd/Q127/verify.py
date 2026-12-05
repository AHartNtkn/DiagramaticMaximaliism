"""Independent replay for Q127 request 02. Run: python verify.py."""
from dataclasses import replace
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

from geometry import Compiler
from native_oracle import native_key, compose as native_compose


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def rejected(action):
    try:
        action()
    except ValueError as error:
        return str(error)
    raise AssertionError("Expected rejection")


def reindex(d):
    k,n=len(d.inputs),len(d.operations)
    def ref(v):
        return v if v<k else k+n-1-(v-k)
    return replace(d, operations=tuple((f,tuple(map(ref,args))) for f,args in reversed(d.operations)),
                   outputs=tuple(map(ref,d.outputs)))


def small_programs(max_bindings=3):
    level=[[]]
    for n in range(max_bindings+1):
        for bindings in level:
            for outs in product(range(n+1),repeat=2):
                yield {"inputs":["T"],"bindings":bindings,"outputs":list(outs)}
        if n<max_bindings:
            options=[(f,list(args)) for f,arity in [("a",1),("f",2)]
                     for args in product(range(n+1),repeat=arity)]
            level=[bindings+[[f,args]] for bindings in level for f,args in options]


def copy_equation(f,arity):
    args=list(range(arity))
    one={"inputs":["T"]*arity,"bindings":[[f,args]],"outputs":[arity,arity]}
    two={"inputs":["T"]*arity,"bindings":[[f,args],[f,args]],"outputs":[arity,arity+1]}
    return {"left":one,"right":two}


def run():
    root=Path(__file__).resolve().parent
    data=json.loads((root/"inputs.json").read_text())
    sig,p=data["signature"],data["proofs"]
    summaries={}
    for name in ("sensitive","merge_h","concealed_h"):
        c=Compiler({"signature":sig,**data["specifications"][name]})
        graphs={key:c.depict(value) for key,value in p.items()}
        eq=lambda a,b:c.key(a)==c.key(b)
        shared,separate=graphs["shared"],graphs["separate"]
        require(eq(shared,separate)==("h" in c.mergeable),"Wrong sharing distinction")
        require(eq(graphs["hk"],graphs["kh_same_returns"]),"Schedule exchange lost")
        require(not eq(graphs["hk"],graphs["hk_reversed_returns"]),"Output order lost")
        after_id=[c.compose(d,graphs["identity_pair"]) for d in (shared,separate)]
        after_proj=[c.compose(d,graphs["first_projection"]) for d in (shared,separate)]
        require(eq(*after_id)==eq(shared,separate),"Identity changed proof identity")
        require(eq(*after_proj),"Projection failed to erase dead work")
        seam=c.compose(graphs["copy_input"],graphs["two_distinct_premises"])
        require(len(graphs["two_distinct_premises"].operations)==2,"Distinct premises prematurely merged")
        require(len(seam.operations)==(1 if "h" in c.mergeable else 2),"Join normalization failed")
        for label,d in graphs.items():
            c.verify(d)
            require(c.key(d)==c.key(reindex(d)),"Identifiers became proof observations")
            require(native_key(sig,p[label],c.mergeable)==native_key(sig,c.decode(d),c.mergeable),
                    "Readback changed native proof")
        summaries[name]={"mergeable":sorted(c.mergeable),"certificates":c.certificates,
                         "original_equal":eq(shared,separate),"after_identity_equal":eq(*after_id),
                         "after_projection_equal":eq(*after_proj),
                         "projection_invocations":list(map(lambda d:len(d.operations),after_proj)),
                         "cut_before_invocations":2,"cut_after_invocations":len(seam.operations)}
    c=Compiler({"signature":sig,**data["specifications"]["sensitive"]})
    summary={"lesson":summaries,"rejections":{
        "opaque_equation":rejected(lambda:Compiler({"signature":sig,**data["specifications"]["opaque_equation_rejected"]})),
        "incompatible_cut":rejected(lambda:c.compose(c.depict(p["shared"]),c.depict(p["shared"])))}}
    checks={}
    signature={"a":(["T"],"T"),"f":(["T","T"],"T")}
    programs=list(small_programs())
    for selected in ((),("a",),("f",),("a","f")):
        equations=[copy_equation(f,len(signature[f][0])) for f in selected]
        c=Compiler({"signature":signature,"equations":equations})
        require(c.mergeable==set(selected),"Wrong inferred copy laws")
        forward,backward={},{}
        cuts=0
        for proof in programs:
            a=native_key(signature,proof,selected)
            d=c.depict(proof)
            b=c.key(d)
            require(forward.setdefault(a,b)==b,"One native class has two figures")
            require(backward.setdefault(b,a)==a,"Figure collapsed native classes")
            require(native_key(signature,c.decode(d),selected)==a,"Native readback mismatch")
            require(c.key(reindex(d))==b,"Renumbering mismatch")
            for cut in range(len(proof["bindings"])+1):
                left={"inputs":["T"],"bindings":proof["bindings"][:cut],"outputs":list(range(cut+1))}
                right={"inputs":["T"]*(cut+1),"bindings":proof["bindings"][cut:],"outputs":proof["outputs"]}
                require(native_key(signature,native_compose(signature,left,right),selected)==a,"Native cut mismatch")
                require(c.key(c.compose(c.depict(left),c.depict(right)))==b,"Graph cut mismatch")
                cuts+=1
        checks[",".join(selected) or "none"]={"programs":len(programs),"classes":len(forward),"cuts":cuts}
    require([checks[k]["classes"] for k in ("none","a","f","a,f")]==[479,461,457,439],"Class counts changed")
    summary["bounded_programs"]=checks
    shared_distribution={(0,0):Fraction(1,2),(0,1):Fraction(0),(1,0):Fraction(0),(1,1):Fraction(1,2)}
    separate_distribution={pair:Fraction(1,4) for pair in product((0,1),repeat=2)}
    off=lambda d:d[(0,1)]+d[(1,0)]
    require(off(shared_distribution)==0 and off(separate_distribution)==Fraction(1,2),"Countermodel arithmetic")
    summary["opaque_equation_countermodel"]={"shared_off_diagonal":str(off(shared_distribution)),
                                              "separate_off_diagonal":str(off(separate_distribution)),
                                              "constant_p_result_probability":"1"}
    summary["result"]="PASS"
    return summary


if __name__=="__main__":
    result=run()
    output=Path(__file__).with_name("verification.json")
    output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,indent=2,sort_keys=True))
