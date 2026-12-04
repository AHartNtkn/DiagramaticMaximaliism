"""Interfaces for loop-free guarded calculations with named spend limits."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Dict, Iterable, Mapping, Optional, Sequence, Tuple, Union


class BoolExpr:
    """Base type of the finite pure Boolean syntax."""


@dataclass(frozen=True)
class Const(BoolExpr):
    value: bool

    def __post_init__(self) -> None:
        if type(self.value) is not bool:
            raise TypeError("A Boolean literal must be a bool.")


@dataclass(frozen=True)
class Var(BoolExpr):
    name: str

    def __post_init__(self) -> None:
        check_name(self.name)


@dataclass(frozen=True)
class Not(BoolExpr):
    term: BoolExpr


@dataclass(frozen=True)
class And(BoolExpr):
    left: BoolExpr
    right: BoolExpr


@dataclass(frozen=True)
class Or(BoolExpr):
    left: BoolExpr
    right: BoolExpr


@dataclass(frozen=True)
class Xor(BoolExpr):
    left: BoolExpr
    right: BoolExpr


def check_name(name: str) -> None:
    if not isinstance(name, str) or not name:
        raise ValueError("Declaration names must be nonempty strings.")


def free_variables(term: BoolExpr) -> frozenset[str]:
    if isinstance(term, Const):
        return frozenset()
    if isinstance(term, Var):
        return frozenset((term.name,))
    if isinstance(term, Not):
        return free_variables(term.term)
    if isinstance(term, (And, Or, Xor)):
        return free_variables(term.left) | free_variables(term.right)
    raise TypeError(f"Unknown Boolean syntax: {term!r}")


def evaluate_boolean(term: BoolExpr, values: Mapping[str, bool]) -> bool:
    if isinstance(term, Const):
        return term.value
    if isinstance(term, Var):
        if term.name not in values:
            raise ValueError(f"Missing Boolean declaration: {term.name}")
        result = values[term.name]
        if type(result) is not bool:
            raise TypeError(f"Non-Boolean value for {term.name}: {result!r}")
        return result
    if isinstance(term, Not):
        return not evaluate_boolean(term.term, values)
    if isinstance(term, And):
        return evaluate_boolean(term.left, values) and evaluate_boolean(term.right, values)
    if isinstance(term, Or):
        return evaluate_boolean(term.left, values) or evaluate_boolean(term.right, values)
    if isinstance(term, Xor):
        return evaluate_boolean(term.left, values) != evaluate_boolean(term.right, values)
    raise TypeError(f"Unknown Boolean syntax: {term!r}")


def substitute_boolean(term: BoolExpr, substitution: Mapping[str, BoolExpr]) -> BoolExpr:
    if isinstance(term, Const):
        return term
    if isinstance(term, Var):
        return substitution.get(term.name, term)
    if isinstance(term, Not):
        return Not(substitute_boolean(term.term, substitution))
    if isinstance(term, (And, Or, Xor)):
        return type(term)(substitute_boolean(term.left, substitution),
                          substitute_boolean(term.right, substitution))
    raise TypeError(f"Unknown Boolean syntax: {term!r}")


def boolean_text(term: BoolExpr) -> str:
    if isinstance(term, Const):
        return "True" if term.value else "False"
    if isinstance(term, Var):
        return term.name
    if isinstance(term, Not):
        return f"not ({boolean_text(term.term)})"
    symbols = {And: "&&", Or: "||", Xor: "/="}
    if type(term) in symbols:
        return f"({boolean_text(term.left)} {symbols[type(term)]} {boolean_text(term.right)})"
    raise TypeError(f"Unknown Boolean syntax: {term!r}")


def conjunction(terms: Iterable[BoolExpr]) -> BoolExpr:
    items = tuple(terms)
    if not items:
        return Const(True)
    result = items[0]
    for item in items[1:]:
        result = And(result, item)
    return result


def disjunction(terms: Iterable[BoolExpr]) -> BoolExpr:
    items = tuple(terms)
    if not items:
        return Const(False)
    result = items[0]
    for item in items[1:]:
        result = Or(result, item)
    return result


def valuations(names: Sequence[str]) -> Iterable[Dict[str, bool]]:
    for bits in product((False, True), repeat=len(names)):
        yield dict(zip(names, bits))


def dnf(names: Sequence[str], rows: Iterable[Sequence[bool]]) -> BoolExpr:
    minterms = []
    for row in rows:
        if len(row) != len(names):
            raise ValueError("DNF row has the wrong arity.")
        minterms.append(conjunction(Var(name) if value else Not(Var(name))
                                   for name, value in zip(names, row)))
    return disjunction(minterms)


@dataclass(frozen=True)
class GuardedSpend:
    ticket: str
    guard: BoolExpr

    def __post_init__(self) -> None:
        check_name(self.ticket)
        free_variables(self.guard)


@dataclass(frozen=True)
class Fragment:
    outputs: Tuple[Tuple[str, BoolExpr], ...]
    spends: Tuple[GuardedSpend, ...]

    def __post_init__(self) -> None:
        names = tuple(name for name, _ in self.outputs)
        require_distinct_names(names, "native outputs")
        for _, expr in self.outputs:
            free_variables(expr)
        for spend in self.spends:
            if not isinstance(spend, GuardedSpend):
                raise TypeError("A native spend must be a GuardedSpend.")

    def input_names(self) -> Tuple[str, ...]:
        result = frozenset()
        for _, expression in self.outputs:
            result |= free_variables(expression)
        for spend in self.spends:
            result |= free_variables(spend.guard)
        return tuple(sorted(result))

    def ticket_names(self) -> Tuple[str, ...]:
        return tuple(sorted({spend.ticket for spend in self.spends}))


def require_distinct_names(names: Sequence[str], label: str) -> None:
    for name in names:
        check_name(name)
    if len(set(names)) != len(names):
        raise ValueError(f"Duplicate names among {label}.")


@dataclass(frozen=True)
class NativeObservation:
    outputs: Tuple[Tuple[str, bool], ...]
    counts: Tuple[Tuple[str, int], ...]


def evaluate_native(fragment: Fragment, values: Mapping[str, bool]) -> NativeObservation:
    """The source semantics: no count truncation is performed here."""
    outputs = tuple((name, evaluate_boolean(expression, values))
                    for name, expression in fragment.outputs)
    counts = dict.fromkeys(fragment.ticket_names(), 0)
    for spend in fragment.spends:
        if evaluate_boolean(spend.guard, values):
            counts[spend.ticket] += 1
    return NativeObservation(outputs, tuple(sorted(counts.items())))


@dataclass(frozen=True)
class Row:
    values: Tuple[bool, ...]
    counts: Tuple[int, ...]


@dataclass(frozen=True)
class Prepared:
    """A finite contract; no Boolean AST, source program, or proof tree is stored."""
    inputs: Tuple[str, ...]
    outputs: Tuple[str, ...]
    tickets: Tuple[str, ...]
    capacity: int
    rows: Tuple[Row, ...]

    def __post_init__(self) -> None:
        require_distinct_names(self.inputs, "prepared inputs")
        require_distinct_names(self.outputs, "prepared outputs")
        require_distinct_names(self.tickets, "prepared tickets")
        if type(self.capacity) is not int or self.capacity < 0:
            raise ValueError("Capacity must be a nonnegative integer.")
        if len(self.rows) != 2 ** len(self.inputs):
            raise ValueError("The table must have exactly one row per input valuation.")
        for row in self.rows:
            if len(row.values) != len(self.outputs) or len(row.counts) != len(self.tickets):
                raise ValueError("A prepared table row has the wrong shape.")
            if any(type(value) is not bool for value in row.values):
                raise TypeError("Prepared output values must be Boolean.")
            if any(type(count) is not int or not 0 <= count <= self.capacity + 1
                   for count in row.counts):
                raise ValueError("A prepared count is outside the finite counter alphabet.")

    def evaluate(self, values: Mapping[str, bool]) -> Row:
        index = 0
        for name in self.inputs:
            if name not in values or type(values[name]) is not bool:
                raise ValueError(f"Missing or non-Boolean source value: {name}")
            index = 2 * index + int(values[name])
        return self.rows[index]


def prepare(fragment: Fragment, capacity: int = 1) -> Prepared:
    """Derive all marks and the joint table from native free declarations and runs."""
    if type(capacity) is not int or capacity < 0:
        raise ValueError("Capacity must be a nonnegative integer.")
    inputs = fragment.input_names()
    outputs = tuple(name for name, _ in fragment.outputs)
    tickets = fragment.ticket_names()
    rows = []
    for values in valuations(inputs):
        native = evaluate_native(fragment, values)
        exact = dict(native.counts)
        rows.append(Row(tuple(value for _, value in native.outputs),
                        tuple(min(capacity + 1, exact[ticket]) for ticket in tickets)))
    return Prepared(inputs, outputs, tickets, capacity, tuple(rows))


def trim_inputs(prepared: Prepared) -> Prepared:
    """Optional semantic lowering; it is not used by core source-faithful preparation.

    This changes the syntactically required Boolean context.  It therefore
    describes an observationally equal replacement, such as its canonical
    native readback, rather than claiming that the original source syntax no
    longer mentions the discarded declarations.
    """
    relevant = []
    for name in prepared.inputs:
        for values in valuations(prepared.inputs):
            changed = dict(values)
            changed[name] = not changed[name]
            if prepared.evaluate(values) != prepared.evaluate(changed):
                relevant.append(name)
                break
    rows = []
    for values in valuations(relevant):
        extended = dict.fromkeys(prepared.inputs, False)
        extended.update(values)
        rows.append(prepared.evaluate(extended))
    return Prepared(tuple(relevant), prepared.outputs, prepared.tickets,
                    prepared.capacity, tuple(rows))


@dataclass(frozen=True)
class Source:
    name: str

    def __post_init__(self) -> None:
        check_name(self.name)


@dataclass(frozen=True)
class Literal:
    value: bool

    def __post_init__(self) -> None:
        if type(self.value) is not bool:
            raise TypeError("A literal connection must be Boolean.")


@dataclass(frozen=True)
class Port:
    step: str
    output: str

    def __post_init__(self) -> None:
        check_name(self.step)
        check_name(self.output)


Actual = Union[Source, Literal, Port]


@dataclass(frozen=True)
class Step:
    name: str
    contract: Prepared
    bindings: Tuple[Tuple[str, Actual], ...]
    ticket_map: Tuple[Tuple[str, str], ...] = ()


@dataclass(frozen=True)
class NativeStep:
    name: str
    fragment: Fragment
    bindings: Tuple[Tuple[str, Actual], ...]
    ticket_map: Tuple[Tuple[str, str], ...] = ()


def validate_connections(name: str, inputs: Sequence[str], outputs: Sequence[str],
                         tickets: Sequence[str], bindings: Sequence[Tuple[str, Actual]],
                         ticket_map: Sequence[Tuple[str, str]],
                         previous: Mapping[str, Sequence[str]]) -> Tuple[Dict[str, Actual], Dict[str, str]]:
    check_name(name)
    if name in previous:
        raise ValueError(f"Repeated execution identifier: {name}")
    pairs = dict(bindings)
    if len(pairs) != len(bindings) or set(pairs) != set(inputs):
        raise ValueError(f"Connections for {name} must name each input exactly once.")
    for actual in pairs.values():
        if isinstance(actual, Port):
            if actual.step not in previous or actual.output not in previous[actual.step]:
                raise ValueError(f"A connection must refer to a previous output: {actual!r}")
        elif not isinstance(actual, (Source, Literal)):
            raise TypeError(f"Unknown connection: {actual!r}")
    renamed = dict(ticket_map)
    if len(renamed) != len(ticket_map) or not set(renamed) <= set(tickets):
        raise ValueError(f"Invalid ticket map for {name}.")
    for target in renamed.values():
        check_name(target)
    result = {ticket: renamed.get(ticket, ticket) for ticket in tickets}
    return pairs, result


def validate_exports(exports: Sequence[Tuple[str, Port]], previous: Mapping[str, Sequence[str]]) -> None:
    require_distinct_names(tuple(name for name, _ in exports), "exported outputs")
    for _, port in exports:
        if not isinstance(port, Port) or port.step not in previous or port.output not in previous[port.step]:
            raise ValueError(f"Invalid exported output: {port!r}")


def compose(steps: Sequence[Step], exports: Sequence[Tuple[str, Port]] = (),
            empty_capacity: int = 1) -> Prepared:
    """Compose already prepared contracts, without accessing a native Fragment.

    Every Step is one execution.  Reusing its output is value fanout and does
    not execute it again.  A second Step using the same contract does execute
    it again, so its spend counts are added.
    """
    if not steps:
        if exports:
            raise ValueError("An empty network has no outputs to export.")
        return Prepared((), (), (), empty_capacity, (Row((), ()),))
    capacity = steps[0].contract.capacity
    previous: Dict[str, Sequence[str]] = {}
    prepared_connections = []
    input_set: set[str] = set()
    ticket_set: set[str] = set()
    for step in steps:
        if step.contract.capacity != capacity:
            raise ValueError("All contracts must be prepared for the same native ticket capacity.")
        bindings, ticket_map = validate_connections(
            step.name, step.contract.inputs, step.contract.outputs, step.contract.tickets,
            step.bindings, step.ticket_map, previous)
        input_set.update(actual.name for actual in bindings.values() if isinstance(actual, Source))
        ticket_set.update(ticket_map.values())
        prepared_connections.append((step, bindings, ticket_map))
        previous[step.name] = step.contract.outputs
    validate_exports(exports, previous)
    inputs = tuple(sorted(input_set))
    tickets = tuple(sorted(ticket_set))
    rows = []
    for values in valuations(inputs):
        results: Dict[Tuple[str, str], bool] = {}
        counts = dict.fromkeys(tickets, 0)
        for step, bindings, ticket_map in prepared_connections:
            actual_values = {}
            for formal, actual in bindings.items():
                if isinstance(actual, Source):
                    actual_values[formal] = values[actual.name]
                elif isinstance(actual, Literal):
                    actual_values[formal] = actual.value
                else:
                    actual_values[formal] = results[(actual.step, actual.output)]
            row = step.contract.evaluate(actual_values)
            for name, value in zip(step.contract.outputs, row.values):
                results[(step.name, name)] = value
            for ticket, amount in zip(step.contract.tickets, row.counts):
                target = ticket_map[ticket]
                counts[target] = min(capacity + 1, counts[target] + amount)
        rows.append(Row(tuple(results[(port.step, port.output)] for _, port in exports),
                        tuple(counts[ticket] for ticket in tickets)))
    return Prepared(inputs, tuple(name for name, _ in exports), tickets, capacity, tuple(rows))


def compose_native(steps: Sequence[NativeStep], exports: Sequence[Tuple[str, Port]] = ()) -> Fragment:
    """Native simultaneous substitution, performed directly on Boolean syntax."""
    previous: Dict[str, Sequence[str]] = {}
    expressions: Dict[Tuple[str, str], BoolExpr] = {}
    spends = []
    for step in steps:
        output_names = tuple(name for name, _ in step.fragment.outputs)
        bindings, ticket_map = validate_connections(
            step.name, step.fragment.input_names(), output_names, step.fragment.ticket_names(),
            step.bindings, step.ticket_map, previous)
        substitution = {}
        for formal, actual in bindings.items():
            if isinstance(actual, Source):
                substitution[formal] = Var(actual.name)
            elif isinstance(actual, Literal):
                substitution[formal] = Const(actual.value)
            else:
                substitution[formal] = expressions[(actual.step, actual.output)]
        for spend in step.fragment.spends:
            spends.append(GuardedSpend(ticket_map[spend.ticket],
                                       substitute_boolean(spend.guard, substitution)))
        for name, expression in step.fragment.outputs:
            expressions[(step.name, name)] = substitute_boolean(expression, substitution)
        previous[step.name] = output_names
    validate_exports(exports, previous)
    return Fragment(tuple((name, expressions[(port.step, port.output)]) for name, port in exports),
                    tuple(spends))


def activate_native(fragment: Fragment, activation_name: str) -> Fragment:
    """Execute the fragment only when a fresh Boolean parameter is true.

    Its Boolean outputs default to False on the inactive branch.
    """
    check_name(activation_name)
    if activation_name in fragment.input_names():
        raise ValueError("The activation parameter must be fresh.")
    guard = Var(activation_name)
    return Fragment(tuple((name, And(guard, expression)) for name, expression in fragment.outputs),
                    tuple(GuardedSpend(spend.ticket, And(guard, spend.guard))
                          for spend in fragment.spends))


def activate(prepared: Prepared, activation_name: str) -> Prepared:
    check_name(activation_name)
    if activation_name in prepared.inputs:
        raise ValueError("The activation parameter must be fresh.")
    inputs = tuple(sorted(prepared.inputs + (activation_name,)))
    rows = []
    for values in valuations(inputs):
        if values[activation_name]:
            rows.append(prepared.evaluate(values))
        else:
            rows.append(Row((False,) * len(prepared.outputs), (0,) * len(prepared.tickets)))
    return Prepared(inputs, prepared.outputs, prepared.tickets, prepared.capacity, tuple(rows))


@dataclass(frozen=True)
class Conflict:
    values: Tuple[Tuple[str, bool], ...]
    outputs: Tuple[Tuple[str, bool], ...]
    counts: Tuple[Tuple[str, int], ...]
    violated: Tuple[str, ...]


@dataclass(frozen=True)
class Licence:
    licensed: bool
    checked_valuations: int
    conflict: Optional[Conflict]


def license(prepared: Prepared, assumption: BoolExpr = Const(True)) -> Licence:
    """Check every admissible ambient run and return a concrete bad valuation.

    A surrounding expression may add source declarations after preparation.
    Lift the table to that ambient context by ignoring its extra coordinates;
    the premise and any reported witness still name all those coordinates.
    """
    ambient_inputs = tuple(sorted(set(prepared.inputs) | free_variables(assumption)))
    allowed = 0
    first_conflict = None
    for values in valuations(ambient_inputs):
        if not evaluate_boolean(assumption, values):
            continue
        allowed += 1
        row = prepared.evaluate(values)
        violated = tuple(ticket for ticket, amount in zip(prepared.tickets, row.counts)
                         if amount > prepared.capacity)
        if violated and first_conflict is None:
            first_conflict = Conflict(tuple(values.items()), tuple(zip(prepared.outputs, row.values)),
                                      tuple(zip(prepared.tickets, row.counts)), violated)
    return Licence(first_conflict is None, allowed, first_conflict)


def canonical_readback(prepared: Prepared) -> Fragment:
    """Construct a native calculation with exactly the retained observations.

    For each ticket the j-th guarded spend is enabled precisely on rows with
    counter >= j.  Thus an overflow row performs exactly capacity + 1 spends.
    """
    assignments = tuple(tuple(values[name] for name in prepared.inputs)
                        for values in valuations(prepared.inputs))
    outputs = []
    for index, name in enumerate(prepared.outputs):
        outputs.append((name, dnf(prepared.inputs, (bits for bits, row in zip(assignments, prepared.rows)
                                                  if row.values[index]))))
    spends = []
    for index, ticket in enumerate(prepared.tickets):
        for threshold in range(1, prepared.capacity + 2):
            rows = tuple(bits for bits, row in zip(assignments, prepared.rows)
                         if row.counts[index] >= threshold)
            if rows:
                spends.append(GuardedSpend(ticket, dnf(prepared.inputs, rows)))
    return Fragment(tuple(outputs), tuple(spends))


def native_text(fragment: Fragment) -> str:
    statements = [f"when ({boolean_text(spend.guard)}) (spend {spend.ticket})"
                  for spend in fragment.spends]
    statements.append("return {" + ", ".join(f"{name} = {boolean_text(expression)}"
                                             for name, expression in fragment.outputs) + "}")
    return "\n".join(statements)


def equivalent(left: Prepared, right: Prepared) -> bool:
    if left.capacity != right.capacity or left.outputs != right.outputs:
        return False
    inputs = tuple(sorted(set(left.inputs) | set(right.inputs)))
    tickets = tuple(sorted(set(left.tickets) | set(right.tickets)))
    for values in valuations(inputs):
        lrow, rrow = left.evaluate(values), right.evaluate(values)
        if lrow.values != rrow.values:
            return False
        lcounts = dict(zip(left.tickets, lrow.counts))
        rcounts = dict(zip(right.tickets, rrow.counts))
        if any(lcounts.get(ticket, 0) != rcounts.get(ticket, 0) for ticket in tickets):
            return False
    return True


def table_data(prepared: Prepared) -> dict:
    return {"inputs": list(prepared.inputs), "outputs": list(prepared.outputs),
            "tickets": list(prepared.tickets), "capacity": prepared.capacity,
            "rows": [{"input": values, "output": dict(zip(prepared.outputs, row.values)),
                      "counts": dict(zip(prepared.tickets, row.counts))}
                     for values, row in zip(valuations(prepared.inputs), prepared.rows)]}


def licence_data(result: Licence) -> dict:
    answer = {"licensed": result.licensed, "checked_valuations": result.checked_valuations}
    if result.conflict is not None:
        answer["conflict"] = {"input": dict(result.conflict.values),
                              "output": dict(result.conflict.outputs),
                              "saturated_counts": dict(result.conflict.counts),
                              "violated_tickets": list(result.conflict.violated)}
    return answer
