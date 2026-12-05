#!/usr/bin/env python3
"""Create and verify the complete Q196 request-02 delivery archive."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT=Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    required=["Q196-resolution.md","Q196-reader.html","README.md","final-review.md",
              "reviewer-prediction.md","reviewer-readback.md","verification/summary.json",
              "figures/transfer.png","figures/control.png","requirements-render.txt"]
    for name in required:
        if not (ROOT/name).is_file():
            raise FileNotFoundError("Required completed artifact: "+name)
    summary=json.loads((ROOT/"verification/summary.json").read_text())
    assert summary["all_checks_passed"] and summary["mode"]=="full"
    paths=sorted(p for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts
                 and p.suffix!=".pyc" and p.name!="MANIFEST.sha256")
    manifest="".join(sha(p.read_bytes())+"  "+str(p.relative_to(ROOT))+"\n" for p in paths)
    (ROOT/"MANIFEST.sha256").write_text(manifest)
    paths.append(ROOT/"MANIFEST.sha256")
    archive=ROOT.parent/"Q196-request-02-complete.zip"
    prefix="Q196-request-02/"
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(paths):
            name=prefix+str(p.relative_to(ROOT))
            entry=zipfile.ZipInfo(name,date_time=(2026,12,5,0,0,0))
            entry.compress_type=zipfile.ZIP_DEFLATED
            entry.external_attr=0o100644<<16
            z.writestr(entry,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(paths)
        for row in manifest.splitlines():
            expected,name=row.split("  ",1)
            assert sha(z.read(prefix+name))==expected,name
        assert z.read(prefix+"MANIFEST.sha256").decode()==manifest
    receipt={"file":str(archive),"files":len(paths),"bytes":archive.stat().st_size,
             "sha256":sha(archive.read_bytes()),"all_manifest_entries_verified":True}
    (ROOT.parent/"Q196-request-02-package-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt,indent=2))


if __name__=="__main__":
    main()
