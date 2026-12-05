"""Pull physical samples back to rational gain constraints and plan identifying exposures."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations


def rational(x):
    if type(x) not in (str, int):
        raise ValueError("Use integer values or rational strings")
    return F(x)


def signal(exposure, groups):
    """A registered pixel contributes according to its measured relative position."""
    if len(exposure["at"]) != 2 or any(type(c) is not int for c in exposure["at"]):
        raise ValueError("The inspection site needs two integer coordinates")
    if any(len(p) not in (2, 3) or any(type(c) is not int for c in p[:2]) for p in exposure["pixels"]):
        raise ValueError("A pixel needs integer coordinates and optionally a radiance")
    x, y = exposure["at"]
    pixels = {(p[0], p[1]): rational(p[2]) if len(p) == 3 else F(1) for p in exposure["pixels"]}
    if any(value < 0 for value in pixels.values()):
        raise ValueError("Pixel radiance must be nonnegative")
    if len(pixels) != len(exposure["pixels"]):
        raise ValueError("Each pixel has one radiance")
    return pixels.get((x, y), F(0)), tuple(
        sum((pixels.get((x + dx, y + dy), F(0)) for dx, dy in taps), F(0))
        for taps in groups)


def dot(row, point):
    return sum(x*y for x, y in zip(row, point))


def vertex(planes):
    matrix = [list(row) + [bound] for row, bound, _ in planes]
    for j in range(len(planes)):
        pivot = next((i for i in range(j, len(matrix)) if matrix[i][j]), None)
        if pivot is None:
            return None
        matrix[j], matrix[pivot] = matrix[pivot], matrix[j]
        scale = matrix[j][j]
        matrix[j] = [v / scale for v in matrix[j]]
        for i, row in enumerate(matrix):
            if i != j:
                matrix[i] = [v-row[j]*c for v, c in zip(row, matrix[j])]
    return tuple(row[-1] for row in matrix)


def witness(constraints, dimension):
    """A bounded polytope has vertices. Their barycenter meets every attainable strict facet."""
    vertices = set()
    for planes in combinations(constraints, dimension):
        point = vertex(planes)
        if point is not None and all(dot(row, point) <= bound for row, bound, _ in constraints):
            vertices.add(point)
    if not vertices:
        return None
    interior = tuple(sum(p[j] for p in vertices)/len(vertices) for j in range(dimension))
    if any(strict and dot(row, interior) >= bound for row, bound, strict in constraints):
        return None
    return list(map(str, interior))


def threshold_constraint(response, value, threshold):
    central, row = response
    if type(value) is not int or value not in (0, 1):
        raise ValueError("Binary comparator reports must be 0 or 1")
    if value:
        return tuple(-v for v in row), central-threshold, False
    return row, threshold-central, True


def transport(source):
    groups = source["tap_groups"]
    n = len(groups)
    if not n or n != len(source["bounds"]):
        raise ValueError("Supply a bounded gain for every nonempty list of tap groups")
    if any(not taps or any(len(p) != 2 or any(type(c) is not int for c in p) for p in taps) for taps in groups):
        raise ValueError("A tap group needs one or more integer offsets")
    fixed = []
    for j, bounds in enumerate(source["bounds"]):
        lo, hi = map(rational,bounds)
        row = tuple(F(i == j) for i in range(n))
        fixed.extend([(row,hi,False),(tuple(-x for x in row),-lo,False)])
    threshold = rational(source["threshold"])
    for observed in source["observations"]:
        central, row = signal(observed,groups)
        if "raw" in observed and "bit" not in observed:
            target = rational(observed["raw"])-central
            fixed.extend([(row,target,False),(tuple(-x for x in row),-target,False)])
        elif "bit" in observed and "raw" not in observed:
            fixed.append(threshold_constraint((central,row),observed["bit"],threshold))
        else:
            raise ValueError("Specify one raw or comparator reading for each observation")
    goal = signal(source["target"],groups)
    trials = [(trial["name"],signal(trial,groups)) for trial in source["trials"]]
    if len({name for name,_ in trials}) != len(trials):
        raise ValueError("Trial names must be distinct")

    @lru_cache(None)
    def plan(history):
        used = {i for i,_ in history}
        constraints = fixed + [threshold_constraint(trials[i][1], bit, threshold) for i,bit in history]
        accounts = {str(bit): witness(constraints+[threshold_constraint(goal,bit,threshold)], n) for bit in (0,1)}
        outcomes = [value for value, point in accounts.items() if point is not None]
        if not outcomes:
            return None, None
        if len(outcomes)==1:
            return 0, {"identified_target_bit":int(outcomes[0])}
        best = None
        for i,(name,_) in enumerate(trials):
            if i in used:
                continue
            branches = [plan(tuple(sorted(history+((i,bit),)))) for bit in (0,1)]
            if any(depth is None for depth,_ in branches):
                continue
            depth = 1 + max(d for d,_ in branches)
            if best is None or depth < best[0]:
                best = depth, {"trial":name, "on_report":[tree for _,tree in branches]}
        if best is not None:
            return best
        # If learning all outcomes cannot decide the target, at least one complete
        # transcript admits both answers. Return accounts from the SAME transcript.
        if len(used) == len(trials):
            return None, {"trial_transcript":{trials[i][0]:b for i,b in history}, "opposing_gains":accounts}
        i = next(i for i in range(len(trials)) if i not in used)
        for bit in (0,1):
            depth, tree = plan(tuple(sorted(history+((i,bit),))))
            if depth is None and tree is not None:
                return None, tree
        raise RuntimeError("No ambiguous complete transcript found")

    depth, tree = plan(())
    if tree is None:
        raise ValueError("Source observations contradict the physical law or bounds")
    return {"target_self":str(goal[0]), "target_coefficients":list(map(str,goal[1])),
            "least_worst_case_extra_trials":depth,"result":tree}
