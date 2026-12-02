#!/usr/bin/env python3
"""Adversarial certificate tests. Every mutation begins from a checked genuine packet."""
import copy
import json
from itertools import combinations, permutations
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(name, data, raw=False):
    result = subprocess.run([sys.executable, "-I", str(ROOT / name)],
                            input=data if raw else json.dumps(data),
                            text=True, capture_output=True)
    try:
        answer = json.loads(result.stdout)
    except ValueError as exc:
        raise ValueError("tool did not return JSON: " + result.stderr + result.stdout) from exc
    return result.returncode, answer


def genuine(instance, target, hint=None):
    request = {"schema": "q92.request/1", "instance": instance, "target": target}
    if hint is not None:
        request["hint"] = hint
    code, packet = run("engine.py", request)
    if code or packet.get("schema") != "q92.certificate/1":
        raise ValueError("baseline synthesis failed: " + str(packet))
    code, checked = run("checker.py", packet)
    if code or checked.get("accepted") is not True:
        raise ValueError("baseline verification failed: " + str(checked))
    return packet


def main():
    midpoint = {"type": "algebra", "size": 3,
                "op": [[(2*a+2*b)%3 for b in range(3)] for a in range(3)]}
    scalar = genuine(midpoint, {"primitive": "scalar_affine", "field": 3, "coefficients": [2,2]})
    scalar_no = genuine(midpoint, {"primitive": "scalar_affine", "field": "Q", "coefficients": None})
    scalar_fixed_no = genuine(midpoint, {"primitive": "scalar_affine", "field": 5, "coefficients": [2,2]})
    midpoint_no = genuine(midpoint, {"primitive": "scalar_affine", "field": "Q",
                                    "coefficients": ["1/2","1/2"]})
    point_no = genuine(midpoint, {"primitive": "point_reflection", "field": "Q"})
    band = {"type": "algebra", "size": 4,
            "op": [[2*(a//2)+b%2 for b in range(4)] for a in range(4)]}
    matrix = genuine(band, {"primitive": "matrix_affine", "field": "Q", "commuting": True})
    shifted = {"type": "algebra", "size": 4,
               "op": [[2*(a%2)+b//2 for b in range(4)] for a in range(4)]}
    noncommuting = genuine(shifted, {"primitive": "matrix_affine", "field": "Q", "commuting": False})
    group = list(permutations(range(3)))
    s3 = {"type": "algebra", "size": 6,
          "op": [[group.index(tuple(a[b[i]] for i in range(3))) for b in group] for a in group]}
    law = genuine(s3, {"primitive": "scalar_affine", "field": "Q", "coefficients": None})
    matrix_no = genuine(s3, {"primitive": "matrix_affine", "field": 3, "commuting": False})
    boolean = {"type": "lattice", "size": 8,
               "meet": [[a&b for b in range(8)] for a in range(8)],
               "join": [[a|b for b in range(8)] for a in range(8)]}
    order = genuine(boolean, {"primitive": "minmax", "field": "Q"})
    diamond_meet = [[a if a == b else 0 if a == 0 or b == 0 else b if a == 4
                    else a if b == 4 else 0 for b in range(5)] for a in range(5)]
    diamond_join = [[a if a == b else 4 if a == 4 or b == 4 else b if a == 0
                    else a if b == 0 else 4 for b in range(5)] for a in range(5)]
    diamond = {"type": "lattice", "size": 5, "meet": diamond_meet, "join": diamond_join}
    sublattice = genuine(diamond, {"primitive": "minmax", "field": "Q"})
    bits = [4,2,1,6,5,3,7]
    plane = {"type": "incidence", "size": 7, "collinear": [
        list(t) for t in combinations(range(7),3) if bits[t[0]]^bits[t[1]]^bits[t[2]] == 0]}
    incidence = genuine(plane, {"primitive": "incidence", "field": 2})
    fano_no = genuine(plane, {"primitive": "incidence", "field": "Q"})
    nonpappus_instance = {"type": "incidence", "size": 9, "collinear": sorted([
        [0,1,2],[3,4,5],[0,4,6],[1,3,6],[0,5,7],[2,3,7],[1,5,8],[2,4,8]])}
    nonpappus = genuine(nonpappus_instance, {"primitive": "incidence", "field": "Q"})
    b2 = {"type": "algebra", "size": 4,
          "op": [[0,1,3,2],[0,1,3,2],[1,0,2,3],[1,0,2,3]]}
    reflection = genuine(b2, {"primitive": "hyperplane_reflection", "field": "Q"},
                         {"kind": "realization", "coordinates": [[1,0],[0,1],[1,1],[1,-1]],
                          "parameters": {}})
    singleton = {"type": "algebra", "size": 1, "op": [[0]]}
    singleton_reflection = genuine(singleton, {"primitive": "hyperplane_reflection", "field": 5})
    rejected = []

    def mutate(name, baseline, path, value=None, delete=False):
        data = copy.deepcopy(baseline)
        dest = data
        for key in path[:-1]:
            dest = dest[key]
        if delete:
            del dest[path[-1]]
        else:
            dest[path[-1]] = value
        code, checked = run("checker.py", data)
        if code == 0 or checked.get("accepted") is not False:
            raise ValueError("forgery accepted: " + name + " " + str(checked))
        rejected.append(name)

    mutate("hidden root lookup", scalar, ["lookup"], [[0,1],[1,0]])
    mutate("hidden certificate lookup", scalar, ["certificate","lookup"], [[0]])
    mutate("hidden scalar parameter table", scalar, ["certificate","parameters","table"], midpoint["op"])
    mutate("noninjective coordinates", scalar, ["certificate","coordinates",1],
           scalar["certificate"]["coordinates"][0])
    mutate("wrong closure translation", scalar, ["certificate","parameters","c"],
           [(x+1)%3 for x in scalar["certificate"]["parameters"]["c"]])
    mutate("changed fixed coefficient", scalar, ["certificate","parameters","alpha"], 1)
    mutate("empty vector", scalar, ["certificate","coordinates",0], [])
    mutate("ragged vector", scalar, ["certificate","coordinates",0], [0]*19)
    mutate("Boolean coordinate", scalar, ["certificate","coordinates",0,0], True)
    mutate("Boolean table index", scalar, ["instance","op",0,0], False)
    mutate("Boolean size", scalar, ["instance","size"], True)
    mutate("composite field", scalar, ["target","field"], 9)
    mutate("unsupported real witness field", scalar, ["target","field"], "R")
    mutate("missing target coefficient declaration", scalar, ["target","coefficients"], delete=True)
    mutate("unknown primitive", scalar, ["target","primitive"], "encoded_lookup")
    mutate("Boolean commuting flag", matrix, ["target","commuting"], 1)
    mutate("wrong matrix size", matrix, ["certificate","parameters","A"], [[1]])
    mutate("matrix noncommutation", noncommuting, ["target","commuting"], True)
    mutate("matrix hidden decoder", matrix, ["certificate","parameters","decoder"], band["op"])
    mutate("wrong row span dual", scalar_fixed_no, ["certificate","dual"],
           [0]*len(scalar_fixed_no["certificate"]["dual"]))
    mutate("truncated row span dual", scalar_fixed_no, ["certificate","dual"], [])
    mutate("dual proves a repeated pair", scalar_fixed_no, ["certificate","pair"], [0,0])
    mutate("missing exhausted coefficient", scalar_no, ["certificate","branches"],
           scalar_no["certificate"]["branches"][:-1])
    mutate("duplicated exhausted coefficient", scalar_no, ["certificate","branches",1],
           scalar_no["certificate"]["branches"][0])
    mutate("tampered exhaustion dual", scalar_no, ["certificate","branches",0,"dual"],
           [0]*len(scalar_no["certificate"]["branches"][0]["dual"]))
    mutate("forged counterassignment", law, ["certificate","tuple"], [0,0,0,0])
    mutate("law outside target theory", law, ["target"],
           {"primitive":"matrix_affine","field":"Q","commuting":False})
    mutate("wrong matrix collapse pair", matrix_no, ["certificate","pair"], [0,0])
    mutate("zero matrix collapse dual", matrix_no, ["certificate","dual"],
           [0]*len(matrix_no["certificate"]["dual"]))
    mutate("invalid forward derivation reference", matrix_no, ["certificate","steps",0],
           {"kind":"image","operator":"A","source":0})
    mutate("unjustified commutator relation", matrix_no, ["certificate","steps",0],
           {"kind":"commutator","index":1})
    mutate("finite midpoint in positive characteristic", midpoint_no, ["target"],
           {"primitive":"scalar_affine","field":3,"coefficients":[2,2]})
    mutate("finite midpoint for projection", midpoint_no, ["target","coefficients"], [1,0])
    mutate("finite reflection in positive characteristic", point_no, ["target","field"], 3)
    mutate("reflection zero normal", reflection, ["certificate","coordinates",0], [0,0])
    mutate("reflection proportional collision", reflection, ["certificate","coordinates",1], [2,0])
    mutate("reflection forbidden parameter", reflection, ["certificate","parameters","c"], [0,0])
    mutate("reflection isotropic normal", singleton_reflection, ["certificate","coordinates"], [[1,2]])
    mutate("reflection characteristic two", singleton_reflection, ["target","field"], 2)
    mutate("lattice altered meet", order, ["instance","meet",1,2], 1)
    mutate("false minimum dimension antichain", order, ["certificate","optimality","antichain"], [1])
    mutate("duplicate join irreducibles", order, ["certificate","optimality","join_irreducibles"], [1,1,2,4])
    mutate("overlapping chains", order, ["certificate","optimality","chains"], [[1],[1],[4]])
    mutate("minmax hidden parameter", order, ["certificate","parameters","table"], boolean["meet"])
    mutate("wrong forbidden sublattice shape", sublattice, ["certificate","shape"], "N5")
    mutate("duplicate forbidden sublattice index", sublattice, ["certificate","elements"], [0,1,1,3,4])
    mutate("Fano wrong characteristic", fano_no, ["target","field"], 2)
    mutate("Fano missing incidence", fano_no, ["instance","collinear"], plane["collinear"][1:])
    mutate("Fano repeated ID", fano_no, ["certificate","points"], [0,1,2,3,4,5,5])
    mutate("Non-Pappus no longer violates Pappus", nonpappus, ["instance","collinear"],
           sorted(nonpappus_instance["collinear"]+[[6,7,8]]))
    mutate("incidence accidental missing line", incidence, ["instance","collinear"], plane["collinear"][1:])
    mutate("incidence spurious extra line", incidence, ["instance","collinear"],
           sorted(plane["collinear"]+[[0,1,2]]))
    mutate("incidence zero projective point", incidence, ["certificate","coordinates",0], [0,0,0])
    mutate("incidence repeated projective point", incidence, ["certificate","coordinates",1],
           incidence["certificate"]["coordinates"][0])
    mutate("incidence vector dimension", incidence, ["certificate","coordinates"], [[i,1] for i in range(7)])
    mutate("incidence duplicate triple", incidence, ["instance","collinear"],
           plane["collinear"]+[plane["collinear"][0]])
    mutate("capacity not exceeded", incidence, ["certificate"], {"kind":"projective_capacity"})
    feasible_line = {"schema":"q92.certificate/1",
                     "instance":{"type":"incidence","size":3,"collinear":[[0,1,2]]},
                     "target":{"primitive":"incidence","field":2},
                     "certificate":{"kind":"finite_projective_exhaustion"}}
    code, checked = run("checker.py", feasible_line)
    if code == 0 or checked.get("accepted") is not False:
        raise ValueError("false finite exhaustion accepted")
    rejected.append("false finite exhaustion")
    qpacket = copy.deepcopy(matrix)
    for bad in ("01", "1/0", "1/-2", "1e2", "+1", "NaN"):
        mutate("invalid rational "+bad, qpacket, ["certificate","coordinates",0,0], bad)
    encoded = json.dumps(scalar, separators=(",",":"))
    raw_bad = [
        ("duplicate root key", '{"schema":"q92.certificate/1",'+encoded[1:]),
        ("float JSON number", encoded.replace('"size":3', '"size":3.0',1)),
        ("NaN JSON number", encoded.replace('"size":3', '"size":NaN',1)),
        ("Infinity JSON number", encoded.replace('"size":3', '"size":Infinity',1))
    ]
    for name, text in raw_bad:
        code, checked = run("checker.py", text, True)
        if code == 0 or checked.get("accepted") is not False:
            raise ValueError("invalid JSON accepted: "+name)
        rejected.append(name)
    bad_hint = {"schema":"q92.request/1","instance":b2,
                "target":{"primitive":"hyperplane_reflection","field":"Q"},
                "hint":{"kind":"realization","coordinates":[[1,0]]*4,"parameters":{}}}
    code, answer = run("engine.py", bad_hint)
    if code == 0 or answer.get("status") != "error":
        raise ValueError("bad candidate was not reported as an input/candidate error")
    rejected.append("bad hint does not become impossibility")
    print(json.dumps({"passed":True, "genuine_baselines":16, "rejected_forgeries":len(rejected),
                      "tests":rejected}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
