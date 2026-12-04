"""Plan observations over finite whole interpretations and their correlated readings."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from types import MappingProxyType
from typing import Callable, Hashable, Iterable, Mapping, Sequence, Union


Reading = tuple[Hashable, ...]
CandidateIds = tuple[str, ...]


class InconsistentEvidence(ValueError):
    """No candidate survives the observations supplied by the caller."""


@dataclass(frozen=True)
class Undefined:
    """A literal reading value when a partial interpretation is undefined."""

    reason: str = "outside the interpretation domain"


@dataclass(frozen=True)
class Probe:
    """A legal source observation and its predictions for every candidate.

    ``meaning`` states what is actually observed.  Correct grounding and the
    truth of the prediction table are hypotheses, not conclusions of this
    finite calculation.  Costs are exact positive rational numbers.
    """

    name: str
    meaning: str
    predictions: Mapping[str, Hashable]
    cost: Union[int, Fraction] = 1

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name:
            raise ValueError("a probe needs a nonempty name")
        if not isinstance(self.meaning, str) or not self.meaning:
            raise ValueError("a probe needs its independently grounded meaning")
        if isinstance(self.cost, bool) or not isinstance(self.cost, (int, Fraction)):
            raise TypeError("probe costs must be integers or fractions.Fraction")
        cost = Fraction(self.cost)
        if cost <= 0:
            raise ValueError("probe costs must be strictly positive")
        predictions = dict(self.predictions)
        for answer in predictions.values():
            hash(answer)
        object.__setattr__(self, "cost", cost)
        object.__setattr__(self, "predictions", MappingProxyType(predictions))


@dataclass(frozen=True)
class JointAnswers:
    by_candidate: tuple[tuple[str, Reading], ...]
    possible: tuple[Reading, ...]
    certain: Union[Reading, None]

    def grants(self, predicate: Callable[[Reading], bool]) -> bool:
        """Whether every surviving candidate satisfies the supplied property."""
        return all(predicate(reading) for _, reading in self.by_candidate)


@dataclass(frozen=True)
class ObservationCell:
    responses: tuple[tuple[str, Hashable], ...]
    candidate_ids: CandidateIds
    readings: tuple[Reading, ...]


@dataclass(frozen=True)
class Obstruction:
    """Different readings with the same answer to every permitted probe."""

    left: str
    right: str
    left_reading: Reading
    right_reading: Reading
    common_responses: tuple[tuple[str, Hashable], ...]


@dataclass(frozen=True)
class Resolved:
    candidate_ids: CandidateIds
    reading: Reading


@dataclass(frozen=True)
class Ask:
    candidate_ids: CandidateIds
    probe: str
    cost: Fraction
    branches: tuple[tuple[Hashable, "DecisionTree"], ...]


DecisionTree = Union[Resolved, Ask]


@dataclass(frozen=True)
class OptimalPlan:
    worst_case_cost: Fraction
    tree: DecisionTree
    subsets_evaluated: int


@dataclass(frozen=True)
class Diagnosis:
    certain: Union[Reading, None]
    suggested_probe: Union[str, None]
    branches: tuple[tuple[Hashable, CandidateIds], ...]
    obstruction: Union[Obstruction, None]

    @property
    def completely_resolvable(self) -> bool:
        return self.obstruction is None


class FiniteEvidence:
    """A nonempty finite family of candidate readings and legal observations."""

    def __init__(
        self,
        readings: Mapping[str, Reading],
        probes: Sequence[Probe] = (),
    ) -> None:
        values = dict(readings)
        if not values:
            raise InconsistentEvidence("the admissible candidate family is empty")
        arities: set[int] = set()
        for candidate_id, reading in values.items():
            if not isinstance(candidate_id, str) or not candidate_id:
                raise ValueError("candidate identifiers must be nonempty strings")
            if not isinstance(reading, tuple):
                raise TypeError("each reading must be a whole correlated tuple")
            hash(reading)
            arities.add(len(reading))
        if len(arities) != 1:
            raise ValueError("all readings must have the same tuple arity")
        probe_tuple = tuple(probes)
        names = [probe.name for probe in probe_tuple]
        if len(set(names)) != len(names):
            raise ValueError("probe names must be distinct")
        for probe in probe_tuple:
            if set(probe.predictions) != set(values):
                raise ValueError(
                    f"probe {probe.name!r} must predict exactly the candidate identifiers"
                )
        self.readings: Mapping[str, Reading] = MappingProxyType(values)
        self.probes = probe_tuple
        self.candidate_ids = tuple(values)
        self._probes_by_name = {probe.name: probe for probe in probe_tuple}

    def _ids(self, candidate_ids: Union[Iterable[str], None]) -> CandidateIds:
        ids = self.candidate_ids if candidate_ids is None else tuple(candidate_ids)
        if not ids:
            raise InconsistentEvidence("no candidate survives this observation")
        if len(set(ids)) != len(ids):
            raise ValueError("a candidate subset must not repeat an identifier")
        unknown = set(ids).difference(self.readings)
        if unknown:
            raise KeyError(f"unknown candidate identifiers: {sorted(unknown)!r}")
        chosen = set(ids)
        return tuple(cid for cid in self.candidate_ids if cid in chosen)

    def certain_possible(
        self, candidate_ids: Union[Iterable[str], None] = None
    ) -> JointAnswers:
        ids = self._ids(candidate_ids)
        paired = tuple((cid, self.readings[cid]) for cid in ids)
        possible = tuple(dict.fromkeys(reading for _, reading in paired))
        certain = possible[0] if len(possible) == 1 else None
        return JointAnswers(paired, possible, certain)

    def _partition(
        self, ids: CandidateIds, probe: Probe
    ) -> tuple[tuple[Hashable, CandidateIds], ...]:
        groups: dict[Hashable, list[str]] = {}
        for cid in ids:
            groups.setdefault(probe.predictions[cid], []).append(cid)
        return tuple((answer, tuple(group)) for answer, group in groups.items())

    def observational_partition(
        self, candidate_ids: Union[Iterable[str], None] = None
    ) -> tuple[ObservationCell, ...]:
        ids = self._ids(candidate_ids)
        groups: dict[tuple[Hashable, ...], list[str]] = {}
        for cid in ids:
            signature = tuple(probe.predictions[cid] for probe in self.probes)
            groups.setdefault(signature, []).append(cid)
        return tuple(
            ObservationCell(
                tuple((probe.name, answer) for probe, answer in zip(self.probes, signature)),
                tuple(group),
                self.certain_possible(group).possible,
            )
            for signature, group in groups.items()
        )

    def separating_probe(self, left: str, right: str) -> Union[Probe, None]:
        """Return one permitted distinction for this pair, if one exists."""
        if left not in self.readings or right not in self.readings:
            raise KeyError("both candidate identifiers must belong to this family")
        return next(
            (
                probe
                for probe in self.probes
                if probe.predictions[left] != probe.predictions[right]
            ),
            None,
        )

    def obstruction(
        self, candidate_ids: Union[Iterable[str], None] = None
    ) -> Union[Obstruction, None]:
        for cell in self.observational_partition(candidate_ids):
            if len(cell.readings) > 1:
                left = cell.candidate_ids[0]
                right = next(
                    cid
                    for cid in cell.candidate_ids
                    if self.readings[cid] != self.readings[left]
                )
                return Obstruction(
                    left,
                    right,
                    self.readings[left],
                    self.readings[right],
                    cell.responses,
                )
        return None

    def diagnostic(
        self, candidate_ids: Union[Iterable[str], None] = None
    ) -> Diagnosis:
        """Return certainty, an informative probe, or a complete obstruction.

        A suggested probe separates a pair of different readings.  It need
        not resolve the reading alone.  Use ``optimal_plan`` to choose an
        optimal adaptive sequence.  When an obstruction exists, complete
        resolution is impossible using this exact set of permitted probes.
        """
        ids = self._ids(candidate_ids)
        answers = self.certain_possible(ids)
        if answers.certain is not None:
            return Diagnosis(answers.certain, None, (), None)
        blocked = self.obstruction(ids)
        if blocked is not None:
            return Diagnosis(None, None, (), blocked)
        left = ids[0]
        right = next(cid for cid in ids if self.readings[cid] != self.readings[left])
        probe = self.separating_probe(left, right)
        if probe is None:
            raise AssertionError("different response classes need a separating probe")
        return Diagnosis(None, probe.name, self._partition(ids, probe), None)

    def restrict(self, candidate_ids: Iterable[str]) -> "FiniteEvidence":
        ids = self._ids(candidate_ids)
        return FiniteEvidence(
            {cid: self.readings[cid] for cid in ids},
            tuple(
                Probe(
                    probe.name,
                    probe.meaning,
                    {cid: probe.predictions[cid] for cid in ids},
                    probe.cost,
                )
                for probe in self.probes
            ),
        )

    def observe(self, probe_name: str, answer: Hashable) -> "FiniteEvidence":
        """Filter by an independently obtained source answer to a legal probe."""
        probe = self._probes_by_name[probe_name]
        return self.restrict(
            cid for cid in self.candidate_ids if probe.predictions[cid] == answer
        )

    def optimal_plan(
        self, candidate_ids: Union[Iterable[str], None] = None
    ) -> Union[OptimalPlan, Obstruction]:
        """Minimize worst-case total cost among all finite adaptive plans.

        At a nonconstant candidate subset S, a probe is considered only if
        it splits S into at least two nonempty proper subsets.  Consequently
        every recursive call has strictly fewer candidates.  Repeating a
        previously asked probe cannot help and creates no recursion cycle.

        The memoized recursion has at most 2**h - 1 nonempty states for h
        candidates.  Apart from the returned tree, its direct work is bounded
        by O(k * h * 2**h) dictionary operations for k permitted probes.
        """
        start = self._ids(candidate_ids)
        blocked = self.obstruction(start)
        if blocked is not None:
            return blocked
        state_count = 0

        @lru_cache(maxsize=None)
        def solve(ids: CandidateIds) -> tuple[Fraction, DecisionTree]:
            nonlocal state_count
            state_count += 1
            answers = self.certain_possible(ids)
            if answers.certain is not None:
                return Fraction(0), Resolved(ids, answers.certain)
            best: Union[tuple[Fraction, DecisionTree], None] = None
            for probe in self.probes:
                partition = self._partition(ids, probe)
                if len(partition) <= 1:
                    continue
                costs_and_trees = tuple(
                    (answer, solve(group)) for answer, group in partition
                )
                cost = probe.cost + max(result[0] for _, result in costs_and_trees)
                if best is None or cost < best[0]:
                    branches = tuple(
                        (answer, result[1]) for answer, result in costs_and_trees
                    )
                    best = cost, Ask(ids, probe.name, probe.cost, branches)
            if best is None:
                raise AssertionError("a nonconstant resolvable subset must admit a split")
            return best

        cost, tree = solve(start)
        return OptimalPlan(cost, tree, state_count)


def render_plan(plan: Union[OptimalPlan, Obstruction]) -> str:
    """Render a plan without discarding the number of surviving dictionaries."""
    if isinstance(plan, Obstruction):
        return (
            f"unresolvable: {plan.left!r} and {plan.right!r} predict "
            f"{plan.common_responses!r}, but grant {plan.left_reading!r} and "
            f"{plan.right_reading!r}"
        )
    lines = [f"optimal worst-case cost: {plan.worst_case_cost}"]

    def visit(tree: DecisionTree, indent: str) -> None:
        if isinstance(tree, Resolved):
            lines.append(
                f"{indent}certain {tree.reading!r}; {len(tree.candidate_ids)} candidates"
            )
            return
        lines.append(f"{indent}ask {tree.probe!r}, cost {tree.cost}")
        for answer, subtree in tree.branches:
            lines.append(f"{indent}  answer {answer!r}:")
            visit(subtree, indent + "    ")

    visit(plan.tree, "")
    return "\n".join(lines)
