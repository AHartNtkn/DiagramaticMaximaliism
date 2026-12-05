#!/usr/bin/env python3
"""Build the self-contained reader and a portable, checksummed Q184-02 archive."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import zipfile


ROOT = Path(__file__).resolve().parent
MANIFEST = "PACKAGE-MANIFEST.json"


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def inline(text: str) -> str:
    text = escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)


def answers_html(markdown: str) -> str:
    """Render the headings, paragraphs, lists and tables used in ANSWERS.md."""
    lines = markdown.splitlines()
    blocks: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            level = min(len(heading.group(1)) + 1, 6)
            blocks.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
            i += 1
        elif line.startswith("|"):
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            blocks.append('<div class="table-scroll"><table>')
            for row_index, cells in enumerate(rows):
                tag = "th" if row_index == 0 else "td"
                blocks.append("<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in cells) + "</tr>")
            blocks.append("</table></div>")
        elif line.startswith("- "):
            blocks.append("<ul>")
            while i < len(lines) and lines[i].strip().startswith("- "):
                blocks.append("<li>" + inline(lines[i].strip()[2:]) + "</li>")
                i += 1
            blocks.append("</ul>")
        else:
            paragraph = [line]
            i += 1
            while i < len(lines) and lines[i].strip():
                if re.match(r"^(?:#{1,6}\s|\||-\s)", lines[i].strip()):
                    break
                paragraph.append(lines[i].strip())
                i += 1
            blocks.append("<p>" + inline(" ".join(paragraph)) + "</p>")
    return "\n".join(blocks)


class ReaderCheck(HTMLParser):
    def __init__(self):
        super().__init__()
        self.svg_count = 0
        self.details_count = 0
        self.open_details = 0
        self.external_assets: list[str] = []
        self.scripts = 0

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "svg":
            self.svg_count += 1
        if tag == "details":
            self.details_count += 1
            self.open_details += int("open" in values)
        if tag == "script":
            self.scripts += 1
        for key in ("src", "href"):
            if key in values and values[key] and not values[key].startswith("#"):
                self.external_assets.append(values[key])


def build_reader() -> dict:
    source = (ROOT / "designer" / "READER.html").read_text()
    answer = (ROOT / "designer" / "ANSWERS.md").read_text()
    assert source.count("</body>") == 1
    intro = """<header class="delivery-header">
<h1>Q184-02 · Discoveries and reader worksheets</h1>
<p>Six figures, their meanings, and the tasks appear before the selected native answers.
Read the worksheets first. The answer section is collapsed at the end and works offline.</p>
<p><a href="#native-answers">Go to the answer section</a></p>
</header>"""
    extra_style = """<style>
.delivery-header{padding:10px 0 24px;border-bottom:2px solid #d8e0e5;margin-bottom:28px}
.table-scroll{overflow-x:auto}code{overflow-wrap:anywhere}
details{border:1px solid #b9cbd6;border-radius:8px;padding:18px;margin:48px 0}
summary{cursor:pointer;font-size:20px;font-weight:bold}
details p{overflow-wrap:anywhere}details h2{margin-top:24px}
@media(max-width:600px){body{padding:0 14px;margin:20px auto}th,td{padding:6px}}
</style>"""
    title = "<title>Q184-02 · Figures, tasks and native answers</title>"
    result = re.sub(r"<title>.*?</title>", title, source, count=1, flags=re.S)
    result = result.replace("</head>", extra_style + "</head>", 1)
    result = result.replace("<body>", "<body>" + intro, 1)
    result = result.replace("</body>", '<details id="native-answers"><summary>Show native answers, proofs and certificates</summary>\n' + answers_html(answer) + "\n</details></body>", 1)
    original_figures = re.findall(r"<svg\b.*?</svg>", source, re.S)
    delivered_figures = re.findall(r"<svg\b.*?</svg>", result, re.S)
    assert original_figures == delivered_figures and len(original_figures) == 6
    check = ReaderCheck()
    check.feed(result)
    assert check.svg_count == 6 and check.details_count == 1
    assert check.open_details == 0 and check.scripts == 0 and not check.external_assets
    target = ROOT / "Q184-02-reader.html"
    target.write_text(result)
    return {
        "reader": target.name,
        "reader_sha256": digest(target),
        "source_reader_sha256": digest(ROOT / "designer" / "READER.html"),
        "source_answers_sha256": digest(ROOT / "designer" / "ANSWERS.md"),
        "six_embedded_svgs_byte_identical_to_sealed_reader": True,
        "answer_details_initially_closed": True,
        "scripts": 0,
        "external_assets": 0,
        "validation_scope": "HTML structure, source identity and offline assets; the SVG/PNG renderings were separately inspected. No browser-layout test is claimed."
    }


def included_files() -> list[Path]:
    excluded_names = {MANIFEST, ".DS_Store"}
    return sorted(p for p in ROOT.rglob("*") if p.is_file()
                  and p.name not in excluded_names
                  and p.suffix not in {".pyc", ".zip"}
                  and "__pycache__" not in p.parts
                  and not any(part.startswith(".") for part in p.relative_to(ROOT).parts))


def package(output: Path) -> dict:
    files = included_files()
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Complete delivered Q184-02 source, design, figures, checks and review record; excludes this self-referential manifest.",
        "files": {str(p.relative_to(ROOT)): digest(p) for p in files}
    }
    (ROOT / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n")
    files.append(ROOT / MANIFEST)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, "Q184-02/" + str(path.relative_to(ROOT)))
    return {"archive": str(output), "files": len(files), "bytes": output.stat().st_size,
            "sha256": digest(output), "manifest_sha256": digest(ROOT / MANIFEST)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, help="Also write the complete archive at this path.")
    args = parser.parse_args()
    report = build_reader()
    (ROOT / "evidence" / "delivery-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    if args.zip:
        report["package"] = package(args.zip.resolve())
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
