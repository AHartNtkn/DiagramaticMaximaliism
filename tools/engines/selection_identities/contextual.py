"""Exact contextual quotients of a finite total many-sorted algebra.

Scope: each sort is explicitly finite; operations are deterministic and total;
all values of every sort may be retained as parameters in a future context.
The exact value of an observable sort is an observation.  A partial operation
must first be totalized with an observable failure status.  A protocol whose
legal parameters depend on its state must instead encode complete legal states.

No candidate quotient or equality on producer records is supplied.  ``derive``
starts with one block on each unobserved sort and derives the coarsest congruence
whose observable-sort relations are equality.  A distinguishing context is
returned for every rejected identification.  Constants in that context are
native parameter values, not newly invented names for quotient classes.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Any, Callable, Hashable, Iterable, Mapping, Sequence


Value = Hashable
Partition = dict[str, dict[Value, int]]


@dataclass(frozen=True)
class Hole:
    sort: str


@dataclass(frozen=True)
class Literal:
    sort: str
    value: Value


@dataclass(frozen=True)
class Apply:
    operation: str
    arguments: tuple[Term, ...]


Term = Hole | Literal | Apply


@dataclass(frozen=True)
class Operation:
    name: str
    inputs: tuple[str, ...]
    output: str
    table: Mapping[tuple[Value, ...], Value]

    @staticmethod
    def tabulate(
        name: str,
        inputs: Sequence[str],
        output: str,
        sorts: Mapping[str, Sequence[Value]],
        function: Callable[..., Value],
    ) -> Operation:
        """Evaluate the supplied native operation on every input tuple."""
        input_sorts = tuple(inputs)
        return Operation(
            name,
            input_sorts,
            output,
            {
                args: function(*args)
                for args in product(*(sorts[s] for s in input_sorts))
            },
        )


@dataclass(frozen=True)
class Translation:
    """One primitive operation with all arguments but one fixed."""

    input: str
    output: str
    context: Term
    table: Mapping[Value, Value]


class FiniteAlgebra:
    def __init__(
        self,
        sorts: Mapping[str, Iterable[Value]],
        operations: Iterable[Operation],
        observable: Iterable[str],
    ) -> None:
        self.sorts = {name: tuple(values) for name, values in sorts.items()}
        for name, values in self.sorts.items():
            if not isinstance(name, str):
                raise TypeError("Sort names must be strings")
            if len(set(values)) != len(values):
                raise ValueError(f"Sort {name} repeats an equal value")
        self.observable = frozenset(observable)
        if not self.observable <= self.sorts.keys():
            raise ValueError("An observable sort is not declared")
        self.operations: dict[str, Operation] = {}
        for op in operations:
            if op.name in self.operations:
                raise ValueError(f"Repeated operation name: {op.name}")
            if op.output not in self.sorts or any(
                s not in self.sorts for s in op.inputs
            ):
                raise ValueError(f"Undeclared sort in {op.name}")
            expected = set(product(*(self.sorts[s] for s in op.inputs)))
            actual = set(op.table)
            if actual != expected:
                raise ValueError(f"Operation {op.name} is not an exact total table")
            output_values = set(self.sorts[op.output])
            if any(value not in output_values for value in op.table.values()):
                raise ValueError(f"Operation {op.name} returns a wrong-sort value")
            self.operations[op.name] = Operation(
                op.name, tuple(op.inputs), op.output, dict(op.table)
            )
        self.translations = self._translations()

    def _translations(self) -> dict[str, tuple[Translation, ...]]:
        collected: dict[str, list[Translation]] = {
            name: [] for name in self.sorts
        }
        for op in self.operations.values():
            for slot, hole_sort in enumerate(op.inputs):
                if not self.sorts[hole_sort]:
                    continue
                other_slots = tuple(i for i in range(len(op.inputs)) if i != slot)
                for parameters in product(
                    *(self.sorts[op.inputs[i]] for i in other_slots)
                ):
                    fixed = dict(zip(other_slots, parameters))
                    args = tuple(
                        Hole(hole_sort)
                        if i == slot
                        else Literal(op.inputs[i], fixed[i])
                        for i in range(len(op.inputs))
                    )
                    context = Apply(op.name, args)
                    table = {
                        value: op.table[
                            tuple(
                                value if i == slot else fixed[i]
                                for i in range(len(op.inputs))
                            )
                        ]
                        for value in self.sorts[hole_sort]
                    }
                    collected[hole_sort].append(
                        Translation(hole_sort, op.output, context, table)
                    )
        return {name: tuple(items) for name, items in collected.items()}

    def term_sort(self, term: Term) -> str:
        if isinstance(term, (Hole, Literal)):
            if term.sort not in self.sorts:
                raise ValueError("A term uses an undeclared sort")
            if isinstance(term, Literal) and term.value not in self.sorts[term.sort]:
                raise ValueError("A term uses a wrong-sort parameter")
            return term.sort
        op = self.operations[term.operation]
        actual_inputs = tuple(self.term_sort(arg) for arg in term.arguments)
        if actual_inputs != op.inputs:
            raise ValueError("An operation application is ill-typed")
        return op.output

    def evaluate(self, term: Term, value: Value, hole_sort: str) -> Value:
        """Run a native one-hole context.  Repeated holes are also supported."""
        if value not in self.sorts[hole_sort]:
            raise ValueError("The replacement value has the wrong sort")
        self.term_sort(term)

        def go(node: Term) -> Value:
            if isinstance(node, Hole):
                if node.sort != hole_sort:
                    raise ValueError("A term has holes of different sorts")
                return value
            if isinstance(node, Literal):
                return node.value
            operation = self.operations[node.operation]
            return operation.table[tuple(go(arg) for arg in node.arguments)]

        return go(term)

    def operation(self, name: str, *arguments: Value) -> Value:
        return self.operations[name].table[tuple(arguments)]


def substitute(term: Term, replacement: Term) -> Term:
    """Replace every hole in ``term`` by ``replacement``."""
    if isinstance(term, Hole):
        return replacement
    if isinstance(term, Literal):
        return term
    return Apply(
        term.operation,
        tuple(substitute(argument, replacement) for argument in term.arguments),
    )


def render(term: Term) -> str:
    if isinstance(term, Hole):
        return f"?{term.sort}"
    if isinstance(term, Literal):
        return f"{term.sort}:{term.value!r}"
    return f"{term.operation}({', '.join(render(x) for x in term.arguments)})"


@dataclass
class Quotient:
    algebra: FiniteAlgebra
    history: tuple[Partition, ...]

    @property
    def partition(self) -> Partition:
        return self.history[-1]

    @property
    def strict_refinement_rounds(self) -> int:
        return len(self.history) - 1

    def equivalent(self, sort: str, left: Value, right: Value) -> bool:
        return self.partition[sort][left] == self.partition[sort][right]

    def classes(self, sort: str) -> tuple[tuple[Value, ...], ...]:
        """The full correspondence from each class to its native records."""
        fibres: dict[int, list[Value]] = {}
        for value in self.algebra.sorts[sort]:
            fibres.setdefault(self.partition[sort][value], []).append(value)
        return tuple(tuple(fibres[index]) for index in sorted(fibres))

    def quotient_operations(
        self,
    ) -> dict[str, dict[tuple[int, ...], int]]:
        """Build every descended operation, checking representative independence."""
        result: dict[str, dict[tuple[int, ...], int]] = {}
        for op in self.algebra.operations.values():
            table: dict[tuple[int, ...], int] = {}
            for arguments, value in op.table.items():
                key = tuple(
                    self.partition[sort][arg]
                    for sort, arg in zip(op.inputs, arguments)
                )
                output = self.partition[op.output][value]
                if key in table and table[key] != output:
                    raise AssertionError("The derived partition is not a congruence")
                table[key] = output
            result[op.name] = table
        return result

    def witness(self, sort: str, left: Value, right: Value) -> Term | None:
        """Return an observable native context separating two values, or None."""
        if self.equivalent(sort, left, right):
            return None

        def build(current_sort: str, x: Value, y: Value, maximum: int) -> Term:
            level = next(
                k
                for k in range(maximum + 1)
                if self.history[k][current_sort][x]
                != self.history[k][current_sort][y]
            )
            if level == 0:
                if current_sort not in self.algebra.observable:
                    raise AssertionError("An unobservable sort split initially")
                return Hole(current_sort)
            previous = self.history[level - 1]
            for translation in self.algebra.translations[current_sort]:
                tx = translation.table[x]
                ty = translation.table[y]
                if previous[translation.output][tx] != previous[translation.output][ty]:
                    continuation = build(translation.output, tx, ty, level - 1)
                    return substitute(continuation, translation.context)
            raise AssertionError("A refinement has no separating translation")

        term = build(sort, left, right, self.strict_refinement_rounds)
        if self.algebra.term_sort(term) not in self.algebra.observable:
            raise AssertionError("A distinguishing context has no observable result")
        if self.algebra.evaluate(term, left, sort) == self.algebra.evaluate(
            term, right, sort
        ):
            raise AssertionError("A distinguishing context does not distinguish")
        return term


def derive(algebra: FiniteAlgebra) -> Quotient:
    """Compute the largest equivalence preserved by every promised future use."""
    current: Partition = {
        sort: {
            value: index if sort in algebra.observable else 0
            for index, value in enumerate(values)
        }
        for sort, values in algebra.sorts.items()
    }
    history = [current]
    maximum_rounds = sum(
        max(0, len(values) - 1)
        for sort, values in algebra.sorts.items()
        if sort not in algebra.observable
    )
    while True:
        refined: Partition = {}
        for sort, values in algebra.sorts.items():
            signatures: dict[tuple[int, ...], int] = {}
            blocks: dict[Value, int] = {}
            for value in values:
                signature = (current[sort][value],) + tuple(
                    current[translation.output][translation.table[value]]
                    for translation in algebra.translations[sort]
                )
                if signature not in signatures:
                    signatures[signature] = len(signatures)
                blocks[value] = signatures[signature]
            refined[sort] = blocks
        if refined == current:
            quotient = Quotient(algebra, tuple(history))
            quotient.quotient_operations()
            return quotient
        history.append(refined)
        current = refined
        if len(history) - 1 > maximum_rounds:
            raise AssertionError("A strict refinement failed to increase a block count")


def delayed_example() -> Quotient:
    sorts = {"Clock": (0, 1, 2, 3), "Bool": (False, True)}
    operations = (
        Operation.tabulate("advance", ("Clock",), "Clock", sorts, lambda x: min(x + 1, 3)),
        Operation.tabulate("alarm", ("Clock",), "Bool", sorts, lambda x: x == 3),
    )
    return derive(FiniteAlgebra(sorts, operations, ("Bool",)))


def clicks_example(size: int = 4, *, membership: bool = True, first: bool = False) -> Quotient:
    if size < 2:
        raise ValueError("At least two atoms are required")
    atoms = tuple(range(size))
    records = tuple((a, b) for a in atoms for b in atoms if a != b)
    sorts = {"Atom": atoms, "Clicks": records, "Bool": (False, True)}
    operations = []
    if membership:
        operations.append(
            Operation.tabulate(
                "member", ("Clicks", "Atom"), "Bool", sorts,
                lambda record, atom: atom == record[0] or atom == record[1],
            )
        )
    if first:
        operations.append(
            Operation.tabulate("first", ("Clicks",), "Atom", sorts, lambda record: record[0])
        )
    return derive(FiniteAlgebra(sorts, operations, ("Atom", "Bool")))


def demo() -> dict[str, Any]:
    delayed = delayed_example()
    separator = delayed.witness("Clock", 0, 1)
    if separator is None:
        raise AssertionError("The delayed example must separate 0 and 1")
    membership = clicks_example()
    first = clicks_example(membership=False, first=True)
    combined = clicks_example(membership=True, first=True)
    return {
        "delayed": {
            "classes": len(delayed.classes("Clock")),
            "strict_refinement_rounds": delayed.strict_refinement_rounds,
            "separating_context": render(separator),
            "outputs": [delayed.algebra.evaluate(separator, x, "Clock") for x in (0, 1)],
        },
        "two_clicks": {
            "raw_records": len(membership.algebra.sorts["Clicks"]),
            "membership_classes": len(membership.classes("Clicks")),
            "first_only_classes": len(first.classes("Clicks")),
            "membership_and_first_classes": len(combined.classes("Clicks")),
            "membership_fibres": membership.classes("Clicks"),
            "swap_preserves_membership_identity": membership.equivalent("Clicks", (0, 1), (1, 0)),
            "swap_changes_first_identity": not first.equivalent("Clicks", (0, 1), (1, 0)),
        },
    }


if __name__ == "__main__":
    import json

    print(json.dumps(demo(), indent=2))
