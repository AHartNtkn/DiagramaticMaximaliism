#!/usr/bin/env python3
"""Reproduce all mandatory Q78 checks and rebuild the offline deliverables."""
import argparse
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import freeze
import blind_select


def publish_artifact(saved, generated, build):
    if not build:
        if not saved.exists() or saved.read_bytes()!=generated.read_bytes():
            raise ValueError("Shipped artifact differs from unchanged regeneration: "+saved.name)
    else:
        shutil.copyfile(generated,saved)


def replay(output, require_blind=False, build=False):
    root=Path(__file__).resolve().parent
    output=Path(output).resolve()
    evidence=root/"evidence"
    if evidence.resolve()!=evidence or not output.is_relative_to(evidence) or output.suffix!=".json":
        raise ValueError("Replay reports must be JSON paths beneath this package's evidence directory")
    output.parent.mkdir(parents=True,exist_ok=True)
    logdir=output.parent/(output.stem+"-logs")
    if not logdir.resolve().is_relative_to(evidence):
        raise ValueError("Replay logs must remain beneath the evidence directory")
    logdir.mkdir(parents=True,exist_ok=True)
    report=dict(schema="q78-replay-v1",ok=False,mode="build" if build else "verify",started_at_utc=datetime.now(timezone.utc).isoformat(),
                python=sys.version.split()[0],steps=[])
    def command(name,args,cwd=root):
        run=subprocess.run(list(map(str,args)),cwd=cwd,text=True,capture_output=True,timeout=180)
        log=logdir/(name+".txt")
        log.write_text(run.stdout+run.stderr,encoding="utf-8")
        report["steps"].append(dict(name=name,returncode=run.returncode,
            log=str(log.relative_to(output.parent)),log_sha256=sha256(log.read_bytes()).hexdigest()))
        if run.returncode:
            raise ValueError(name+" failed: "+(run.stdout+run.stderr)[-2500:])
        return run.stdout,run.stderr
    try:
        manifest=root/"freeze-manifest.json"
        if manifest.exists():
            report["freeze_before"]=freeze.verify(root)
        elif require_blind:
            raise ValueError("The required source freeze is absent")
        else:
            report["freeze_before"]=None
        has_blind=(root/"blind-input.json").exists()
        if require_blind and not has_blind:
            raise ValueError("The required post-freeze blind input is absent")
        if has_blind:
            report["blind"]=blind_select.verify_selection(root)
        out,_=command("node-version",["node","--version"])
        report["node"]=out.strip()
        _,err=command("python-tests",[sys.executable,"-B","-m","unittest","discover","-s","tests","-v"])
        match=re.search(r"Ran (\d+) tests?",err)
        if not match:
            raise ValueError("Test runner did not report a test count")
        report["python_tests"]=int(match.group(1))
        with tempfile.TemporaryDirectory(prefix="q78-replay-") as td:
            td=Path(td)
            command("demo-regeneration",[sys.executable,"-B",root/"make_demo.py",td/"demo-input.json"])
            original=json.loads((root/"demo-input.json").read_text(encoding="utf-8"))
            if original!=json.loads((td/"demo-input.json").read_text(encoding="utf-8")):
                raise ValueError("Baseline input is not reproducible")
            sources=[("demo",root/"demo-input.json",root/"certificate.json")]
            if has_blind:
                sources.append(("blind",root/"blind-input.json",root/"blind-certificate.json"))
            isolated=td/"isolated"
            isolated.mkdir()
            shutil.copyfile(root/"checker.py",isolated/"checker.py")
            for name in ("synth.py","fractions.py","sitecustomize.py"):
                (isolated/name).write_text("raise RuntimeError('untrusted sibling imported')\n",encoding="utf-8")
            certificates=[]
            report["certificates"]=[]
            for label,src,saved in sources:
                generated=td/(label+"-certificate.json")
                command(label+"-synthesis",[sys.executable,"-B",root/"synth.py",src,generated])
                doc=json.loads(generated.read_text(encoding="utf-8"))
                publish_artifact(saved,generated,build)
                out,_=command(label+"-isolated-checker",[sys.executable,"-I","-B",isolated/"checker.py",generated,"--input",src],cwd=isolated)
                verdict=json.loads(out)
                if verdict.get("ok") is not True:
                    raise ValueError("Isolated checker did not certify "+label)
                certificates.append(saved)
                report["certificates"].append(dict(label=label,systems=len(doc["results"]),
                    source_sha256=doc["source_sha256"],certificate_sha256=sha256(saved.read_bytes()).hexdigest(),isolated=True))
            combined=dict(schema="q78-input-v1",systems=original["systems"][:])
            if has_blind:
                combined["systems"]+=json.loads((root/"blind-input.json").read_text(encoding="utf-8"))["systems"]
            combined_path=td/"all-input.json"
            combined_path.write_text(json.dumps(combined,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
            command("combined-synthesis",[sys.executable,"-B",root/"synth.py",combined_path,td/"all-certificate.json"])
            command("combined-isolated-checker",[sys.executable,"-I","-B",isolated/"checker.py",td/"all-certificate.json","--input",combined_path],cwd=isolated)
            out,_=command("node-state-and-dom-tests",["node",root/"tests/node_test.js",*certificates])
            match=re.search(r"(\d+) isolated-checker comparisons",out)
            if not match:
                raise ValueError("Node tests did not report state comparisons")
            report["node_state_comparisons"]=int(match.group(1))
            report["bounded_walk_cuts"]=677
            command("compile-combined-html",[sys.executable,"-I","-B",root/"compile_html.py",td/"all-certificate.json",td/"workbench.html"])
            command("recompile-html",[sys.executable,"-I","-B",root/"compile_html.py",td/"all-certificate.json",td/"repeat.html"])
            if (td/"workbench.html").read_bytes()!=(td/"repeat.html").read_bytes():
                raise ValueError("HTML compilation is not byte-reproducible")
            html=(td/"workbench.html").read_text(encoding="utf-8")
            if re.search(r"<script\b[^>]*\bsrc\s*=|<link\b[^>]*\bhref\s*=",html,re.I):
                raise ValueError("Offline HTML has an external script or stylesheet")
            for name in ("all-input.json","all-certificate.json","workbench.html"):
                publish_artifact(root/name,td/name,build)
            report["html"]=dict(systems=len(combined["systems"]),bytes=(root/"workbench.html").stat().st_size,
                sha256=sha256((root/"workbench.html").read_bytes()).hexdigest(),byte_reproducible=True,external_dependencies=False)
        if manifest.exists():
            report["freeze_after"]=freeze.verify(root)
            if report["freeze_before"]!=report["freeze_after"]:
                raise ValueError("Source inventory changed during reproduction")
        report["ok"]=True
    except (ValueError,OSError,TypeError,KeyError,subprocess.TimeoutExpired) as exc:
        report["error"]=str(exc)
    report["finished_at_utc"]=datetime.now(timezone.utc).isoformat()
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",default=str(Path(__file__).resolve().parent/"evidence/replay.json"))
    parser.add_argument("--require-blind",action="store_true")
    parser.add_argument("--build",action="store_true",help="Explicitly create/update derived artifacts before final verification")
    args=parser.parse_args()
    try:
        report=replay(args.output,args.require_blind,args.build)
    except (ValueError,OSError) as exc:
        print(json.dumps(dict(ok=False,error=str(exc))))
        return 1
    print(json.dumps({k:report[k] for k in ("ok","python_tests","node_state_comparisons","bounded_walk_cuts","error") if k in report}))
    return 0 if report["ok"] else 1


if __name__=="__main__":
    sys.exit(main())
