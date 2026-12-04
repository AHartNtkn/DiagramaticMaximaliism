#!/usr/bin/env python3
"""Compile native continuous plane choices to the shared integer solver.

This module derives local frames, edge paths and exact face windings. It does
not use a surface-specific global existence or charge-routing algorithm.
Every global decision is made by affine.solve_integer and checked by
affine.check_integer. Deleting face-obligation blocks has the proved native
meaning of permitting a puncture at the corresponding triangle center.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import sympy as S

import plane_engine as E


def compile_source(source):
    """Derive A=D and rhs=-c from native rational affine matrix rows."""
    faces,normals,inc,charts,fixed,vertices = E.validate_source(source)
    for i,n in enumerate(normals):
        if i not in vertices:
            vertices[i] = next(E.cross(n,a) for a in E.AXES
                               if E.dot(E.cross(n,a),E.cross(n,a)))
    paths = dict(fixed)
    edge_charts = {}
    for key in sorted(inc):
        if key in paths:
            continue
        i,j = E.edge(key)
        chart = E.derive_chart([normals[i],normals[j]])
        edge_charts[key] = chart
        paths[key] = E.free_path(E.edge_normal(normals,key),chart,
                                 vertices[i],vertices[j])
    # Check all constructed paths against the original rows before deriving
    # any topological equation. No global decision is made in this step.
    for key,path in paths.items():
        i,j = E.edge(key)
        E.check_path(path,E.edge_normal(normals,key),vertices[i],vertices[j])
    cochain = E.cochain(faces,charts,normals,paths)
    free_edges = sorted(set(inc)-set(fixed))
    matrix = [[0]*len(free_edges) for _ in faces]
    for column,key in enumerate(free_edges):
        for face,sign in inc[key]:
            matrix[face][column] = sign
    blocks = [{"id":f"face-{i}","rows":[i],"face":i,
               "meaning":"Extend the common boundary arrow over this entire triangle",
               "deletion_meaning":"Permit the triangle center to be omitted; retain every boundary arrow"}
              for i in range(len(faces))]
    regions,_,_ = E.dual_regions(inc,fixed,len(faces))
    for region in regions:
        region["sum"] = sum(cochain[i] for i in region["faces"])
    local = {
        "oriented_triangles":[list(f) for f in faces],
        "face_charts":charts,"edge_charts":edge_charts,
        "vertex_arrows":{str(i):E.enc_v(v) for i,v in sorted(vertices.items())},
        "edge_paths":{key:E.enc_path(path) for key,path in sorted(paths.items())},
        "cochain":cochain,"free_edges":free_edges,
        "incidence":{key:[[i,s] for i,s in entries] for key,entries in sorted(inc.items())},
        "regions":regions,
    }
    pieces = sum(len(path) for path in paths.values())
    max_degree = max((max(0,int(E.poly(x).degree())) if not E.poly(x).is_zero else 0
                      for path in paths.values() for a,b,v in path for x in v),default=0)
    return {
        "format":"q149-native-surface-2","family":"continuous-surface",
        "source_sha256":E.signature(source),"source":copy.deepcopy(source),
        "matrix":matrix,"rhs":[-x for x in cochain],"nvars":len(free_edges),
        "row_blocks":blocks,"local_data":local,
        "costs":{"vertices":len(normals),"edges":len(inc),"faces":len(faces),
                 "derived_face_frames":len(charts),"derived_edge_frames":len(edge_charts),
                 "edge_path_pieces":pieces,"max_raw_path_degree":max_degree,
                 "integer_rows":len(faces),"integer_columns":len(free_edges),
                 "refinements":0},
    }


def check_compilation(source,compiled):
    """Re-derive local arithmetic; never call a global existence routine."""
    if compile_source(source) != compiled:
        raise ValueError("The surface compilation differs from the native source")
    return {"verified":True,"rows":len(compiled["rhs"]),
            "faces":len(compiled["local_data"]["oriented_triangles"])}


def _integer_vector(compiled,solution):
    if not isinstance(solution,list) or len(solution)!=compiled["nvars"] \
            or any(type(x) is not int for x in solution):
        raise ValueError("The edge-turn vector must have the compiled integer dimension")
    return solution


def _residual(compiled,solution):
    _integer_vector(compiled,solution)
    c=compiled["local_data"]["cochain"]
    return [c[i]+sum(a*b for a,b in zip(row,solution))
            for i,row in enumerate(compiled["matrix"])]


def decode_solution(source,compiled,solution):
    """Decode a checked integer solution to actual native edge rotations."""
    residual=_residual(compiled,solution)
    if any(residual):
        raise ValueError("The proposed global edge turns leave a nonzero face degree")
    return {"turns":dict(zip(compiled["local_data"]["free_edges"],solution)),
            "residual":residual,"punctured_faces":[],
            "promise":"One continuous unit native-kernel arrow at every point, preserving the prescribed subgraph"}


def _removed_faces(compiled,removed_blocks):
    if not isinstance(removed_blocks,list):
        raise ValueError("Removed obligation blocks must be listed")
    by_id={block["id"]:block["face"] for block in compiled["row_blocks"]}
    result=[]
    for item in removed_blocks:
        if type(item) is int:
            if not 0<=item<len(compiled["rhs"]):
                raise ValueError("Unknown face obligation")
            result.append(item)
        elif isinstance(item,str) and item in by_id:
            result.append(by_id[item])
        else:
            raise ValueError("Unknown face-obligation block")
    if len(set(result))!=len(result):
        raise ValueError("Repeated removed obligation block")
    return sorted(result)


def decode_repair(source,compiled,removed_blocks,solution):
    """Decode row deletion into a prescribed-data-preserving punctured section.

    This verifies feasibility, not optimality of the removed block set.
    Optimality, when claimed, belongs to the shared repair-search certificate.
    """
    removed=_removed_faces(compiled,removed_blocks)
    residual=_residual(compiled,solution)
    if any(value and i not in removed for i,value in enumerate(residual)):
        raise ValueError("The repair violates a retained face-extension obligation")
    return {
        "removed_blocks":[f"face-{i}" for i in removed],
        "solution":list(solution),
        "turns":dict(zip(compiled["local_data"]["free_edges"],solution)),
        "residual":residual,"punctured_faces":[i for i,x in enumerate(residual) if x],
        "promise":"Retain every prescribed arrow and all joins; omit the listed centers or retain a center-chart label",
    }


def check_decision(source,compiled,certificate,repair=None):
    from affine import check_integer
    check_compilation(source,compiled)
    check_integer(compiled["matrix"],compiled["rhs"],certificate,nvars=compiled["nvars"])
    result={"verified":True,"verdict":certificate["verdict"],
            "native_rows":len(compiled["rhs"]),"native_free_edges":compiled["nvars"]}
    if certificate["verdict"]=="YES":
        result["native_construction"]=decode_solution(source,compiled,certificate["solution"])
    elif certificate["verdict"]!="NO":
        raise ValueError("Unknown shared integer verdict")
    else:
        obstruction=certificate["obstruction"]
        coefficients=obstruction["row_combination"]
        result["native_obstruction"]={
            "face_coefficients":[{"face":i,"coefficient":z}
                                 for i,z in enumerate(coefficients) if z],
            "winding_pairing":sum(z*c for z,c in zip(coefficients,compiled["local_data"]["cochain"])),
            "modulus":obstruction["modulus"],
            "meaning":"This weighted native-face winding cannot be cancelled by the allowed edge turns"}
    if repair is not None:
        if not isinstance(repair,dict) or "solution" not in repair:
            raise ValueError("A repair must give removed blocks and an integer solution")
        removed=repair.get("removed_blocks",repair.get("removed"))
        decoded=decode_repair(source,compiled,removed,repair["solution"])
        removed_faces=set(_removed_faces(compiled,removed))
        retained=[i for i in range(len(compiled["rhs"])) if i not in removed_faces]
        if "retained_rows" in repair and repair["retained_rows"]!=retained:
            raise ValueError("The repair's retained row list is incorrect")
        if "integer_certificate" in repair:
            reduced=repair["integer_certificate"]
            check_integer([compiled["matrix"][i] for i in retained],
                          [compiled["rhs"][i] for i in retained],reduced,
                          nvars=compiled["nvars"])
            if reduced["verdict"]!="YES" or reduced["solution"]!=repair["solution"]:
                raise ValueError("The reduced-system certificate and native repair disagree")
        for key in ("turns","residual","punctured_faces"):
            if key in repair and repair[key]!=decoded[key]:
                raise ValueError(f"Incorrect native repair field {key}")
        result["native_repair"]=decoded
    return result


def reader_certificate(source,compiled,certificate,repair=None,verify=True):
    """Produce local-evaluator data only after the shared certificate is checked."""
    if verify:
        check_decision(source,compiled,certificate,repair)
    local=compiled["local_data"]
    if certificate["verdict"]=="YES":
        decoded=decode_solution(source,compiled,certificate["solution"])
        turns=decoded["turns"]
        repair_decoded=decoded if repair is None else decode_repair(
            source,compiled,repair.get("removed_blocks",repair.get("removed")),repair["solution"])
    else:
        turns=None
        if repair is None:
            raise ValueError("A negative decision needs a checked reduced-system repair before reading a punctured section")
        repair_decoded=decode_repair(source,compiled,
                    repair.get("removed_blocks",repair.get("removed")),repair["solution"])
    return {
        "format":"q149-shared-integer-reader-2","verdict":certificate["verdict"],
        "oriented_triangles":local["oriented_triangles"],
        "face_charts":local["face_charts"],"edge_charts":local["edge_charts"],
        "vertex_arrows":local["vertex_arrows"],"edge_paths":local["edge_paths"],
        "cochain":local["cochain"],"regions":local["regions"],"turns":turns,
        "repair_turns":repair_decoded["turns"],
        "repair_residual":repair_decoded["residual"],
        "punctured_faces":repair_decoded["punctured_faces"],
        "shared_integer_certificate":certificate,
    }


def make_reader(source,compiled,certificate,repair=None,verify=True):
    records=reader_certificate(source,compiled,certificate,repair,verify=verify)
    return E.Reader(source,records,verify=False)


def reader_transcript(source,compiled,certificate,repair=None):
    reader=make_reader(source,compiled,certificate,repair)
    cert=reader.certificate
    face=len(reader.faces)//2
    lam=[S.Rational(1,7),S.Rational(2,7),S.Rational(4,7)]
    evaluator=reader.arrow if cert["verdict"]=="YES" else reader.repaired_arrow
    v=evaluator(face,lam)
    normal=[sum(lam[j]*reader.normals[reader.faces[face][j]][i] for j in range(3))
            for i in range(3)]
    expression=(reader.arrow_expression if cert["verdict"]=="YES"
                else reader.repaired_arrow_expression)(face,lam)
    result={"source":source.get("name","unnamed surface"),"verdict":cert["verdict"],
            "cochain":cert["cochain"],"regions":cert["regions"],
            "fresh_point":{"face":face,"barycentric":list(map(str,lam)),
                           "arrow":v,"exact_arrow":list(map(str,expression)),
                           "native_normal":list(map(str,normal)),
                           "matrix_residual":sum(float(x)*y for x,y in zip(normal,v)),
                           "norm_squared":sum(x*x for x in v)},
            "punctured_faces":cert["punctured_faces"],
            "repair_residual":cert["repair_residual"]}
    inc=E.incidence(reader.faces)
    interior=next(((key,entries) for key,entries in inc.items() if len(entries)==2),None)
    if interior:
        key,entries=interior
        i,j=E.edge(key);t=S.Rational(2,5)
        overlap={"edge":key,"canonical_parameter":str(t),
                 "face_ids":[f for f,s in entries],"local_answers":[],"compatible_answers":[]}
        for f,s in entries:
            bary=[1-t if k==i else t if k==j else S.Integer(0) for k in reader.faces[f]]
            overlap["local_answers"].append(reader.local_arrow(f,bary))
            overlap["compatible_answers"].append(evaluator(f,bary))
        overlap["second_to_first_frame"]=reader.transition(entries[0][0],entries[1][0],key,t)
        overlap["numerical_disagreement"]=max(abs(a-b) for a,b in zip(*overlap["compatible_answers"]))
        result["fresh_overlap"]=overlap
    if cert["punctured_faces"]:
        f=cert["punctured_faces"][0]
        bary=[S.Rational(1,4),S.Rational(1,3),S.Rational(5,12)]
        result["center_chart_comparison"]={
            "face":f,"barycentric":list(map(str,bary)),
            "punctured_section":reader.repaired_arrow(f,bary),
            "center_chart_section":reader.local_arrow(f,bary),
            "annular_discrepancy_winding":cert["repair_residual"][f],
            "omitted_point_barycentric":["1/3"]*3}
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for name in ("compile","solve"):
        p=sub.add_parser(name);p.add_argument("source");p.add_argument("output")
    p=sub.add_parser("check");p.add_argument("source");p.add_argument("certificate")
    p=sub.add_parser("read");p.add_argument("source");p.add_argument("certificate")
    p.add_argument("face",type=int);p.add_argument("barycentric",nargs=3)
    p.add_argument("--exact",action="store_true");p.add_argument("--digits",type=int)
    args=parser.parse_args()
    source=json.loads(Path(args.source).read_text())
    if args.command=="compile":
        result=compile_source(source)
        Path(args.output).write_text(json.dumps(result,indent=2)+"\n")
        print(json.dumps(result["costs"],sort_keys=True))
    elif args.command=="solve":
        from affine import solve_integer,minimum_block_repairs,check_repairs
        compiled=compile_source(source)
        linear=solve_integer(compiled["matrix"],compiled["rhs"],nvars=compiled["nvars"])
        repair=None
        search=None
        if linear["verdict"]=="NO":
            search=minimum_block_repairs(compiled["matrix"],compiled["rhs"],
                                         compiled["row_blocks"],nvars=compiled["nvars"])
            check_repairs(compiled["matrix"],compiled["rhs"],compiled["row_blocks"],
                          search,nvars=compiled["nvars"])
            repair=search["repairs"][0]
        checked=check_decision(source,compiled,linear,repair)
        result={"compiled":compiled,"linear_certificate":linear,"repair":repair,"repair_search":search,
                "checked":checked,"transcript":reader_transcript(source,compiled,linear,repair)}
        Path(args.output).write_text(json.dumps(result,indent=2)+"\n")
        print(json.dumps(checked,sort_keys=True))
    else:
        data=json.loads(Path(args.certificate).read_text())
        compiled,linear=data["compiled"],data["linear_certificate"]
        repair=data.get("repair")
        if args.command=="check":
            if data.get("repair_search") is not None:
                from affine import check_repairs
                check_repairs(compiled["matrix"],compiled["rhs"],compiled["row_blocks"],
                              data["repair_search"],nvars=compiled["nvars"])
            print(json.dumps(check_decision(source,compiled,linear,repair),sort_keys=True))
        else:
            reader=make_reader(source,compiled,linear,repair)
            expr=(reader.arrow_expression if linear["verdict"]=="YES"
                  else reader.repaired_arrow_expression)(args.face,args.barycentric)
            result={"face":args.face,"barycentric":args.barycentric,
                    "construction":"global section" if linear["verdict"]=="YES" else "punctured repair",
                    "omitted_face_centers":reader.certificate["punctured_faces"]}
            if args.exact:
                result["arrow_exact_original_coordinates"]=list(map(str,expr))
            if not args.exact or args.digits is not None:
                digits=args.digits or 17
                if digits<2:
                    raise ValueError("Request at least two decimal digits")
                result["arrow_original_coordinates"]=[str(S.N(x,digits)) for x in expr]
            print(json.dumps(result))


if __name__=="__main__":
    main()
