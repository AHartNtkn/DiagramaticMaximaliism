"""Show Unicode 17 grapheme boundaries on ASCII letters and Regional Indicators."""
import argparse
import html
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
OFFICIAL = HERE / "GraphemeBreakTest-17.0.0.txt"


def symbol(char):
    if "A" <= char <= "Z" or "a" <= char <= "z":
        return "letter"
    if 0x1F1E6 <= ord(char) <= 0x1F1FF:
        return "RI"
    return None


def classify(text):
    kinds = []
    for i, char in enumerate(text):
        kind = symbol(char)
        if kind is None:
            raise ValueError(f"U+{ord(char):04X} at code-point offset {i} is outside the ASCII letter / Regional Indicator alphabet.")
        kinds.append(kind)
    return kinds


def brief():
    # Tail of the final cluster as the supplied source description.
    states = ["empty", "letter", "single RI", "paired RIs"]
    return {"schema": "dm.design/1", "subject": {
        "kind": "finite_transition_system", "states": states,
        "edits": {"letter": dict.fromkeys(states, "letter"),
                  "RI": dict(zip(states, ["single RI", "single RI", "paired RIs", "single RI"]))},
        "observations": {"break before next RI": {s: s != "single RI" for s in states}}},
        "task": {"kind": "distinguish_states", "readings": ["break before next RI"]}}


def direct(kinds):
    """Symbolic streaming baseline, including the mandatory end boundary."""
    odd = False
    gaps = []
    for kind in kinds:
        gaps.append(kind != "RI" or not odd)
        odd = not odd if kind == "RI" else False
    return gaps + [True]


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run(script, *args):
    result = subprocess.run([sys.executable, "-B", str(TOOLS / script), *map(str, args)],
                            capture_output=True, text=True)
    if result.returncode:
        raise ValueError(result.stderr.strip() or result.stdout.strip())


def reader(classes):
    source = brief()["subject"]
    block = {s: c["name"] for c in classes for s in c["members"]}
    readings = source["observations"]["break before next RI"]
    rules = {block[s]: {"before_RI": readings[s],
                        "append": {k: block[op[s]] for k, op in source["edits"].items()}}
             for s in source["states"]}
    return block["empty"], rules


def trace(text, classes):
    kinds = classify(text)
    state, rules = reader(classes)
    run_start = byte = utf16 = 0
    gaps = []
    for i in range(len(kinds) + 1):
        kind = kinds[i] if i < len(kinds) else "end"
        is_break = kind != "RI" or rules[state]["before_RI"]
        gaps.append({"code_point": i, "utf8_byte": byte, "utf16_unit": utf16,
                     "RI_run_start": run_start, "preceding_RIs": i - run_start,
                     "right": kind, "class": state, "break": is_break})
        if kind != "end":
            state = rules[state]["append"][kind]
            if kind == "letter":
                run_start = i + 1
            byte += len(text[i].encode("utf-8"))
            utf16 += len(text[i].encode("utf-16-le")) // 2
    cuts = [gap["code_point"] for gap in gaps if gap["break"]]
    clusters = [{"start": i, "stop": j, "text": text[i:j]} for i, j in zip(cuts, cuts[1:])]
    if [gap["break"] for gap in gaps] != direct(kinds):
        raise ValueError("The diagram and direct parity reader disagree on a source boundary.")
    return {"unicode_version": "17.0.0", "gaps": gaps, "clusters": clusters,
            "costs": {"input_code_points": len(kinds), "CAD_transitions": len(kinds),
                      "parity_updates": len(kinds), "streaming_states": len(rules),
                      "indexed_positions": len(gaps)}}


def conformance(classes):
    admitted = []
    total = 0
    for line_number, line in enumerate(OFFICIAL.read_text(encoding="utf-8").splitlines(), 1):
        tokens = line.partition("#")[0].split()
        if not tokens:
            continue
        total += 1
        text = "".join(chr(int(h, 16)) for h in tokens[1::2])
        if not all(symbol(c) for c in text):
            continue
        expected = [t == "÷" for t in tokens[::2]]
        got = trace(text, classes)
        if [g["break"] for g in got["gaps"]] != expected:
            raise ValueError(f"Unicode 17 GraphemeBreakTest line {line_number} disagrees.")
        admitted.append({"line": line_number, "text": text, "breaks": [i for i, b in enumerate(expected) if b]})
    if not admitted:
        raise ValueError("The Unicode file contained no applicable test cases.")
    return {"unicode_version": "17.0.0", "official_cases": total, "applicable": admitted}


def show(text, report):
    def char_label(char):
        return f"{char} (U+{ord(char):04X})"

    def gap_card(gap):
        i = gap["code_point"]
        count = gap["preceding_RIs"]
        right = gap["right"]
        if right == "end":
            reason = "The source ends at this position."
        elif i == 0:
            reason = "The source starts at this position."
        elif right == "letter":
            reason = "An ASCII letter starts a cluster in this alphabet."
        else:
            reason = (f"The preceding Regional Indicator run has {count} code points, starting at "
                      f"offset {gap['RI_run_start']}. An odd run joins the next indicator to its last "
                      "indicator. An even run starts a new pair.")
        left = char_label(text[i-1]) if i else "start"
        following = char_label(text[i]) if i < len(text) else "end"
        verdict = "Boundary" if gap["break"] else "Joined"
        return (f'<details id="gap-{i}"><summary>Offset {i} · {verdict}</summary><p>'
                f'{html.escape(left)} │ {html.escape(following)}</p><p>{reason} '
                f'The prefix reaches {html.escape(gap["class"])}.</p><p>UTF-8 byte {gap["utf8_byte"]} · '
                f'UTF-16 unit {gap["utf16_unit"]}</p></details>')

    spans = []
    for c in report["clusters"]:
        label = " ".join(char_label(char) for char in c["text"])
        spans.append(f'<a class="cluster" href="#gap-{c["start"]}">{html.escape(label)}'
                     f'<small>[{c["start"]}, {c["stop"]})</small></a>')
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
            'content="width=device-width, initial-scale=1"><title>Read the text boundaries</title>'
            '<style>body{font:1rem/1.5 system-ui;max-width:64rem;margin:2rem auto;padding:0 1rem}'
            '.clusters{display:flex;flex-wrap:wrap;gap:.4rem}.cluster,details{padding:.45rem .65rem;'
            'border:1px solid #677482;border-radius:.25rem}small{display:block}details{margin:.4rem 0}'
            'summary{cursor:pointer}details:target{outline:3px solid #177963}</style>'
            '<main><h1>Read the text boundaries</h1><p>Each box is one grapheme cluster. '
            'Choose a box to locate its start in the source, or open any offset to inspect the reason.</p>'
            f'<p>Source text: <bdi>{html.escape(text) or "(empty)"}</bdi></p><div class="clusters">'
            f'{"".join(spans)}</div><h2>Source positions</h2>'
            f'{"".join(gap_card(g) for g in report["gaps"])}'
            '<p><a href="cad/diagram.html">Inspect the derived state classes and transitions</a></p>'
            '</main><script>function selectGap(){const gap=document.getElementById(location.hash.slice(1));'
            'if(gap instanceof HTMLDetailsElement)gap.open=true}window.addEventListener("hashchange",selectGap);'
            'selectGap()</script></html>')


def load_text(args):
    if args.file is not None:
        return args.file.read_bytes().decode("utf-8")
    return args.text


def check(directory, text=None):
    source = (directory / "source.txt").read_bytes().decode("utf-8")
    if text is not None and text != source:
        raise ValueError("This bundle represents different source text.")
    if read(directory / "brief.json") != brief():
        raise ValueError("The CAD brief does not encode the supported Unicode rules.")
    run("finite_task_view.py", "check", directory / "brief.json", directory / "cad")
    classes = read(directory / "cad" / "quotient.json")["classes"]
    report = trace(source, classes)
    if read(directory / "positions.json") != report:
        raise ValueError("Saved positions do not agree with the original text and derived reader.")
    trials = conformance(classes)
    if read(directory / "official.json") != trials:
        raise ValueError("Official cases and the saved report disagree.")
    return f"{len(source)} code points, {len(report['clusters'])} clusters, {len(classes)} CAD states; {len(trials['applicable'])}/{trials['official_cases']} official cases in scope, all passed."


def build(text, target):
    classify(text)
    if target.exists():
        raise ValueError("Choose a new output directory.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as staging:
        root = Path(staging) / "bundle"
        root.mkdir()
        (root / "source.txt").write_bytes(text.encode("utf-8"))
        write(root / "brief.json", brief())
        run("dm.py", "design", root / "brief.json", "--portable", "--out", root / "cad")
        classes = read(root / "cad" / "quotient.json")["classes"]
        report = trace(text, classes)
        write(root / "positions.json", report)
        write(root / "official.json", conformance(classes))
        (root / "index.html").write_text(show(text, report), encoding="utf-8")
        outcome = check(root, text)
        root.rename(target)
        return outcome


def build_subject(path: Path, directory: Path, previous: Path | None = None):
    subject = read(path)
    if (not isinstance(subject, dict) or subject.get("kind") != "regional_indicator_text"
            or not isinstance(subject.get("text"), str)):
        raise ValueError("Supply a regional_indicator_text subject and its text string.")
    text = subject["text"]
    bundle = directory / "graphemes"
    build(text, bundle)
    report = read(bundle / "positions.json")
    evidence = "graphemes/"
    claims = [
        {"id": "cluster-selection", "label": "Locate each cluster in the original text", "status": "covered",
         "detail": f"{len(report['clusters'])} clusters over {len(text)} code points. "
                   "Select a cluster to recover its source span and inspect either boundary.",
         "evidence": evidence + "index.html"},
        {"id": "predict-boundary", "label": "Explain the next boundary after any admitted prefix",
         "status": "covered", "detail": "Two classes suffice. One trailing unpaired indicator joins the next "
                                        "indicator. A letter resets the class.",
         "evidence": evidence + "cad/diagram.html"},
        {"id": "external-check", "label": "Compare with the published Unicode boundary decisions",
         "status": "covered",
         "detail": "The two-state reader and direct parity rule satisfy every in-scope Unicode 17.0.0 test.",
         "evidence": evidence + "official.json"}
    ]
    artifacts = [evidence + name for name in ("index.html", "positions.json", "official.json", "cad/diagram.html")]
    if previous is not None and (previous / "graphemes" / "source.txt").is_file():
        earlier = previous / "graphemes"
        old_text = (earlier / "source.txt").read_bytes().decode("utf-8")
        before = direct(classify(old_text))
        after = [g["break"] for g in report["gaps"]]
        changed = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
        # Preserve the earlier decisions as evidence even if the owner later moves the old bundle.
        comparison = {"correspondence": "same code-point offset",
                      "earlier_text": old_text, "current_text": text,
                      "earlier_boundaries": [i for i, b in enumerate(before) if b],
                      "current_boundaries": [i for i, b in enumerate(after) if b],
                      "changed_shared_offsets": changed,
                      "shared_offset_range_inclusive": [0, min(len(old_text), len(text))]}
        write(bundle / "comparison.json", comparison)
        artifacts.append(evidence + "comparison.json")
        if changed:
            i = changed[0]
            detail = f"At code-point offset {i}, the previous verdict was " + (
                "a boundary" if before[i] else "joined") + " and the current verdict is " + (
                "a boundary." if after[i] else "joined.")
        else:
            detail = "Every offset present in both texts retains its boundary verdict."
        detail += f" The earlier and current texts have {len(old_text)} and {len(text)} code points."
        claims.append({"id": "source-review", "label": "Compare boundary decisions at the same source offset",
                       "status": "covered", "detail": detail, "evidence": evidence + "comparison.json"})
    return {"claims": claims, "artifacts": artifacts}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(dest="action", required=True)
    create = actions.add_parser("build")
    create.add_argument("--out", type=Path, required=True)
    verify = actions.add_parser("check")
    verify.add_argument("directory", type=Path)
    for cmd in (create, verify):
        choice = cmd.add_mutually_exclusive_group(required=cmd is create)
        choice.add_argument("--text")
        choice.add_argument("--file", type=Path, help="Exact UTF-8 source. A trailing newline is outside the supported alphabet.")
    args = cli.parse_args()
    try:
        text = load_text(args)
        print(build(text, args.out) if args.action == "build" else check(args.directory, text))
    except (ValueError, OSError, KeyError, TypeError) as error:
        cli.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
