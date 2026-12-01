"""Verify all saved reports with only the standalone checker available.

Usage: python verify_saved_reports.py
The checker is copied outside the project and loaded in Python isolated mode.
No analyzer, optimizer, or report generator is copied or imported.
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ISOLATED_PROGRAM = r'''
import json
from pathlib import Path
import sys

checker_directory, specification_path, report_path = sys.argv[1:]
sys.path.insert(0, checker_directory)
import check

with open(specification_path, encoding="utf-8") as stream:
    specification = json.load(stream)
with open(report_path, encoding="utf-8") as stream:
    report = json.load(stream)
verified = check.check(specification, report)
forbidden = {"analyze", "finite", "continuous", "linear", "motion",
             "quantities", "product", "examples", "continuous_examples",
             "product_examples", "run_all", "quality"}
imported = forbidden.intersection(sys.modules)
if imported:
    raise RuntimeError("producer modules imported: " + repr(sorted(imported)))
print(json.dumps({"name": specification.get("name", ""),
                  "verified": verified,
                  "producer_modules_imported": []}, sort_keys=True))
'''


def main():
    root = Path(__file__).resolve().parent
    specifications = sorted((root / "examples").glob("*.json"))
    report_names = {path.name for path in (root / "reports").glob("*.json")}
    specification_names = {path.name for path in specifications}
    if not specifications or report_names != specification_names:
        raise RuntimeError("the saved specifications and reports must match exactly")
    forbidden_files = {"analyze.py", "finite.py", "continuous.py", "linear.py",
                       "motion.py", "quantities.py", "product.py", "examples.py",
                       "continuous_examples.py", "product_examples.py", "run_all.py"}
    actual_files = {path.name for path in (root / "checker").rglob("*.py")}
    if forbidden_files.intersection(actual_files):
        raise RuntimeError("the standalone checker directory has producer files")
    with tempfile.TemporaryDirectory(prefix="q58-checker-") as temporary:
        isolated = Path(temporary) / "checker"
        shutil.copytree(root / "checker", isolated,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        for specification in specifications:
            report = root / "reports" / specification.name
            completed = subprocess.run(
                [sys.executable, "-I", "-c", ISOLATED_PROGRAM,
                 str(isolated), str(specification), str(report)],
                cwd=temporary, capture_output=True, text=True,
            )
            if completed.returncode:
                sys.stderr.write(completed.stdout)
                sys.stderr.write(completed.stderr)
                raise SystemExit(completed.returncode)
            result = json.loads(completed.stdout)
            print(json.dumps(result, sort_keys=True))
    print(json.dumps({"isolated_reports_verified": len(specifications),
                      "producer_modules_imported": []}, sort_keys=True))


if __name__ == "__main__":
    main()
