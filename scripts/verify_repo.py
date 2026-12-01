#!/usr/bin/env python3
"""Repository-wide verification suite for Diagrammatic Maximalism.

Checks:
  1. Live Markdown relative links, GitHub-style heading anchors, and forbidden
     local/sandbox URI schemes (file://, sandbox:).
  2. Research-frontier invariants (all open requests indexed; pending inbox clean).
  3. Built-in self-tests for every runnable solver in tools/ and the full
     unittest suite for tools/refinement_diagrams/.
  4. Documented CLI examples in tools/README.md.
  5. JavaScript syntax and mathematical exactness of docs/domain-problems/mixing/index.html.
  6. Byte-for-byte reproducibility of guide/figures/*.svg from generate_figures.py.

Usage:
  python3 scripts/verify_repo.py                  # Run all checks
  python3 scripts/verify_repo.py --fast           # Skip slower exhaustive tool suites
  python3 scripts/verify_repo.py --strict-pending # Fail on unreviewed pending responses
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def github_slug(heading: str) -> str:
    """Approximate GitHub Flavored Markdown heading anchor generation."""
    text = heading.strip()
    # Remove inline markdown links [label](url) -> label
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    # Remove formatting characters (` * _ ~)
    text = re.sub(r"[`*_~]", "", text)
    text = text.lower()
    out: list[str] = []
    for ch in text:
        if ch == " " or ch == "-":
            out.append("-")
        elif ch.isalnum() or unicodedata.category(ch).startswith(("L", "N")):
            out.append(ch)
        # Punctuation (including ·, :, ., /, ?, etc.) is dropped.
    return "".join(out)


def extract_anchors(md_path: Path) -> set[str]:
    text = md_path.read_text(encoding="utf-8", errors="replace")
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    for line in text.splitlines():
        if re.match(r"^\s*(`{3,}|~{3,})", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if m:
            base = github_slug(m.group(1))
            if base in counts:
                counts[base] += 1
                anchors.add(f"{base}-{counts[base]}")
            else:
                counts[base] = 0
                anchors.add(base)
    return anchors


def strip_fenced_code(text: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if re.match(r"^\s*(`{3,}|~{3,})", line):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def check_links() -> list[str]:
    errors: list[str] = []
    pending_dir = (ROOT / "docs" / "research" / "responses" / "pending").resolve()
    live_md: list[Path] = [ROOT / "README.md", ROOT / "archive" / "README.md"]
    for subdir in ("docs", "tools", "guide"):
        base = ROOT / subdir
        if base.exists():
            for md in sorted(base.rglob("*.md")):
                # Preserve unreviewed researcher submissions unchanged; only lint pending/README.md.
                if md.resolve().parent == pending_dir and md.name != "README.md":
                    continue
                live_md.append(md)

    anchor_cache: dict[Path, set[str]] = {}

    def get_anchors(path: Path) -> set[str]:
        resolved = path.resolve()
        if resolved not in anchor_cache:
            anchor_cache[resolved] = extract_anchors(resolved)
        return anchor_cache[resolved]

    link_re = re.compile(r"!?\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    checked = 0

    for md_path in sorted(set(live_md)):
        rel_src = md_path.relative_to(ROOT)
        text = strip_fenced_code(md_path.read_text(encoding="utf-8", errors="replace"))
        for m in link_re.finditer(text):
            target = m.group(2)
            checked += 1
            if target.startswith(("file://", "sandbox:")):
                errors.append(f"{rel_src}: forbidden URI scheme in link ({target})")
                continue
            if target.startswith(("http://", "https://", "mailto:")):
                continue

            if "#" in target:
                file_part, anchor_part = target.split("#", 1)
            else:
                file_part, anchor_part = target, ""

            if file_part:
                resolved = (md_path.parent / file_part).resolve()
                if not resolved.exists():
                    errors.append(f"{rel_src}: broken relative link -> {target}")
                    continue
            else:
                resolved = md_path.resolve()

            if anchor_part and resolved.is_file() and resolved.suffix.lower() == ".md":
                # Allow GitHub line anchors like #L123
                if re.match(r"^L\d+(-L\d+)?$", anchor_part):
                    continue
                anchors = get_anchors(resolved)
                if anchor_part not in anchors:
                    errors.append(
                        f"{rel_src}: broken anchor #{anchor_part} in {resolved.relative_to(ROOT)}"
                    )

    print(f"[links] Checked {checked} links across {len(set(live_md))} live Markdown files.")
    return errors


def check_research_invariants(strict_pending: bool) -> list[str]:
    errors: list[str] = []
    open_dir = ROOT / "docs" / "research" / "open"
    index_path = ROOT / "docs" / "research" / "README.md"
    index_text = index_path.read_text(encoding="utf-8")

    open_files = sorted(p.name for p in open_dir.glob("*.md"))
    gh_pin_re = re.compile(
        r"https://github\.com/AHartNtkn/DiagramaticMaximaliism/(blob|tree)/([0-9a-f]+)/([^)#\s]+)"
    )
    link_re = re.compile(r"!?\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    pinned_checked = 0

    for name in open_files:
        if f"open/{name}" not in index_text:
            errors.append(f"docs/research/README.md does not index open request open/{name}")
        req_text = strip_fenced_code((open_dir / name).read_text(encoding="utf-8"))
        for m in link_re.finditer(req_text):
            target = m.group(2)
            if not target.startswith(("http://", "https://", "mailto:", "#")):
                errors.append(
                    f"docs/research/open/{name}: relative link not allowed in standalone request ({target})"
                )
        for m in gh_pin_re.finditer(req_text):
            rev, path = m.group(2), m.group(3)
            pinned_checked += 1
            res = run_cmd(["git", "cat-file", "-e", f"{rev}:{path}"])
            if res.returncode != 0:
                errors.append(
                    f"docs/research/open/{name}: commit-pinned GitHub target not found in git ({rev}:{path})"
                )

    pending_dir = ROOT / "docs" / "research" / "responses" / "pending"
    pending_extra = sorted(p.name for p in pending_dir.iterdir() if p.name != "README.md")
    if pending_extra and strict_pending:
        errors.append(
            f"Unreviewed files in docs/research/responses/pending/: {', '.join(pending_extra)}"
        )

    pending_note = f" ({', '.join(pending_extra)})" if pending_extra else ""
    print(
        f"[research] Verified {len(open_files)} standalone open requests ({pinned_checked} commit-pinned links); "
        f"pending inbox has {len(pending_extra)} unreviewed item(s){pending_note}."
    )
    return errors


def run_cmd(cmd: list[str], cwd: Path = ROOT, stdin_text: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        input=stdin_text,
        text=True,
        capture_output=True,
        check=False,
    )


def check_tools(fast: bool) -> list[str]:
    errors: list[str] = []
    py = sys.executable

    tool_tests: list[tuple[str, list[str]]] = [
        ("finite_measurements", [py, "tools/finite_measurements.py", "--self-test"]),
        ("boolean_pin_conflicts", [py, "tools/boolean_pin_conflicts.py", "--self-test"]),
        ("singleton_wires", [py, "tools/singleton_wires.py", "--self-test"]),
        ("structure_discovery", [py, "tools/structure_discovery.py", "--self-test"]),
    ]
    if not fast:
        tool_tests.append(("unary_wires", [py, "tools/unary_wires.py", "--self-test"]))

    for name, cmd in tool_tests:
        res = run_cmd(cmd)
        if res.returncode != 0:
            errors.append(f"Tool self-test failed ({name}):\n{res.stdout}\n{res.stderr}")
        else:
            print(f"[tools] {name} --self-test passed.")

    # Full unittest suite for tools/refinement_diagrams
    rd_cmd = [py, "-m", "unittest", "discover", "-s", "tools/refinement_diagrams"]
    res = run_cmd(rd_cmd)
    if res.returncode != 0:
        errors.append(f"tools/refinement_diagrams unittest failed:\n{res.stdout}\n{res.stderr}")
    else:
        summary_line = [ln for ln in res.stderr.splitlines() if ln.startswith("Ran ")]
        print(f"[tools] refinement_diagrams unittest passed ({summary_line[0] if summary_line else 'OK'}).")

    # tools/substrate_synthesizer (Q55 Round 02 promoted synthesizer)
    ss_dir = ROOT / "tools" / "substrate_synthesizer"
    r_freeze = run_cmd([py, "freeze.py", "verify", "freeze.json"], cwd=ss_dir)
    if r_freeze.returncode != 0:
        errors.append(f"tools/substrate_synthesizer freeze verification failed:\n{r_freeze.stdout}\n{r_freeze.stderr}")
    else:
        print("[tools] substrate_synthesizer freeze.json verified (38 frozen files).")

    if not fast:
        ss_cmd = [py, "-m", "unittest", "discover", "-s", "."]
        res = run_cmd(ss_cmd, cwd=ss_dir)
        if res.returncode != 0:
            errors.append(f"tools/substrate_synthesizer unittest failed:\n{res.stdout}\n{res.stderr}")
        else:
            summary_line = [ln for ln in res.stderr.splitlines() if ln.startswith("Ran ")]
            print(f"[tools] substrate_synthesizer unittest passed ({summary_line[0] if summary_line else 'OK'}).")
    else:
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td) / "loop5_out"
            r1 = run_cmd([py, "synth.py", "inputs/loop5.json", str(out_dir)], cwd=ss_dir)
            r2 = run_cmd([py, "-I", "checker.py", "inputs/loop5.json", str(out_dir / "bundle.json"), "observations.json"], cwd=ss_dir) if r1.returncode == 0 else r1
            if r1.returncode != 0 or r2.returncode != 0:
                errors.append(f"tools/substrate_synthesizer smoke failed:\n{r1.stderr}\n{r2.stderr}")
            else:
                print("[tools] substrate_synthesizer loop5 synth + isolated -I checker smoke passed.")

    # Smoke-test documented CLI examples (expect exit 0 + valid JSON output)
    cli_smokes: list[tuple[str, list[str], str | None]] = [
        ("finite_measurements hom", [py, "tools/finite_measurements.py", "hom", "tools/examples/bit.json", "tools/examples/bit_pair.json"], None),
        ("finite_measurements diagram", [py, "tools/finite_measurements.py", "diagram", "tools/examples/bit.json", "tools/examples/bit_pair.json", "tools/examples/bit_sum.json"], None),
        ("finite_measurements check", [py, "tools/finite_measurements.py", "check", "tools/examples/bit.json", "tools/examples/bit_pair.json", "tools/examples/bit_sum.json", "tools/examples/odd_labels.json"], None),
        ("finite_measurements search", [py, "tools/finite_measurements.py", "search", "tools/examples/bit.json", "2", "--max-power", "2"], None),
        ("finite_measurements plane", [py, "tools/finite_measurements.py", "plane", "--q", "2", "--with-homs"], None),
        ("boolean_pin_conflicts equality", [py, "tools/boolean_pin_conflicts.py", "--example", "equality"], None),
        ("boolean_pin_conflicts OR_negative", [py, "tools/boolean_pin_conflicts.py", "--example", "OR_negative", "--pump", "3"], None),
        ("unary_wires verify", [py, "tools/unary_wires.py", "verify", "tools/examples/flip.json"], None),
        ("unary_wires minimize", [py, "tools/unary_wires.py", "minimize", "tools/examples/flip.json"], None),
        (
            "singleton_wires stdin",
            [py, "tools/singleton_wires.py", "-"],
            '{"signature":{"red":[1,1],"blue":[1,1]},"models":[{"red":true,"blue":false},{"red":false,"blue":true}]}',
        ),
        ("structure_discovery edit-cuts", [py, "tools/structure_discovery.py", "edit-cuts", "tools/examples/square_edits.json"], None),
        ("structure_discovery concepts", [py, "tools/structure_discovery.py", "concepts", "tools/examples/sierpinski_topology.json"], None),
        ("structure_discovery congruence", [py, "tools/structure_discovery.py", "congruence", "tools/examples/z4_ring.json"], None),
        ("structure_discovery symmetries", [py, "tools/structure_discovery.py", "symmetries", "tools/examples/z6_ring.json"], None),
        ("structure_discovery petri-regions", [py, "tools/structure_discovery.py", "petri-regions", "tools/examples/diamond_transitions.json"], None),
        ("dm doctor", [py, "tools/dm.py", "doctor"], None),
        ("dm list --json", [py, "tools/dm.py", "list", "--json"], None),
        ("dm pipeline q59 transfer_05", [py, "tools/dm.py", "pipeline", "tools/substrate_synthesizer/inputs/transfer_05.json", "--engine", "q59"], None),
    ]
    for label, cmd, stdin_text in cli_smokes:
        res = run_cmd(cmd, stdin_text=stdin_text)
        if res.returncode != 0:
            errors.append(f"CLI smoke failed ({label}): exit {res.returncode}\n{res.stderr}")
            continue
        try:
            json.loads(res.stdout)
        except json.JSONDecodeError as exc:
            errors.append(f"CLI smoke ({label}) did not return valid JSON: {exc}")
    print(f"[tools] Verified {len(cli_smokes)} documented CLI example commands.")

    tk_res = run_cmd([py, "-m", "unittest", "tools/test_toolkit.py"])
    if tk_res.returncode != 0:
        errors.append(f"tools/test_toolkit.py failed:\n{tk_res.stdout}\n{tk_res.stderr}")
    else:
        summary_line = [ln for ln in tk_res.stderr.splitlines() if ln.startswith("Ran ")]
        print(f"[tools] Unified toolkit integration tests passed ({summary_line[0] if summary_line else 'OK'}).")
    return errors


def check_mixing_html() -> list[str]:
    errors: list[str] = []
    if shutil.which("node") is None:
        print("[mixing] Node.js not found; skipping mixing/index.html JS tests.")
        return errors

    html_path = ROOT / "docs" / "domain-problems" / "mixing" / "index.html"
    html = html_path.read_text(encoding="utf-8")
    scripts = re.findall(r"<script>([\s\S]*?)</script>", html)
    if len(scripts) < 2:
        return ["docs/domain-problems/mixing/index.html: expected 2 <script> blocks"]

    test_js = r"""
const assert = require("assert");
const vm = require("vm");
const fs = require("fs");

const html = fs.readFileSync(process.argv[1], "utf8");
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
// Syntax check both script blocks
for (let i = 0; i < scripts.length; i++) {
  new vm.Script(scripts[i], { filename: `mixing-script-${i}.js` });
}

// Execute math core block in an isolated context
const ctx = {};
vm.runInNewContext(scripts[0] + "\nthis.api = { buildOrbit, hull, mixture, samePoint, separates, certificate };", ctx);
const { buildOrbit, hull, mixture, samePoint, separates, certificate } = ctx.api;

// 1. Default C4 rotations of [3, 1]
const c4 = [[1,0,0,1],[0,-1,1,0],[-1,0,0,-1],[0,1,-1,0]];
const pts = buildOrbit(c4, [3, 1]);
assert.strictEqual(pts.length, 4);
assert.strictEqual(hull(pts).length, 4);

// Two distinct witnesses for origin (0,0,1)
assert.ok(samePoint(mixture(pts, [1n, 0n, 0n, 1n]), [0n, 0n, 1n]));
assert.ok(samePoint(mixture(pts, [0n, 1n, 1n, 0n]), [0n, 0n, 1n]));

// Exact separating direction for (4,0,1)
assert.ok(separates(pts, [4n, 0n, 1n], [1n, 0n]));
const sepCert = certificate(pts, [4n, 0n, 1n]);
assert.ok(sepCert.normal && separates(pts, [4n, 0n, 1n], sepCert.normal));

// 40-digit exact rational target inside hull
const bigD = 10n ** 39n;
const bigTarget = [bigD, bigD, bigD]; // (1, 1)
const inCert = certificate(pts, bigTarget);
assert.ok(inCert.weights && samePoint(mixture(pts, inCert.weights), bigTarget));

// 2. Segment orbit {I, -I}
const segPts = buildOrbit([[1,0,0,1],[-1,0,0,-1]], [3, 1]);
assert.strictEqual(segPts.length, 2);
assert.ok(certificate(segPts, [0n, 0n, 1n]).weights);
assert.ok(certificate(segPts, [6n, 2n, 1n]).normal);

// 3. Singleton orbit {I}
const singlePts = buildOrbit([[1,0,0,1]], [3, 1]);
assert.strictEqual(singlePts.length, 1);
assert.ok(certificate(singlePts, [3n, 1n, 1n]).weights);
assert.ok(certificate(singlePts, [3n, 2n, 1n]).normal);

// 4. Reject non-group / non-unimodular inputs
assert.throws(() => buildOrbit([[0,-1,1,0]], [1, 0]));
assert.throws(() => buildOrbit([[1,0,0,1],[2,0,0,1]], [1, 0]));
console.log("mixing-js-ok");
"""
    res = run_cmd(["node", "-e", test_js, str(html_path)])
    if res.returncode != 0 or "mixing-js-ok" not in res.stdout:
        errors.append(f"mixing/index.html JS test failed:\n{res.stdout}\n{res.stderr}")
    else:
        print("[mixing] Verified JS syntax and exact geometric certificates in mixing/index.html.")
    return errors


def check_guide_figures() -> list[str]:
    errors: list[str] = []
    fig_dir = ROOT / "guide" / "figures"
    script = fig_dir / "generate_figures.py"
    if not script.exists():
        return errors

    expected: dict[str, str] = {}
    for svg in sorted(fig_dir.glob("*.svg")):
        expected[svg.name] = hashlib.sha256(svg.read_bytes()).hexdigest()

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        tmp_script = tmp_dir / "generate_figures.py"
        shutil.copy2(script, tmp_script)
        res = run_cmd([sys.executable, str(tmp_script)], cwd=tmp_dir)
        if res.returncode != 0:
            return [f"guide/figures/generate_figures.py failed:\n{res.stderr}"]
        generated = {
            svg.name: hashlib.sha256(svg.read_bytes()).hexdigest()
            for svg in sorted(tmp_dir.glob("*.svg"))
        }

    if set(expected) != set(generated):
        errors.append(
            f"Guide SVG file list mismatch: committed={sorted(expected)} vs generated={sorted(generated)}"
        )
    else:
        for name, digest in expected.items():
            if generated[name] != digest:
                errors.append(f"guide/figures/{name} is out of sync with generate_figures.py")
    if not errors:
        print(f"[guide] Verified all {len(expected)} SVG figures match generate_figures.py byte-for-byte.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Diagrammatic Maximalism repository integrity.")
    parser.add_argument("--fast", action="store_true", help="Skip slower exhaustive tool self-tests.")
    parser.add_argument(
        "--strict-pending",
        action="store_true",
        help="Fail if unreviewed files exist in docs/research/responses/pending/.",
    )
    args = parser.parse_args()

    all_errors: list[str] = []
    all_errors.extend(check_links())
    all_errors.extend(check_research_invariants(args.strict_pending))
    all_errors.extend(check_tools(args.fast))
    all_errors.extend(check_mixing_html())
    all_errors.extend(check_guide_figures())

    if all_errors:
        print("\nVERIFICATION FAILED:", file=sys.stderr)
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("\nALL REPOSITORY CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
