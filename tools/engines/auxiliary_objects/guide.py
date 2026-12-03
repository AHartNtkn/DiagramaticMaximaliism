"""Derive and inspect auxiliary objects and compare their checked deployments."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

if __package__:
    from .contract import subject
    from .display_json import read, write
else:
    from contract import subject
    from display_json import read, write

HERE = Path(__file__).resolve().parent


def worker(mode, source, directory):
    proc = subprocess.run([sys.executable, "-B", HERE / "bundle.py", mode, source, directory],
                          capture_output=True, text=True)
    if proc.returncode:
        message = proc.stderr.strip() or proc.stdout.strip()
        raise ValueError(message or "The auxiliary-object calculation did not return a result")
    return json.loads(proc.stdout)


def build(raw, directory):
    original = directory / "source.json"
    write(original, subject(raw))
    verification = worker("build", original, directory)
    return "CHECKED", {"verification": verification, "diagram": "diagram.html",
                       "minimum_structural_records": verification["minimum_structural_records"],
                       "minimum_structural_data_fields": verification["minimum_structural_data_fields"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("bundle", type=Path, nargs="?")
    parser.add_argument("--check", action="store_true", help="Check both result files in the bundle against the original subject")
    parser.add_argument("--out", type=Path, help="New directory for an interactive diagram and its checked mathematical data")
    args = parser.parse_args()
    try:
        original = args.input
        # Registered native commands run from the engine directory. Also accept
        # a repository-relative input, as in the public design command.
        if not original.is_absolute() and not original.exists() and Path.cwd() == HERE:
            original = HERE.parents[2] / original
        raw = read(original)
        if args.check:
            if args.bundle is None or args.out:
                parser.error("checking needs the original subject and an existing bundle directory")
            with tempfile.TemporaryDirectory() as work:
                original = Path(work) / "source.json"
                write(original, subject(raw))
                report = worker("check", original, args.bundle.resolve())
        else:
            if args.bundle is not None or args.out is None:
                parser.error("generation needs a subject and --out DIR")
            dest = args.out.resolve()
            if dest.exists():
                raise ValueError(f"Choose a new output directory. {dest} exists.")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                stage = Path(tmp) / "output"
                stage.mkdir()
                status, report = build(raw, stage)
                stage.rename(dest)
            report.update(status=status, output=str(dest))
        print(json.dumps(report, indent=2, ensure_ascii=False))
    except (ValueError, OSError, TypeError, KeyError) as exc:
        parser.exit(2, f"auxiliary objects: {exc}\n")


if __name__ == "__main__":
    main()
