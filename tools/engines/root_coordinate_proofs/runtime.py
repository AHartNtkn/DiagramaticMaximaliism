"""Exact interaction consuming generated chart decoders and compiled edits."""
from fractions import Fraction
import copy

import exact
from contract import formula_value, signs_at, sample_record, task_evidence_indices, ptext, formula_text
from geometry import locate, decode, same_tuple, root_evidence, stack_roots, scalar_label


class Session:
    def __init__(self, request, program, view="normalized"):
        from checker import check_program
        # Bind the running interaction to the exact snapshot that is validated.
        request, program = copy.deepcopy(request), copy.deepcopy(program)
        check_program(request, program)
        if view not in program["atlas"]["views"]:
            raise ValueError("unknown generated view")
        self.request, self.program = request, program
        self.atlas, self.view = program["atlas"], view
        self.problem, self.point = self.atlas["problem"], None

    def _read_state(self, record):
        if not isinstance(record, dict) or set(record) != set(self.problem["variables"]):
            raise ValueError("an explicit exact value for every source variable is required")
        data = [str(v) if type(v) is int else v for v in (record[n] for n in self.problem["variables"])]
        point = exact.deserialize_sample(data)
        if not formula_value(self.problem["source"], signs_at(self.problem, point)):
            raise ValueError("state violates the model or source window")
        return point

    def set_state(self, record):
        self.point = self._read_state(record)
        return self.snapshot()

    def set_chart(self, location):
        point = decode(self.atlas, location)
        if not formula_value(self.problem["source"], signs_at(self.problem, point)):
            raise ValueError("decoded state violates the independently bound source")
        self.point = point
        return self.snapshot()

    def snapshot(self):
        if self.point is None:
            raise ValueError("no current source state")
        problem, point = self.problem, self.point
        location = locate(self.atlas, point)
        if not same_tuple(point, decode(self.atlas, location)):
            raise ValueError("generated chart encoder and decoder disagree")
        signs = signs_at(problem, point)
        coordinates = {}
        for axis, value in zip(self.atlas["views"][self.view]["axes"], point):
            coordinates[axis["display"]] = exact.ra_serialize(Fraction(axis["scale"])*value+Fraction(axis["offset"]))
        evidence = []
        for i in task_evidence_indices(problem):
            reduction = next((r for r in self.atlas["reductions"] if r["target_polynomial"] == i), None)
            poly = reduction["reduced_polynomial"] if reduction else problem["polynomials"][i]
            row = root_evidence(poly, problem["variables"], point)
            if reduction:
                row["identity"] = (ptext(problem["polynomials"][i], problem["variables"]) + " = (" +
                                   ptext(poly, problem["variables"]) + ") + (" +
                                   ptext(reduction["multiplier"], problem["variables"]) + ")*(" +
                                   ptext(problem["polynomials"][reduction["equation"]], problem["variables"]) +
                                   "). The last factor is zero on every legal source chart. " + row["identity"])
            evidence.append(row)
        result = {"title": self.request.get("name", "Generated proof diagram"),
                  "source": sample_record(problem, point), "location": location,
                  "chart_id": location["chart_id"], "view": self.view,
                  "view_coordinates": coordinates,
                  "view_axes": copy.deepcopy(self.atlas["views"][self.view]["axes"]),
                  "current_hypotheses": formula_value(problem["hypotheses"], signs),
                  "current_claim": formula_value(problem["claim"], signs) if problem["claim"] else None,
                  "theorem_status": self.atlas["verdict"]["status"], "verdict": copy.deepcopy(self.atlas["verdict"]), "evidence": evidence,
                  "note": "Exact root order, multiplicities and Sturm certificates govern inference. Screen positions are illustrative. The chart id and every parameter are explicit source-state witnesses.",
                  "assumptions": "Source: " + formula_text(problem["source"], problem) +
                                 "; H: " + formula_text(problem["hypotheses"], problem) +
                                 ("; claim: " + formula_text(problem["claim"], problem) if problem["claim"] else
                                  "; task: " + problem["task"]["kind"]),
                  "uniform_cells": [{"chart": row["chart_id"],
                                     "parameters": len(next(c for c in self.atlas["charts"] if c["id"] == row["chart_id"])["parameters"]),
                                     "hypotheses": row["hypotheses"], "claim": row["claim"],
                                     "task_signs": [row["signs"][i] for i in row["evidence_polynomials"]]}
                                    for row in self.atlas["inference"]]}
        if problem["condition"] is not None:
            result["assumptions"] += "; witness condition: " + formula_text(problem["condition"], problem)
            result["current_condition"] = formula_value(problem["condition"], signs)
        if problem["expression"] is not None:
            result["value_expression"] = ptext(problem["polynomials"][problem["expression"]], problem["variables"])
            result["value"] = exact.ra_serialize(exact.evaluate(problem["polynomials"][problem["expression"]], point))
        if problem["classifiers"]:
            chart = next(c for c in self.atlas["charts"] if c["id"] == location["chart_id"])
            base_id = chart["path"][0]["cell"]
            result["fiber_counts"] = [copy.deepcopy(next(row for row in self.atlas["fiber_rows"]
                                                         if row["parameter_cell"] == base_id))]
            result["fiber_parameter"] = problem["task"]["parameter"]
            for name, f in problem["classifiers"].items():
                result["assumptions"] += "; " + name + ": " + formula_text(f, problem)
            selection = problem["task"].get("select")
            if selection:
                result["assumptions"] += "; selected fibres have " + str(selection["count"]) + " members of class " + selection["class"]
            result["classification"] = {k: formula_value(f, signs) for k, f in problem["classifiers"].items()}
        return result

    def _completion_samples(self, edit):
        completion = edit["completion"]
        cells = {c["id"]: c for c in completion["cad"]["cells"]}
        out = []
        for cellid in completion["target_cells"]:
            cell = cells[cellid]
            missing = dict(zip(completion["slice"]["variables"], cell["sample"]))
            record = {v: edit["values"].get(v, missing.get(v)) for v in self.problem["variables"]}
            out.append({"cell": cellid, "dimension": cell["dimension"], "source": copy.deepcopy(record)})
        return out

    def edit(self, identifier, choice=None, witness=None):
        if self.point is None:
            raise ValueError("no current source state")
        edit = next((e for e in self.program["edits"] if e["id"] == identifier), None)
        if edit is None:
            raise ValueError("unknown edit")
        if choice is not None and witness is not None:
            raise ValueError("Supply either a candidate choice or a source witness, not both")
        if edit["kind"] == "map" and (choice is not None or witness is not None):
            raise ValueError("A polynomial map has a determined image and takes no choice or witness")
        before = self.snapshot()
        source = list(self.point)
        signs = signs_at(self.problem, source)
        if not formula_value(edit["guard"], signs):
            return {"status": "DISABLED", "reason": "source edit guard is false", "before": before}
        if edit["kind"] == "map":
            target = [exact.evaluate(p, source) for p in edit["images"]]
            if not formula_value(self.problem["source"], signs_at(self.problem, target)):
                return {"status": "OUTSIDE_EDIT_DOMAIN", "reason": "specified update leaves the source",
                        "attempted_target": sample_record(self.problem, target), "before": before}
            restored = decode(self.atlas, before["location"])
            chart_target = [exact.evaluate(p, restored) for p in edit["images"]]
            axes = self.atlas["views"][self.view]["axes"]
            displayed = [Fraction(a["scale"])*s+Fraction(a["offset"]) for a, s in zip(axes, source)]
            displayed_target = [exact.evaluate(p, displayed) for p in edit["display_updates"][self.view]]
            affine_target = [(z-Fraction(a["offset"]))/Fraction(a["scale"])
                             for z, a in zip(displayed_target, axes)]
            commutes = same_tuple(target, chart_target) and same_tuple(target, affine_target)
            if not commutes:
                raise ValueError("compiled edit does not commute with the actual chart/view decoder")
            path_data = {"edit_then_display_source": sample_record(self.problem, target),
                         "decode_chart_then_edit_source": sample_record(self.problem, chart_target),
                         "edit_display_then_decode_source": sample_record(self.problem, affine_target)}
            relation_deterministic = True
        else:
            cardinality = edit["completion"]["cardinality"]
            candidates = self._completion_samples(edit)
            if cardinality == 0:
                return {"status": "OUTSIDE_EDIT_DOMAIN", "reason": "no legal target satisfies the assignment",
                        "before": before, "candidates": []}
            if witness is not None:
                target = self._read_state(witness)
                for name, expected in edit["values"].items():
                    if exact.ra_sgn(target[self.problem["variables"].index(name)]-Fraction(expected)):
                        raise ValueError("selected witness violates the target assignment")
            elif choice is not None:
                if type(choice) is not int or not 0 <= choice < len(candidates):
                    raise ValueError("choice must index an explicitly listed completion sample")
                target = self._read_state(candidates[choice]["source"])
            elif cardinality == 1:
                target = self._read_state(candidates[0]["source"])
            else:
                return {"status": "AMBIGUOUS", "reason": "multiple source states satisfy the assignment; select an explicit witness",
                        "cardinality": cardinality, "candidates": candidates, "before": before}
            restored = decode(self.atlas, before["location"])
            commutes = same_tuple(source, restored) and formula_value(edit["guard"], signs_at(self.problem, restored))
            relation_deterministic = cardinality == 1
            target_location = locate(self.atlas, target)
            decoded_target = decode(self.atlas, target_location)
            commutes = commutes and same_tuple(target, decoded_target)
            path_data = {"selected_target_witness": sample_record(self.problem, target),
                         "assignment_then_display_source": sample_record(self.problem, target),
                         "decode_then_same_assignment_witness_source": sample_record(self.problem, decoded_target),
                         "justification": "The checked completion set is source independent after the guard. Both paths use the same explicit target witness; a singleton needs no choice."}
        self.point = target
        after = self.snapshot()
        if not same_tuple(target, decode(self.atlas, after["location"])):
            raise ValueError("target chart lost the selected state")
        return {"status": "APPLIED", "before": before, "after": after, "commutes": commutes,
                "relation_deterministic": relation_deterministic,
                "chart_changed": before["chart_id"] != after["chart_id"],
                "hypotheses_changed": before["current_hypotheses"] != after["current_hypotheses"],
                "current_claim_changed": before["current_claim"] != after["current_claim"],
                "proof_transport": "recomputed_on_same_chart" if before["chart_id"] == after["chart_id"] else "recomputed_on_target_chart",
                "paths": path_data}

    def fiber_at(self, parameter):
        if self.problem["task"]["kind"] != "fiber_count":
            raise ValueError("this task does not request fibre counts")
        value = exact.deserialize_sample([str(parameter) if type(parameter) is int else parameter])[0]
        roots = stack_roots(self.atlas, 1, [], [value])
        equal = next((j for j, r in enumerate(roots) if exact.ra_sgn(value-r) == 0), None)
        index = 2*equal+1 if equal is not None else 2*sum(exact.ra_sgn(value-r) > 0 for r in roots)
        base = next(cell for cell in self.atlas["cad"]["cells"] if cell["id"] == 0)
        base_id = base["children"][index]
        row = next((r for r in self.atlas["fiber_rows"] if r["parameter_cell"] == base_id), None)
        if row is None:
            raise ValueError("parameter outside its source window")
        points = []
        for candidate in stack_roots(self.atlas, 2, [value], [value]):
            point = [value, candidate]
            signs = signs_at(self.problem, point)
            if formula_value(self.problem["source"], signs) and formula_value(self.problem["hypotheses"], signs):
                points.append({"source": sample_record(self.problem, point),
                               "classifications": {name: formula_value(f, signs) for name, f in self.problem["classifiers"].items()}})
        return {"parameter": exact.ra_serialize(value), "parameter_cell": base_id,
                "total": row["total"], "class_counts": dict(row["class_counts"]),
                "selected": row["selected"], "section_states": points,
                "note": "Section states are exhaustive when total is finite; continuum fibres additionally include the certified sectors."}
