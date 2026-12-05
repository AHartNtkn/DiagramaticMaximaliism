#!/usr/bin/env python3
"""Exact finite checks for the assignment examples in Q181.

Run with Python 3.10 or newer, using only the standard library::

    python assignment_check.py

The native input is a finite permission relation and a specified feasible
base matching. Workers and jobs have separate, arbitrary string names.

Four independent calculations are compared:

* enumerate feasible assignments directly as permutations of the jobs;
* enumerate every directed simple cycle of the exchange relation;
* select all families of vertex-disjoint cycles and apply their exchanges;
* compute forced changes both from feasible assignments and from cycles.

The exhaustive check covers all 2**12 = 4096 permission relations on four
workers and four jobs for which the diagonal is permitted. The displayed
examples additionally test independent worker/job renamings and every
permutation of their input-row order.

An important regression has cycle supports {1, 2} and {1, 2, 3}. Its only
globally inclusion-minimal nonempty changed support is {1, 2}, although
worker 3 can change. Globally minimal supports cannot replace all cycles
when answering every worker's conditional-dependence question.

Reader costs refer to two SPECIFIED programs, not an optimal-reader lower
bound. A k-cycle is printed as k permission records, each with source and
target names. In the assembled version each target abuts the next source:
one endpoint-name equality check per continuation gives k comparisons.
In the scattered version the program restarts a linear search at the
first source record on every continuation. Every source is sought once,
so its comparisons total 1 + ... + k = k*(k+1)//2, irrespective of record
order. Reading permissions, reading the legend, and choosing the initial
record are common costs excluded from these navigation counts. A reader
allowed an index, extra working memory, or another strategy need not pay
the scattered program's count.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import permutations
import json
from typing import Iterable, Iterator, Mapping, Sequence


class VerificationFailure(RuntimeError):
    """A disagreement between independently computed finite results."""


def require(condition: bool, message: str) -> None:
    """Keep verification active even when Python is run with -O."""
    if not condition:
        raise VerificationFailure(message)


@dataclass(frozen=True)
class AssignmentProblem:
    workers: tuple[str, ...]
    jobs: tuple[str, ...]
    allowed: tuple[frozenset[str], ...]
    base: tuple[str, ...]

    def __post_init__(self) -> None:
        n = len(self.workers)
        if len(set(self.workers)) != n:
            raise ValueError("Worker names must be distinct.")
        if len(self.jobs) != n or len(set(self.jobs)) != n:
            raise ValueError("There must be n distinct job names.")
        if len(self.allowed) != n or len(self.base) != n:
            raise ValueError("One permission set and base job per worker are required.")
        if set(self.base) != set(self.jobs):
            raise ValueError("The base must be a bijection onto the jobs.")
        jobs = set(self.jobs)
        for worker, permitted, base_job in zip(
            self.workers, self.allowed, self.base
        ):
            if not permitted <= jobs:
                raise ValueError(f"Unknown job in permissions for {worker}.")
            if base_job not in permitted:
                raise ValueError(f"The base assignment for {worker} is not permitted.")

    @classmethod
    def from_maps(
        cls,
        permissions: Mapping[str, Iterable[str]],
        base: Mapping[str, str],
        worker_order: Sequence[str] | None = None,
    ) -> AssignmentProblem:
        workers = tuple(permissions) if worker_order is None else tuple(worker_order)
        if set(workers) != set(permissions) or len(workers) != len(permissions):
            raise ValueError("worker_order must list every worker exactly once.")
        if set(base) != set(workers):
            raise ValueError("The base and permissions must name the same workers.")
        base_jobs = tuple(base[worker] for worker in workers)
        return cls(
            workers=workers,
            jobs=base_jobs,
            allowed=tuple(frozenset(permissions[worker]) for worker in workers),
            base=base_jobs,
        )


Matching = tuple[str, ...]
Cycle = tuple[int, ...]
Adjacency = tuple[frozenset[int], ...]
ConditionalForcing = tuple[frozenset[int] | None, ...]


def enumerate_matchings(problem: AssignmentProblem) -> tuple[Matching, ...]:
    """Use only the native permission relation, not its exchange cycles."""
    return tuple(
        matching
        for matching in permutations(problem.jobs)
        if all(job in permitted for job, permitted in zip(matching, problem.allowed))
    )


def exchange_adjacency(problem: AssignmentProblem) -> Adjacency:
    """i -> j iff i may take the job assigned to j by the base matching."""
    base_owner = {job: i for i, job in enumerate(problem.base)}
    return tuple(
        frozenset(
            base_owner[job]
            for job in permitted
            if base_owner[job] != i
        )
        for i, permitted in enumerate(problem.allowed)
    )


def directed_simple_cycles(adjacency: Adjacency) -> tuple[Cycle, ...]:
    """Enumerate directed simple cycles once, up to cyclic rotation.

    The minimum input-row index is used as the starting index solely to
    remove repeated rotations. A reversed directed cycle is a different
    cycle unless it is the same two-vertex cycle.
    """
    n = len(adjacency)
    for i, successors in enumerate(adjacency):
        if i in successors or any(j < 0 or j >= n for j in successors):
            raise ValueError("Expected loop-free adjacency on indices 0 .. n-1.")
    found: list[Cycle] = []

    def visit(start: int, path: Cycle, used: frozenset[int]) -> None:
        for successor in sorted(adjacency[path[-1]]):
            if successor == start:
                if len(path) >= 2:
                    found.append(path)
            elif successor > start and successor not in used:
                visit(start, path + (successor,), used | {successor})

    for start in range(n):
        visit(start, (start,), frozenset({start}))
    return tuple(sorted(found))


def cycle_packing_matchings(
    problem: AssignmentProblem, cycles: Sequence[Cycle]
) -> Iterator[tuple[tuple[Cycle, ...], Matching]]:
    """Yield every vertex-disjoint cycle family and its native assignment."""
    cycle_sets = tuple(frozenset(cycle) for cycle in cycles)

    def extend(
        next_index: int,
        used: frozenset[int],
        chosen: tuple[Cycle, ...],
        matching: Matching,
    ) -> Iterator[tuple[tuple[Cycle, ...], Matching]]:
        yield chosen, matching
        for index in range(next_index, len(cycles)):
            if used.isdisjoint(cycle_sets[index]):
                cycle = cycles[index]
                moved = list(matching)
                for position, worker in enumerate(cycle):
                    successor = cycle[(position + 1) % len(cycle)]
                    moved[worker] = problem.base[successor]
                yield from extend(
                    index + 1,
                    used | cycle_sets[index],
                    chosen + (cycle,),
                    tuple(moved),
                )

    yield from extend(0, frozenset(), (), problem.base)


def decompose_matching(problem: AssignmentProblem, matching: Matching) -> tuple[Cycle, ...]:
    """Recover the unique nontrivial permutation-cycle decomposition."""
    if len(matching) != len(problem.workers) or set(matching) != set(problem.jobs):
        raise ValueError("Expected a bijection from workers to the native jobs.")
    base_owner = {job: i for i, job in enumerate(problem.base)}
    image = tuple(base_owner[job] for job in matching)
    seen: set[int] = set()
    cycles: list[Cycle] = []
    for start in range(len(image)):
        if start in seen:
            continue
        current = start
        path: list[int] = []
        while current not in seen:
            path.append(current)
            seen.add(current)
            current = image[current]
        require(current == start, "A permutation traversal did not close at its start.")
        if len(path) >= 2:
            least = min(range(len(path)), key=path.__getitem__)
            cycles.append(tuple(path[least:] + path[:least]))
    return tuple(sorted(cycles))


def changed_support(problem: AssignmentProblem, matching: Matching) -> frozenset[int]:
    return frozenset(
        i for i, (job, base_job) in enumerate(zip(matching, problem.base))
        if job != base_job
    )


def forcing_from_matchings(
    problem: AssignmentProblem, matchings: Sequence[Matching]
) -> ConditionalForcing:
    supports = tuple(changed_support(problem, matching) for matching in matchings)
    result: list[frozenset[int] | None] = []
    for worker in range(len(problem.workers)):
        relevant = tuple(support for support in supports if worker in support)
        result.append(frozenset.intersection(*relevant) if relevant else None)
    return tuple(result)


def forcing_from_cycles(n: int, cycles: Sequence[Cycle]) -> ConditionalForcing:
    supports = tuple(frozenset(cycle) for cycle in cycles)
    result: list[frozenset[int] | None] = []
    for worker in range(n):
        relevant = tuple(support for support in supports if worker in support)
        result.append(frozenset.intersection(*relevant) if relevant else None)
    return tuple(result)


def minimal_nonempty_supports(supports: Iterable[frozenset[int]]) -> tuple[frozenset[int], ...]:
    """Inclusion minima; these are not enough for every conditional query."""
    distinct = frozenset(support for support in supports if support)
    return tuple(sorted(
        (support for support in distinct if not any(other < support for other in distinct)),
        key=lambda support: (len(support), tuple(sorted(support))),
    ))


@dataclass(frozen=True)
class VerifiedProblem:
    matchings: tuple[Matching, ...]
    cycles: tuple[Cycle, ...]
    forcing: ConditionalForcing


def verify_problem(problem: AssignmentProblem) -> VerifiedProblem:
    matchings = enumerate_matchings(problem)
    cycles = directed_simple_cycles(exchange_adjacency(problem))
    generated: dict[Matching, tuple[Cycle, ...]] = {}
    for packing, matching in cycle_packing_matchings(problem, cycles):
        require(matching not in generated, "Two cycle families produced the same assignment.")
        generated[matching] = packing
    require(
        set(generated) == set(matchings),
        "Cycle families disagree with direct native assignment enumeration.",
    )
    for matching in matchings:
        recovered = decompose_matching(problem, matching)
        require(
            recovered == generated[matching],
            "A generated cycle family differs from the native permutation decomposition.",
        )
        require(
            all(cycle in cycles for cycle in recovered),
            "A native feasible assignment uses an unenumerated exchange cycle.",
        )
    from_matchings = forcing_from_matchings(problem, matchings)
    from_cycles = forcing_from_cycles(len(problem.workers), cycles)
    require(
        from_matchings == from_cycles,
        "Conditional forced changes disagree between native assignments and simple cycles.",
    )
    return VerifiedProblem(matchings, cycles, from_matchings)


def make_problem(rows: Sequence[Iterable[int]]) -> AssignmentProblem:
    """Convenience constructor; row job indices in examples are one-based."""
    permissions = {
        str(i + 1): {f"j{j}" for j in row}
        for i, row in enumerate(rows)
    }
    base = {str(i + 1): f"j{i + 1}" for i in range(len(rows))}
    return AssignmentProblem.from_maps(permissions, base)


def renamed_problem(
    problem: AssignmentProblem,
    worker_names: Mapping[str, str],
    job_names: Mapping[str, str],
    old_worker_order: Sequence[str],
) -> AssignmentProblem:
    if set(worker_names) != set(problem.workers) or len(set(worker_names.values())) != len(problem.workers):
        raise ValueError("The worker renaming must be bijective.")
    if set(job_names) != set(problem.jobs) or len(set(job_names.values())) != len(problem.jobs):
        raise ValueError("The job renaming must be bijective.")
    permissions = {
        worker_names[worker]: frozenset(job_names[job] for job in permitted)
        for worker, permitted in zip(problem.workers, problem.allowed)
    }
    base = {
        worker_names[worker]: job_names[job]
        for worker, job in zip(problem.workers, problem.base)
    }
    return AssignmentProblem.from_maps(
        permissions, base, tuple(worker_names[worker] for worker in old_worker_order)
    )


def matching_relation(problem: AssignmentProblem, matching: Matching) -> frozenset[tuple[str, str]]:
    return frozenset(zip(problem.workers, matching))


def cycle_arc_relation(problem: AssignmentProblem, cycle: Cycle) -> frozenset[tuple[str, str]]:
    return frozenset(
        (problem.workers[worker], problem.workers[cycle[(position + 1) % len(cycle)]])
        for position, worker in enumerate(cycle)
    )


def named_forcing(problem: AssignmentProblem, forcing: ConditionalForcing) -> dict[str, frozenset[str] | None]:
    return {
        worker: None if forced is None else frozenset(problem.workers[j] for j in forced)
        for worker, forced in zip(problem.workers, forcing)
    }


def verify_renaming(problem: AssignmentProblem) -> dict[str, object]:
    original = verify_problem(problem)
    worker_names = {
        worker: f"opaque-worker-{len(problem.workers) - i}"
        for i, worker in enumerate(problem.workers)
    }
    job_names = {
        job: f"independent-job-{(i * 7 + 11)}"
        for i, job in enumerate(problem.jobs)
    }
    expected_matchings = {
        frozenset((worker_names[worker], job_names[job]) for worker, job in matching_relation(problem, matching))
        for matching in original.matchings
    }
    expected_cycles = {
        frozenset((worker_names[source], worker_names[target]) for source, target in cycle_arc_relation(problem, cycle))
        for cycle in original.cycles
    }
    expected_forcing = {
        worker_names[worker]: None if forced is None else frozenset(worker_names[j] for j in forced)
        for worker, forced in named_forcing(problem, original.forcing).items()
    }
    checked = 0
    for order in permutations(problem.workers):
        renamed = renamed_problem(problem, worker_names, job_names, order)
        verified = verify_problem(renamed)
        require(
            {matching_relation(renamed, matching) for matching in verified.matchings} == expected_matchings,
            "Native matchings failed independent-name/input-order equivariance.",
        )
        require(
            {cycle_arc_relation(renamed, cycle) for cycle in verified.cycles} == expected_cycles,
            "Simple cycles failed independent-name/input-order equivariance.",
        )
        require(
            named_forcing(renamed, verified.forcing) == expected_forcing,
            "Conditional forcing failed independent-name/input-order equivariance.",
        )
        checked += 1
    return {
        "passed": True,
        "worker_renaming": worker_names,
        "job_renaming": job_names,
        "input_row_orders_checked": checked,
    }


def report_problem(problem: AssignmentProblem) -> dict[str, object]:
    verified = verify_problem(problem)
    supports = tuple(changed_support(problem, matching) for matching in verified.matchings)
    global_minima = minimal_nonempty_supports(supports)
    name_support = lambda support: [problem.workers[i] for i in sorted(support)]
    named_conditional = named_forcing(problem, verified.forcing)
    globally_covered = frozenset().union(*global_minima)
    movable = frozenset(i for i, forced in enumerate(verified.forcing) if forced is not None)
    return {
        "workers": list(problem.workers),
        "jobs": list(problem.jobs),
        "permissions": {
            worker: [job for job in problem.jobs if job in permitted]
            for worker, permitted in zip(problem.workers, problem.allowed)
        },
        "base": dict(zip(problem.workers, problem.base)),
        "native_matchings": [dict(zip(problem.workers, matching)) for matching in verified.matchings],
        "number_of_native_matchings": len(verified.matchings),
        "directed_simple_cycles": [[problem.workers[i] for i in cycle] for cycle in verified.cycles],
        "forced_when_changed": {
            worker: "fixed" if forced is None else [j for j in problem.workers if j in forced]
            for worker, forced in named_conditional.items()
        },
        "global_minimal_nonempty_change_supports": [name_support(support) for support in global_minima],
        "minimal_change_supports_by_queried_worker": {
            worker: [name_support(support) for support in minimal_nonempty_supports(
                support for support in supports if i in support
            )]
            for i, worker in enumerate(problem.workers)
        },
        "movable_workers_missing_from_global_minima": name_support(movable - globally_covered),
        "renaming_check": verify_renaming(problem),
    }


def exhaustive_four_worker_check() -> dict[str, int | bool]:
    n = 4
    possible_arcs = tuple((i, j) for i in range(n) for j in range(n) if i != j)
    totals = {
        "instances_checked": 0,
        "native_matchings_checked": 0,
        "directed_simple_cycles_checked": 0,
        "fixed_worker_instances": 0,
        "nonvacuous_strict_forcing_pairs": 0,
        "maximum_matchings_in_one_instance": 0,
        "maximum_cycles_in_one_instance": 0,
    }
    for mask in range(1 << len(possible_arcs)):
        rows = [{i + 1} for i in range(n)]
        for bit, (i, j) in enumerate(possible_arcs):
            if mask & (1 << bit):
                rows[i].add(j + 1)
        problem = make_problem(rows)
        verified = verify_problem(problem)
        totals["instances_checked"] += 1
        totals["native_matchings_checked"] += len(verified.matchings)
        totals["directed_simple_cycles_checked"] += len(verified.cycles)
        totals["fixed_worker_instances"] += sum(forced is None for forced in verified.forcing)
        totals["nonvacuous_strict_forcing_pairs"] += sum(
            len(forced) - 1 for forced in verified.forcing if forced is not None
        )
        totals["maximum_matchings_in_one_instance"] = max(
            totals["maximum_matchings_in_one_instance"], len(verified.matchings)
        )
        totals["maximum_cycles_in_one_instance"] = max(
            totals["maximum_cycles_in_one_instance"], len(verified.cycles)
        )
    return {"passed": True, "free_nonbase_permission_bits": len(possible_arcs), **totals}


def specified_reader_navigation_costs(
    cycle_order: Sequence[str], scattered_order: Sequence[str]
) -> dict[str, object]:
    """Count equality comparisons by the two declared continuation programs."""
    k = len(cycle_order)
    if k < 2 or len(set(cycle_order)) != k:
        raise ValueError("Expected a simple cycle of at least two distinct source names.")
    if len(scattered_order) != k or set(scattered_order) != set(cycle_order):
        raise ValueError("The scattered version must preserve every source exactly once.")
    successor = {
        source: cycle_order[(position + 1) % k]
        for position, source in enumerate(cycle_order)
    }
    contacts = 0
    scans = 0
    for position, source in enumerate(cycle_order):
        target = successor[source]
        contacts += 1
        require(cycle_order[(position + 1) % k] == target, "Assembled endpoints disagree.")
        for candidate in scattered_order:
            scans += 1
            if candidate == target:
                break
    require(contacts == k, "The local-contact count disagrees with k.")
    require(scans == k * (k + 1) // 2, "The fixed-scan count disagrees with the sum of ranks.")
    return {
        "cycle_order": list(cycle_order),
        "scattered_record_order": list(scattered_order),
        "local_endpoint_equality_comparisons": contacts,
        "restarted_linear_search_equality_comparisons": scans,
        "common_permission_record_reads_excluded": k,
        "scope": "Counts for specified programs; no optimal-reader lower bound is claimed.",
    }


def run_all() -> dict[str, object]:
    examples = {
        "A_three_cycle": make_problem(({1, 2}, {2, 3}, {1, 3})),
        "B_swap_and_fixed": make_problem(({1, 2}, {1, 2}, {3})),
        "fresh_five_worker_two_cycles_at_3": make_problem(
            ({1, 2}, {2, 3}, {1, 3, 4}, {4, 5}, {3, 5})
        ),
        "regression_global_minima_lose_worker_3": make_problem(
            ({1, 2}, {1, 2, 3}, {1, 3})
        ),
    }
    return {
        "all_checks_passed": True,
        "semantics": {
            "cycle": "A directed simple cycle, listed without repeating its first worker.",
            "fixed": "No native feasible assignment changes this worker.",
            "forced_when_changed": "Intersection of changed-worker sets over all assignments changing the queried worker; includes the queried worker.",
            "vacuity": "Fixed workers are reported as fixed rather than assigned a vacuous universal implication set.",
            "verification_scope": "Finite exhaustive evidence accompanies, and does not replace, the general cycle-decomposition proof.",
        },
        "examples": {name: report_problem(problem) for name, problem in examples.items()},
        "exhaustive_four_worker": exhaustive_four_worker_check(),
        "reader_navigation": {
            "formula_local": "k",
            "formula_restarted_linear_scan": "k*(k+1)/2",
            "examples": [
                specified_reader_navigation_costs(("a", "b", "c"), ("b", "a", "c")),
                specified_reader_navigation_costs(("a", "b", "c", "d", "e"), ("d", "b", "e", "a", "c")),
            ],
        },
    }


if __name__ == "__main__":
    print(json.dumps(run_all(), indent=2, sort_keys=True))
