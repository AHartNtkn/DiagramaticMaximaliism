"""Compare two contrast atlases in the relative luminances of WCAG 2.2."""
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OFFSET = Fraction(1, 20)
MINIMUM = Fraction(9, 2)
STANDARD = "https://www.w3.org/TR/WCAG22/#contrast-minimum"


def luminance(value):
    try:
        result = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("use a rational luminance") from exc
    if not 0 <= result <= 1:
        raise ValueError("relative luminance must lie in [0,1]")
    return result


def ratio(foreground, background):
    return (max(foreground, background) + OFFSET) / (min(foreground, background) + OFFSET)


def check_atlas(atlas, background):
    problem = atlas["problem"]
    condition = problem["condition"]
    clauses = condition["args"]
    if condition["op"] != "or" or len(clauses) != 2 or any(a["op"] != ">=" for a in clauses):
        raise ValueError("expected two inclusive contrast inequalities")
    cells = sorted((c for c in atlas["cad"]["cells"] if c["level"] == 1 and c["truth"]),
                   key=lambda c: c["stack_index"])
    thresholds = [(background + OFFSET) / MINIMUM - OFFSET,
                  (background + OFFSET) * MINIMUM - OFFSET]
    sections = {Fraction(c["sample"][0]) for c in cells if c["kind"] == "section"}
    required = {0, 1}.union(x for x in thresholds if 0 <= x <= 1)
    if not required <= sections:
        raise ValueError("atlas missed an endpoint of the original relative-luminance requirement")

    runs = []
    current = []
    for cell in cells:
        value = Fraction(cell["sample"][0])
        passes = any(cell["signs"][a["poly"]] >= 0 for a in condition["args"])
        if passes != (ratio(value, background) >= MINIMUM):
            raise ValueError(f"wrong contrast reading at {value}")
        if passes:
            current.append(cell)
        elif current:
            runs.append(current)
            current = []
    if current:
        runs.append(current)
    bands = []
    for run in runs:
        if run[0]["kind"] != "section" or run[-1]["kind"] != "section":
            raise ValueError("a passing endpoint is missing")
        bands.append([run[0]["sample"][0], run[-1]["sample"][0]])
    return bands


def evaluate(out, name, background, selected):
    target = out / name
    target.mkdir()
    shifted = f"({background} + 1/20)"
    source = {"format": "root-proof/1", "name": f"Text contrast at background {background}",
              "variables": ["L"], "units": {"L": "1"}, "window": {"L": ["0", "1"]},
              "initial": {"L": str(selected)}, "edits": [],
              "task": {"kind": "witness", "condition": {"or": [
                  {">=": f"(L + 1/20) - (9/2)*{shifted}"},
                  {">=": f"{shifted} - (9/2)*(L + 1/20)"}]}}}
    source_path = target / "source.json"
    source_path.write_text(json.dumps(source, indent=2) + "\n")
    artifacts = target / "root-diagram"
    subprocess.run([sys.executable, ROOT / "tools/dm.py", "run", "root_coordinate_proofs",
                    source_path, "--out", artifacts], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable, ROOT / "tools/dm.py", "check", "root_coordinate_proofs",
                    source_path, artifacts / "program.json"], check=True, stdout=subprocess.DEVNULL)
    bands = check_atlas(json.loads((artifacts / "atlas.json").read_text()), background)
    selected_ratio = ratio(selected, background)
    return {"background": str(background), "closed_passing_bands": bands,
            "selected_ratio": str(selected_ratio), "selected_passes": selected_ratio >= MINIMUM,
            "native_figure": str((artifacts / "diagram.svg").relative_to(out))}


def comparison_figure(path, rows, selected):
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="780", height=str(85 + len(rows) * 122),
                     viewBox=f"0 0 780 {85 + len(rows) * 122}", role="img")
    ET.SubElement(svg, "title").text = "Ordinary text contrast by foreground relative luminance"
    ET.SubElement(svg, "desc").text = "Lengths are schematic. All labelled passing intervals include both endpoints."
    ET.SubElement(svg, "rect", width="100%", height="100%", fill="white")

    def label(x, y, content, size=16):
        ET.SubElement(svg, "text", x=str(x), y=str(y), fill="#182a38",
                      attrib={"font-family": "sans-serif", "font-size": str(size)}).text = content

    label(25, 30, "Foreground relative luminance meeting 4.5 to 1", 22)
    label(25, 54, "Threshold order shown schematically. Each passing interval includes its endpoints.", 14)
    for index, row in enumerate(rows):
        top = 87 + index * 122
        label(25, top, f"Background {row['background']}")
        bands = row["closed_passing_bands"]
        segments = []
        last = "0"
        for lo, hi in bands:
            if Fraction(lo) > Fraction(last):
                segments.append((False, last, lo))
            segments.append((True, lo, hi))
            last = hi
        if Fraction(last) < 1:
            segments.append((False, last, "1"))
        step = 710 / len(segments)
        for j, (passes, lo, hi) in enumerate(segments):
            left = 25 + step * j
            ET.SubElement(svg, "rect", x=str(left), y=str(top + 9), width=str(step - 2),
                          height="39", fill="#bfe4cf" if passes else "#f4e5dc")
            if passes:
                endpoints = f"[{lo}, {hi}]"
            else:
                endpoints = ("[" if lo == "0" and all(b[0] != "0" for b in bands) else "(")
                endpoints += f"{lo}, {hi}"
                endpoints += "]" if hi == "1" and all(b[1] != "1" for b in bands) else ")"
            label(left + 9, top + 34, f"{'Pass' if passes else 'Fail'} {endpoints}")
        label(25, top + 73, f"Selected foreground {selected}   ·   ratio {row['selected_ratio']} to 1   ·   "
                             f"{'passes' if row['selected_passes'] else 'fails'}")
    ET.ElementTree(svg).write(path, encoding="utf-8", xml_declaration=True)


def write_summary(directory, rows, selected):
    comparison_figure(directory / "contrast.svg", rows, selected)
    result = {"standard": STANDARD, "minimum_ratio": str(MINIMUM),
              "selected_foreground": str(selected), "cases": rows}
    (directory / "contrast.json").write_text(json.dumps(result, indent=2) + "\n")


def read_brief(data):
    if not isinstance(data, dict) or data.get("kind") != "text_contrast" or "background" not in data:
        raise ValueError("text_contrast needs a background relative luminance")
    if data.keys() - {"kind", "background", "foreground"}:
        raise ValueError("text_contrast accepts kind, background and optional foreground")
    return luminance(str(data["background"])), luminance(str(data.get("foreground", 1)))


def describe_bands(row):
    return " and ".join(f"[{lo}, {hi}]" for lo, hi in row["closed_passing_bands"])


def build(brief_path: Path, directory: Path, previous: Path | None = None) -> dict:
    directory = directory.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    brief = json.loads(brief_path.read_text(), parse_float=str)
    background, selected = read_brief(brief)
    rows = []
    if previous is not None and (previous / "contrast-subject.json").is_file():
        old_background, _ = read_brief(json.loads((previous / "contrast-subject.json").read_text(), parse_float=str))
        if old_background != background:
            # Recompile from the previous subject; a stale result cannot certify a new selection.
            rows.append(evaluate(directory, "previous-background", old_background, selected))
    current = evaluate(directory, "current", background, selected)
    rows.append(current)
    write_summary(directory, rows, selected)
    (directory / "contrast-subject.json").write_text(json.dumps(brief, indent=2) + "\n")
    claims = [
        {"id": "passing-foregrounds", "label": "Which foreground luminances pass?",
         "status": "covered", "detail": f"At background {background} the complete passing bands are "
                                        f"{describe_bands(current)}, including the endpoints.",
         "evidence": "contrast.svg"},
        {"id": "selected-foreground", "label": "Does the selected foreground pass?",
         "status": "covered", "detail": f"Foreground {selected} {'passes' if current['selected_passes'] else 'fails'}"
                                        f" at {current['selected_ratio']} to 1 against the required 9/2 to 1.",
         "evidence": "contrast.json"}]
    if len(rows) > 1:
        old = rows[0]
        claims.append({"id": "background-change", "label": "What changed with the background?",
                       "status": "covered", "detail": f"At {old['background']}, {describe_bands(old)} passed. "
                           f"At {background}, {describe_bands(current)} pass. The selected ratio changed "
                           f"from {old['selected_ratio']} to {current['selected_ratio']}.",
                       "evidence": "contrast.svg"})
    return {"claims": claims, "artifacts": ["contrast.svg", "contrast.json", "current/source.json",
                                            current["native_figure"]]}
