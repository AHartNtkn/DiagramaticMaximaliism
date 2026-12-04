"""Design a checked diagram or compare readings from a mathematical subject and task."""
from contextlib import contextmanager
from pathlib import Path
import json
import subprocess
import sys
import tempfile

from audit import is_reading_brief, load_exact_json
from engines.task_display_discovery.display_contract import GOALS as DISPLAY_GOALS, PROFILES as DISPLAY_PROFILES, native_profile
from engines.auxiliary_objects.contract import GOAL as AUX_GOAL, SIGNATURES as AUX_SIGNATURES
import carrier_readings
from carrier_readings import record_fields, records

TOOLS = Path(__file__).resolve().parent
REFINEMENT = TOOLS / "refinement_diagrams"

# Each public task specifies the observable mathematical outcome. The native
# format is an implementation choice made by the dispatcher.
FAMILIES = {
    "finite_transition_system": (
        "distinguish_states", None, {"states", "edits", "observations"}, set(), {"readings"}),
    "moving_line_segment": (
        "prove_intersection", None, {"slope", "intercept", "segment", "parameter_domain"}, set(), set()),
    "semialgebraic_model": ("prove_with_edits", None, {"variables", "units", "window"},
                           {"name", "model", "initial", "edits"}, {"claim"}),
    "finite_projection": ("edit_outcomes", "system", {"S", "T", "pi", "edits"}, set(), set()),
    "predicate_table": ("implication", "finite", {"objects", "predicates"}, set(), {"queries"}),
    "quadratic_form": ("nonnegativity", "quadratic", {"A"}, {"change"}, set()),
    "polynomial_model": ("compare_readings", None, {"variables"},
                         {"equations", "inequalities", "laws", "symmetries", "operations", "policy"},
                         {"window", "tasks", "profiles"}),
}
CONVENTIONS = {
    "distinguish_states": (
        "Finite states, named partial edits, and the observations requested by the task.",
        "The coarsest classes preserving those readings and edit availability under every finite sequence, and a distinguishing experiment for each separated pair.",
        "Each named edit is deterministic where enabled. The guarantee concerns observable behavior for this task; a selected original state can carry additional information."),
    "prove_intersection": (
        "A moving line, a fixed horizontal segment, and a parameter interval with exact rational coefficients and bounds.",
        "A checked classification of the original intersection claim and its geometric witnesses over the parameter interval.",
        "This construction covers a single real parameter and a horizontal segment. The display distinguishes false claims, failed witness constructions and unresolved searches."),
    "prove_with_edits": (
        "A bounded dimensionless real polynomial model, an exact task and any named source edits.",
        "An atlas of ordered roots and intervening intervals, checked against the original task, with a runnable edit program.",
        "The language supplies root lines, polynomial signs and Boolean inference. The certificate uses exact arithmetic. Diagram quality and efficient generation are separate questions."),
    "edit_outcomes": (
        "The source and target states, their projection and the named partial edits.",
        "The view of each fibre, its enabled and disabled outcomes and one source witness per outcome.",
        "The shared canvas uses labelled states and fibre groups. The calculation preserves every source edit. Human layout quality remains unevaluated."),
    "implication": (
        "Predicate truth values, premise names and conclusions.",
        "A refinement diagram for each query and a source row for each failed implication.",
        "The construction uses sign comparisons on the premise and conclusion defects. Its conclusions range over the supplied objects."),
    "nonnegativity": (
        "A rational symmetric matrix, the universal real-vector claim and any supplied change of coordinates.",
        "A rational congruence decomposition, an exact sign reading, and either the kernel or a negative witness.",
        "The proof uses signed coordinates derived by algebraic refinement. Other visual proofs can exist."),
    "compare_readings": (
        "An exact model, source window, observables, tolerances and reader profiles.",
        "Certified state carriers, pulled-back observables and window, and comparisons of full-parameter and individual source-coordinate readings.",
        "The bridge accepts global polynomial graph or affine state charts with an axis-separable window. Ranking and inconclusive results are relative to the supplied reader and bounded decoder search."),
}


for signature, (required, optional, _) in AUX_SIGNATURES.items():
    FAMILIES[signature] = (AUX_GOAL, None, required, optional, set())
CONVENTIONS[AUX_GOAL] = (
    "Finite source tables, their mathematical signature, and any restrictions on evidence, endpoints or Boolean effects.",
    "Minimum structural witness families, deployed readers and comparisons under fixed field-cost and evidence profiles.",
    "Optimality is relative to the declared witness/probe classes and reader library. Field counts, live memory and execution costs are separate.",
)
for subject_kind, (fields, goal, task_fields, _, _) in DISPLAY_PROFILES.items():
    FAMILIES[subject_kind] = (goal, None, fields, set(), task_fields)
CONVENTIONS.update({
    "design_bit_memory": ("A finite state set, query and update tables, and budgets for mutable bit cells, reads and writes.",
                          "A checked memory interpretation and executable routines, or a scoped infeasibility certificate.",
                          "The guarantee covers post-loading operations with unrestricted immutable program code and transient control."),
    "design_prefix_parity": ("A word length, source encoding, requested budgets and the interval-summary and routing classes.",
                             "A checked interval layout and its routes, or an obstruction for the declared class.",
                             "The objective and route accounting apply to explicit unshared routes."),
    "design_monitor": ("An alphabet, forbidden factors and any persistent-state budget.",
                       "A minimum append-only monitor, source histories and separating suffixes.",
                       "The lower bound assumes deterministic processing without rereading the word."),
    "design_chain_coordinates": ("A finite partial order or distributive lattice operation tables.",
                                 "Chain coordinates and a matching antichain lower bound.",
                                 "The dimension guarantee covers coordinatewise chain embeddings. It makes no assertion about total runtime or perceptual quality."),
})


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def public_brief(raw):
    """Accept the published standalone inputs as well as the task envelope."""
    if not isinstance(raw, dict):
        raise ValueError("brief must be a JSON object")
    if "schema" in raw:
        return raw
    if is_reading_brief(raw):
        carrier_readings.validate_fields(raw)
        subject = {k: v for k, v in raw["subject"].items() if k != "schema"}
        task = {k: v for k, v in raw.items() if k != "subject"}
        return {"schema": "dm.design/1", "subject": {**subject, "kind": "polynomial_model"},
                "task": {**task, "kind": "compare_readings"}}
    for kind, (goal, native, required, optional, requested) in FAMILIES.items():
        if native is not None and raw.get("kind") == native:
            record_fields(raw, required | requested | {"kind"}, optional, "native subject")
            return {"schema": "dm.design/1",
                    "subject": {"kind": kind, **{k: raw[k] for k in required | optional if k in raw}},
                    "task": {"kind": goal, **{k: raw[k] for k in requested}}}
    return raw


def prepare(raw):
    if isinstance(raw, dict) and raw.get("format") in ("root-proof/1", "Q117/1"):
        return raw, "prove_with_edits", None, None
    if isinstance(raw, dict) and isinstance(raw.get("signature"), str) and raw["signature"] in AUX_SIGNATURES:
        return raw, AUX_GOAL, None, None
    display_kind = native_profile(raw)
    if display_kind:
        return raw, DISPLAY_PROFILES[display_kind][1], None, None
    brief = public_brief(raw)
    if brief.get("schema") != "dm.design/1":
        return None, None, "UNSUPPORTED", "Expected a dm.design/1 subject and task or a supported native brief."
    record_fields(brief, {"subject", "task", "schema"}, set(), "brief")
    subject, task = brief["subject"], brief["task"]
    if not all(isinstance(item, dict) and isinstance(item.get("kind"), str) for item in (subject, task)):
        raise ValueError("subject and task must each have a string kind")
    kind, goal = subject["kind"], task["kind"]
    if kind not in FAMILIES or goal not in CONVENTIONS:
        return None, goal, "UNSUPPORTED", f"No implemented construction for {kind!r} with task {goal!r}."
    supported, native, required, optional, requested = FAMILIES[kind]
    if goal != supported:
        return None, goal, "INCOMPATIBLE", f"The {goal!r} task requires a different kind of subject than {kind!r}."
    record_fields(subject, required | {"kind"}, optional, "subject")
    task_options = {"compare_readings": {"search"}, "prove_intersection": {"max_cells"},
                    "prove_with_edits": {"hypotheses"}}
    task_options["design_monitor"] = {"state_budget"}
    if goal == AUX_GOAL:
        task_options[goal] = AUX_SIGNATURES[kind][2]
    record_fields(task, requested | {"kind"}, task_options.get(goal, set()), "task")
    subject = {k: v for k, v in subject.items() if k != "kind"}
    task = {k: v for k, v in task.items() if k != "kind"}
    if goal == "implication":
        for path, query in records(task["queries"], "task.queries"):
            record_fields(query, {"premises", "conclusion"}, set(), path)
    if goal in DISPLAY_GOALS or goal == AUX_GOAL:
        bound = brief
    elif goal == "compare_readings":
        bound = {"subject": {"schema": "q110.spec.v1", **subject}, **task}
    elif goal == "prove_with_edits":
        bound = {"format": "root-proof/1", **subject, "task": {"kind": "prove", "claim": task["claim"]}}
        if "hypotheses" in task:
            bound["hypotheses"] = task["hypotheses"]
    elif goal == "prove_intersection":
        bound = brief
    elif native is None:
        bound = {**subject, **task}
    else:
        bound = {"kind": native, **subject, **task}
    return bound, goal, None, None


def refinement(spec, directory):
    source = directory / "input.json"
    write(source, spec)
    run = subprocess.run([sys.executable, "-B", REFINEMENT / "generator.py", source, "--out", directory],
                         capture_output=True, text=True)
    if run.returncode:
        raise ValueError((run.stdout or run.stderr).strip())
    check = subprocess.run([sys.executable, "-I", "-B", REFINEMENT / "checker.py", source,
                            directory / "construction.json", directory / "observations.json"],
                           capture_output=True, text=True)
    if check.returncode:
        raise ValueError(f"Construction failed independent checking: {(check.stdout or check.stderr).strip()}")
    verdict = json.loads(check.stdout)
    if verdict.get("valid") is not True:
        raise ValueError("The checker did not accept the generated construction")
    write(directory / "verification.json", verdict)
    results = verdict["results"]
    if spec["kind"] == "system":
        for operation in results:
            for fibre in operation["fibers"]:
                fibre["target_name"] = spec["T"][fibre["target"]]
                named = []
                for code, index in zip(fibre["outcome_codes"], fibre["witnesses"]):
                    outcome = {"kind": "disabled"} if code == len(spec["T"]) else {
                        "kind": "target", "target": spec["T"][code]}
                    named.append({**outcome, "source_witness": spec["S"][index]})
                fibre["outcomes"] = named
    status = "REFUTED" if any(row.get("verdict") == "refuted" for row in results) else "CHECKED"
    return status, {"results": results, "observations_checked": verdict["observations_checked"]}


def root_coordinate_design(spec, directory):
    source = directory / "subject-task.json"
    write(source, spec)
    bundle = directory / "root-diagram"
    runner = TOOLS / "engines" / "root_coordinate_proofs" / "guide.py"
    completed = subprocess.run([sys.executable, str(runner), str(source), "--out", str(bundle)],
                               capture_output=True, text=True)
    if completed.returncode:
        raise ValueError(completed.stderr.strip() or "Root-coordinate diagram generation failed.")
    source.unlink()  # The engine publishes the source it actually checked inside the bundle.
    native = json.loads(completed.stdout)
    verdict = native["verdict"]
    status = {"DISPROVED": "REFUTED", "NO_WITNESS": "NO_WITNESS"}.get(verdict["status"], "CHECKED")
    goal = {"prove": "prove_with_edits", "witness": "find_witness",
            "fiber_count": "count_fibres", "value": "read_value"}[spec["task"]["kind"]]
    return status, {"task": goal, "source_task": spec["task"]["kind"], "verdict": verdict,
                    "charts": native["charts"], "edits": native["edits"],
                    "displayed_start": native["displayed_start"],
                    "diagram": "root-diagram/diagram.svg" if (bundle / "diagram.svg").is_file() else None,
                    "program": "root-diagram/program.json",
                    "counterexample_diagram": ("root-diagram/counterexample.svg"
                                               if (bundle / "counterexample.svg").is_file() else None)}


def reading_design(spec, directory):
    summary = carrier_readings.compare_readings(spec, directory)
    from reading_viewer import write_reading_viewer
    write_reading_viewer(spec, directory, summary)
    readings = []
    for comparison in summary["comparisons"]:
        report = load_exact_json(directory / comparison["readings"])
        readings.append({"carrier": comparison["carrier"], "frontiers": report["frontiers"],
                         "chart_analysis": report["chart_analysis"]})
    if readings:
        status = "CHECKED" if all(f["complete"] for r in readings for f in r["frontiers"]) else "PARTIAL"
    else:
        status = {"INCONCLUSIVE": "INCONCLUSIVE", "OBSTRUCTED": "NO_ELIGIBLE_CHART"}.get(
            summary["carrier_status"], "UNSUPPORTED_HANDOFF")
    carriers = load_exact_json(directory / "carrier-result.json")
    return status, {"carrier_status": summary["carrier_status"], "obstructions": carriers["obstructions"],
                    "comparisons": readings}


@contextmanager
def output_bundle(out_dir, prefix):
    """Publish a complete generated bundle only after its producer succeeds."""
    if out_dir is not None:
        destination = Path(out_dir).resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            raise ValueError(f"Choose a new output directory. {destination} already exists.")
        parent = destination.parent
    else:
        destination = None
        parent = None
    with tempfile.TemporaryDirectory(prefix=f"dm-{prefix}-stage-", dir=parent) as temporary:
        directory = Path(temporary) / "output"
        directory.mkdir()
        if destination is None:
            destination = Path(tempfile.mkdtemp(prefix=f"dm-{prefix}-")) / "bundle"
        try:
            yield directory, destination
            directory.rename(destination)
        finally:
            if out_dir is None and not destination.exists():
                destination.parent.rmdir()


def run_design(source, out_dir=None, *, portable=False):
    raw = load_exact_json(Path(source))
    spec, goal, status, reason = prepare(raw)
    with output_bundle(out_dir, "design") as (directory, destination):
        write(directory / "brief.json", raw)
        if spec is None:
            result = {"status": status, "reason": reason, "verified": False}
        else:
            if goal == AUX_GOAL:
                from engines.auxiliary_objects.guide import build
                status, analysis = build(spec, directory)
            elif goal in DISPLAY_GOALS:
                from engines.task_display_discovery.guide import build
                status, analysis = build(spec, directory)
            elif goal == "compare_readings":
                status, analysis = reading_design(spec, directory)
            elif goal == "prove_with_edits":
                status, analysis = root_coordinate_design(spec, directory)
            elif goal == "distinguish_states":
                from finite_task_view import design_transition_view
                status, analysis = design_transition_view(spec, directory)
            elif goal == "prove_intersection":
                from proof_viewer import build
                analysis = dict(build(spec, directory))
                status = analysis.pop("status")
            else:
                status, analysis = refinement(spec, directory)
            supplied, derived, limits = CONVENTIONS[goal]
            if goal == "compare_readings" and status in ("INCONCLUSIVE", "UNSUPPORTED_HANDOFF", "NO_ELIGIBLE_CHART"):
                derived = "A checked carrier-search report. No eligible chart was passed to the reader comparison."
            result = {"status": status, "task": goal, "verified": True, "supplied": supplied,
                      "derived": derived, "limits": limits, **analysis}
        result["output"] = str(destination)
        if goal == "prove_with_edits" and spec is not None:
            artifacts = (p.relative_to(directory) for p in directory.rglob("*") if p.is_file())
        else:
            artifacts = (p.name for p in directory.iterdir())
        result["artifacts"] = sorted(map(str, artifacts)) + ["report.json"]
        write(directory / "report.json", {**result, "output": "."} if portable else result)
    return result


def run_comparison(source, out_dir=None):
    from rendered_quality.presentation import compare_figures
    with output_bundle(out_dir, "compare") as (directory, destination):
        summary = compare_figures(Path(source), directory)
    return {**summary, "output": str(destination)}


def format_design(report):
    lines = [f"{report['status']}  {report.get('task', 'design brief')}"]
    for key in ("reason", "supplied", "derived", "limits"):
        if key in report:
            lines.append(f"{key.capitalize()}: {report[key]}")
    if "source_task" in report:
        verdict = report["verdict"]
        lines.append(f"Source task {report['source_task']}: {verdict['status']}")
        if verdict.get("nonvacuous") is False:
            lines.append("The hypothesis holds at no legal state.")
    if "class_count" in report:
        lines.append(f"{report['class_count']} observable classes; "
                     f"{report['distinguished_pair_count']} distinguishable source pairs.")
    for row in report.get("results", []):
        lines.append(f"{row['claim']}: {row['verdict']}")
        if row.get("witness_object") is not None:
            lines.append(f"  Counterexample object: {row['witness_object']}")
        if row.get("negative_index") is not None:
            lines.append(f"  At {row['witness']} the form equals {row['value']}.")
        if "kernel_basis" in row:
            lines.append(f"  Equality space basis: {row['kernel_basis']}")
        ambiguous = [f for f in row.get("fibers", []) if len(f["outcomes"]) > 1]
        if ambiguous:
            fibre = ambiguous[0]
            lines.append(f"  {len(ambiguous)} target state(s) have several possible outcomes.")
            for outcome in fibre["outcomes"]:
                destination = (f"target {outcome['target']!r}" if outcome["kind"] == "target"
                               else "disabled")
                lines.append(f"  At {fibre['target_name']!r}, source {outcome['source_witness']!r} gives {destination}.")
    for comparison in report.get("comparisons", []):
        for front in comparison["frontiers"]:
            qualifier = "complete" if front["complete"] else "partial"
            lines.append(f"{front['task']} ({front['profile']}, {qualifier}): {', '.join(front['candidates'])}")
    prefix = Path(report["output"])
    if "diagram.html" in report["artifacts"]:
        lines.append(f"Diagram: {prefix / 'diagram.html'}")
    elif report.get("diagram"):
        lines.append(f"Diagram: {prefix / report['diagram']}")
    if report.get("counterexample_diagram"):
        lines.append(f"Counterexample: {prefix / report['counterexample_diagram']}")
    lines.append(f"Result and artifacts: {prefix / 'report.json'}")
    return "\n".join(lines)
