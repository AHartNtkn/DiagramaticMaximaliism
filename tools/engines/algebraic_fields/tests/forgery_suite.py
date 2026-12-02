"""Submit forged documents to an isolated copy of the verifier in two interpreter modes."""
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def dumps(data):
    return json.dumps(data, sort_keys=True, separators=(",",":"))


def bundle(case):
    return {"schema":"q93-v1","cases":[case]}


def instance(doc):
    return {"schema":"q93-input-v1","cases":[{k:v for k,v in case.items() if k != "certificate"}
                                             for case in doc["cases"]]}


def examples():
    cases = {case["id"]: case for case in json.loads((ROOT/"data/worlds.json").read_text())["cases"]}
    names = {"field":"w1_near_root_sign","ldl":"w1_zero_diagonal_pivot","primal":"w1_quadratic_primal",
             "dual":"w1_quadratic_dual","face":"w1_retained_affine_contradiction","edm":"w2_metric_0",
             "inc":"w3_perles","degree":"w1_cubic_degree","quadratic":"w1_quadratic_degree",
             "iso":"w3_rotation_0"}
    return {alias:cases[name] for alias,name in names.items()}


def attacks(controls):
    samples = []
    def edit(alias, title, reason, *changes):
        case = deepcopy(controls[alias])
        for path,replacement in changes:
            parent = case
            keys = path.split("/")
            for key in keys[:-1]:
                parent = parent[int(key) if type(parent) is list else key]
            final = int(keys[-1]) if type(parent) is list else keys[-1]
            parent[final] = deepcopy(replacement)
        doc = bundle(case)
        samples.append((title,reason,dumps(doc),dumps(instance(doc))))

    field = controls["field"]
    raw = dumps(bundle(field))
    expected = dumps(instance(bundle(field)))
    samples.append(("duplicate nested JSON key","duplicate key",
                    raw.replace('"signs":[1,1]', '"signs":[0,0],"signs":[1,1]'),expected))
    samples.append(("JSON floating-point literal","invalid numeric token",
                    raw.replace('"signs":[1,1]', '"signs":[1.0,1]'),expected))
    samples.append(("nonfinite JSON NaN","invalid numeric token",
                    raw.replace('"signs":[1,1]', '"signs":[NaN,1]'),expected))
    edit("field","boolean posing as integer sign","integer array",("certificate/signs/0",True))
    edit("field","noncanonical rational token","noncanonical rational",("input/a/0","0665857"))
    edit("field","reducible quartic without rational roots","reducible defining polynomial",
         ("field",{"polynomial":["-2","0","-1","0","1"],"interval":["1","2"]}))
    edit("field","repeated defining root","reducible defining polynomial",
         ("field",{"polynomial":["1","-2","1"],"interval":["0","2"]}))
    edit("field","three roots despite endpoint sign change","invalid isolating interval",
         ("field",{"polynomial":["-1","-2","1","1"],"interval":["-2","2"]}))
    edit("field","root at a declared endpoint","invalid isolating interval",
         ("field",{"polynomial":["0","1"],"interval":["0","1"]}))
    edit("field","conjugate field with unchanged positive signs","incorrect signs",
         ("field/interval",["-2","-1"]))
    edit("field","false sign near a convergent","incorrect signs",("certificate/signs/0",-1))
    edit("field","forged product","incorrect operation",("certificate/product",["0"]))
    edit("field","forged reciprocal","incorrect multiplicative inverse",("certificate/inverse",["1"]))
    edit("primal","duplicate permutation index","invalid permutation",("certificate/ldl/perm",[0,2,2,3]))
    edit("primal","permutation of wrong source rows","congruence failed",("certificate/ldl/perm",[0,1,2,3]))
    edit("primal","nonunit diagonal of L","invalid unit lower triangle",("certificate/ldl/L/1/1",["2"]))
    edit("primal","lower triangle multiplier changed","congruence failed",("certificate/ldl/L/2/0",["2"]))
    edit("ldl","singular two-dimensional pivot","singular two-dimensional pivot",
         ("certificate/ldl/D/0/1",["0"]),("certificate/ldl/D/1/0",["0"]))
    edit("ldl","off-block symmetric D entry","cross-block entry",
         ("certificate/ldl/D/0/2",["1"]),("certificate/ldl/D/2/0",["1"]))
    edit("ldl","false positive inertia","wrong inertia",("certificate/ldl/inertia",[2,0,1]))
    edit("primal","kernel missing a basis vector","array shape",("certificate/ldl/kernel",
         controls["primal"]["certificate"]["ldl"]["kernel"][:1]))
    edit("primal","dependent kernel basis of right cardinality","invalid kernel basis",
         ("certificate/ldl/kernel/1",controls["primal"]["certificate"]["ldl"]["kernel"][0]))
    edit("ldl","non-kernel vector with correct dimension","invalid kernel basis",
         ("certificate/ldl/kernel/0",[["1"],["0"],["0"]]))
    edit("primal","changed primal pencil parameter","incorrect pencil evaluation",("input/point/0","1"))
    edit("dual","false numerical dual pairing","invalid separating pairing",("certificate/pairing",["-6"]))
    edit("dual","accurate but nonseparating dual pairing","invalid separating pairing",
         ("input/b",["0","0"]),("certificate/pairing",["0"]))
    edit("face","face step drops affine right side","invalid face pairing",("input/b/0","1"))
    edit("face","forged new face basis","invalid next face basis",("certificate/steps/0/basis/0/0",["1"]))
    edit("face","terminal nonnegative pairing","invalid terminal pairing",
         ("input/terminal",["0","1"]),("certificate/terminal/pairing",["1"]))
    edit("face","terminal compressed matrix forged","terminal compression",("certificate/terminal/matrix/0/0",["1"]))
    edit("edm","changed Euclidean coordinate","incorrect Gram",("input/points/1/0",["2"]))
    edit("edm","symmetric but incorrect squared distance","metric distances disagree",
         ("input/distances/1/2","24"),("input/distances/2/1","24"))
    edit("edm","indefinite metric and its valid congruence","metric must be PD",
         ("input/metric",[["1","0"],["0","-1"]]),("certificate/metric_ldl/D/1/1",["-1"]),
         ("certificate/metric_ldl/inertia",[1,1,0]))
    inc = controls["inc"]["input"]
    edit("inc","missing incidence triple","incomplete incidence partition",("input/zero",inc["zero"][1:]))
    edit("inc","duplicate incidence triple","invalid incidence triple",("input/nonzero",inc["nonzero"]+inc["nonzero"][:1]))
    edit("inc","noncollinear triple relabelled as collinear","incorrect determinant or incidence",
         ("input/zero",inc["zero"]+inc["nonzero"][:1]),("input/nonzero",inc["nonzero"][1:]))
    edit("inc","nonzero determinant replaced with zero","incorrect determinant or incidence",("certificate/determinants/2",["0"]))
    edit("inc","two coincident projective points","coincident projective points",("input/points/1",inc["points"][0]))
    edit("degree","wrong annihilating polynomial","candidate does not annihilate",("input/polynomial/0","1"))
    edit("degree","forged power-coordinate row","incorrect power vector",("certificate/powers/1",["0","0","1"]))
    edit("degree","annihilator with a dependent lower power list","degree overclaimed",
         ("input/element","1"),("input/polynomial",["-1","0","0","1"]),
         ("certificate/powers",[["1","0","0"]]*3))
    edit("quadratic","false quadratic-tower obstruction","invalid quadratic-tower claim",("input/quadratic_tower_obstruction",True))
    iso = controls["iso"]["certificate"]
    edit("iso","nonminimal isometry order with correct powers","incorrect exact order",
         ("input/order",10),("certificate/powers",iso["powers"]*2))
    edit("iso","map fails to preserve specified metric","metric is not preserved",("input/map/0/0",["2"]))
    substituted = instance(bundle(field))
    substituted["cases"][0]["id"] = "different source claim"
    samples.append(("independently supplied source mismatch","external instance does not match",raw,dumps(substituted)))
    return samples


def run():
    controls = examples()
    mutations = attacks(controls)
    records = []
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        isolated = home/"verifier"
        isolated.mkdir()
        script = isolated/"checker.py"
        shutil.copyfile(ROOT/"checker.py",script)
        work = home/"work"
        work.mkdir()
        for module in ("fractions","json"):
            (work/(module+".py")).write_text("raise RuntimeError('poisoned search path')\n")
        env = dict(os.environ,PYTHONPATH=str(work))
        cert,stated = work/"submission.json",work/"instance.json"
        def submit(mode,raw,source):
            cert.write_text(raw)
            stated.write_text(source)
            return subprocess.run([sys.executable,"-I",*mode,str(script),str(cert),"--input",str(stated)],
                                  cwd=work,env=env,capture_output=True,text=True)
        for mode in ([],["-O"]):
            for key,case in controls.items():
                doc = bundle(case)
                result = submit(mode,dumps(doc),dumps(instance(doc)))
                if result.returncode != 0:
                    raise RuntimeError(f"valid control {key} rejected under {mode}: {result.stderr}")
            for title,reason,data,source in mutations:
                result = submit(mode,data,source)
                if result.returncode != 1 or not result.stderr.startswith("rejected: ") or reason not in result.stderr:
                    raise RuntimeError(f"{title} under {mode}: expected rejection '{reason}', "
                                       f"got status {result.returncode} {result.stdout!r} {result.stderr!r}")
            records.append({"flags":["-I",*mode],"accepted_controls":len(controls),"rejected_attacks":len(mutations)})
    return {"attacks":[title for title,_,_,_ in mutations],"modes":records}


if __name__ == "__main__":
    print(json.dumps(run(),sort_keys=True))
