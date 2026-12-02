#!/usr/bin/env python3
"""Static source checks, with explicit limits: this is not a proof of behavior."""
import ast
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EXCLUDED = frozenset(("receipts", "replay", "holdout", "__pycache__"))


def package_files(suffix):
    return [path for path in sorted(ROOT.rglob("*")) if path.is_file() and path.suffix == suffix
            and not any(part in EXCLUDED for part in path.relative_to(ROOT).parts[:-1])]


def fixture_names():
    result = set()
    for path in sorted((ROOT / "data").glob("*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        if type(value) is dict and value.get("schema") == "q92.world/1":
            result.update(case["id"] for case in value["cases"] if type(case.get("id")) is str)
    return result


def audit_python(path, fixtures):
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text, filename=path.name)
    core = path.name in ("checker.py", "engine.py")
    counts = {"assert_statements": 0, "float_or_complex_constants": 0,
              "relative_imports": 0, "nonstdlib_imports": 0, "sibling_imports": 0,
              "dynamic_import_calls": 0, "world_or_fixture_literals": 0}
    imports, issues = set(), []
    siblings = {p.stem for p in ROOT.glob("*.py")}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            counts["assert_statements"] += 1
        if isinstance(node, ast.Constant):
            if type(node.value) in (float, complex):
                counts["float_or_complex_constants"] += 1
            if core and type(node.value) is str:
                if node.value in fixtures or re.search(r"\bworld[\s_-]*[0-9]+\b", node.value, re.IGNORECASE):
                    counts["world_or_fixture_literals"] += 1
                    issues.append({"line": node.lineno, "problem": "world or benchmark case literal", "value": node.value})
        names = []
        if isinstance(node, ast.Import):
            names = [alias.name.split(".")[0] for alias in node.names]
        if isinstance(node, ast.ImportFrom):
            if node.level:
                counts["relative_imports"] += 1
            if node.module:
                names = [node.module.split(".")[0]]
        for name in names:
            imports.add(name)
            if name not in sys.stdlib_module_names and name != "__future__":
                counts["nonstdlib_imports"] += 1
            if name in siblings:
                counts["sibling_imports"] += 1
        if isinstance(node, ast.Call):
            dynamic = isinstance(node.func, ast.Name) and node.func.id == "__import__"
            dynamic = dynamic or (isinstance(node.func, ast.Attribute) and node.func.attr == "import_module")
            if dynamic:
                counts["dynamic_import_calls"] += 1
                issues.append({"line": node.lineno, "problem": "dynamic import requires separate review"})
    return {"file": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(text.encode()).hexdigest(),
            "core": core, "imports": sorted(imports), "counts": counts,
            "issues": issues, "passed": not any(counts.values())}


class SourceHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.attributes = []
        self.scripts = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        self.attributes.extend((tag, key, value or "") for key, value in attrs)
        if tag == "script":
            values = dict(attrs)
            self.current = values.get("id", "unnamed")
            self.scripts.setdefault(self.current, [])

    def handle_endtag(self, tag):
        if tag == "script":
            self.current = None

    def handle_data(self, data):
        if self.current is not None:
            self.scripts[self.current].append(data)


def audit_html():
    path = ROOT / "explorer.html"
    source = path.read_text(encoding="utf-8")
    parsed = SourceHTML()
    parsed.feed(source)
    core = "".join(parsed.scripts.get("exact-core", []))
    problems = []
    urls = re.findall(r"(?:https?|wss?|ftp)://[^\s\"'<>]+", source, re.IGNORECASE)
    external = sorted(set(url for url in urls if url != "http://www.w3.org/2000/svg"))
    if external:
        problems.append("external URLs")
    # A single-file explorer has no source attributes, imports, CSS imports, or network APIs.
    sources = [(tag, key, value) for tag, key, value in parsed.attributes
               if key.lower() in ("src", "srcset") and value]
    remote_attributes = [(tag, key, value) for tag, key, value in parsed.attributes
                         if key.lower() in ("href", "action", "poster", "data")
                         and re.match(r"(?:[A-Za-z][A-Za-z0-9+.-]*:|//)", value)]
    network = re.findall(r"\b(?:fetch\s*\(|XMLHttpRequest\b|WebSocket\b|EventSource\b|sendBeacon\s*\(|importScripts\s*\(|import\s*\()", source)
    css_imports = re.findall(r"@import\b|url\s*\(\s*[\"']?(?:https?:|//)", source, re.IGNORECASE)
    if sources or remote_attributes or network or css_imports:
        problems.append("external resources or network entry points")
    if not core:
        problems.append("missing exact-core script")
    conversions = re.findall(r"\b(?:Number\s*\(|parseFloat\s*\(|parseInt\s*\(|Math\s*\.)", core)
    number_members = re.findall(r"\bNumber\.([A-Za-z_$][\w$]*)", core)
    forbidden_members = [name for name in number_members if name != "isSafeInteger"]
    if conversions or forbidden_members:
        problems.append("approximate numeric conversion or arithmetic in exact core")
    bigints = re.findall(r"\b[0-9]+n\b", core)
    if not bigints or "BigInt(" not in core:
        problems.append("exact core lacks BigInt scalar arithmetic")
    return {"file": "explorer.html", "sha256": hashlib.sha256(source.encode()).hexdigest(),
            "external_non_svg_urls": external, "source_attribute_count": len(sources),
            "remote_attribute_count": len(remote_attributes), "network_entry_point_count": len(network),
            "css_import_count": len(css_imports), "exact_core_bigint_literals": len(bigints),
            "exact_core_number_conversions": len(conversions),
            "exact_core_number_members": number_members, "issues": problems, "passed": not problems,
            "scope": "Static checks plus Node agreement; safe integer guards and finite label indices are permitted. This is not a JavaScript semantic proof."}


def main():
    sys.set_int_max_str_digits(0)
    try:
        fixtures = fixture_names()
        python = [audit_python(path, fixtures) for path in package_files(".py")]
        html = audit_html()
        totals = {key: sum(item["counts"][key] for item in python) for key in python[0]["counts"]}
        missing = sorted({"checker.py", "engine.py"} - {item["file"] for item in python})
        passed = not missing and all(item["passed"] for item in python) and html["passed"]
        result = {"schema": "q92.source-audit/1", "status": "passed" if passed else "failed",
                  "passed": passed, "python_file_count": len(python), "known_fixture_id_count": len(fixtures),
                  "missing_core_files": missing, "python_totals": totals, "python": python, "html": html}
    except (OSError, ValueError, TypeError, KeyError, IndexError, SyntaxError) as exc:
        result = {"schema": "q92.source-audit/1", "status": "error", "passed": False, "error": str(exc)}
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
