#!/usr/bin/env python3
"""Generic native/visible validator and non-directive counterexample interface."""
from __future__ import annotations
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import hashlib
import json
from itertools import permutations

from geometry import rational
from native import load as load_native
from source import source_check
from visual import validate_scene, scene_regions, read_bool, render_svg, parse_svg

METHOD_LIMITS={"pieces":16,"pieces_per_owner":4,"coordinate_bound":8,"coordinate_numerator":64,
               "coordinate_denominator":64,"reader_nodes":128,"witness_points":0}


def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def frozen_check(directory):
    path=Path(directory)/"method_manifest.json"
    if not path.exists():return {"frozen":False}
    manifest=json.loads(path.read_text())
    mismatches=[name for name,value in manifest["files"].items() if digest(Path(directory)/name)!=value]
    return {"frozen":True,"manifest_sha256":digest(path),"unchanged":not mismatches,"mismatches":mismatches}


def coordinates(piece):
    kind=piece["kind"]
    if kind=="point":return piece["at"]
    if kind=="segment":return piece["from"]+piece["to"]
    if kind=="rect":return piece["bounds"]
    return [x for p in piece["vertices"] for x in p]


def budget(scene,items):
    summary=validate_scene(scene)
    owners={m["owner"] for m in scene["marks"]}
    if owners!=set(items):raise ValueError("Visible owners must be exactly the native query argument IDs")
    counts={owner:sum(len(m["pieces"]) for m in scene["marks"] if m["owner"]==owner) for owner in owners}
    if sum(counts.values())>METHOD_LIMITS["pieces"] or max(counts.values(),default=0)>METHOD_LIMITS["pieces_per_owner"]:
        raise ValueError("Primitive budget exceeded")
    if summary["reader_nodes"]>METHOD_LIMITS["reader_nodes"]:raise ValueError("Reader budget exceeded")
    if len(scene.get("witness_points",[]))>METHOD_LIMITS["witness_points"]:raise ValueError("Witness glyph budget exceeded")
    vals=[x for m in scene["marks"] for p in m["pieces"] for x in coordinates(p)]
    vals += [x for w in scene.get("witness_points",[]) for x in w["at"]]
    for value in vals:
        x=rational(value)
        if abs(x)>8 or abs(x.numerator)>64 or x.denominator>64:raise ValueError("Coordinate budget exceeded")
    return {**summary,"primitive_pieces":sum(counts.values()),"pieces_per_owner":counts}


def scalar_text(x):
    x=rational(x)
    return int(x) if x.denominator==1 else str(x)


def transform_owner(scene,owner,scale,dx,dy):
    result=deepcopy(scene)
    def move(p):return [scalar_text(rational(p[0])*scale+dx),scalar_text(rational(p[1])*scale+dy)]
    for mark in result["marks"]:
        if mark["owner"]!=owner:continue
        for p in mark["pieces"]:
            if p["kind"]=="point":p["at"]=move(p["at"])
            elif p["kind"]=="segment":p["from"],p["to"]=move(p["from"]),move(p["to"])
            elif p["kind"]=="rect":
                a=move(p["bounds"][:2]);b=move(p["bounds"][2:]);p["bounds"]=a+b
            else:p["vertices"]=[move(v) for v in p["vertices"]]
    return result


def geometry_ablation(scene,model):
    transforms=[(Fraction(1),dx,dy) for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(4,0),(-4,0),(0,4),(0,-4)]]
    transforms += [(Fraction(1,2),0,0),(Fraction(2),0,0)]
    for owner in model.items:
        for scale,dx,dy in transforms:
            moved=transform_owner(scene,owner,scale,dx,dy)
            try:budget(moved,model.items)
            except Exception:continue
            for query in model.queries:
                actual=model.answer(query); observed=read_bool(moved,query)
                if actual!=observed:
                    return {"owner":owner,"scale":str(scale),"translation":[dx,dy],"query":list(query),
                            "native_answer":actual,"rearranged_reading":observed,"labels_and_ownership_preserved":True},moved
    return None,None


def verify(native_path,candidate_path,source_mode="closed",output=None,require_ablation=True,allow_unfrozen=False):
    model=load_native(native_path)
    candidate_path=Path(candidate_path)
    scene=json.loads(candidate_path.read_text())
    result={"candidate":candidate_path.name,"native_sha256":digest(native_path),"candidate_sha256":digest(candidate_path),
            "source_mode":source_mode,"frozen_resources":frozen_check(Path(__file__).parent)}
    if not result["frozen_resources"].get("frozen") and not allow_unfrozen:
        return {**result,"accepted":False,"failure":"No committed method manifest"}
    if result["frozen_resources"].get("frozen") and not result["frozen_resources"]["unchanged"]:
        return {**result,"accepted":False,"failure":"Frozen resource changed","details":result["frozen_resources"]}
    try:
        result["budget"]=budget(scene,model.items)
        result["query_checks"]=[]
        ordered_queries=[p for q in model.queries for p in permutations(q)]
        for query in ordered_queries:
            actual=model.answer(query); observed=read_bool(scene,query)
            result["query_checks"].append({"query":list(query),"native_answer":actual,"visible_answer":observed})
            if actual!=observed:
                return {**result,"accepted":False,"failure":"native_visible_disagreement","counterexample":result["query_checks"][-1]}
        if source_mode!="none":
            fit=source_check(scene["reader"],strict=source_mode=="strict")
            result["donor_check"]=fit
            if not fit["fits"]:
                return {**result,"accepted":False,"failure":"donor_reader_disagreement","counterexample":fit}
        else:result["donor_check"]={"not_supplied":True}
        svg_path=candidate_path.with_suffix(".svg")
        render_svg(scene,svg_path,title=model.packet["title"]+" | native question: joint feasibility")
        parsed=parse_svg(svg_path)
        # Binding and reader are reconstructed from visible labels/calibration.
        for query in ordered_queries:
            if read_bool(parsed,query)!=model.answer(query):raise ValueError("SVG round-trip reading mismatch")
        result["svg_sha256"]=digest(svg_path)
        result["native_subsets_checked"]=len(model.queries)
        result["svg_ordered_queries_checked"]=len(ordered_queries)
        ablation,moved=geometry_ablation(scene,model)
        result["geometry_ablation"]=ablation
        if require_ablation and ablation is None:
            return {**result,"accepted":False,"failure":"No geometry-sensitive reading found within fixed ablation probes"}
        if moved is not None:
            moved_path=candidate_path.with_name(candidate_path.stem+"-rearranged.json")
            moved_path.write_text(json.dumps(moved,indent=2)+"\n")
            render_svg(moved,moved_path.with_suffix(".svg"),title="Geometry ablation: native ownership and labels fixed")
        result["accepted"]=True
    except Exception as error:
        result.update({"accepted":False,"failure":type(error).__name__,"details":str(error)})
    if output is not None:Path(output).write_text(json.dumps(result,indent=2,default=str)+"\n")
    return result


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("native",type=Path)
    parser.add_argument("candidate",type=Path)
    parser.add_argument("--source",choices=("closed","strict","none"),default="closed")
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    answer=verify(args.native,args.candidate,args.source,args.out)
    # Save failures too: the fixed feedback is the complete machine result.
    if args.out is not None:args.out.write_text(json.dumps(answer,indent=2,default=str)+"\n")
    print(json.dumps(answer,indent=2,default=str))
