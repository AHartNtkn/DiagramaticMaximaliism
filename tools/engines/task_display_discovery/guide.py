"""Find and check a display for the given task within its declared design class."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

if __package__:
    from .display_contract import source
    from .display_json import read, write
    from .display_view import render
else:
    from display_contract import source
    from display_json import read, write
    from display_view import render

HERE = Path(__file__).resolve().parent


def invoke(family, path, output, *, checking=False, first=False):
    if family == "lattice":
        script = "lattice_witness.py"
        args = [path, "--check" if checking else "--out", output]
    else:
        script = family + ("_check.py" if checking else "_synth.py")
        args = [path, output]
        if first:
            if family != "parity" or checking:
                raise ValueError("The first-tree option applies only to interval-parity synthesis")
            args.append("--first")
    completed = subprocess.run([sys.executable, "-B", HERE / script, *args], capture_output=True, text=True)
    if completed.returncode:
        message = (completed.stderr or completed.stdout).strip()
        try:
            explanation = json.loads(message)
        except ValueError:
            explanation = None
        if isinstance(explanation, dict):
            message = explanation.get("error") or explanation.get("reason") or message
        elif message:
            message = message.splitlines()[-1]
        raise ValueError(f"{family}: {message or 'computation did not finish'}")
    if checking:
        return json.loads(completed.stdout)


def build(raw, directory, *, first=False):
    family, spec = source(raw)
    if first and family != "parity":
        raise ValueError("--first applies to the interval-parity family")
    specfile, certfile = directory / "source.json", directory / "certificate.json"
    write(specfile, spec)
    invoke(family, specfile, certfile, first=first)
    verification = invoke(family, specfile, certfile, checking=True)
    certificate = read(certfile)
    status = ("INFEASIBLE" if certificate.get("status") in ("infeasible", "rejected") or
              verification.get("budget_feasible") is False else "CHECKED")
    write(directory / "verification.json", verification)
    (directory / "diagram.html").write_text(render(family, spec, certificate, verification, status), encoding="utf-8")
    return status, {"display_family": family, "verification": verification, "diagram": "diagram.html"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("certificate", nargs="?", type=Path)
    p.add_argument("--out", type=Path, help="New directory for the checked result and diagram")
    p.add_argument("--first", action="store_true", help="Return the first admissible interval-parity tree")
    p.add_argument("--check", action="store_true", help="Check an existing certificate against the supplied source")
    args = p.parse_args()
    try:
        raw = read(args.input)
        if args.check:
            if args.out or args.first or not args.certificate:
                p.error("checking needs an original input and a certificate")
            family, spec = source(raw)
            with tempfile.TemporaryDirectory() as work:
                bound = Path(work) / "source.json"
                write(bound, spec)
                report = invoke(family, bound, args.certificate.resolve(), checking=True)
        else:
            if args.certificate or not args.out:
                p.error("generation needs --out and a new directory")
            destination = args.out.resolve()
            if destination.exists():
                raise ValueError(f"Choose a new output directory. {destination} exists.")
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=destination.parent) as work:
                output = Path(work) / "bundle"
                output.mkdir()
                status, data = build(raw, output, first=args.first)
                output.rename(destination)
                report = {"status": status, "verified": True, "output": str(destination), **data}
        print(json.dumps(report, indent=2, ensure_ascii=False))
    except (ValueError, OSError, KeyError, TypeError, IndexError) as exc:
        p.exit(2, f"display error: {exc}\n")


if __name__ == "__main__":
    main()
