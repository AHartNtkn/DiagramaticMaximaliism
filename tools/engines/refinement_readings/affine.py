#!/usr/bin/env python3
"""Exact affine observation compiler and independently checked reader traces.

Python 3.10+, standard library only.  The planner receives a source specification
and finite reports.  Hidden fixture values are used only by FixtureOracle.
"""

from __future__ import annotations

import copy
import itertools
import json
from fractions import Fraction as F
from typing import Any


def rational(x: Any) -> F:
    if isinstance(x, bool) or isinstance(x, float):
        raise ValueError("Rationals must be integers or exact fraction strings")
    return F(x)


def show(x: F) -> str:
    return str(x)


def vec(xs: list[Any]) -> list[F]:
    return [rational(x) for x in xs]


def dot(a: list[F], b: list[F]) -> F:
    if len(a) != len(b):
        raise ValueError("Vector dimension mismatch")
    return sum((x * y for x, y in zip(a, b)), F(0))


def transpose(a: list[list[F]], columns: int) -> list[list[F]]:
    return [[row[j] for row in a] for j in range(columns)]


def reduce_rows(a: list[list[F]], columns: int) -> tuple[list[list[F]], list[int]]:
    """RREF with pivots restricted to the declared coefficient columns."""
    rows = [list(row) for row in a]
    if any(len(row) < columns for row in rows):
        raise ValueError("Short matrix row")
    pivot_columns: list[int] = []
    k = 0
    for j in range(columns):
        pivot = next((i for i in range(k, len(rows)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[k], rows[pivot] = rows[pivot], rows[k]
        p = rows[k][j]
        rows[k] = [x / p for x in rows[k]]
        for i in range(len(rows)):
            if i != k and rows[i][j]:
                p = rows[i][j]
                rows[i] = [x - p * y for x, y in zip(rows[i], rows[k])]
        pivot_columns.append(j)
        k += 1
        if k == len(rows):
            break
    return rows, pivot_columns


def rank(a: list[list[F]], columns: int) -> int:
    return len(reduce_rows(a, columns)[1])


def solve(a: list[list[F]], b: list[F], columns: int) -> list[F] | None:
    if len(a) != len(b):
        raise ValueError("Linear system dimension mismatch")
    rr, pivots = reduce_rows([row + [v] for row, v in zip(a, b)], columns)
    if any(not any(row[:columns]) and row[columns] for row in rr):
        return None
    answer = [F(0)] * columns
    for i, j in enumerate(pivots):
        answer[j] = rr[i][columns]
    return answer


def affine_solution(a: list[list[F]], b: list[F], columns: int
                    ) -> tuple[list[F], list[list[F]]]:
    rr, pivots = reduce_rows([row + [v] for row, v in zip(a, b)], columns)
    if any(not any(row[:columns]) and row[columns] for row in rr):
        raise ValueError("Inconsistent native affine laws")
    theta0 = [F(0)] * columns
    for i, j in enumerate(pivots):
        theta0[j] = rr[i][columns]
    null_basis = []
    for free in range(columns):
        if free in pivots:
            continue
        direction = [F(0)] * columns
        direction[free] = F(1)
        for i, j in enumerate(pivots):
            direction[j] = -rr[i][free]
        null_basis.append(direction)
    return theta0, null_basis


def bits(q: F) -> int:
    return max(1, abs(q.numerator).bit_length()) + q.denominator.bit_length() + 1


def json_bytes(value: Any) -> int:
    return len(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def load_source(raw: dict[str, Any]) -> dict[str, Any]:
    if raw.get("schema") != "refinement.source.v1":
        raise ValueError("Unsupported source schema")
    d = raw["dimension"]
    if type(d) is not int or d < 1:
        raise ValueError("Positive dimension required")
    selection = raw["selection"]
    if set(selection) != {"id", "version"} or not all(
        isinstance(selection[k], str) and selection[k] for k in selection
    ):
        raise ValueError("An immutable source ID and version are required")
    a = [vec(row) for row in raw["laws"]["A"]]
    b = vec(raw["laws"]["b"])
    if len(a) != len(b) or any(len(row) != d for row in a):
        raise ValueError("Invalid law matrix")
    probes = []
    for p in raw["probes"]:
        row, cost = vec(p["row"]), rational(p["cost"])
        if len(row) != d or cost <= 0 or not isinstance(p["id"], str):
            raise ValueError("Invalid native probe")
        probes.append({"id": p["id"], "row": row, "cost": cost})
    if len({p["id"] for p in probes}) != len(probes):
        raise ValueError("Probe IDs must be unique")
    probes.sort(key=lambda p: p["id"])
    task = raw["task"]
    if task["kind"] not in {"sign", "any_positive", "first_positive"}:
        raise ValueError("Unknown task kind")
    forms = []
    for native_index, f in enumerate(task["forms"]):
        row = vec(f["row"])
        if len(row) != d or not isinstance(f["id"], str):
            raise ValueError("Invalid task form")
        forms.append({"id": f["id"], "row": row,
                      "constant": rational(f.get("constant", "0")),
                      "native_index": native_index})
    if not forms or len({f["id"] for f in forms}) != len(forms):
        raise ValueError("Task IDs must be nonempty and unique")
    if task["kind"] == "sign" and len(forms) != 1:
        raise ValueError("A sign task needs exactly one affine form")
    promise = task.get("existence_promise", False)
    if type(promise) is not bool:
        raise ValueError("The existence promise is Boolean")
    return {"dimension": d, "selection": copy.deepcopy(selection), "A": a,
            "b": b, "probes": probes, "forms": forms, "kind": task["kind"],
            "existence_promise": promise, "raw": copy.deepcopy(raw)}


def compile_source(raw: dict[str, Any]) -> dict[str, Any]:
    source = load_source(raw)
    d, a, b = source["dimension"], source["A"], source["b"]
    theta0, n_basis = affine_solution(a, b, d)
    if source["existence_promise"] and not any(
        any(dot(f["row"], n) for n in n_basis) or f["constant"] + dot(f["row"], theta0) > 0
        for f in source["forms"]
    ):
        raise ValueError("Existence promise is inconsistent with the affine source laws")
    probes = source["probes"]
    reduced = [[dot(p["row"], n) for n in n_basis] for p in probes]
    free_dim = len(n_basis)
    r = rank(reduced, free_dim)
    bases = []
    trials = 0
    for indices in itertools.combinations(range(len(probes)), r):
        trials += 1
        if rank([reduced[j] for j in indices], free_dim) == r:
            bases.append(indices)
    formulas: dict[str, list[dict[str, Any]]] = {}
    invisible: dict[str, list[F]] = {}
    for f in source["forms"]:
        target = [dot(f["row"], n) for n in n_basis]
        formulas[f["id"]] = []
        seen = set()
        for basis in bases:
            basis_rows = [reduced[j] for j in basis]
            mu = solve(transpose(basis_rows, free_dim), target, len(basis))
            if mu is None:
                continue
            coefficients = {probes[j]["id"]: value for j, value in zip(basis, mu)
                            if value}
            remainder = [f["row"][k] - sum(
                (value * probes[j]["row"][k] for j, value in zip(basis, mu)), F(0)
            ) for k in range(d)]
            eta = solve(transpose(a, d), remainder, len(a))
            if eta is None:
                raise AssertionError("Quotient equality failed to lift to source laws")
            constant = f["constant"] + dot(eta, b)
            key = (show(constant), tuple(sorted((k, show(v)) for k, v in coefficients.items())))
            if key in seen:
                continue
            seen.add(key)
            formulas[f["id"]].append({"task_id": f["id"], "constant": show(constant),
                "weights": {k: show(v) for k, v in sorted(coefficients.items())},
                "law_multipliers": [show(x) for x in eta]})
        if not formulas[f["id"]]:
            _, directions = affine_solution(a + [p["row"] for p in probes],
                                            [F(0)] * (len(a) + len(probes)), d)
            direction = next((v for v in directions if dot(f["row"], v)), None)
            if direction is None:
                raise AssertionError("Unobservable target lacks a kernel direction")
            invisible[f["id"]] = direction
    dominance = []
    dominance_relations = []
    strictly_dominated = set()
    dominance_pairs = 0
    for upper in source["forms"]:
        certificates = []
        dominates_all = True
        for lower in source["forms"]:
            dominance_pairs += 1
            difference = [x - y for x, y in zip(upper["row"], lower["row"])]
            eta = solve(transpose(a, d), difference, len(a))
            if eta is None:
                dominates_all = False
                continue
            gap = upper["constant"] - lower["constant"] + dot(eta, b)
            if gap < 0:
                dominates_all = False
                continue
            proof = {"upper": upper["id"], "lower": lower["id"],
                     "gap": show(gap), "law_multipliers": [show(x) for x in eta]}
            certificates.append(proof)
            dominance_relations.append(proof)
            if gap > 0:
                strictly_dominated.add(lower["id"])
        if dominates_all:
            dominance.append({"target_id": upper["id"], "proofs": certificates})
    return {"source": source, "theta0": theta0, "null_basis": n_basis,
            "probe_rank": r, "bases": bases, "formulas": formulas,
            "invisible": invisible, "dominance": dominance,
            "dominance_relations": dominance_relations,
            "maximal_targets": [f["id"] for f in source["forms"]
                                if f["id"] not in strictly_dominated],
            "compile_counts": {"basis_subsets_tested": trials,
                "independent_bases": len(bases),
                "formula_basis_pairs_tested": len(bases) * len(source["forms"]),
                "dominance_pairs_tested": dominance_pairs,
                "source_specification_json_bytes": json_bytes(raw),
                "derived_formula_json_bytes": json_bytes(formulas),
                "derived_formulas": sum(map(len, formulas.values())),
                "free_dimension": free_dim, "probe_rank": r}}


def formula_interval(formula: dict[str, Any], readings: dict[str, tuple[F, F]]
                     ) -> tuple[F, F] | None:
    lo = hi = rational(formula["constant"])
    for probe_id, text in formula["weights"].items():
        if probe_id not in readings:
            return None
        weight, (left, right) = rational(text), readings[probe_id]
        lo += weight * (left if weight >= 0 else right)
        hi += weight * (right if weight >= 0 else left)
    return lo, hi


def task_bounds(compiled: dict[str, Any], readings: dict[str, tuple[F, F]]
                ) -> dict[str, tuple[F, F] | None]:
    answer = {}
    for task_id, formulas in compiled["formulas"].items():
        intervals = [v for f in formulas if (v := formula_interval(f, readings)) is not None]
        if not intervals:
            answer[task_id] = None
            continue
        lo, hi = max(v[0] for v in intervals), min(v[1] for v in intervals)
        if lo > hi:
            raise ValueError("Inconsistent source reports")
        answer[task_id] = lo, hi
    return answer


def delta(formulas: list[dict[str, Any]], widths: dict[str, F]) -> F | None:
    values = [sum((abs(rational(v)) * widths[k] for k, v in f["weights"].items()), F(0))
              for f in formulas if all(k in widths for k in f["weights"])]
    return min(values) if values else None


def sign_of(interval: tuple[F, F] | None) -> str | None:
    if interval is None:
        return None
    lo, hi = interval
    if lo > 0:
        return "positive"
    if hi < 0:
        return "negative"
    if lo == hi == 0:
        return "zero"
    return None


def selection_ref(source: dict[str, Any], f: dict[str, Any]) -> dict[str, Any]:
    return {"source_id": source["selection"]["id"],
            "source_version": source["selection"]["version"],
            "task_id": f["id"], "native_index": f["native_index"]}


def verdict(compiled: dict[str, Any], bounds: dict[str, tuple[F, F] | None]
            ) -> dict[str, Any] | None:
    s = compiled["source"]
    if s["kind"] == "sign":
        f = s["forms"][0]
        if (value := sign_of(bounds[f["id"]])) is not None:
            return {"kind": "sign", "value": value, "selection": selection_ref(s, f)}
        return None
    for i, f in enumerate(s["forms"]):
        interval = bounds[f["id"]]
        if interval is not None and interval[0] > 0:
            if s["kind"] == "any_positive" or all(
                bounds[g["id"]] is not None and bounds[g["id"]][1] <= 0
                for g in s["forms"][:i]
            ):
                return {"kind": s["kind"], "selection": selection_ref(s, f)}
    if all(bounds[f["id"]] is not None and bounds[f["id"]][1] <= 0 for f in s["forms"]):
        if s["existence_promise"]:
            raise ValueError("Reports contradict the native existence promise")
        return {"kind": "none_positive"}
    return None


def unresolved(compiled: dict[str, Any], bounds: dict[str, tuple[F, F] | None]) -> list[str]:
    s = compiled["source"]
    if s["kind"] == "sign":
        return [s["forms"][0]["id"]]
    end = len(s["forms"])
    if s["kind"] == "first_positive":
        end = next((i for i, f in enumerate(s["forms"])
                    if bounds[f["id"]] is not None and bounds[f["id"]][0] > 0), end)
    return [f["id"] for f in s["forms"][:end]
            if (s["kind"] != "any_positive" or f["id"] in compiled["maximal_targets"])
            if bounds[f["id"]] is None or bounds[f["id"]][1] > 0]


def choose_probe(compiled: dict[str, Any], target: str, readings: dict[str, tuple[F, F]]
                 ) -> dict[str, Any]:
    widths = {k: hi - lo for k, (lo, hi) in readings.items()}
    old = delta(compiled["formulas"][target], widths)
    if old is None:
        raise ValueError("No observable formula for the selected obligation")
    candidates = []
    for probe in compiled["source"]["probes"]:
        pid = probe["id"]
        if not widths[pid]:
            continue
        changed = dict(widths)
        changed[pid] /= 2
        new = delta(compiled["formulas"][target], changed)
        if new is None:
            raise AssertionError("Formula disappeared after width reduction")
        gain = old - new
        candidates.append({"probe_id": pid, "gain": gain,
                           "ratio": gain / probe["cost"], "after": new})
    candidates.sort(key=lambda v: (-v["ratio"], v["probe_id"]))
    if not candidates or candidates[0]["gain"] <= 0:
        raise ValueError("No strict uncertainty reduction is available")
    chosen = candidates[0]
    n = 0
    while F(1, 2 ** n) > widths[chosen["probe_id"]] / 2:
        n += 1
    return {"probe_id": chosen["probe_id"], "requested_level": n,
            "target_id": target, "delta_before": show(old),
            "guaranteed_delta_after": show(chosen["after"]),
            "gain": show(chosen["gain"]), "gain_per_cost": show(chosen["ratio"]),
            "candidates": [{k: show(v) if isinstance(v, F) else v for k, v in x.items()}
                           for x in candidates]}


class FixtureOracle:
    """A legal simulator. Its exact rational point is never passed to the planner."""

    def __init__(self, source_json: dict[str, Any], fixture: dict[str, Any]):
        self.source = load_source(source_json)
        self.point = vec(fixture["hidden_values"])
        if len(self.point) != self.source["dimension"] or any(
            dot(row, self.point) != b for row, b in zip(self.source["A"], self.source["b"])
        ):
            raise ValueError("Fixture violates source laws")
        if self.source["existence_promise"] and not any(
            f["constant"] + dot(f["row"], self.point) > 0 for f in self.source["forms"]
        ):
            raise ValueError("Fixture violates the existence promise")
        self.initial = fixture.get("initial_intervals", {})
        self.prior: dict[str, tuple[F, F]] = {}
        self.probes = {p["id"]: p for p in self.source["probes"]}

    def read(self, probe_id: str, n: int) -> dict[str, Any]:
        value = dot(self.probes[probe_id]["row"], self.point)
        if n == 0 and probe_id in self.initial:
            lo, hi = vec(self.initial[probe_id])
        else:
            radius = F(1, 2 ** (n + 1))
            lo, hi = value - radius, value + radius
        if probe_id in self.prior:
            old_lo, old_hi = self.prior[probe_id]
            lo, hi = max(lo, old_lo), min(hi, old_hi)
        if not lo <= value <= hi or hi - lo > F(1, 2 ** n):
            raise ValueError("Illegal fixture interval")
        self.prior[probe_id] = lo, hi
        return {"selection": copy.deepcopy(self.source["selection"]),
                "probe_id": probe_id, "level": n,
                "interval": [show(lo), show(hi)]}


def serialize_bounds(bounds: dict[str, tuple[F, F] | None]) -> dict[str, Any]:
    return {k: None if v is None else [show(x) for x in v] for k, v in bounds.items()}


def render_panel(panel: dict[str, Any]) -> str:
    rows = [f"Panel {panel['number']} — source {panel['selection']['id']} / {panel['selection']['version']}"]
    for pid, interval in panel["readings"].items():
        rows.append(f"{pid}: [{interval[0]}, {interval[1]}]")
    for tid, interval in panel["task_intervals"].items():
        rows.append(f"task {tid}: " + ("not bounded by these observations" if interval is None
                    else f"[{interval[0]}, {interval[1]}]"))
    if panel.get("instruction"):
        a = panel["instruction"]
        rows.append(f"Open probe {a['probe_id']}; request level {a['requested_level']} for {a['target_id']}.")
    if panel.get("answer"):
        rows.append("Certified answer: " + json.dumps(panel["answer"], sort_keys=True))
    return "\n".join(rows)


def run(source_json: dict[str, Any], oracle, limit: int = 30) -> dict[str, Any]:
    if type(limit) is not int or limit < 0:
        raise ValueError("Nonnegative preview limit required")
    c = compile_source(source_json)
    s = c["source"]
    readings: dict[str, tuple[F, F]] = {}
    observations: list[dict[str, Any]] = []
    report_levels: dict[str, int] = {}
    panels: list[dict[str, Any]] = []
    epsilon = F(1)
    planner_counts = {"bound_evaluations": 0, "probe_choices": 0, "phase_halvings": 0}

    def get_bounds():
        planner_counts["bound_evaluations"] += 1
        return task_bounds(c, readings)

    def panel(instruction=None, answer=None):
        current = get_bounds()
        p = {"number": len(panels), "selection": copy.deepcopy(s["selection"]),
             "epsilon": show(epsilon),
             "readings": {k: [show(x) for x in v] for k, v in sorted(readings.items())},
             "task_intervals": serialize_bounds(current), "instruction": instruction,
             "answer": answer, "observations_so_far": len(observations)}
        p["text"] = render_panel(p)
        panels.append(p)

    def certificate(answer: dict[str, Any], proof_kind="interval", extra=None):
        cert = {"schema": "refinement.certificate.v1", "selection": copy.deepcopy(s["selection"]),
                "proof_kind": proof_kind, "answer": answer,
                "observations": copy.deepcopy(observations),
                "formulas": copy.deepcopy(c["formulas"])}
        if extra:
            cert.update(extra)
        return cert

    def acquire(probe_id: str, level: int, acquisition: str, target: str | None = None):
        received = oracle.read(probe_id, level)
        require(isinstance(received, dict), "The oracle did not return a report record")
        require(received.get("selection") == s["selection"], "Live report source/version mismatch")
        require(received.get("probe_id") == probe_id and type(received.get("level")) is int and
                received["level"] == level, "Live report does not answer the requested native probe")
        interval = received.get("interval")
        require(isinstance(interval, list) and len(interval) == 2, "Malformed live interval")
        lo, hi = vec(interval)
        require(lo <= hi and hi - lo <= F(1, 2 ** level), "Live report violates its accuracy contract")
        if probe_id in readings:
            old_lo, old_hi = readings[probe_id]
            require(old_lo <= lo <= hi <= old_hi, "Live report is not nested")
            require(level > report_levels[probe_id] and hi - lo <= (old_hi - old_lo) / 2,
                    "Live report does not perform the requested refinement")
        else:
            require(level == 0 and acquisition == "initial", "Missing live initial report")
        report = {"selection": copy.deepcopy(s["selection"]), "probe_id": probe_id,
                  "level": level, "interval": [show(lo), show(hi)], "acquisition": acquisition}
        if target is not None:
            require(target in c["formulas"], "Unknown live target dependency")
            report["requested_target"] = target
        observations.append(report)
        readings[probe_id] = lo, hi
        report_levels[probe_id] = level

    initial_answer = verdict(c, get_bounds())
    cert = None
    status = "certified"
    if initial_answer:
        cert = certificate(initial_answer)
        panel(answer=initial_answer)
    elif s["existence_promise"] and len(s["forms"]) == 1:
        answer = {"kind": s["kind"], "selection": selection_ref(s, s["forms"][0])}
        if s["kind"] == "sign":
            answer["value"] = "positive"
        cert = certificate(answer, "promise_singleton")
        panel(answer=answer)
    elif s["kind"] == "any_positive" and s["existence_promise"] and c["dominance"]:
        d = c["dominance"][0]
        f = next(f for f in s["forms"] if f["id"] == d["target_id"])
        answer = {"kind": "any_positive", "selection": selection_ref(s, f)}
        cert = certificate(answer, "promise_dominance", {"dominance": d["proofs"]})
        panel(answer=answer)
    elif s["kind"] == "sign" and s["forms"][0]["id"] in c["invisible"]:
        f = s["forms"][0]
        status = "intrinsic_access_limit"
        answer = {"kind": "invisible_direction", "selection": selection_ref(s, f)}
        cert = certificate(answer, "invisible_direction",
                           {"direction": [show(x) for x in c["invisible"][f["id"]]]})
        panel(answer=answer)
    else:
        # These reports are acquired, not supplied to the compiler as source laws.
        for probe in s["probes"]:
            acquire(probe["id"], 0, "initial")
            acquired_answer = verdict(c, get_bounds())
            if acquired_answer:
                cert = certificate(acquired_answer)
                panel(answer=acquired_answer)
                break
        for step in range(limit + 1):
            if cert is not None:
                break
            current = get_bounds()
            answer = verdict(c, current)
            if answer:
                cert = certificate(answer)
                panel(answer=answer)
                break
            if step == limit:
                status = "unresolved_finite_preview"
                panel()
                break
            active = unresolved(c, current)
            widths = {k: hi - lo for k, (lo, hi) in readings.items()}
            observable = [tid for tid in active if c["formulas"][tid]]
            if not observable:
                status = "unresolved_finite_preview"
                panel()
                break
            while True:
                eligible = [tid for tid in observable if delta(c["formulas"][tid], widths) > epsilon]
                if eligible:
                    target = eligible[0]
                    break
                epsilon /= 2
                planner_counts["phase_halvings"] += 1
            action = choose_probe(c, target, readings)
            planner_counts["probe_choices"] += 1
            panel(instruction=action)
            acquire(action["probe_id"], action["requested_level"], "refinement", target)
    endpoints = [rational(x) for ob in observations for x in ob["interval"]]
    costs = {"compilation": c["compile_counts"], "planning": planner_counts,
             "initial_reads": sum(ob["acquisition"] == "initial" for ob in observations),
             "refinement_reads": sum(ob["acquisition"] == "refinement" for ob in observations),
             "native_calls": len(observations),
             "native_cost": show(sum((next(p["cost"] for p in s["probes"]
                                 if p["id"] == ob["probe_id"]) for ob in observations), F(0))),
             "endpoint_encoding_bits": sum(bits(x) for x in endpoints),
             "max_endpoint_encoding_bits": max(map(bits, endpoints), default=0),
             "observation_json_bytes": json_bytes(observations),
             "display_panels": len(panels),
             "display_record_emissions": sum(len(p["readings"]) + len(p["task_intervals"])
                                               for p in panels),
             "display_utf8_bytes": sum(len(p["text"].encode()) for p in panels),
             "certificate_json_bytes": json_bytes(cert) if cert else 0,
             "cost_scope": "Native prices; exact output sizes; structural compiler, planner, display, and checker counts. These are not CPU-time measurements or global optimality claims."}
    result = {"schema": "refinement.trace.v1", "selection": copy.deepcopy(s["selection"]),
              "status": status, "preview_refinement_limit": limit,
              "source": source_json, "derived": {"theta0": [show(x) for x in c["theta0"]],
                  "null_basis": [[show(x) for x in row] for row in c["null_basis"]],
                  "probe_rank": c["probe_rank"],
                  "maximal_targets_for_any_positive": c["maximal_targets"],
                  "dominance_relations": c["dominance_relations"],
                  "probe_bases": [[s["probes"][j]["id"] for j in basis] for basis in c["bases"]],
                  "formulas": c["formulas"]},
              "observations": observations, "panels": panels, "certificate": cert, "costs": costs}
    if cert:
        costs["checking"] = check_certificate(source_json, cert)
    else:
        costs["checking"] = {"certificate_present": False,
            "explanation": "A finite preview is not a proof of nontermination or intrinsic impossibility."}
    return result


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def check_certificate(source_json: dict[str, Any], cert: dict[str, Any]) -> dict[str, Any]:
    """Verify native references, report contracts and algebra, without the fixture.

    This function does not call compile_source, choose_probe, task_bounds,
    formula_interval, verdict, or FixtureOracle. Containment of
    the actual source point is part of the native observation contract.
    """
    s = load_source(source_json)
    require(solve(s["A"], s["b"], s["dimension"]) is not None,
            "The native affine source laws are inconsistent")
    if s["existence_promise"]:
        theta0, directions = affine_solution(s["A"], s["b"], s["dimension"])
        require(any(any(dot(f["row"], v) for v in directions) or
                    f["constant"] + dot(f["row"], theta0) > 0 for f in s["forms"]),
                "The native existence promise is inconsistent with the source laws")
    require(cert.get("schema") == "refinement.certificate.v1", "Bad certificate schema")
    require(cert["selection"] == s["selection"], "Certificate names a different source selection")
    probes = {p["id"]: p for p in s["probes"]}
    forms = {f["id"]: f for f in s["forms"]}
    current: dict[str, tuple[F, F]] = {}
    previous_levels: dict[str, int] = {}
    for report in cert["observations"]:
        require(report["selection"] == s["selection"], "Observation source/version mismatch")
        pid, n = report["probe_id"], report["level"]
        require(pid in probes and type(n) is int and n >= 0, "Invalid probe or level")
        require(len(report["interval"]) == 2, "Invalid interval arity")
        lo, hi = vec(report["interval"])
        require(lo <= hi and hi - lo <= F(1, 2 ** n), "Invalid interval width")
        if pid in current:
            old_lo, old_hi = current[pid]
            require(old_lo <= lo <= hi <= old_hi, "Observation is not nested")
            require(n > previous_levels[pid], "A refinement level must increase")
            require(hi - lo <= (old_hi - old_lo) / 2, "Requested halving contract failed")
            require(report.get("acquisition") == "refinement", "Incorrect acquisition label")
            require(report.get("requested_target") in forms, "Missing task dependency")
        else:
            require(n == 0 and report.get("acquisition") == "initial", "Missing initial report")
        current[pid] = lo, hi
        previous_levels[pid] = n
    declared = cert["formulas"]
    require(set(declared) == set(forms), "Formula task IDs differ from source tasks")
    computed: dict[str, tuple[F, F] | None] = {}
    formula_count = inequality_count = 0
    for tid, values in declared.items():
        f = forms[tid]
        intervals = []
        for formula in values:
            formula_count += 1
            require(formula["task_id"] == tid, "Formula target mismatch")
            weights = {k: rational(v) for k, v in formula["weights"].items()}
            require(set(weights) <= set(probes), "Formula references an unknown probe")
            eta = vec(formula["law_multipliers"])
            require(len(eta) == len(s["A"]), "Incorrect law multiplier dimension")
            for coordinate in range(s["dimension"]):
                rhs = sum((w * probes[pid]["row"][coordinate] for pid, w in weights.items()), F(0))
                rhs += sum((v * row[coordinate] for v, row in zip(eta, s["A"])), F(0))
                require(rhs == f["row"][coordinate], "False affine coefficient identity")
            kappa = rational(formula["constant"])
            require(kappa == f["constant"] + dot(eta, s["b"]), "False affine constant identity")
            if all(pid in current for pid in weights):
                lo = hi = kappa
                for pid, w in weights.items():
                    left, right = current[pid]
                    terms = (w * left, w * right)
                    lo += min(terms)
                    hi += max(terms)
                    inequality_count += 2
                intervals.append((lo, hi))
        computed[tid] = ((max(lo for lo, _ in intervals), min(hi for _, hi in intervals))
                         if intervals else None)
        if computed[tid] is not None:
            require(computed[tid][0] <= computed[tid][1], "Contradictory computed task bounds")
    answer = cert["answer"]
    if "selection" in answer:
        ref = answer["selection"]
        require(ref["source_id"] == s["selection"]["id"] and
                ref["source_version"] == s["selection"]["version"], "Answer source/version mismatch")
        require(ref["task_id"] in forms, "Unknown answer target")
        f = forms[ref["task_id"]]
        require(ref["native_index"] == f["native_index"], "Answer changed the native target index")
    proof_kind = cert["proof_kind"]
    if proof_kind == "promise_singleton":
        require(s["existence_promise"] and len(s["forms"]) == 1,
                "Missing singleton existence promise")
        require(answer["kind"] == s["kind"] and
                answer["selection"]["task_id"] == s["forms"][0]["id"],
                "Incorrect singleton promised output")
        if s["kind"] == "sign":
            require(answer["value"] == "positive", "Singleton existence only proves positivity")
    elif proof_kind == "promise_dominance":
        require(s["kind"] == "any_positive" and s["existence_promise"], "Missing existence promise")
        require(answer["kind"] == "any_positive", "Incorrect promised output")
        tid = answer["selection"]["task_id"]
        require(len(cert["dominance"]) == len(forms), "Incomplete dominance proof")
        require({p["lower"] for p in cert["dominance"]} == set(forms), "Dominance omitted a task")
        for proof in cert["dominance"]:
            require(proof["upper"] == tid, "Dominance names a different witness")
            upper, lower = forms[tid], forms[proof["lower"]]
            eta = vec(proof["law_multipliers"])
            require(len(eta) == len(s["A"]), "Bad dominance multiplier dimension")
            for coordinate in range(s["dimension"]):
                require(upper["row"][coordinate] - lower["row"][coordinate] == sum(
                    (v * row[coordinate] for v, row in zip(eta, s["A"])), F(0)),
                    "False dominance coefficient identity")
            gap = upper["constant"] - lower["constant"] + dot(eta, s["b"])
            require(gap == rational(proof["gap"]) and gap >= 0, "False dominance gap")
            inequality_count += 1
    elif proof_kind == "invisible_direction":
        require(s["kind"] == "sign" and answer["kind"] == "invisible_direction", "Wrong access-limit task")
        require(not s["existence_promise"], "The existence promise already fixes this scalar sign")
        v = vec(cert["direction"])
        require(len(v) == s["dimension"], "Incorrect direction dimension")
        require(all(dot(row, v) == 0 for row in s["A"]), "Direction violates source laws")
        require(all(dot(p["row"], v) == 0 for p in s["probes"]), "Direction changes a native observation")
        require(dot(forms[answer["selection"]["task_id"]]["row"], v) != 0,
                "Direction does not change the task")
    elif proof_kind == "interval":
        kind = answer["kind"]
        if kind == "sign":
            require(s["kind"] == "sign", "Task-kind mismatch")
            interval = computed[answer["selection"]["task_id"]]
            require(interval is not None, "Missing sign bound")
            lo, hi = interval
            value = answer["value"]
            require((value == "positive" and lo > 0) or (value == "negative" and hi < 0) or
                    (value == "zero" and lo == hi == 0), "Unsupported exact sign answer")
            inequality_count += 1
        elif kind in {"any_positive", "first_positive"}:
            require(s["kind"] == kind, "Task-kind mismatch")
            tid = answer["selection"]["task_id"]
            interval = computed[tid]
            require(interval is not None and interval[0] > 0, "Returned target is not certified positive")
            inequality_count += 1
            if kind == "first_positive":
                for earlier in s["forms"][:forms[tid]["native_index"]]:
                    old = computed[earlier["id"]]
                    require(old is not None and old[1] <= 0, "Earlier native target not excluded")
                    inequality_count += 1
        elif kind == "none_positive":
            require(s["kind"] != "sign" and not s["existence_promise"], "Incompatible negative verdict")
            require(all(v is not None and v[1] <= 0 for v in computed.values()), "Missing absence bound")
            inequality_count += len(computed)
        else:
            raise ValueError("Unsupported interval output")
    else:
        raise ValueError("Unknown certificate proof kind")
    return {"certificate_present": True, "accepted": True,
            "observation_records_checked": len(cert["observations"]),
            "affine_identities_checked": formula_count,
            "bound_and_verdict_inequalities_checked": inequality_count,
            "fixture_values_read": 0}
