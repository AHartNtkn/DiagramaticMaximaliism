#!/usr/bin/env python3
"""Replay Q128-03 evidence; optional rendering and actual-browser gates are explicit.

Default: Python standard-library mathematical checks, including every saved
certificate, independent verification, tampering tests, exhaustive finite
controls, and cost-protocol comparisons.  --render additionally requires Node
and Inkscape.  --browser implies --render and additionally requires Slicer with
QtWebEngine.  Every attempted, passed, failed, or skipped gate is recorded in
replay-results.json; an unavailable requested dependency is a failure.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parent
METHOD_SHA256 = "0adf095d65081a8ddc5a5c15b5d9ce120793a10d03b7320a24e445d1922b6fd9"
COMPILER_SHA256 = "689f868911d68580b025de744f6d79be52c4d8b2f1d711fe319388e4fbfeff6f"
FRESH_HASHES = {
    "NATIVE-SPEC.md": "e0e512b70a8e6ee42f08d90518bd7da6de656b55a7bc4b809b7a482e9db22649",
    "make_native_inputs.py": "711aace5726b5d86a5fb6f6547e921683e1e9c7607b716c448ba8411e0aecac9",
    "ultrametric-replacement.json": "b7b8863ae7ab7831b4163b8bd75d2025c67d1bc8db1a33e794f8b5a0181f255d",
    "ultrametric-steps.json": "f3dd6271c5ae0bde30d1efc8c6ef0f057b9af3ed721e970e7f519d8cee5f8762",
}
CONTROL_STEMS = (
    "coupled-pairs", "independent", "nullary", "parity-blocked", "parity-lifted",
    "parity-widened", "product-pairs", "route-a", "route-b", "singleton",
)
FRESH_STEMS = ("ultrametric-replacement", "ultrametric-steps")


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + ".writing")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def file_record(path):
    path = Path(path)
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": sha256(data).hexdigest()}


class Replay:
    def __init__(self, args):
        self.args = args
        self.env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        self.report = {
            "schema": "q128-03.replay/1", "status": "running", "started_utc": utc_now(),
            "python": {"executable": sys.executable, "version": sys.version},
            "requested": {"mathematics": True, "render": bool(args.render or args.browser),
                          "actual_browser": bool(args.browser)},
            "scope": "Only gates marked passed ran successfully in this replay. Existing optional artifacts do not make a skipped gate pass.",
            "gates": [], "artifacts": [],
        }
        self.gate_record = None
        self.rendered_figure_stems = []
        self.started = time.monotonic()
        self.save()

    def save(self):
        write_json(ROOT / "replay-results.json", self.report)

    def run(self, name, operation):
        record = {"gate": name, "status": "running", "started_utc": utc_now(), "commands": []}
        self.report["gates"].append(record)
        self.gate_record = record
        self.save()
        print("RUN " + name, flush=True)
        started = time.monotonic()
        try:
            record["result"] = operation()
            record["status"] = "passed"
        except (Exception, KeyboardInterrupt) as error:
            record["status"] = "failed"
            record["error"] = {"type": type(error).__name__, "message": str(error)}
            raise
        finally:
            record["elapsed_seconds"] = round(time.monotonic() - started, 6)
            record["finished_utc"] = utc_now()
            self.gate_record = None
            self.save()
            print(record["status"].upper() + " " + name, flush=True)

    def skip(self, name, reason):
        self.report["gates"].append({"gate": name, "status": "skipped", "reason": reason})
        self.save()
        print("SKIPPED " + name + ": " + reason, flush=True)

    def command(self, arguments, timeout=300):
        command = {"argv": [str(item) for item in arguments], "cwd": ".", "timeout_seconds": timeout}
        self.gate_record["commands"].append(command)
        started = time.monotonic()
        try:
            result = subprocess.run(command["argv"], cwd=ROOT, env=self.env,
                                    capture_output=True, text=True, timeout=timeout, check=False)
            command.update(returncode=result.returncode, stdout=result.stdout, stderr=result.stderr)
            require(result.returncode == 0,
                    "Command failed with exit code " + str(result.returncode) + ": " + " ".join(command["argv"]))
            return result.stdout
        except subprocess.TimeoutExpired as error:
            command["timed_out"] = True
            command["stdout"] = error.stdout.decode(errors="replace") if isinstance(error.stdout, bytes) else error.stdout
            command["stderr"] = error.stderr.decode(errors="replace") if isinstance(error.stderr, bytes) else error.stderr
            raise
        finally:
            command["elapsed_seconds"] = round(time.monotonic() - started, 6)

    def python(self, script, *arguments, timeout=300):
        return self.command([sys.executable, "-B", script, *arguments], timeout=timeout)

    def integrity(self):
        require(sys.version_info >= (3, 10), "Python 3.10 or later is required for this replay.")
        seal = load(ROOT / "compiler-seal.json")
        require(seal["compiler_path"] == "family_synthesis.py", "Compiler seal names a different file")
        require(seal["compiler_sha256"] == COMPILER_SHA256, "Compiler seal differs from the recorded original seal")
        require(seal["method_freeze_sha256"] == METHOD_SHA256, "Compiler seal names a different method freeze")
        require(seal["fresh_source_inspected"] is False, "Compiler seal does not state blind implementation")
        expected = {"family_synthesis.py": COMPILER_SHA256, "METHOD-FREEZE.md": METHOD_SHA256}
        selection = load(ROOT / "fresh" / "SELECTION-COMMIT.json")
        require(selection["frozen_method_sha256"] == METHOD_SHA256, "Fresh selection refers to a different freeze")
        require(selection["files"] == FRESH_HASHES, "Fresh selection hashes differ from the independently fixed inputs")
        expected.update({"fresh/" + name: digest for name, digest in FRESH_HASHES.items()})
        verified = []
        for relative, digest in expected.items():
            record = file_record(ROOT / relative)
            require(record["sha256"] == digest, "Frozen byte hash mismatch: " + relative)
            verified.append(record)
        return {"verified_files": verified,
                "seal": file_record(ROOT / "compiler-seal.json"),
                "selection_commit": file_record(ROOT / "fresh" / "SELECTION-COMMIT.json"),
                "scope": "Checks byte integrity against recorded hashes; a replay does not independently prove historical chronology."}

    def regenerate_native(self):
        with tempfile.TemporaryDirectory(prefix="q128-native-replay-") as directory:
            temporary = Path(directory)
            script = temporary / "make_native_inputs.py"
            shutil.copyfile(ROOT / "fresh" / script.name, script)
            self.python(str(script))
            comparisons = []
            for stem in FRESH_STEMS:
                name = stem + ".json"
                digest = sha256((temporary / name).read_bytes()).hexdigest()
                require(digest == FRESH_HASHES[name], "Native source regeneration changed bytes: " + name)
                comparisons.append({"file": "fresh/" + name, "sha256": digest, "byte_equal": True})
        return {"generated_in_temporary_directory": True, "source_files_overwritten": False,
                "comparisons": comparisons}

    def native_verification(self):
        output = json.loads(self.python("fresh/verify_native.py"))
        report = load(ROOT / "fresh" / "native-verification.json")
        require(report["verified"] is True, "Native verification did not pass")
        return output

    def controls(self):
        output = json.loads(self.python("controls.py"))
        actual = tuple(path.stem for path in sorted((ROOT / "controls").glob("*.json")))
        require(actual == CONTROL_STEMS, "Control source set differs from the ten packaged controls")
        return output

    def source_paths(self):
        return [("controls", stem) for stem in CONTROL_STEMS] + [("fresh", stem) for stem in FRESH_STEMS]

    def compile_certificates(self):
        summaries = []
        for directory, stem in self.source_paths():
            source = directory + "/" + stem + ".json"
            output = "certificates/" + stem + ".json"
            self.python("family_synthesis.py", source, output)
            certificate = load(ROOT / output)
            summaries.append({"source": source, "status": certificate["stopping"]["status"],
                              "legal": len(certificate["legal_rows"]),
                              "alternatives": len(certificate["alternative_rows"]),
                              "families": len(certificate["families"]),
                              "price": certificate["minimum_native_primary_cost"],
                              "choice": certificate["display_choice"]})
        write_json(ROOT / "compilation-results.json", summaries)
        return {"certificates": len(summaries), "cases": summaries,
                "expected_noncompletion": "parity-blocked is intentionally NEEDS_RESOURCE; its obstruction is verified rather than treated as a replay failure."}

    def verify_certificates(self):
        results = []
        for directory, stem in self.source_paths():
            source = directory + "/" + stem + ".json"
            certificate = "certificates/" + stem + ".json"
            verification = json.loads(self.python("verify_family.py", source, certificate))
            require(verification["verified"] is True, "Independent verification did not pass: " + stem)
            results.append({"source": source, "certificate": certificate, "verification": verification})
        report = {"verified": True, "cases_checked": len(results), "results": results}
        write_json(ROOT / "replay-family-verification.json", report)
        return report

    def tests(self):
        self.command([sys.executable, "-B", "-m", "unittest", "-v", "test_verifier"])
        last = self.gate_record["commands"][-1]
        match = re.search(r"Ran (\d+) tests? in", last["stderr"] + last["stdout"])
        require(match is not None, "The unittest runner did not report a test count")
        return {"tests": int(match.group(1)), "suite": "test_verifier", "passed": True}

    def exhaustive(self):
        self.python("exhaustive_controls.py", timeout=600)
        result = load(ROOT / "exhaustive-results.json")
        require(result["status"] == "all_exhaustive_checks_passed", "Exhaustive finite verification did not pass")
        return result

    def baseline_costs(self):
        summary = json.loads(self.python("baseline_costs.py"))
        report = load(ROOT / "baseline-costs.json")
        require(len(report["cases"]) == 2 and all(case["pin_contexts_checked"] == 64 for case in report["cases"]),
                "The cost comparison does not cover both complete sets of pin contexts")
        return summary

    def stronger_baselines(self):
        summary = json.loads(self.python("stronger_baselines.py"))
        report = load(ROOT / "stronger-baselines.json")
        require(report["schema"] == "q128-03.stronger-baselines/1" and
                report["status"] == "all_stronger_baselines_passed", "Stronger baseline verification did not pass")
        require(set(report["cases"]) == set(FRESH_STEMS), "Stronger baselines do not cover both fresh uses")
        agreement_fields = ("all_characteristic_vector_native_answers_match", "all_addressed_characteristic_vector_native_answers_match", "all_native_law_answers_match",
                            "all_native_parametric_generator_answers_match")
        for stem, case in report["cases"].items():
            require(case["checks"]["pin_contexts"] == 64 and
                    case["checks"]["individual_membership_bit_mutations_checked"] == case["native_product_size"] and
                    all(case["checks"][field] is True for field in agreement_fields),
                    "A stronger baseline disagrees with native meanings: " + stem)
        return summary

    def render(self):
        node = self.args.node or os.environ.get("CODEX_PRIMARY_RUNTIME_NODE") or shutil.which("node")
        require(bool(node), "--render requires Node on PATH, --node, or CODEX_PRIMARY_RUNTIME_NODE")
        node = shutil.which(str(node)) or str(Path(node).expanduser().resolve())
        require(Path(node).is_file(), "Node executable is unavailable: " + str(node))
        ink = shutil.which("inkscape")
        require(bool(ink), "--render requires Inkscape on PATH")
        self.env["CODEX_PRIMARY_RUNTIME_NODE"] = node
        versions = {"node": self.command([node, "--version"]).strip(),
                    "inkscape": self.command([ink, "--version"]).strip()}
        self.python("render_figures.py", timeout=300)
        metadata = load(ROOT / "figure-data.json")
        reader = load(ROOT / "reader-ui-verification.json")
        keys = load(ROOT / "key-rendering-verification.json")
        stems = [figure["stem"] for figure in metadata["figures"]]
        require(bool(stems) and len(set(stems)) == len(stems), "Renderer figure identities are empty or duplicated")
        require(all(type(stem) is str and re.fullmatch(r"[a-z0-9-]+", stem) for stem in stems),
                "Renderer figure identities are not safe local file stems")
        require(reader["verified"] is True, "Actual JavaScript reader verification did not pass")
        require(keys["verified"] is True and keys["svg_whitespace_collisions_excluded"] is True and
                keys["actual_svg_label_roundtrips"] == keys["distinct_native_string_keys"] + keys["explicit_tuple_keys"],
                "Native-key rendering roundtrips did not pass")
        require(reader["all_pin_contexts_checked"] == 128, "JavaScript reader did not cover both 64-context cases")
        for stem in stems:
            for suffix in (".svg", ".png"):
                require((ROOT / "figures" / (stem + suffix)).is_file(), "Missing rendered file: " + stem + suffix)
        self.rendered_figure_stems = stems
        return {"dependencies": versions, "svg_figures": len(stems), "png_figures": len(stems),
                "html": file_record(ROOT / "Q128-03-figures.html"), "javascript_reader": reader,
                "native_key_rendering": keys,
                "scope": "Generates SVG, PNG and HTML and executes the actual reader JavaScript with Node. Browser DOM events require --browser."}

    def browser(self):
        slicer = Path(self.args.slicer).expanduser().resolve()
        qt_plugins = Path(self.args.qt_platform_plugins).expanduser().resolve()
        require(slicer.is_file(), "--browser requires Slicer at " + str(slicer))
        require(qt_plugins.is_dir(), "--browser requires the Qt platform-plugin directory " + str(qt_plugins))
        self.python("verify_gallery.py", "--slicer", str(slicer), "--qt-platform-plugins", str(qt_plugins), timeout=60)
        report = load(ROOT / "browser-ui-verification.json")
        require(report["status"] == "passed", "Actual browser DOM gate did not pass")
        require(report["html_sha256"] == file_record(ROOT / "Q128-03-figures.html")["sha256"],
                "Browser result refers to different HTML bytes")
        require(report["checks"]["pin_contexts"] == 128, "Actual browser did not check all pin contexts")
        return report

    def artifacts(self):
        paths = ["run_all.py", "README.md", "family_synthesis.py", "METHOD-FREEZE.md", "compiler-seal.json", "fresh/SELECTION-COMMIT.json",
                 "fresh/verify_native.py", "controls.py", "reference_model.py", "verify_family.py", "test_verifier.py",
                 "exhaustive_controls.py", "baseline_costs.py", "stronger_baselines.py", "stronger-baselines.json",
                 "fresh/native-verification.json", "compilation-results.json", "replay-family-verification.json",
                 "exhaustive-results.json", "baseline-costs.json", "request/Q128-request-03.md",
                 "prior/prior-art-assessment.md", "prior/provenance.json"]
        paths += ["fresh/" + name for name in FRESH_HASHES]
        paths += [directory + "/" + stem + ".json" for directory, stem in self.source_paths()]
        paths += ["certificates/" + stem + ".json" for _, stem in self.source_paths()]
        if self.args.render or self.args.browser:
            paths += ["render_figures.py", "figure-data.json", "Q128-03-figures.html", "reader-ui-verification.json", "key-rendering-verification.json", "reader.js", "verify_reader.js"]
            paths += ["figures/" + stem + suffix for stem in self.rendered_figure_stems for suffix in (".svg", ".png")]
        if self.args.browser:
            paths += ["verify_gallery.py", "browser-ui-verification.json"]
        return [file_record(ROOT / path) for path in sorted(set(paths))]

    def execute(self):
        try:
            self.run("frozen_input_integrity_before", self.integrity)
            self.run("native_source_regeneration", self.regenerate_native)
            self.run("independent_native_verification", self.native_verification)
            self.run("generate_ten_control_sources", self.controls)
            self.run("compile_twelve_certificates", self.compile_certificates)
            self.run("independently_verify_twelve_certificates", self.verify_certificates)
            self.run("semantic_and_tampering_tests", self.tests)
            self.run("exhaustive_three_boolean_coordinate_relations", self.exhaustive)
            self.run("five_reader_cost_protocols", self.baseline_costs)
            self.run("characteristic_vector_and_native_law_baselines", self.stronger_baselines)
            if self.args.render or self.args.browser:
                self.run("render_and_actual_javascript_reader", self.render)
            else:
                self.skip("render_and_actual_javascript_reader", "Not requested; use --render. Requires Inkscape and Node.")
            if self.args.browser:
                self.run("actual_browser_dom", self.browser)
            else:
                self.skip("actual_browser_dom", "Not requested; use --browser. Requires Slicer with QtWebEngine and Qt platform plugins.")
            self.run("frozen_input_integrity_after", self.integrity)
            self.report["artifacts"] = self.artifacts()
            self.report["status"] = "passed"
            returncode = 0
        except (Exception, KeyboardInterrupt) as error:
            self.report["status"] = "failed"
            self.report["failure"] = {"type": type(error).__name__, "message": str(error)}
            returncode = 1
        self.report["finished_utc"] = utc_now()
        self.report["elapsed_seconds"] = round(time.monotonic() - self.started, 6)
        self.report["gate_counts"] = {status: sum(gate["status"] == status for gate in self.report["gates"])
                                      for status in ("passed", "failed", "skipped")}
        self.save()
        print(json.dumps({"status": self.report["status"], "gates": self.report["gate_counts"],
                          "report": str(ROOT / "replay-results.json")}, indent=2), flush=True)
        return returncode


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true", help="Regenerate all SVG/PNG figures and HTML; execute reader.js with Node.")
    parser.add_argument("--browser", action="store_true", help="Also test actual browser DOM events with Slicer QtWebEngine; implies --render.")
    parser.add_argument("--node", help="Node executable for --render; defaults to CODEX_PRIMARY_RUNTIME_NODE, then PATH.")
    parser.add_argument("--slicer", default="/opt/slicer/5.12.4/Slicer", help="Slicer executable for --browser.")
    parser.add_argument("--qt-platform-plugins", default="/usr/lib/x86_64-linux-gnu/qt5/plugins",
                        help="Installed Qt platform-plugin directory for --browser.")
    return Replay(parser.parse_args(argv)).execute()


if __name__ == "__main__":
    raise SystemExit(main())
