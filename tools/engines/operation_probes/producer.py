"""Command-line producer, independent checker, and post-compilation queries.

python producer.py produce source.json out --operation 'x1*y1'
python producer.py check source.json out/certificate.json
python producer.py query source.json out/certificate.json --left 'x1*y1' --right 0
python producer.py compose source.json out/certificate.json --left x1 --right y1
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time

import sympy as S

import square_zero
import structured
import split_points
import merged
from core import (compile_input, action_certificate, check_action, matrix, column,
                   json_matrix, json_vector, linear_combination, difference_witness,
                   check_difference_witness, response_witness, check_response_witness)
from probes import build_split_probes, check_split_probes, read_split_composition
from render import matrix_svg, composition_svg


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path,value):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


def parse_query(value):
    value=value.strip()
    return json.loads(value) if value.startswith("[") else value


def accounting(value):
    """Count the actual serialized arrays, including duplicated certificates.

    This is a storage census, not an optimal-encoding claim. Exact byte size
    includes scalar fields and labels not classified as coefficient matrices.
    """
    arrays=[]
    translations={"source_basis","inverse_basis","source_map","split_map",
                  "readback_matrix","source_evaluations","quotient_lift_source",
                  "centroid_output_basis_source"}
    labels=0
    def walk(v,path):
        nonlocal labels
        if isinstance(v,dict):
            for key,item in v.items():
                if key in ("names","basis") and isinstance(item,list):
                    labels+=sum(isinstance(x,str) for x in item)
                walk(item,path+[key])
        elif isinstance(v,list):
            if v and all(isinstance(row,list) and len(row)==len(v[0]) for row in v):
                try:
                    if any(isinstance(c,(list,dict,bool,float)) for row in v for c in row):
                        raise ValueError("Not a rational coefficient array")
                    qs=[S.Rational(c) for row in v for c in row]
                except (ValueError,TypeError):
                    pass
                else:
                    bits=sum(max(1,abs(int(c.p)).bit_length())+max(1,int(c.q).bit_length()) for c in qs)
                    arrays.append({"path":"/".join(map(str,path)),"rows":len(v),"columns":len(v[0]),
                                   "coefficients":len(qs),"nonzero":sum(c!=0 for c in qs),
                                   "coefficient_bits":bits,"translation":bool(set(path)&translations)})
                    return
            for index,item in enumerate(v):
                walk(item,path+[index])
    walk(value,[])
    return {"compact_json_utf8_bytes":len(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()),
            "matrix_coefficient_slots_including_duplicates":sum(a["coefficients"] for a in arrays),
            "matrix_coefficient_bits_including_duplicates":sum(a["coefficient_bits"] for a in arrays),
            "translation_matrix_slots_including_duplicates":sum(a["coefficients"] for a in arrays if a["translation"]),
            "explicit_basis_name_labels":labels,"matrix_arrays":arrays}


def choose(candidates,preference):
    if preference=="regular":
        return "regular"
    if preference=="smallest":
        return min(candidates,key=lambda c:(c["cost"]["action_dimension"],
                   c["cost"]["nonzero_basis_coefficients"],c["name"]))["name"]
    if preference=="reading":
        return next(name for name in ("rational_points","square_zero","field_tensor","merged_diagonal",
                                      "paired_probes","supplied_action","regular")
                    if any(c["name"]==name for c in candidates))
    raise ValueError("Unknown selection preference")


def ties(candidates):
    dimension=min(c["cost"]["action_dimension"] for c in candidates)
    cost=min((c["cost"]["action_dimension"],c["cost"]["nonzero_basis_coefficients"]) for c in candidates)
    return {"minimum_emitted_action_dimension":dimension,
            "dimension_minimizers":sorted(c["name"] for c in candidates if c["cost"]["action_dimension"]==dimension),
            "action_cost_minimizers":sorted(c["name"] for c in candidates if
                (c["cost"]["action_dimension"],c["cost"]["nonzero_basis_coefficients"])==cost),
            "tie_break":"After dimension and nonzero entries, use the candidate name in lexical order."}


def _candidate(A,name,action,reading=None):
    cert=action_certificate(A,action,name)
    nonzero=sum(sum(c!=0 for c in m) for m in action)
    return {"name":name,"action":cert,"reading":reading,
            "cost":{"action_dimension":cert["action_dimension"],
                    "expanded_basis_coefficient_slots":A.n*cert["action_dimension"]**2,
                    "nonzero_basis_coefficients":nonzero}}


def produce(spec, preference="reading"):
    start=time.perf_counter()
    A=compile_input(spec)
    candidates=[_candidate(A,"regular",A.regular_action())]
    points=split_points.discover(A)
    if points is not None:
        candidates.append(_candidate(A,"rational_points",points["action"],points["reading"]))
    if A.source.get("kind") in ("operators","response"):
        candidates.append(_candidate(A,"supplied_action",[matrix(m) for m in A.source["original_action"]]))
    sq=square_zero.discover(A)
    split=None
    tensor=None
    if sq is not None:
        candidates.append(_candidate(A,"square_zero",sq["action"],sq["metadata"]))
    elif A.n>=4:
        tensor=structured.discover(A)
        split=tensor.split if tensor is not None else structured.discover_split(A)
        if tensor is not None:
            candidates.append(_candidate(A,"field_tensor",tensor.action,tensor.to_dict()))
        elif split is not None:
            collector=merged.discover_merged(A,split)
            if collector is not None:
                action=[collector.inverse_basis*L*collector.source_basis for L in A.regular_action()]
                candidates.append(_candidate(A,"merged_diagonal",action,collector.to_dict()))
            else:
                p,q,k=split.metadata["p"],split.metadata["q"],split.field_degree
                nz=split.metadata["rational_mixed_dimension"]
                probes=build_split_probes(A,split.source_basis,k*p,k*q,nz)
                candidates.append({"name":"paired_probes","action":probes["action"],
                                   "reading":{"split":split.to_dict(),"probes":probes},
                                   "cost":{"action_dimension":probes["action"]["action_dimension"],
                                           "expanded_basis_coefficient_slots":A.n*probes["action"]["action_dimension"]**2,
                                           "nonzero_basis_coefficients":sum(sum(c!=0 for c in matrix(m)) for m in probes["action"]["basis_matrices"])}})
    selected_name=choose(candidates,preference)
    cert={"format":"operation-probes-producer-v1",
          "normalized_source":A.to_dict(),"source_dimension":A.n,
          "selected":selected_name,"selection_policy":preference,"candidates":candidates,
          "elapsed_seconds_observed":time.perf_counter()-start,
          "scope":"Faithfulness is complete; candidate dimension optimization is not exhaustive."}
    cert["decision"]=ties(candidates)
    cert["storage_accounting"]=accounting(cert)
    return A,cert


def selected(cert):
    choices=[c for c in cert["candidates"] if c["name"]==cert["selected"]]
    if len(choices)!=1:
        raise ValueError("No unique selected candidate")
    return choices[0]


def check(spec, cert):
    A=compile_input(spec)
    if cert.get("format")!="operation-probes-producer-v1":
        raise ValueError("Certificate is not for the supplied source")
    if cert.get("normalized_source")!=A.to_dict() or cert.get("source_dimension")!=A.n:
        raise ValueError("Incorrect normalized source/readback metadata")
    names=[c["name"] for c in cert["candidates"]]
    if len(set(names))!=len(names) or "regular" not in names:
        raise ValueError("Candidate names must be distinct and include the regular action")
    if cert.get("selected")!=choose(cert["candidates"],cert.get("selection_policy")):
        raise ValueError("Selected candidate disagrees with the declared decision rule")
    if cert.get("decision")!=ties(cert["candidates"]):
        raise ValueError("Incorrect tie/minimum report for emitted candidates")
    payload={key:value for key,value in cert.items() if key!="storage_accounting"}
    if cert.get("storage_accounting")!=accounting(payload):
        raise ValueError("Incorrect serialized storage accounting")
    results=[]
    for candidate in cert["candidates"]:
        result=check_action(A,candidate["action"])
        name=candidate["name"]
        reading=candidate.get("reading")
        if name=="rational_points":
            split_points.check(A,reading,[matrix(m) for m in candidate["action"]["basis_matrices"]])
        elif name=="square_zero":
            square_zero.check(A,reading)
            # Bind the claimed arrow locations to the checked action.
            P=matrix(reading["source_basis"])
            inv=matrix(reading["inverse_basis"])
            u,w=reading["U"],reading["W"]
            target=[S.eye(u+w)]
            for col,row in reading["addresses"]:
                m=S.zeros(u+w)
                m[u+row,col]=1
                target.append(m)
            want=[linear_combination(inv.col(i),target) for i in range(A.n)]
            if want != [matrix(m) for m in candidate["action"]["basis_matrices"]]:
                raise ValueError("Square-zero arrows do not match the action")
        elif name=="field_tensor":
            structured.check_reading(A,reading)
            if reading["action"]!=candidate["action"]["basis_matrices"]:
                raise ValueError("Reading/action mismatch")
        elif name=="paired_probes":
            structured.check_reading(A,reading["split"])
            check_split_probes(A,reading["probes"])
            if reading["probes"]["action"]!=candidate["action"]:
                raise ValueError("Probe/action mismatch")
        elif name=="merged_diagonal":
            merged.check_merged(A,reading)
            P,inv=matrix(reading["source_basis"]),matrix(reading["inverse_basis"])
            expected=[inv*L*P for L in A.regular_action()]
            if expected!=[matrix(m) for m in candidate["action"]["basis_matrices"]]:
                raise ValueError("The common-diagonal reading does not match the action")
        elif name=="regular":
            if [matrix(m) for m in candidate["action"]["basis_matrices"]]!=A.regular_action():
                raise ValueError("A regular-action label names a different action")
        elif name=="supplied_action":
            if A.source.get("kind") not in ("operators","response") or candidate["action"]["basis_matrices"]!=A.source["original_action"]:
                raise ValueError("A supplied-action label names a different action")
        else:
            raise ValueError("Unknown candidate label")
        expected={"action_dimension":result["action_dimension"],
                  "expanded_basis_coefficient_slots":A.n*result["action_dimension"]**2,
                  "nonzero_basis_coefficients":result["nonzero_basis_coefficients"]}
        if candidate.get("cost") != expected:
            raise ValueError("Incorrect expanded storage accounting")
        results.append({"name":name,**result})
    selected(cert)
    return A,{"valid":True,"selected":cert["selected"],"candidates":results}


def query(A,cert,left,right="0"):
    choice=selected(cert)
    action=[matrix(m) for m in choice["action"]["basis_matrices"]]
    witness=difference_witness(A,action,left,right)
    check_difference_witness(A,choice["action"],left,right,witness)
    result={"left":left,"right":right,"candidate":choice["name"],"witness":witness}
    if A.source.get("kind")=="response":
        actual=response_witness(A,left,right)
        check_response_witness(A,left,right,actual)
        result["permitted_response"]=actual
    return result


def compose(A,cert,left,right):
    choice=selected(cert)
    if choice["name"]=="merged_diagonal":
        d=choice["reading"]
        reading=merged.MergedReading(d["size"],d["field_degree"],
                                     d["field_delta"],matrix(d["source_basis"]),matrix(d["inverse_basis"]),
                                     d["names"],d["metadata"])
        result=merged.read_product(A,reading,left,right)
        result.update(candidate="merged_diagonal",source_product=result["result_source"],
                      source_readback=A.readback(result["result_source"]),
                      method="shared field multiplication, common diagonal sum, and source-coordinate readback")
        return result
    if choice["name"]=="rational_points":
        E=matrix(choice["reading"]["source_evaluations"])
        R=matrix(choice["reading"]["readback_matrix"])
        a,b=E*A.vector(left),E*A.vector(right)
        marks=a.multiply_elementwise(b)
        source=R*marks
        return {"candidate":choice["name"],"left_values":json_vector(a),"right_values":json_vector(b),
                "product_values":json_vector(marks),"source_product":json_vector(source),
                "source_readback":A.readback(source),"method":"multiply at each discovered rational point"}
    if choice["name"]=="paired_probes":
        return read_split_composition(A,choice["reading"]["probes"],left,right)
    if choice["name"] in ("field_tensor","square_zero"):
        data=choice["reading"]
        P=matrix(data["source_basis"])
        Pinv=matrix(data["inverse_basis"])
        a,b=Pinv*A.vector(left),Pinv*A.vector(right)
        out=S.zeros(A.n,1)
        out[0]=a[0]*b[0]
        out[1:,:]=a[0]*b[1:,:]+b[0]*a[1:,:]
        paths=[]
        if choice["name"]=="field_tensor":
            k,p,q=(data["metadata"][x] for x in ("field_degree","p","q"))
            delta=None if k==1 else S.Rational(data["field_delta"])
            first_y,first_z=1+k*p,1+k*(p+q)
            for i in range(p):
                for j in range(q):
                    for ia in range(k):
                        for jb in range(k):
                            sign=delta if ia+jb==2 else S.S.One
                            target=first_z+k*(i*q+j)+(ia+jb)%k
                            c=sign*a[1+k*i+ia]*b[first_y+k*j+jb]
                            d=sign*b[1+k*i+ia]*a[first_y+k*j+jb]
                            out[target]+=c+d
                            if c or d:
                                paths.append({"x_index":i,"y_index":j,"x_field_coordinate":ia,
                                              "y_field_coordinate":jb,"first_order":str(c),
                                              "reverse_order":str(d),"destination":target})
        source=P*out
        return {"candidate":choice["name"],"left_marks":json_vector(a),"right_marks":json_vector(b),
                "path_contributions":paths,"product_marks":json_vector(out),
                "source_product":json_vector(source),"source_readback":A.readback(source),
                "method":"primitive layer rules plus the certified source-coordinate map"}
    # Universal weighted-path reading: exact sums at every input/output pair.
    action=[matrix(m) for m in choice["action"]["basis_matrices"]]
    x,y=linear_combination(A.vector(left),action),linear_combination(A.vector(right),action)
    d=x.rows
    output=S.zeros(d)
    paths=[]
    for i in range(d):
        for j in range(d):
            terms=[]
            for k in range(d):
                c=x[i,k]*y[k,j]
                if c:
                    terms.append({"via":k,"weight":str(c)})
                    output[i,j]+=c
            if terms:
                paths.append({"input":j,"output":i,"terms":terms,"sum":str(output[i,j])})
    source_columns=S.Matrix.hstack(*(S.Matrix(list(m)) for m in action)) if action else S.zeros(0,0)
    source=source_columns.gauss_jordan_solve(S.Matrix(list(output)))[0] if A.n else S.zeros(0,1)
    return {"candidate":choice["name"],"path_contributions":paths,
            "product_action":json_matrix(output),"source_product":json_vector(source),
            "source_readback":A.readback(source),"method":"weighted paths and exact linear readback"}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("produce")
    p.add_argument("source"); p.add_argument("directory")
    p.add_argument("--prefer",choices=["reading","smallest","regular"],default="reading")
    p.add_argument("--operation",default="1")
    p=sub.add_parser("check"); p.add_argument("source"); p.add_argument("certificate")
    for name in ("query","compose"):
        p=sub.add_parser(name); p.add_argument("source"); p.add_argument("certificate")
        p.add_argument("--left",required=True); p.add_argument("--right",default="0")
        p.add_argument("--output")
    p.add_argument("--svg", help="Draw a chosen coefficient of the composed action")
    p.add_argument("--input-index", type=int, default=0)
    p.add_argument("--output-index", type=int, default=0)
    args=parser.parse_args()
    try:
        spec=load(args.source)
        if args.command=="produce":
            A,cert=produce(spec,args.prefer)
            folder=Path(args.directory); folder.mkdir(parents=True,exist_ok=True)
            c=selected(cert)
            operation=A.vector(parse_query(args.operation))
            M=linear_combination(operation,[matrix(m) for m in c["action"]["basis_matrices"]],c["action"]["action_dimension"])
            save(folder/"certificate.json",cert)
            matrix_svg(folder/"operation.svg",M,f"{c['name']}: {args.operation}")
            result={"certificate":str(folder/"certificate.json"),"diagram":str(folder/"operation.svg"),
                    "selected":cert["selected"],"source_dimension":A.n,
                    "action_dimension":c["action"]["action_dimension"]}
        elif args.command=="check":
            _,result=check(spec,load(args.certificate))
        else:
            cert=load(args.certificate)
            A,_=check(spec,cert)
            left,right=parse_query(args.left),parse_query(args.right)
            result=query(A,cert,left,right) if args.command=="query" else compose(A,cert,left,right)
            if args.command == "compose":
                calculated = A.multiply(A.vector(left), A.vector(right))
                if json_vector(calculated) != result["source_product"]:
                    raise ValueError("Probe composition disagrees with the original source")
                if args.svg:
                    action = selected(cert)["action"]
                    matrices = [matrix(m) for m in action["basis_matrices"]]
                    def represented(expr):
                        return linear_combination(A.vector(expr), matrices, action["action_dimension"])
                    result["displayed_coefficient"] = composition_svg(
                        args.svg, represented(left), represented(right),
                        args.input_index, args.output_index, str(left), str(right))
            if args.output:
                save(args.output,result)
        print(json.dumps(result,indent=2,ensure_ascii=False))
    except (ValueError,KeyError,TypeError) as exc:
        parser.exit(2,f"error: {exc}\n")


if __name__=="__main__":
    main()
