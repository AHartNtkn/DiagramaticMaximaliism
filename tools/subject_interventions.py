"""Keep a subject's native intervention workload, checked readings and editable diagram together."""
from pathlib import Path
import json
import subprocess
import sys


ENGINE = Path(__file__).resolve().parent / "engines" / "source_interventions"


def _read(path):
    def unique(pairs):
        value = dict(pairs)
        if len(value) != len(pairs):
            raise ValueError("Duplicate JSON field in intervention record.")
        return value
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def _save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _run(script, *args):
    result = subprocess.run([sys.executable, str(ENGINE / script), *map(str, args)],
                            capture_output=True, text=True)
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"{script} failed")


def _brief(path):
    raw = _read(path)
    if not isinstance(raw, dict) or set(raw) != {"kind", "source", "workload"} or raw["kind"] != "source_interventions":
        raise ValueError("Intervention brief requires exactly kind=source_interventions, source and workload.")
    return raw["source"], raw["workload"]


def _readings(directory, source):
    labels = source["labels"]
    ops = _read(directory / "interventions" / "transcript.json")["records"]
    workload, readings = [], []
    disabled = set()
    for idx, row in enumerate(ops, 1):
        if row["op"] == "set":
            name = labels[row["vertex"]]
            if row["value"]:
                disabled.discard(name)
            else:
                disabled.add(name)
            workload.append(["set", name, row["value"]])
            continue
        a, b = row["from"], row["to"]
        workload.append(["query", labels[a], labels[b], row["evidence"]])
        reading = {"step": idx, "from": labels[a], "to": labels[b], "answer": row["answer"],
                   "disabled": sorted(disabled)}
        if "path" in row:
            reading["path"] = [labels[j] for j in row["path"]]
        elif "trace" in row:
            trace = row["trace"]
            if trace["kind"] == "topological-order":
                reading["reason"] = "The target precedes the source."
            else:
                reading["values"] = [[labels[a + j], v] for j, v in enumerate(trace["values"])]
        readings.append(reading)
    return workload, readings


def _describe(row, algebra):
    label = f"Step {row['step']}, {row['from']} → {row['to']}"
    if row["disabled"]:
        label += " with " + ", ".join(row["disabled"]) + " disabled"
    value = (("is reachable" if row["answer"] else "is unreachable") if algebra == "bool"
             else f"has coefficient {row['answer']} modulo 3")
    if "path" in row:
        return f"{label} {value}. The path is " + " → ".join(row["path"]) + "."
    if "values" in row:
        terms = ", ".join(f"{name}={v}" for name, v in row["values"])
        return f"{label} {value}. Native recurrence values are {terms}."
    return f"{label} {value}." + (" " + row["reason"] if "reason" in row else "")


def _review(previous, source, workload, readings):
    old_source = _read(previous / "native-source.json")
    old_work = _read(previous / "workload.json")
    # A workspace binds the saved sidecars to its copy of the designer's brief.
    if (previous.parent / "source.json").is_file() and previous.name == "views":
        if _brief(previous.parent / "source.json") != (old_source, old_work):
            raise ValueError("Saved intervention inputs disagree with the previous subject brief.")
    _run("checker.py", previous / "native-source.json", previous / "workload.json", previous / "interventions")
    old_ops, old_rows = _readings(previous, old_source)
    if source["algebra"] != old_source["algebra"]:
        return {"outcome": "different-contract", "detail": "The algebra changed between Boolean reachability "
                "and field coefficients. The endpoint answers have different meanings."}
    if old_ops != workload:
        return {"outcome": "different-contract", "detail": "The named sequence of interventions, endpoints or "
                "evidence requests changed. Each record answers its own workload."}
    if not readings:
        return {"outcome": "no-queries", "detail": "Both records contain the same named workload with no "
                "endpoint queries to compare."}
    pairs = list(zip(old_rows, readings))
    differences = [{"previous": a, "current": b} for a, b in pairs if a != b]
    old, new = next(((a, b) for a, b in pairs if a["answer"] != b["answer"]),
                    next(((a, b) for a, b in pairs if a != b), pairs[-1]))
    if differences:
        detail = (f"{len(differences)} of {len(readings)} readings changed in answer or returned evidence. "
                  f"Previous reading — {_describe(old, source['algebra'])} Current reading — {_describe(new, source['algebra'])}")
    else:
        detail = (f"All {len(readings)} named answers and requested witnesses agree. "
                  + _describe(new, source["algebra"]))
    return {"outcome": "compared", "detail": detail, "changes": differences,
            "previous_example": old, "current_example": new}


def build(brief_path: Path, directory: Path, previous: Path | None = None) -> dict:
    source, requested = _brief(brief_path)
    native = directory / "native-source.json"
    workload = directory / "workload.json"
    _save(native, source)
    _save(workload, requested)
    _run("design.py", native, workload, "--out", directory / "interventions")
    operations, readings = _readings(directory, source)
    _save(directory / "named-readings.json", {"operations": operations, "readings": readings})
    edits = sum(op[0] == "set" for op in operations)
    claims = [{"id": "intervention-diagram", "label": "Carry named source changes through the diagram",
               "status": "covered", "detail": f"The checked diagram has {len(source['labels'])} named "
               f"vertices at declared span {source['width']}. The workload contains {edits} gate assignments. "
               "Use the switches and endpoint selectors to explore other legal choices.",
               "evidence": "interventions/diagram.html"}]
    artifacts = ["interventions/diagram.html", "named-readings.json", "interventions/transcript.json"]
    if readings:
        claims.append({"id": "endpoint-readings", "label": "Read the requested endpoints",
                       "status": "covered", "detail": f"{len(readings)} endpoint queries were checked. "
                       + _describe(readings[-1], source["algebra"]), "evidence": "named-readings.json"})
    else:
        claims.append({"id": "endpoint-choice", "label": "Choose endpoints to inspect", "status": "choice",
                       "detail": "The workload supplies no endpoint query. Choose two named vertices in the "
                       "diagram to read the changed source.", "evidence": "interventions/diagram.html"})
    if previous is not None:
        try:
            review = _review(previous, source, operations, readings)
        except (ValueError, OSError) as exc:
            review = {"outcome": "unverified", "detail": f"The saved evidence could not be replayed. {exc}"}
        _save(directory / "revision.json", review)
        claims.append({"id": "intervention-review", "label": "Recheck the previous named endpoint workload",
                       "status": "covered" if review["outcome"] == "compared" else "partial",
                       "detail": review["detail"], "evidence": "revision.json"})
        artifacts.append("revision.json")
    return {"claims": claims, "artifacts": artifacts}
