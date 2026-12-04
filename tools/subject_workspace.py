"""Keep several checked readings and outstanding requirements with their mathematical subject."""

from collections import Counter
from html import escape
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import quote



# These descriptions state the design decisions made by each supported route.
ROUTES = {
    "actions": ("Finite command actions", "Action views",
                "Commands are total functions on the named states. A selected endpoint can belong to several histories."),
    "source_interventions": ("Interventions in an ordered calculation", "Interval transfer matrices",
                             "The source supplies named gates and forward dependencies in order. The reader tests reachability or computes a coefficient modulo three after the specified edits."),
    "relation": ("Shared witnesses and adjacency", "Auxiliary objects and rendered SVG comparisons",
                 "The relation is symmetric and irreflexive. A shared mark establishes a positive pair. Visibility depends on the selected SVG resolution."),
    "readings": ("Readings of a polynomial model", "Continuous carrier discovery and task charts",
                 "The chart, source window, named task, sensor and decoder search delimit each recovery claim."),
    "contrast": ("Ordinary-text contrast", "Root-coordinate proofs and the WCAG contrast ratio",
                 "The inputs are effective relative luminances. A ratio of at least 4.5 to 1 passes the specified ordinary-text criterion."),
    "graphemes": ("Grapheme boundaries in source text", "Finite state distinction and Unicode grapheme rules",
                  "The text uses ASCII letters and Regional Indicators. The reader scans in source order under the Unicode 17 rules."),
}


def route_for(source):
    if not isinstance(source, dict):
        raise ValueError("Give a JSON subject or design brief.")
    subject = source.get("subject", source)
    if not isinstance(subject, dict):
        raise ValueError("The subject must be a JSON object.")
    kind = subject.get("kind") or subject.get("signature")
    if kind == "symmetric_irreflexive_relation":
        return "relation"
    if kind == "polynomial_model" or subject.get("schema") == "q110.spec.v1":
        return "readings"
    if kind == "regional_indicator_text":
        return "graphemes"
    if source.get("kind") == "source_interventions":
        return "source_interventions"
    if kind == "text_contrast":
        return "contrast"
    if set(source) == {"states", "commands"}:
        return "actions"
    raise ValueError("No subject workspace route for this input. Use 'dm.py cad' to find other native methods.")


def collect(route, source, output, previous, resolution):
    if route == "relation":
        from subject_relation import build
        return build(source, output, previous, resolution=resolution)
    if route == "readings":
        from subject_readings import build
    elif route == "actions":
        from subject_actions import build
    elif route == "source_interventions":
        from subject_interventions import build
    elif route == "graphemes":
        from grapheme_trial.trial import build_subject as build
    elif route == "contrast":
        from subject_contrast import build
    else:
        raise ValueError(f"Unknown subject route {route!r}.")
    return build(source, output, previous)


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def latest(workspace):
    runs = workspace / "runs"
    if not runs.is_dir():
        raise ValueError(f"No saved subject in {workspace}. Use 'subject open' to create one.")
    candidates = [p for p in runs.iterdir() if p.is_dir() and p.name.isascii() and p.name.isdigit()]
    if not candidates:
        raise ValueError(f"No completed subject record in {workspace}.")
    current = max(candidates, key=lambda p: int(p.name))
    record = json.loads((current / "record.json").read_text(encoding="utf-8"))
    if record.get("schema") != "dm.subject/1":
        raise ValueError(f"Unrecognized subject record in {current}.")
    return current, record


def artifact_path(directory, relative):
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts or not (directory / path).is_file():
        raise ValueError(f"No local evidence file at {relative!r}.")
    return "views/" + path.as_posix()


def assemble(directory, route, result, needs, resolution, source):
    """Publish only obligations whose named evidence was actually produced."""
    views = directory / "views"
    claims = []
    by_id = {}
    for item in result["claims"]:
        claim = dict(item)
        for field in ("id", "label", "status", "detail"):
            if not isinstance(claim.get(field), str) or not claim[field].strip():
                raise ValueError(f"The {route} route returned a claim without {field}.")
        key = claim["id"]
        if key in by_id or claim["status"] not in {"covered", "partial", "choice", "missing"}:
            raise ValueError(f"Invalid claim ID or status for {key!r}.")
        if claim.get("evidence"):
            claim["evidence"] = artifact_path(views, claim["evidence"])
        elif claim["status"] == "covered":
            raise ValueError(f"The covered claim {key!r} needs evidence.")
        claims.append(claim)
        by_id[key] = claim
    requirements = []
    for key in dict.fromkeys(needs):
        if key in by_id:
            requirements.append({"id": key, "label": by_id[key]["label"], "status": by_id[key]["status"]})
        else:
            requirements.append({"id": key, "label": key, "status": "unassessed"})
    artifacts = [artifact_path(views, path) for path in result.get("artifacts", [])]
    subject = source.get("subject", source)
    label, method, assumptions = ROUTES[route]
    title = subject.get("name")
    record = {"schema": "dm.subject/1", "route": route, "source": "source.json",
              "title": title if isinstance(title, str) and title.strip() else label,
              "method": method, "assumptions": assumptions,
              "claims": claims, "requirements": requirements, "artifacts": artifacts}
    if route == "relation":
        record["resolution"] = resolution
    return record


def write_html(directory, record):
    def link(path, label):
        return f'<a href="{quote(path, safe="/")}">{escape(label)}</a>'

    items = []
    for claim in record["claims"]:
        evidence = link(claim["evidence"], "Inspect evidence") if claim.get("evidence") else ""
        obj = f' · {escape(str(claim["object"]))}' if claim.get("object") else ""
        items.append(f'<article><small>{escape(claim["status"])}{obj}</small>'
                     f'<h2>{escape(claim["label"])}</h2><p>{escape(claim["detail"])}</p>'
                     f'{evidence} <code>{escape(claim["id"])}</code></article>')
    needs = "".join(f'<li>{escape(item["label"])} · {escape(item["status"])}</li>'
                    for item in record["requirements"])
    files = "".join(f'<li>{link(path, path.removeprefix("views/"))}</li>' for path in record["artifacts"])
    sections = (f'<section><h2>Requested capabilities</h2><ul>{needs}</ul></section>' if needs else "")
    if files:
        sections += f'<nav><h2>Figures and results</h2><ul>{files}</ul></nav>'
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(record["title"])} · Subject record</title><style>
*{{box-sizing:border-box}}body{{max-width:54rem;margin:auto;padding:2rem 1.25rem;color:#18282d;background:#fafbf8;font:1rem/1.5 "Atkinson Hyperlegible Next",system-ui,sans-serif}}
h1,h2{{line-height:1.15}}h2{{font-size:1.18rem}}small{{font-weight:bold;color:#36554c}}article,nav,section{{border-top:1px solid #bccdc5;padding:1rem 0}}
article p{{white-space:pre-line}}a{{color:#075954}}code{{font-size:.8em;overflow-wrap:anywhere}}li{{margin:.25em 0}}a:focus-visible{{outline:3px solid #ac551f}}
</style><main><h1>{escape(record["title"])}</h1><p>{escape(record["method"])}. {escape(record["assumptions"])}</p><p>{link("source.json", "Mathematical input")} · {link("record.json", "Machine-readable claims")}</p>
{sections}<p>A covered question has checked evidence. A counterexample can settle the question.</p>{''.join(items)}</main></html>"""
    (directory / "index.html").write_text(page, encoding="utf-8")


def build_run(workspace, source, previous, settings):
    # Native tool modules are also executable directly from the tools directory.
    if __package__ and str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    runs = workspace / "runs"
    number = 1 if previous is None else int(previous.name) + 1
    destination = runs / f"{number:06d}"
    with TemporaryDirectory(prefix=".building-", dir=runs) as temp:
        stage = Path(temp) / "run"
        views = stage / "views"
        views.mkdir(parents=True)
        # Both routing and the native solver use this single copy of the supplied source.
        snapshot = stage / "source.json"
        snapshot.write_bytes(source.read_bytes())
        # The native reader validates numerical syntax and all mathematical fields.
        raw = json.loads(snapshot.read_text(encoding="utf-8"))
        route = route_for(raw)
        if previous and route != settings["previous_route"]:
            raise ValueError("The revised input uses a different subject route. Open it as a separate subject.")
        resolution = settings["resolution"]
        if resolution is not None and (route != "relation" or not math.isfinite(resolution) or resolution <= 0):
            raise ValueError("--resolution requires a finite positive value and a relation drawing.")
        if route == "relation" and resolution is None:
            resolution = 2
        result = collect(route, snapshot, views, previous / "views" if previous else None, resolution)
        record = assemble(stage, route, result, settings["needs"], resolution, raw)
        save(stage / "record.json", record)
        write_html(stage, record)
        # Concurrent refreshes of the same run may compute independently. Only one
        # can publish into the same numbered, nonempty directory.
        try:
            stage.rename(destination)
        except OSError:
            if destination.exists():
                raise ValueError("Another refresh finished first. Retry against the current subject.")
            raise
    return destination, record


def open_subject(workspace, source, settings):
    if workspace.exists():
        raise ValueError(f"Choose a new subject directory. {workspace} already exists.")
    workspace.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=workspace.parent) as temp:
        staged = Path(temp) / "workspace"
        (staged / "runs").mkdir(parents=True)
        directory, record = build_run(staged, source, None, settings)
        staged.rename(workspace)
    return workspace / "runs" / directory.name, record


def add_parser(sub):
    parser = sub.add_parser("subject", help="Open, revise or inspect a subject and its checked design claims.")
    commands = parser.add_subparsers(dest="action", required=True)
    create = commands.add_parser("open", help="Build a working record in a new directory.")
    create.add_argument("source", type=Path)
    refresh = commands.add_parser("refresh", help="Recompute on a revised source or display.")
    refresh.add_argument("--source", type=Path, help="Current brief. Defaults to the saved input.")
    show = commands.add_parser("show", help="Inspect the most recently published subject record.")
    for command in (create, refresh, show):
        command.add_argument("directory", type=Path)
        command.add_argument("--json", action="store_true")
    for command in (create, refresh):
        command.add_argument("--resolution", type=float, help="Resolution in SVG units for relation drawings.")
        group = command.add_mutually_exclusive_group()
        group.add_argument("--need", action="append", help="Track a claim ID or a yet-unassessed capability. Repeat as needed.")
        if command is refresh:
            group.add_argument("--clear-needs", action="store_true", help="Clear the requested capability list.")


def run(args):
    workspace = args.directory.resolve()
    try:
        if args.action == "open":
            directory, record = open_subject(workspace, args.source, {"needs": args.need or [], "resolution": args.resolution})
        else:
            directory, record = latest(workspace)
            if args.action == "refresh":
                needs = [item["id"] for item in record["requirements"]] if args.need is None else args.need
                if args.clear_needs:
                    needs = []
                settings = {"needs": needs, "previous_route": record["route"],
                            "resolution": args.resolution if args.resolution is not None else record.get("resolution")}
                source = args.source if args.source is not None else directory / record["source"]
                directory, record = build_run(workspace, source, directory, settings)
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print(f"Subject error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({**record, "directory": str(directory)}, ensure_ascii=False, indent=2))
    else:
        counts = Counter(claim["status"] for claim in record["claims"])
        print(f"{record['route']} · " + ", ".join(f"{n} {state}" for state, n in counts.items()))
        for item in record["requirements"]:
            print(f"{item['status']}  {item['label']}")
        for claim in record["claims"]:
            print(f"{claim['status']}  {claim['label']}  [{claim['id']}]")
            print(f"  {claim['detail']}")
        print(f"Subject record: {directory / 'index.html'}")
    return 0
