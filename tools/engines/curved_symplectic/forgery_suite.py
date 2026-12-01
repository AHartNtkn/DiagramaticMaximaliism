#!/usr/bin/env python3
"""Replay single-claim forgeries against a positive baseline using a clean-room checker."""
import argparse
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent


def wire(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def get(value,path):
    for key in path:
        value = value[key]
    return value


def set_value(value,path,replacement):
    get(value,path[:-1])[path[-1]] = replacement


def children(value,parents,key):
    return [prefix+(key,i) for prefix in parents for i in range(len(get(value,prefix)[key]))]


def choose(value,paths,label,test):
    for path in paths:
        if test(get(value,path)):
            return path
    raise ValueError(f"training fixture missing required {label}")


def claim_edits(cert):
    """Select witnesses by their certified mathematical properties, independent of IDs."""
    meshes = children(cert,[()],"meshes")
    vertices = children(cert,meshes,"vertices")
    positive = choose(cert,vertices,"positive curved vertex",
                      lambda v: not v["boundary"] and Fraction(v["defect"]) > 0)
    negative = choose(cert,vertices,"negative curved vertex",
                      lambda v: not v["boundary"] and Fraction(v["defect"]) < 0)
    mesh = positive[:-2]
    loops = children(cert,meshes,"loops")
    circle = choose(cert,loops,"positive curved disk with nonzero holonomy",
                    lambda l: l["disk"] and len(l["enclosed_vertices"])==1 and
                    Fraction(l["curvature_sum"])>0 and l["holonomy"] != "0")
    period = choose(cert,loops,"nonzero dual homology",lambda l:l["nonzero_homology"])
    cross = circle+("crossings",0)
    maps = children(cert,[()],"maps")
    shrinking = choose(cert,maps,"dissipative 2D map",
                       lambda m:m["dimension"]==2 and 0<Fraction(m["determinant"])<1)
    volume = choose(cert,maps,"nonsymplectic SL4",
                    lambda m:m["dimension"]==4 and m["volume_preserving"] and not m["symplectic"])
    pair = choose(cert,children(cert,[volume],"pairings"),"distorted symplectic pairing",
                  lambda p:p["before"] != p["after"])
    iterated = choose(cert,maps,"iterated area",lambda m:len(m["polygons"])>1)
    packed = choose(cert,maps,"packing obstruction",
                    lambda m:m["packing"] is not None and m["packing"]["symplectic_embedding_obstructed"])
    steps = children(cert,maps,"steps")
    shear = choose(cert,steps,"PL shear step",lambda s:s["kind"] in ("shear_p","shear_q"))
    affine = choose(cert,steps,"affine step",lambda s:s["kind"]=="affine")
    edits = []

    def edit(name,path,replacement):
        old = get(cert,path)
        value = replacement(old) if callable(replacement) else replacement
        if wire(old) == wire(value):
            raise ValueError(f"ineffective forgery {name}")
        edits.append((name,path,value))

    def increment(s):
        return str(Fraction(s)+1)

    def invert(b):
        return not b

    edit("curved_vertex_forged_flat",positive+("flat",),True)
    edit("wrong_angle_sum",positive+("angle_sum",),increment)
    edit("wrong_vertex_defect",negative+("defect",),"0")
    edit("wrong_boundary_classification",positive+("boundary",),True)
    edit("suppress_positive_slit",positive+("slit",),"0")
    edit("suppress_negative_overlap",negative+("overlap",),"0")
    edit("wrong_gauss_bonnet_total",mesh+("gauss_bonnet","sum"),increment)
    edit("wrong_gauss_bonnet_target",mesh+("gauss_bonnet","target"),increment)
    for count in ("V","E","F","boundary_edges","boundary_vertices"):
        edit("wrong_count_"+count,mesh+("counts",count),lambda n:n+1)
    edit("wrong_euler_characteristic",mesh+("chi",),lambda n:n+1)
    edit("wrong_closed_status",mesh+("closed",),invert)
    edit("wrong_metric_compatibility",mesh+("metric","compatible"),False)
    edit("wrong_cyclotomic_order",mesh+("metric","cyclotomic_order"),lambda n:2*n)
    edit("positive_curvature_forged_zero_holonomy",circle+("holonomy",),"0")
    edit("turn_congruent_but_noncanonical",cross+("turn",),lambda r:str(Fraction(r)+2))
    edit("reversed_crossed_edge",cross+("edge",),lambda edge:edge[::-1])
    edit("wrong_crossing_face",cross+("to",),get(cert,cross)["from"])
    edit("changed_face_strip",circle+("faces",1),get(cert,circle)["faces"][0])
    edit("wrong_prefix_turn",circle+("prefix_turns",1),increment)
    edit("omit_enclosed_vertices",circle+("enclosed_vertices",),[])
    edit("wrong_enclosed_curvature_sum",circle+("curvature_sum",),"0")
    edit("suppress_disk",circle+("disk",),False)
    edit("period_forged_trivial_homology",period+("nonzero_homology",),False)
    edit("wrong_iterated_area",iterated+("areas",1),increment)
    edit("wrong_transported_polygon",iterated+("polygons",1,0,0),increment)
    edit("wrong_composite_matrix",volume+("matrix",0,0),increment)
    edit("wrong_composite_translation",volume+("translation",0),increment)
    edit("wrong_composite_determinant",shrinking+("determinant",),"1")
    edit("wrong_composite_pullback",volume+("pullback",0,1),increment)
    edit("dissipative_forged_symplectic",shrinking+("symplectic",),True)
    edit("SL4_forged_symplectic",volume+("symplectic",),True)
    edit("dissipative_forged_volume_preserving",shrinking+("volume_preserving",),True)
    edit("SL4_forged_volume_loss",volume+("volume_preserving",),False)
    edit("wrong_step_slope",shear+("slopes",0),increment)
    edit("wrong_step_determinant",affine+("determinant",),increment)
    edit("wrong_step_symplecticity",affine+("symplectic",),invert)
    edit("wrong_step_pullback",affine+("pullback",0,1),increment)
    edit("forged_4D_pair_input",pair+("u",0),increment)
    edit("wrong_initial_pairing",pair+("before",),increment)
    edit("deny_4D_pairing_distortion",pair+("after",),get(cert,pair)["before"])
    edit("wrong_packing_source_area",packed+("packing","source_area"),increment)
    edit("wrong_packing_target_area",packed+("packing","target_area"),increment)
    edit("deny_packing_obstruction",packed+("packing","symplectic_embedding_obstructed"),False)
    edit("boolean_as_integer_claim",mesh+("counts","V"),True)
    edit("wrong_source_hash",("input_sha256",),lambda h:("1" if h[0]=="0" else "0")+h[1:])
    return edits


def rejection_reason(name,status,stderr,expected):
    diagnostic = stderr.strip()
    if (status != 1 or not diagnostic.startswith("verification failed: ") or
            "Traceback" in diagnostic or expected not in diagnostic):
        raise ValueError(f"{name}: expected checker rejection containing {expected!r}; "
                         f"exit={status}, stderr={diagnostic!r}")
    return diagnostic


def run_forgeries(certificate_path,input_path):
    """Return counts and per-case diagnostics. Fail on a bad baseline or any false acceptance."""
    certificate_path, input_path = Path(certificate_path).resolve(),Path(input_path).resolve()
    details = []
    with TemporaryDirectory(prefix="q84-forgeries-") as folder:
        sandbox = Path(folder)
        shutil.copyfile(ROOT/"checker.py",sandbox/"checker.py")
        candidate = sandbox/"candidate.json"
        source_file = sandbox/"candidate-input.json"

        def invoke(cert,source):
            return subprocess.run([sys.executable,"-I",str(sandbox/"checker.py"),str(cert),
                                   "--input",str(source)],cwd=sandbox,capture_output=True,text=True)

        base = invoke(certificate_path,input_path)
        if base.returncode != 0:
            raise ValueError("positive baseline failed: "+base.stderr.strip())
        cert = json.loads(certificate_path.read_text(encoding="utf-8"))
        original = json.loads(input_path.read_text(encoding="utf-8"))

        def attempt(name,group,cert_bytes,source,expected,path):
            candidate.write_bytes(cert_bytes)
            proc = invoke(candidate,source)
            reason = rejection_reason(name,proc.returncode,proc.stderr,expected)
            details.append(dict(name=name,group=group,path=list(path),checker_exit=proc.returncode,
                                diagnostic=reason))

        for name,path,value in claim_edits(cert):
            forged = deepcopy(cert)
            set_value(forged,path,value)
            attempt(name,"certificate_claim",wire(forged),input_path,"incorrect certificate "+path[0],path)

        forged = deepcopy(cert)
        forged["maps"][0]["unknown_assertion"] = True
        attempt("unknown_result_field","certificate_claim",wire(forged),input_path,
                "incorrect certificate maps",("maps",0,"unknown_assertion"))

        forged = deepcopy(cert)
        forged["source"]["meshes"][0]["title"] += " (substituted)"
        forged["input_sha256"] = sha256(wire(forged["source"])).hexdigest()
        # A title change affects no mathematical claims. Verify that this coherent
        # substitution passes against itself before testing its external binding.
        candidate.write_bytes(wire(forged))
        source_file.write_bytes(wire(forged["source"]))
        coherent = invoke(candidate,source_file)
        if coherent.returncode != 0:
            raise ValueError("internally coherent substitution control failed: "+coherent.stderr)
        attempt("rehashed_source_substitution","input_binding",wire(forged),input_path,
                "not bound to supplied input",("source","meshes",0,"title"))

        # For admission probes the independent input is the same malformed declaration.
        # A binding rejection would therefore fail the required diagnostic check.
        angle_path = ("meshes",0,"faces",0,"angles",0)
        original_angle = Fraction(get(original,angle_path))
        unreduced = f"{2*original_angle.numerator}/{2*original_angle.denominator}"
        admission = [
            ("unreduced_rational",angle_path,unreduced,"noncanonical rational"),
            ("float_coordinate",angle_path,0.5,"expected rational string"),
            ("unknown_input_field",("meshes",0,"unrecognized"),False,"expected record fields"),
            ("boolean_iteration_count",("maps",0,"iterations"),True,"invalid iteration count"),
            ("wrong_face_angle_sum",angle_path,"0","invalid Euclidean face angles"),
            ("duplicate_vertex_id",("meshes",0,"vertices",1),original["meshes"][0]["vertices"][0],
             "duplicate identifiers"),
        ]
        for name,path,value,expected in admission:
            malformed = deepcopy(original)
            set_value(malformed,path,value)
            forged = deepcopy(cert)
            forged["source"] = malformed
            forged["input_sha256"] = sha256(wire(malformed)).hexdigest()
            source_file.write_bytes(wire(malformed))
            attempt(name,"source_admission",wire(forged),source_file,expected,("source",)+path)

        encoded = wire(cert)
        duplicate = b'{"schema":"q84-certificate-v1",'+encoded[1:]
        attempt("duplicate_certificate_key","json_syntax",duplicate,input_path,"duplicate JSON key",("schema",))
        encoded = wire(original)
        source_file.write_bytes(b'{"schema":"q84-input-v1",'+encoded[1:])
        attempt("duplicate_original_key","json_syntax",wire(cert),source_file,"duplicate JSON key",("schema",))

    counts = dict(sorted(Counter(d["group"] for d in details).items()))
    return dict(positive_controls=2,total=len(details),rejected=len(details),counts=counts,details=details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate",nargs="?",type=Path,default=ROOT/"certificates"/"training.json")
    parser.add_argument("input",nargs="?",type=Path,default=ROOT/"inputs"/"training.json")
    parser.add_argument("--out",type=Path,help="save detailed JSON audit")
    args = parser.parse_args()
    try:
        report = run_forgeries(args.certificate,args.input)
        encoded = json.dumps(report,sort_keys=True,indent=2)+"\n"
        if args.out:
            args.out.write_text(encoded,encoding="utf-8")
        else:
            sys.stdout.write(encoded)
    except (ValueError,OSError) as e:
        print(f"forgery suite failed: {e}",file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
