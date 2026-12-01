#!/usr/bin/env python3
"""Compile every checked fixture into a self-contained offline HTML explorer.

Run ``python3 compiler.py`` from any directory. The compiler discovers sorted
fixtures/*.json beside this file, requires matching reports/*.json, verifies
each report using the standalone checker, and writes explorer.html beside this
file. The executable explorer.js text is embedded unchanged.
"""

import json
from pathlib import Path
import re
import sys

from checker import read_json, verify


STYLE = """
:root { color-scheme: light; --ink: #21382a; --muted: #5c6d61; --paper: #f1f3eb; --line: #d7dfd1; --accent: #146a59; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 15px/1.55 system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
main { max-width: 1420px; padding: 46px 38px 70px; margin: auto; }
.hero { padding: 8px 0 25px; }
.eyebrow { color: var(--accent); font-size: 12px; font-weight: 750; letter-spacing: .14em; }
h1 { font-family: Georgia, "Times New Roman", serif; font-size: clamp(34px, 4vw, 57px); font-weight: 500; letter-spacing: -.035em; line-height: 1.1; margin: 13px 0 16px; }
h2 { font-size: 19px; font-weight: 680; margin: 0 0 18px; letter-spacing: -.02em; }
h3 { font-size: 18px; margin: 5px 0 12px; }
p { margin: 10px 0 16px; }
.subtitle { font-size: 18px; color: #4b6454; }
.scope { max-width: 1060px; color: var(--muted); border-left: 3px solid #b9ccba; padding-left: 15px; font-size: 13px; }
.controls { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px; padding: 22px; background: #e4ebde; border: 1px solid #d1dccb; border-radius: 15px; margin: 0 0 24px; }
.control { display: flex; flex-direction: column; gap: 8px; min-width: 0; max-width: 100%; }
.control > span { font-size: 12px; font-weight: 700; color: #405c48; letter-spacing: .02em; }
select, button { font: inherit; border: 1px solid #c1d0bd; border-radius: 8px; background: #fffef9; color: var(--ink); padding: 11px 12px; max-width: 100%; }
select { width: 100%; min-width: 0; }
select:focus-visible, button:focus-visible { outline: 3px solid #9fbdb0; outline-offset: 3px; }
button { cursor: pointer; background: var(--accent); color: white; border-color: var(--accent); font-weight: 650; }
button:disabled, select:disabled { opacity: .55; cursor: default; }
.panel { background: #fffef9; border: 1px solid var(--line); border-radius: 15px; padding: 25px 27px; margin-bottom: 24px; min-width: 0; }
.grid { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); gap: 24px; align-items: start; }
.inline-controls { display: flex; align-items: end; gap: 14px; margin: 0 0 20px; }
.inline-controls .control { flex: 1; }
.muted { font-size: 12px; color: var(--muted); }
.hash { font: 11px/1.6 ui-monospace, SFMono-Regular, Consolas, monospace; overflow-wrap: anywhere; color: var(--muted); }
.notice { background: #f7edda; border-left: 3px solid #ba8b45; padding: 10px 13px; font-size: 13px; }
.checked-label { display: inline-block; padding: 7px 11px; border-radius: 6px; background: #edf0e9; color: #58685b; font-size: 12px; }
.table-scroll { overflow-x: auto; margin-top: 15px; }
table { border-collapse: collapse; font-size: 12px; width: 100%; text-align: left; }
th { color: #647366; font-size: 10px; text-transform: uppercase; letter-spacing: .06em; font-weight: 750; padding: 10px 9px; border-bottom: 1px solid #cad7c6; }
td { padding: 11px 9px; border-bottom: 1px solid #e5e9df; vertical-align: top; overflow-wrap: anywhere; }
tbody tr:last-child td { border-bottom: 0; }
tbody tr:nth-child(even) { background: #f8f9f3; }
.plot { display: block; width: 100%; max-height: 430px; margin: 20px 0 15px; }
.plot circle[role="button"] { cursor: pointer; }
.plot circle[role="button"]:focus-visible { stroke: #b56b37; stroke-width: 5; outline: none; }
#q83-cost-axis { max-width: 400px; }
@media (max-width: 950px) { .controls { grid-template-columns: repeat(2, minmax(0, 1fr)); } .grid { grid-template-columns: 1fr; gap: 0; } }
@media (max-width: 580px) { main { padding: 24px 14px 36px; } .panel { padding: 19px 16px; } .controls { grid-template-columns: 1fr; gap: 12px; padding: 16px; } .inline-controls { align-items: stretch; flex-direction: column; } }
@media print { body { background: white; } main { max-width: none; padding: 0; } .panel { break-inside: avoid; } button { display: none; } }
"""


def compile_explorer(root: Path) -> Path:
    fixtures = sorted((root / "fixtures").glob("*.json"))
    reports = {path.name: path for path in sorted((root / "reports").glob("*.json"))}
    if not fixtures:
        raise ValueError("no JSON fixtures found")
    fixture_names = {path.name for path in fixtures}
    if fixture_names != set(reports):
        raise ValueError(f"fixture/report inventories differ; missing={sorted(fixture_names - set(reports))}, extra={sorted(set(reports) - fixture_names)}")
    entries = []
    for path in fixtures:
        document, report = read_json(path), read_json(reports[path.name])
        verify(document, report)
        entries.append({"file": path.name, "document": document, "report": report})
    source = (root / "explorer.js").read_bytes().decode("utf-8")
    if re.search(r"</script\b", source, re.IGNORECASE):
        raise ValueError("explorer.js has an HTML script terminator and cannot be embedded unchanged")
    bundle = {"schema": "q83.explorer/1", "entries": entries}
    data = json.dumps(bundle, separators=(",", ":"), ensure_ascii=True)
    data = data.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e").replace("/", "\\/")
    boot = """\ntry {
    const bundle = Q83Explorer.parseJSON(document.getElementById("q83-data").textContent);
    Q83Explorer.mount(bundle, document);
} catch (error) {
    document.getElementById("q83-root").textContent = "Explorer validation failed: " + error.message;
    throw error;
}
"""
    html = (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>Q83 — Exact fragment explorer</title>\n<style>' + STYLE + '</style>\n</head>\n'
        '<body>\n<main id="q83-root"></main>\n'
        '<noscript>This offline explorer requires JavaScript with BigInt support.</noscript>\n'
        '<script id="q83-data" type="application/json">' + data + '</script>\n'
        '<script id="q83-code">' + source + '</script>\n'
        '<script id="q83-boot">' + boot + '</script>\n</body>\n</html>\n'
    )
    allowed_namespace = "http://www.w3.org/2000/svg"
    if re.search(r"(?:https?|ftp)://", html.replace(allowed_namespace, ""), re.IGNORECASE):
        raise ValueError("offline output includes an external URL")
    output = root / "explorer.html"
    output.write_bytes(html.encode("utf-8"))
    return output


def main() -> int:
    try:
        output = compile_explorer(Path(__file__).resolve().parent)
        print(json.dumps({"written": str(output), "offline": True}, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        print(json.dumps({"compiled": False, "error": str(error)}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
