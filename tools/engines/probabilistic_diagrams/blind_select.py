#!/usr/bin/env python3
"""Select one fresh four-point rational system ONLY after a valid source freeze."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import secrets
import sys
import freeze


def canonical(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()


def reconstruct(seed_hex):
    """Deterministic replay; this function does not obtain entropy."""
    seed=bytes.fromhex(seed_hex)
    if len(seed)!=32:
        raise ValueError("Expected a 32-byte recorded seed")
    counter=0
    def draw(lo,hi):
        nonlocal counter
        block=sha256(seed+counter.to_bytes(8,"big")).digest()
        counter+=1
        return lo+int.from_bytes(block,"big")%(hi-lo+1)
    def points(denominator):
        at=F(draw(-4,4),denominator)
        out=[]
        for _ in range(4):
            at+=F(draw(1,9),denominator)
            out.append([at,F(draw(-17,17),2)])
        return out
    px,py=points(3),points(4)
    def weights():
        w=[draw(1,23) for _ in range(4)]
        if len(set(w))==1:
            w[-1]+=1
        return [F(v,sum(w)) for v in w]
    mu,nu=weights(),weights()
    costs=[[(a[0]-b[0])**2+(a[1]-b[1])**2 for b in py] for a in px]
    source=dict(schema="q78-input-v1",systems=[dict(id="blind-"+seed_hex[:8],kind="transport",
        title="Blind four-point transport · 2D squared distance",
        x=[str(a[0]) for a in px],y=[str(a[0]) for a in py],
        mu=list(map(str,mu)),nu=list(map(str,nu)),cost=[list(map(str,row)) for row in costs],
        candidate=[[str(a*b) for b in nu] for a in mu])])
    return source,[[str(v) for v in p] for p in px],[[str(v) for v in p] for p in py]


def select(root):
    root=Path(root).resolve()
    frozen=frozen_execution(root)  # Must finish before obtaining any challenge entropy.
    if (root/"blind-input.json").exists() or (root/"blind-provenance.json").exists():
        raise ValueError("Blind selection already exists; never replace it")
    seed=secrets.token_hex(32)
    source,px,py=reconstruct(seed)
    selected=datetime.now(timezone.utc).isoformat()
    if datetime.fromisoformat(selected)<datetime.fromisoformat(frozen["created_utc"]):
        raise ValueError("Selection timestamp precedes freeze")
    provenance=dict(schema="q78-blind-provenance-v1",selected_at_utc=selected,
        manifest_sha256=frozen["manifest_sha256"],seed_hex=seed,
        source_sha256=sha256(canonical(source)).hexdigest(),points_x=px,points_y=py,
        method="Post-freeze OS entropy selects two four-point rational 2D supports and positive nonuniform weights; cost is exact squared Euclidean distance. x/y fields are ordered first coordinates only.",
        chronology_scope="Local execution record and SHA-256 integrity; not externally timestamped attestation.")
    for name,data in (("blind-input.json",source),("blind-provenance.json",provenance)):
        with (root/name).open("x",encoding="utf-8") as f:
            json.dump(data,f,ensure_ascii=False,indent=2)
            f.write("\n")
    return verify_selection(root)


def verify_selection(root):
    root=Path(root).resolve()
    frozen=frozen_execution(root)
    p=json.loads((root/"blind-provenance.json").read_text(encoding="utf-8"))
    actual=json.loads((root/"blind-input.json").read_text(encoding="utf-8"))
    expected,px,py=reconstruct(p["seed_hex"])
    if p.get("schema")!="q78-blind-provenance-v1" or actual!=expected or p["points_x"]!=px or p["points_y"]!=py:
        raise ValueError("Blind input differs from recorded selection")
    if p["manifest_sha256"]!=frozen["manifest_sha256"]:
        raise ValueError("Blind input is bound to a different freeze")
    if p["source_sha256"]!=sha256(canonical(actual)).hexdigest():
        raise ValueError("Blind source hash mismatch")
    if datetime.fromisoformat(p["selected_at_utc"])<datetime.fromisoformat(frozen["created_utc"]):
        raise ValueError("Blind selection precedes source freeze")
    # Check the geometric cost directly as well as replaying the seed.
    cost=actual["systems"][0]["cost"]
    for i,a in enumerate(px):
        for j,b in enumerate(py):
            if F(cost[i][j])!=sum((F(u)-F(v))**2 for u,v in zip(a,b)):
                raise ValueError("Blind cost does not equal 2D squared distance")
    return dict(ok=True,system=actual["systems"][0]["id"],source_sha256=p["source_sha256"],
        manifest_sha256=frozen["manifest_sha256"],frozen_at_utc=frozen["created_utc"],selected_at_utc=p["selected_at_utc"])


def frozen_execution(root):
    if root!=Path(__file__).resolve().parent:
        raise ValueError("Selection must use the executing selector's own frozen directory")
    checked=freeze.verify(root)
    required={"synth.py","checker.py","compile_html.py","workbench.js","workbench.css",
              "freeze.py","blind_select.py","verify.py","make_demo.py","tests/node_test.js",
              "tests/test_suite.py","tests/test_checker.py","tests/test_freeze.py",
              "PROOFS.md","SCHEMA.md","VOCABULARY.md","CONTRACT.md","demo-input.json"}
    manifest=json.loads((root/"freeze-manifest.json").read_text(encoding="utf-8"))
    if not required<=manifest["files"].keys():
        raise ValueError("Freeze does not include the complete required pipeline")
    return checked


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",default=str(Path(__file__).resolve().parent))
    parser.add_argument("--verify",action="store_true")
    args=parser.parse_args()
    try:
        print(json.dumps((verify_selection if args.verify else select)(args.root)))
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(json.dumps(dict(ok=False,error=str(exc))))
        return 1
    return 0


if __name__=="__main__":
    sys.exit(main())
