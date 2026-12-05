"""Exact synthesis for finite deterministic native operations and full scans of raw pages."""
from __future__ import annotations

import itertools
import json
from collections import Counter
from dataclasses import dataclass
from typing import Any, Iterable, Optional


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def natural(value: Any, description: str) -> int:
    require(type(value) is int and value >= 0, description + " must be a nonnegative integer")
    return value


def index_of(values: Iterable[int], base: int) -> int:
    index = 0
    for value in values:
        index = base * index + value
    return index


def all_tuples(size: int, arity: int):
    return itertools.product(range(size), repeat=arity)


def json_key(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def output_index(value: Any, size: int, description: str) -> Optional[int]:
    if value is None:
        return None
    require(type(value) is int and 0 <= value < size, description + " is not a valid index")
    return value


@dataclass(frozen=True)
class Operation:
    name: str
    arity: int
    table: tuple[Optional[int], ...]

    def apply(self, states: tuple[int, ...], size: int) -> Optional[int]:
        return self.table[index_of(states, size)]


@dataclass(frozen=True)
class Native:
    states: tuple[str, ...]
    reads: dict[str, tuple[Any, ...]]
    operations: tuple[Operation, ...]
    witness_costs: tuple[int, ...]
    read_costs: dict[str, int]

    @classmethod
    def from_data(cls, data: dict) -> "Native":
        states = tuple(data["states"])
        require(bool(states) and all(isinstance(x, str) for x in states)
                and len(set(states)) == len(states), "native states must be distinct strings")
        n = len(states)
        reads = {str(name): tuple(table) for name, table in data.get("reads", {}).items()}
        require(all(len(table) == n for table in reads.values()), "wrong read-table length")
        for table in reads.values():
            for answer in table:
                json_key(answer)
        operations = []
        for raw in data.get("operations", []):
            name = raw["name"]
            require(isinstance(name, str), "operation name must be a string")
            arity = natural(raw["arity"], "operation arity")
            table = tuple(output_index(v, n, name) for v in raw["table"])
            require(len(table) == n ** arity, "wrong native operation table length")
            operations.append(Operation(name, arity, table))
        require(len({op.name for op in operations}) == len(operations),
                "operation names must be distinct")
        witnesses = tuple(natural(x, "witness cost")
                          for x in data.get("witness_costs", [0] * n))
        require(len(witnesses) == n, "wrong witness-cost length")
        read_costs = {name: natural(data.get("read_costs", {}).get(name, 0), "read cost")
                      for name in reads}
        return cls(states, reads, tuple(operations), witnesses, read_costs)

    def operation(self, name: str) -> Operation:
        return next(op for op in self.operations if op.name == name)


@dataclass(frozen=True)
class Create:
    name: str
    output: int
    cost: int


@dataclass(frozen=True)
class Plan:
    name: str
    arity: int
    table: tuple[Optional[int], ...]
    costs: tuple[int, ...]


@dataclass(frozen=True)
class Medium:
    pages: tuple[str, ...]
    scan_costs: tuple[int, ...]
    creates: tuple[Create, ...]
    plans: tuple[Plan, ...]
    handoff_costs: tuple[int, ...]
    refusal_cost: int

    @classmethod
    def from_data(cls, data: dict) -> "Medium":
        pages = tuple(data["pages"])
        require(bool(pages) and all(isinstance(x, str) for x in pages)
                and len(set(pages)) == len(pages), "raw pages must be distinct strings")
        m = len(pages)
        scans = tuple(natural(x, "scan cost") for x in data["scan_costs"])
        handoffs = tuple(natural(x, "handoff cost")
                         for x in data.get("handoff_costs", [0] * m))
        require(len(scans) == len(handoffs) == m, "wrong page-cost length")
        creates = []
        for raw in data["creates"]:
            out = output_index(raw["output"], m, "creation output")
            require(out is not None, "creation output cannot be null")
            require(isinstance(raw["name"], str), "creation name must be a string")
            creates.append(Create(raw["name"], out, natural(raw["cost"], "creation cost")))
        require(len({p.name for p in creates}) == len(creates),
                "creation names must be distinct")
        plans = []
        for raw in data.get("plans", []):
            name = raw["name"]
            require(isinstance(name, str), "physical plan name must be a string")
            arity = natural(raw["arity"], "plan arity")
            require(arity >= 1, "use creates for zero-input physical plans")
            table = tuple(output_index(v, m, name) for v in raw["table"])
            require(len(table) == m ** arity, "wrong physical plan table length")
            if "costs" in raw:
                costs = tuple(natural(x, "physical plan cost") for x in raw["costs"])
            else:
                costs = (natural(raw["cost"], "physical plan cost"),) * len(table)
            require(len(costs) == len(table), "wrong physical plan cost-table length")
            plans.append(Plan(name, arity, table, costs))
        require(len({p.name for p in plans}) == len(plans), "physical plan names must be distinct")
        return cls(pages, scans, tuple(creates), tuple(plans), handoffs,
                   natural(data.get("refusal_cost", 0), "refusal cost"))

    def options(self, inputs: tuple[int, ...]):
        if not inputs:
            for plan in self.creates:
                yield {"kind": "create", "name": plan.name,
                       "output": plan.output, "physical_cost": plan.cost}
        else:
            row = index_of(inputs, len(self.pages))
            for plan in self.plans:
                if plan.arity == len(inputs) and plan.table[row] is not None:
                    yield {"kind": "plan", "name": plan.name,
                           "output": plan.table[row], "physical_cost": plan.costs[row]}


def canonical_blocks(signatures: list[Any]) -> tuple[int, ...]:
    by_signature = {}
    result = []
    for signature in signatures:
        key = json_key(signature)
        if key not in by_signature:
            by_signature[key] = len(by_signature)
        result.append(by_signature[key])
    return tuple(result)


def one_hole_contexts(native: Native):
    n = len(native.states)
    for operation in native.operations:
        for hole in range(operation.arity):
            for fixed in all_tuples(n, operation.arity - 1):
                arguments = list(fixed)
                arguments.insert(hole, None)
                yield operation, hole, tuple(arguments)


def plug(arguments: tuple[Optional[int], ...], hole: int, state: int) -> tuple[int, ...]:
    values = list(arguments)
    values[hole] = state
    return tuple(values)


def evaluate_experiment(native: Native, state: int, experiment: dict) -> Any:
    kind = experiment["kind"]
    if kind == "read":
        return native.reads[experiment["name"]][state]
    operation = native.operation(experiment["operation"])
    args = plug(tuple(experiment["arguments"]), experiment["hole"], state)
    successor = operation.apply(args, len(native.states))
    if kind == "enabled":
        return successor is not None
    if successor is None:
        return {"undefined": True}
    return evaluate_experiment(native, successor, experiment["then"])


def contextual_congruence(native: Native) -> dict:
    """Compute the largest congruence and finite experiments separating its classes."""
    n = len(native.states)
    read_names = sorted(native.reads)
    signatures = [[native.reads[name][state] for name in read_names] for state in range(n)]
    partition = canonical_blocks(signatures)
    witnesses: dict[tuple[int, int], dict] = {}
    for a, b in itertools.combinations(range(n), 2):
        for name in read_names:
            if json_key(native.reads[name][a]) != json_key(native.reads[name][b]):
                witnesses[a, b] = {"kind": "read", "name": name}
                break
    contexts = list(one_hole_contexts(native))
    iterations = [list(partition)]
    while True:
        context_results = []
        for operation, hole, arguments in contexts:
            row = [operation.apply(plug(arguments, hole, x), n) for x in range(n)]
            context_results.append(row)
        new_signatures = [
            [partition[x]] + [None if row[x] is None else partition[row[x]]
                              for row in context_results]
            for x in range(n)
        ]
        refined = canonical_blocks(new_signatures)
        if refined == partition:
            break
        for a, b in itertools.combinations(range(n), 2):
            if partition[a] != partition[b] or refined[a] == refined[b]:
                continue
            for (operation, hole, arguments), row in zip(contexts, context_results):
                ra, rb = row[a], row[b]
                if (ra is None) != (rb is None):
                    witnesses[a, b] = {"kind": "enabled", "operation": operation.name,
                                       "hole": hole, "arguments": list(arguments)}
                    break
                if ra is not None and rb is not None and partition[ra] != partition[rb]:
                    prior = witnesses[tuple(sorted((ra, rb)))]
                    witnesses[a, b] = {"kind": "context", "operation": operation.name,
                                       "hole": hole, "arguments": list(arguments), "then": prior}
                    break
            require((a, b) in witnesses, "refinement omitted a separating experiment")
        partition = refined
        iterations.append(list(partition))
    classes = [[x for x in range(n) if partition[x] == q] for q in range(max(partition) + 1)]
    representatives = [min(xs, key=lambda x: (native.witness_costs[x], x)) for xs in classes]
    quotient_operations = {}
    for operation in native.operations:
        rows = []
        for qs in all_tuples(len(classes), operation.arity):
            args = tuple(representatives[q] for q in qs)
            out = operation.apply(args, n)
            answer = None if out is None else partition[out]
            for actual in itertools.product(*(classes[q] for q in qs)):
                value = operation.apply(tuple(actual), n)
                require((None if value is None else partition[value]) == answer,
                        "stable partition is not a congruence")
            rows.append(answer)
        quotient_operations[operation.name] = rows
    separators = []
    for a, b in itertools.combinations(range(n), 2):
        if partition[a] != partition[b]:
            experiment = witnesses[a, b]
            va = evaluate_experiment(native, a, experiment)
            vb = evaluate_experiment(native, b, experiment)
            require(json_key(va) != json_key(vb), "invalid separating experiment")
            separators.append({"states": [a, b], "experiment": experiment,
                               "answers": [va, vb]})
    return {"classes": classes, "state_to_class": list(partition),
            "representatives": representatives, "iterations": iterations,
            "quotient_operations": quotient_operations, "separators": separators}


def create_choices(medium: Medium) -> dict[int, dict]:
    choices = {}
    for plan in medium.creates:
        total = plan.cost + medium.handoff_costs[plan.output]
        entry = {"kind": "create", "name": plan.name, "output": plan.output,
                 "physical_cost": plan.cost, "cost": total}
        if plan.output not in choices or (total, plan.name) < (
                choices[plan.output]["cost"], choices[plan.output]["name"]):
            choices[plan.output] = entry
    return choices


def compile_assignment(native: Native, medium: Medium, congruence: dict,
                       decoder: tuple[int, ...], required_legal: tuple[int, ...]) -> tuple[Optional[dict], dict]:
    classes = congruence["classes"]
    representatives = congruence["representatives"]
    count = len(classes)
    legal = tuple(p for p, q in enumerate(decoder) if q >= 0)
    if any(decoder[p] < 0 for p in required_legal):
        return None, {"kind": "required-page-rejected"}
    if set(decoder) - {-1} != set(range(count)):
        return None, {"kind": "class-not-expressible"}
    creates = create_choices(medium)
    for page in legal:
        if page not in creates:
            return None, {"kind": "accepted-page-not-authorable", "page": page}
    costs = {"author": [], "read": [], "witness": [], "operation": [], "reject": []}
    authoring = [{"page": p, **creates[p]} for p in legal]
    costs["author"] = [x["cost"] for x in authoring]
    preferred = [min((p for p in legal if decoder[p] == q),
                     key=lambda p: (creates[p]["cost"], p)) for q in range(count)]
    readings = []
    for page in legal:
        q = decoder[page]
        witness = representatives[q]
        costs["witness"].append(medium.scan_costs[page] + native.witness_costs[witness])
        answers = {}
        for name, table in native.reads.items():
            answers[name] = table[witness]
            costs["read"].append(medium.scan_costs[page] + native.read_costs[name])
        readings.append({"page": page, "class": q, "native_witness": witness,
                         "answers": answers,
                         "witness_cost": medium.scan_costs[page] + native.witness_costs[witness]})
    for page, q in enumerate(decoder):
        if q < 0:
            costs["reject"].append(medium.scan_costs[page] + medium.refusal_cost)
    policies = {}
    checked_tuples = 0
    for operation in native.operations:
        rows = []
        for inputs in itertools.product(legal, repeat=operation.arity):
            checked_tuples += 1
            qs = tuple(decoder[p] for p in inputs)
            result = congruence["quotient_operations"][operation.name][index_of(qs, count)]
            scan_cost = sum(medium.scan_costs[p] for p in inputs)
            if result is None:
                cost = scan_cost + medium.refusal_cost
                entry = {"inputs": list(inputs), "refuse": True, "cost": cost}
            else:
                options = []
                for plan in medium.options(tuple(inputs)):
                    output = plan["output"]
                    if decoder[output] == result:
                        cost = (scan_cost + plan["physical_cost"] + medium.handoff_costs[output]
                                + native.witness_costs[representatives[result]])
                        options.append({**plan, "cost": cost})
                if not options:
                    return None, {"kind": "missing-physical-implementation",
                                  "operation": operation.name, "inputs": list(inputs),
                                  "native_classes": list(qs), "required_output_class": result}
                chosen = min(options, key=lambda x: (x["cost"], x["output"], x["kind"], x["name"]))
                cost = chosen["cost"]
                entry = {"inputs": list(inputs), "refuse": False, **chosen}
            costs["operation"].append(cost)
            rows.append(entry)
        policies[operation.name] = rows
    maxima = {name: max(values, default=0) for name, values in costs.items()}
    candidate = {"decoder": list(decoder), "legal_pages": list(legal),
                 "authoring": authoring, "preferred_emitter": preferred,
                 "readback": readings, "policies": policies,
                 "worst_cost": max(maxima.values()), "cost_maxima": maxima,
                 "checked_raw_operation_tuples": checked_tuples}
    return candidate, {}


def synthesize(native: Native, medium: Medium, *, required_legal: Iterable[int] = (),
               budget: Optional[int] = None, include_rejections: bool = True) -> dict:
    """Enumerate every public decoder; return an optimum or a replayable exhaustion."""
    required = tuple(sorted(set(required_legal)))
    require(all(type(p) is int and 0 <= p < len(medium.pages) for p in required),
            "invalid required raw page")
    if budget is not None:
        natural(budget, "budget")
    congruence = contextual_congruence(native)
    count = len(congruence["classes"])
    best = None
    optimal_decoders = []
    rejection_counts = Counter()
    rejections = []
    checked = 0
    for assignment in itertools.product(range(-1, count), repeat=len(medium.pages)):
        checked += 1
        candidate, failure = compile_assignment(native, medium, congruence, assignment, required)
        if candidate is None:
            rejection_counts[failure["kind"]] += 1
            if include_rejections:
                rejections.append({"decoder": list(assignment), **failure})
            continue
        if best is None or candidate["worst_cost"] < best["worst_cost"]:
            best = candidate
            optimal_decoders = [list(assignment)]
        elif candidate["worst_cost"] == best["worst_cost"]:
            optimal_decoders.append(list(assignment))
    feasible = best is not None and (budget is None or best["worst_cost"] <= budget)
    report = {"status": "feasible" if feasible else "infeasible",
              "scope": "finite deterministic quotient; full scan; listed physical plans",
              "objective": "minimum worst per-request declared cost",
              "budget": budget, "required_legal": list(required), "congruence": congruence,
              "assignments_examined": checked,
              "rejection_counts": dict(sorted(rejection_counts.items())),
              "optimal_decoder_count": len(optimal_decoders),
              "optimal_decoders": optimal_decoders,
              "solution": best if feasible else None}
    if include_rejections:
        report["rejection_certificate"] = rejections
    if best is not None:
        report["minimum_cost"] = best["worst_cost"]
    if not feasible:
        if best is not None:
            report["counterexample"] = {"kind": "budget-below-exact-minimum",
                                        "budget": budget, "required": best["worst_cost"],
                                        "best_unbudgeted_solution": best}
        elif len(create_choices(medium)) < count:
            report["counterexample"] = {
                "kind": "insufficient-observable-authorable-pages",
                "native_context_classes": count, "authorable_pages": len(create_choices(medium)),
                "proof": "Every native class needs a distinct accepted raw page.",
                "separators": congruence["separators"]}
        else:
            local = next((row for row in rejections
                          if row["kind"] == "missing-physical-implementation"),
                         rejections[0] if rejections else None)
            report["counterexample"] = {"kind": "all-decoder-assignments-refuted",
                                        "assignments": checked,
                                        "first_local_failure": local}
    return report


def verify_solution(native: Native, medium: Medium, report: dict, *,
                    required_legal: Optional[Iterable[int]] = None,
                    budget: Optional[int] = None) -> dict:
    """Check public policies against all actual native readings of every legal raw tuple.

    Verification directly evaluates native operation tables for every compatible
    native tuple. It does not use quotient operation tables to decide correctness.
    """
    solution = report["solution"]
    require(solution is not None, "report has no feasible solution")
    classes = report["congruence"]["classes"]
    decoder = solution["decoder"]
    require(len(decoder) == len(medium.pages), "wrong decoder length")
    require(all(type(q) is int and -1 <= q < len(classes) for q in decoder), "invalid class index")
    require(sorted(x for group in classes for x in group) == list(range(len(native.states))),
            "classes do not partition native states")
    native_class = {x: q for q, group in enumerate(classes) for x in group}
    legal = [p for p, q in enumerate(decoder) if q >= 0]
    require(legal == solution["legal_pages"], "wrong legal-page set")
    require({decoder[p] for p in legal} == set(range(len(classes))), "native class omitted")
    required = report.get("required_legal", []) if required_legal is None else list(required_legal)
    require(all(type(p) is int and 0 <= p < len(medium.pages) for p in required),
            "invalid independently required raw page")
    require(set(required).issubset(legal), "an independently required raw page is rejected")
    require(set(report.get("required_legal", [])).issubset(legal),
            "a report-declared required raw page is rejected")
    author_rows = {row["page"]: row for row in solution["authoring"]}
    require(set(author_rows) == set(legal), "not every legal page is authorable")
    require(len(author_rows) == len(solution["authoring"]), "duplicate authoring page")
    preferred = solution["preferred_emitter"]
    require(len(preferred) == len(classes)
            and all(p in legal and decoder[p] == q for q, p in enumerate(preferred)),
            "preferred emitter has the wrong meaning")
    for page, row in author_rows.items():
        require(row["output"] == page, "creation row names inconsistent output pages")
        require(any(c.name == row["name"] and c.output == page and c.cost == row["physical_cost"]
                    for c in medium.creates), "unavailable creation plan")
        require(row["cost"] == row["physical_cost"] + medium.handoff_costs[page],
                "incorrect creation cost")
    reading_rows = {row["page"]: row for row in solution["readback"]}
    require(set(reading_rows) == set(legal), "readback omits legal page")
    require(len(reading_rows) == len(solution["readback"]), "duplicate readback page")
    for page in legal:
        row = reading_rows[page]
        group = classes[decoder[page]]
        require(row["class"] == decoder[page], "readback class disagrees with decoder")
        require(row["native_witness"] in group, "native witness is outside the possible class")
        require(set(row["answers"]) == set(native.reads), "wrong readback answer fields")
        require(row["witness_cost"] == medium.scan_costs[page]
                + native.witness_costs[row["native_witness"]], "incorrect native-witness cost")
        for name, table in native.reads.items():
            require(all(json_key(table[x]) == json_key(row["answers"][name]) for x in group),
                    "readback disagrees with an admissible native state")
    checked_raw = 0
    checked_native = 0
    operation_costs = []
    for operation in native.operations:
        rows = {tuple(row["inputs"]): row for row in solution["policies"][operation.name]}
        require(len(rows) == len(solution["policies"][operation.name]), "duplicate policy input tuple")
        required_inputs = set(itertools.product(legal, repeat=operation.arity))
        require(set(rows) == required_inputs, "policy omits or adds a raw input tuple")
        for inputs, row in rows.items():
            checked_raw += 1
            require(type(row["refuse"]) is bool, "refusal flag must be Boolean")
            states = itertools.product(*(classes[decoder[p]] for p in inputs))
            native_results = []
            for actual in states:
                checked_native += 1
                native_results.append(operation.apply(tuple(actual), len(native.states)))
            if row["refuse"]:
                require(all(value is None for value in native_results),
                        "policy refuses a native operation that was promised")
                expected_cost = sum(medium.scan_costs[p] for p in inputs) + medium.refusal_cost
            else:
                output = row["output"]
                require(0 <= output < len(decoder) and decoder[output] >= 0,
                        "policy produces an illegal page")
                require(all(value is not None and native_class[value] == decoder[output]
                            for value in native_results), "assembly does not preserve native meaning")
                require(any(p["kind"] == row["kind"] and p["name"] == row["name"]
                            and p["output"] == output and p["physical_cost"] == row["physical_cost"]
                            for p in medium.options(inputs)), "physical plan cannot produce stated output")
                witness = reading_rows[output]["native_witness"]
                expected_cost = (sum(medium.scan_costs[p] for p in inputs) + row["physical_cost"]
                                 + medium.handoff_costs[output] + native.witness_costs[witness])
            require(row["cost"] == expected_cost, "incorrect operation cost")
            operation_costs.append(expected_cost)
    maxima = {
        "author": max((row["cost"] for row in author_rows.values()), default=0),
        "read": max((medium.scan_costs[p] + native.read_costs[name]
                     for p in legal for name in native.reads), default=0),
        "witness": max((medium.scan_costs[p]
                        + native.witness_costs[reading_rows[p]["native_witness"]]
                        for p in legal), default=0),
        "operation": max(operation_costs, default=0),
        "reject": max((medium.scan_costs[p] + medium.refusal_cost
                       for p, q in enumerate(decoder) if q < 0), default=0)}
    require(maxima == solution["cost_maxima"], "cost maxima do not match replay")
    require(max(maxima.values()) == solution["worst_cost"], "wrong worst request cost")
    if report.get("budget") is not None:
        require(solution["worst_cost"] <= report["budget"], "budget exceeded")
    if budget is not None:
        natural(budget, "independent budget")
        require(solution["worst_cost"] <= budget, "independent input budget exceeded")
    return {"verified": True, "raw_operation_tuples": checked_raw,
            "native_operation_tuples": checked_native, "worst_cost": solution["worst_cost"]}
