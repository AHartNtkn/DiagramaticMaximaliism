"""Exact rational box geometry for Q114.

Every geometric number is a Fraction.  ``l2_squared`` compares squared
Euclidean distance with the supplied epsilon; it is not called a metric.
Open endpoints are semantic, including at distance zero.  See
GEOMETRY_NOTES.md for proofs, repair-family restrictions, and objective
definitions.
"""

from dataclasses import dataclass
from fractions import Fraction
import re


Q = Fraction


def rational(value):
    """Parse an exact rational, rejecting JSON floats and booleans."""
    if isinstance(value, bool) or not isinstance(value, (str, int, Fraction)):
        raise TypeError("rational values must be integers or rational strings")
    if isinstance(value, str) and re.fullmatch(r"[+-]?\d+(?:/[+-]?\d+)?", value) is None:
        raise ValueError("rational strings must be integers or numerator/denominator")
    try:
        if isinstance(value, str) and "/" in value:
            numerator, denominator = value.split("/")
            return Q(int(numerator), int(denominator))
        return Q(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid rational value") from exc


@dataclass(frozen=True)
class Box:
    lo: tuple
    hi: tuple
    lo_closed: tuple
    hi_closed: tuple

    @property
    def dimension(self):
        return len(self.lo)

    def midpoint(self):
        return tuple((a + b) / 2 for a, b in zip(self.lo, self.hi))

    def member(self, point):
        return len(point) == self.dimension and all(
            (a < x or (a == x and left)) and
            (x < b or (x == b and right))
            for x, a, b, left, right in
            zip(point, self.lo, self.hi, self.lo_closed, self.hi_closed))

    def json(self):
        return {"lo": list(map(str, self.lo)), "hi": list(map(str, self.hi)),
                "lo_closed": list(self.lo_closed),
                "hi_closed": list(self.hi_closed)}


def parse_box(raw):
    if not isinstance(raw, dict):
        raise TypeError("a box must be a dictionary")
    unknown = set(raw) - {"lo", "hi", "lo_closed", "hi_closed"}
    if unknown:
        raise ValueError("unknown box keys: " + ", ".join(sorted(unknown)))
    if not isinstance(raw.get("lo"), list) or not isinstance(raw.get("hi"), list):
        raise ValueError("box lo and hi must be lists")
    lo, hi = tuple(map(rational, raw["lo"])), tuple(map(rational, raw["hi"]))
    if not lo or len(lo) != len(hi):
        raise ValueError("box dimensions must be positive and agree")
    lc = raw.get("lo_closed", [True] * len(lo))
    hc = raw.get("hi_closed", [True] * len(lo))
    if not isinstance(lc, list) or not isinstance(hc, list):
        raise ValueError("endpoint flags must be lists")
    if len(lc) != len(lo) or len(hc) != len(lo):
        raise ValueError("endpoint flag dimensions must agree")
    if not all(isinstance(x, bool) for x in lc + hc):
        raise ValueError("endpoint flags must be booleans")
    if any(a > b or (a == b and not (left and right))
           for a, b, left, right in zip(lo, hi, lc, hc)):
        raise ValueError("each box interval must be nonempty")
    return Box(lo, hi, tuple(lc), tuple(hc))


def _nonempty(lo, hi, lc, hc):
    return all(a < b or (a == b and left and right)
               for a, b, left, right in zip(lo, hi, lc, hc))


def intersection(a, b):
    lo, hi, lc, hc = [], [], [], []
    for i in range(a.dimension):
        lower, upper = max(a.lo[i], b.lo[i]), min(a.hi[i], b.hi[i])
        lo.append(lower)
        hi.append(upper)
        lc.append((a.lo[i] != lower or a.lo_closed[i]) and
                  (b.lo[i] != lower or b.lo_closed[i]))
        hc.append((a.hi[i] != upper or a.hi_closed[i]) and
                  (b.hi[i] != upper or b.hi_closed[i]))
    if not _nonempty(lo, hi, lc, hc):
        return None
    return Box(tuple(lo), tuple(hi), tuple(lc), tuple(hc))


def _subset_box(a, b):
    return all(
        (a.lo[i] > b.lo[i] or
         (a.lo[i] == b.lo[i] and (not a.lo_closed[i] or b.lo_closed[i]))) and
        (a.hi[i] < b.hi[i] or
         (a.hi[i] == b.hi[i] and (not a.hi_closed[i] or b.hi_closed[i])))
        for i in range(a.dimension))


def _canonical(boxes):
    """Remove duplicates and individually subsumed boxes, preserving order."""
    result = []
    for box in boxes:
        if any(_subset_box(box, other) for other in result):
            continue
        result = [other for other in result if not _subset_box(other, box)]
        result.append(box)
    return result


def subtract_box(a, b):
    """Disjoint finite-box decomposition of A minus B, preserving faces."""
    cut = intersection(a, b)
    if cut is None:
        return [a]
    lo, hi = list(a.lo), list(a.hi)
    lc, hc = list(a.lo_closed), list(a.hi_closed)
    pieces = []
    for axis in range(a.dimension):
        lower_hi, lower_hc = hi.copy(), hc.copy()
        lower_hi[axis], lower_hc[axis] = cut.lo[axis], not cut.lo_closed[axis]
        if _nonempty(lo, lower_hi, lc, lower_hc):
            pieces.append(Box(tuple(lo), tuple(lower_hi), tuple(lc), tuple(lower_hc)))
        upper_lo, upper_lc = lo.copy(), lc.copy()
        upper_lo[axis], upper_lc[axis] = cut.hi[axis], not cut.hi_closed[axis]
        if _nonempty(upper_lo, hi, upper_lc, hc):
            pieces.append(Box(tuple(upper_lo), tuple(hi), tuple(upper_lc), tuple(hc)))
        lo[axis], hi[axis] = cut.lo[axis], cut.hi[axis]
        lc[axis], hc[axis] = cut.lo_closed[axis], cut.hi_closed[axis]
    return pieces


def subtract_union(left, right):
    result = _canonical(left)
    for removed in right:
        result = _canonical([piece for box in result for piece in subtract_box(box, removed)])
        if not result:
            break
    return result


def subset_union(box, union):
    return not subtract_union([box], union)


def point_distance(a, b, metric):
    gaps = [abs(x - y) for x, y in zip(a, b)]
    if metric == "linf":
        return max(gaps, default=Q(0))
    return sum((x * x for x in gaps), Q(0))


def _axis_data(a, b, axis):
    """Coordinate infimum, closure minimizers, and exact attainment."""
    al, ah, bl, bh = a.lo[axis], a.hi[axis], b.lo[axis], b.hi[axis]
    if ah < bl:
        return bl - ah, ah, bl, a.hi_closed[axis] and b.lo_closed[axis]
    if bh < al:
        return al - bh, al, bh, a.lo_closed[axis] and b.hi_closed[axis]
    low, high = max(al, bl), min(ah, bh)
    value = (low + high) / 2
    attained = low < high or (
        (value != al or a.lo_closed[axis]) and
        (value != ah or a.hi_closed[axis]) and
        (value != bl or b.lo_closed[axis]) and
        (value != bh or b.hi_closed[axis]))
    return Q(0), value, value, attained


@dataclass(frozen=True)
class Distance:
    value: object
    attained: bool
    left_index: object = None
    right_index: object = None

    def json(self):
        return {"value": "infinity" if self.value is None else str(self.value),
                "attained": self.attained, "endpoint_safe": not self.attained}


def box_distance(a, b, metric):
    axes = [_axis_data(a, b, i) for i in range(a.dimension)]
    if metric == "linf":
        value = max(data[0] for data in axes)
        attained = all(data[0] < value or data[3] for data in axes)
    else:
        value = sum((data[0] * data[0] for data in axes), Q(0))
        attained = all(data[3] for data in axes)
    return Distance(value, attained)


def distance_union(left, right, metric):
    best = Distance(None, False)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            candidate = box_distance(a, b, metric)
            if best.value is None or candidate.value < best.value or (
                    candidate.value == best.value and candidate.attained and not best.attained):
                best = Distance(candidate.value, candidate.attained, i, j)
    return best


def _safe(distance, epsilon):
    return distance.value is None or distance.value > epsilon or (
        distance.value == epsilon and not distance.attained)


def _closure_points(a, b):
    axes = [_axis_data(a, b, i) for i in range(a.dimension)]
    return tuple(data[1] for data in axes), tuple(data[2] for data in axes)


def _attaining_points(a, b, metric, distance):
    axes = [_axis_data(a, b, i) for i in range(a.dimension)]
    left, right = [], []
    for i, (gap, x, y, attained) in enumerate(axes):
        if not attained:
            # This case occurs only for L-infinity with gap < global minimum.
            u, v = (a.lo[i] + a.hi[i]) / 2, (b.lo[i] + b.hi[i]) / 2
            t = min(Q(1, 2), (distance - gap) / (2 * (abs(u - v) + gap + 1)))
            x, y = (1 - t) * x + t * u, (1 - t) * y + t * v
        left.append(x)
        right.append(y)
    return tuple(left), tuple(right)


def pair_witness(left, right, metric, epsilon, distance=None):
    """Rational member pair with distance <= epsilon, or None if none exists."""
    distance = distance_union(left, right, metric) if distance is None else distance
    if _safe(distance, epsilon):
        return None
    a, b = left[distance.left_index], right[distance.right_index]
    if distance.attained:
        p, q = _attaining_points(a, b, metric, distance.value)
    else:
        p0, q0 = _closure_points(a, b)
        p1, q1 = a.midpoint(), b.midpoint()
        anchor = point_distance(p1, q1, metric)
        # Both the norm and its squared Euclidean counterpart are convex.
        t = min(Q(1, 2), (epsilon - distance.value) /
                (2 * (anchor - distance.value + 1)))
        p = tuple((1 - t) * x + t * y for x, y in zip(p0, p1))
        q = tuple((1 - t) * x + t * y for x, y in zip(q0, q1))
    assert a.member(p) and b.member(q)
    actual = point_distance(p, q, metric)
    assert actual <= epsilon
    return {"left_index": distance.left_index, "right_index": distance.right_index,
            "left_point": list(map(str, p)), "right_point": list(map(str, q)),
            "distance": str(actual)}


def _warrant(cue, negative, metric, epsilon, include_certificates=True):
    distance = distance_union(cue, negative, metric)
    sound = _safe(distance, Q(0))
    safe = _safe(distance, epsilon)
    fragile = sound and distance.value == 0
    result = {"sound_zero": sound, "epsilon_safe": safe,
              "threshold": distance.json(), "fragile": fragile}
    if not include_certificates:
        return result
    witness = pair_witness(cue, negative, metric, epsilon, distance)
    result["violation"] = None if witness is None else {
        "cue_index": witness["left_index"], "negative_index": witness["right_index"],
        "cue_point": witness["left_point"], "negative_point": witness["right_point"],
        "distance": witness["distance"]}
    certificate = None
    if fragile:
        a, b = cue[distance.left_index], negative[distance.right_index]
        p0, q0 = _closure_points(a, b)
        assert p0 == q0
        p1, q1 = a.midpoint(), b.midpoint()
        certificate = {
            "cue_index": distance.left_index, "negative_index": distance.right_index,
            "limit": list(map(str, p0)), "cue_anchor": list(map(str, p1)),
            "negative_anchor": list(map(str, q1)),
            "anchor_distance": str(point_distance(p1, q1, metric)),
            "power": 1 if metric == "linf" else 2,
            "sequence": "limit+(anchor-limit)/(n+1)", "n_min": 1}
    result["fragility_certificate"] = certificate
    return result


def _binary(positive, negative, metric, epsilon):
    distance = distance_union(positive, negative, metric)
    factor = 2 if metric == "linf" else 4
    witness = pair_witness(positive, negative, metric, factor * epsilon, distance)
    obstruction = None
    if witness is not None:
        p = tuple(map(Q, witness["left_point"]))
        n = tuple(map(Q, witness["right_point"]))
        y = tuple((x + z) / 2 for x, z in zip(p, n))
        obstruction = {
            "positive_index": witness["left_index"], "negative_index": witness["right_index"],
            "positive_point": witness["left_point"], "negative_point": witness["right_point"],
            "observation": list(map(str, y)), "source_distance": witness["distance"],
            "positive_noise": str(point_distance(p, y, metric)),
            "negative_noise": str(point_distance(n, y, metric))}
    return {"possible": witness is None, "separation": distance.json(),
            "radius_factor": str(factor), "obstruction": obstruction}


def _any_layout_viewport_obstruction(positive, negative, metric, epsilon, viewport):
    if viewport is None or not positive or not negative:
        return None
    widths = [b - a for a, b in zip(viewport.lo, viewport.hi)]
    diameter = max(widths) if metric == "linf" else sum((w * w for w in widths), Q(0))
    factor = 2 if metric == "linf" else 4
    if diameter > factor * epsilon:
        return None
    return {"diameter_bound": str(diameter), "radius_factor": str(factor),
            "resolution_bound": str(factor * epsilon),
            "scope": "every placement retaining at least one positive and one negative display point within this viewport; no total correct robust binary decoder exists"}


def _expand_linf(box, epsilon):
    return Box(tuple(x - epsilon for x in box.lo),
               tuple(x + epsilon for x in box.hi), box.lo_closed, box.hi_closed)


def _transform(box, scale, translation):
    return Box(tuple(scale * x + t for x, t in zip(box.lo, translation)),
               tuple(scale * x + t for x, t in zip(box.hi, translation)),
               box.lo_closed, box.hi_closed)


def _envelope(boxes):
    if not boxes:
        return None
    dimension = boxes[0].dimension
    lo = tuple(min(b.lo[i] for b in boxes) for i in range(dimension))
    hi = tuple(max(b.hi[i] for b in boxes) for i in range(dimension))
    lc = tuple(any(b.lo[i] == lo[i] and b.lo_closed[i] for b in boxes)
               for i in range(dimension))
    hc = tuple(any(b.hi[i] == hi[i] and b.hi_closed[i] for b in boxes)
               for i in range(dimension))
    return Box(lo, hi, lc, hc)


def _center_translation(envelope, viewport, scale, dimension):
    if viewport is None or envelope is None:
        return (Q(0),) * dimension
    return tuple((a + b - scale * (c + d)) / 2
                 for a, b, c, d in zip(viewport.lo, viewport.hi, envelope.lo, envelope.hi))


def _viewport_scale_bound(boxes, viewport, dimension):
    envelope = _envelope(boxes)
    common = {"envelope": None if envelope is None else envelope.json(),
              "limiting_axes": [], "family_empty": False,
              "translation_at_bound": None}
    if viewport is None or envelope is None:
        return {**common, "value": "infinity", "attained": False,
                "reason": "no finite viewport bound"}, envelope
    ratios = [(i, (viewport.hi[i] - viewport.lo[i]) /
               (envelope.hi[i] - envelope.lo[i]))
              for i in range(dimension) if envelope.hi[i] > envelope.lo[i]]
    if not ratios:
        return {**common, "value": "infinity", "attained": False,
                "reason": "the source envelope has zero width on every axis"}, envelope
    value = min(r for _, r in ratios)
    axes = [i for i, r in ratios if r == value]
    translation = _center_translation(envelope, viewport, value, dimension)
    attained = value > 0 and all(
        _subset_box(_transform(box, value, translation), viewport) for box in boxes)
    return {**common, "value": str(value), "attained": attained,
            "limiting_axes": axes, "family_empty": value == 0,
            "translation_at_bound": list(map(str, translation)) if attained else None,
            "reason": "width ratios with exact endpoint inclusion"}, envelope


def _pareto(candidates):
    feasible = [c for c in candidates if c["feasible"]]
    result = []
    for candidate in feasible:
        score = candidate["objectives"]
        if not any(
            other["objectives"]["information_coverage"] >= score["information_coverage"] and
            other["objectives"]["complexity"] <= score["complexity"] and
            (other["objectives"]["information_coverage"] > score["information_coverage"] or
             other["objectives"]["complexity"] < score["complexity"])
            for other in feasible):
            result.append(candidate["id"])
    return result


def _repair_candidates(positive, negative, cue, metric, epsilon, viewport, scales, dimension):
    source = positive + negative + cue
    bound, envelope = _viewport_scale_bound(source, viewport, dimension)
    chosen = list(dict.fromkeys(scales))
    if bound["value"] != "infinity":
        value = Q(bound["value"])
        if value > 0:
            chosen.append(value if bound["attained"] else value / 2)
    chosen = list(dict.fromkeys(chosen))
    zero_translation = (Q(0),) * dimension
    transforms = [("", Q(1), zero_translation)]
    for index, scale in enumerate(chosen):
        translation = _center_translation(envelope, viewport, scale, dimension)
        if any(scale == s and translation == t for _, s, t in transforms):
            continue
        transforms.append(("scale_" + str(index) + "_", scale, translation))
    candidates = []
    for prefix, scale, translation in transforms:
        p = [_transform(b, scale, translation) for b in positive]
        n = [_transform(b, scale, translation) for b in negative]
        q = [_transform(b, scale, translation) for b in cue]
        fits = viewport is None or all(_subset_box(b, viewport) for b in p + n + q)
        affine_count = 0 if scale == 1 and translation == zero_translation else dimension + 1
        transformation = {"scale": str(scale), "translation": list(map(str, translation))}

        def append(candidate_id, kind, region, safe, positive_records, negative_records,
                   region_tests, visual_labels, margin, rule):
            parts = {"region_tests": region_tests, "visual_labels": visual_labels,
                     "affine_parameters": affine_count}
            candidates.append({
                "id": prefix + candidate_id, "kind": kind, "transform": transformation,
                "viewport_feasible": fits, "safe": safe, "feasible": fits and safe,
                "region": None if region is None else [b.json() for b in region],
                "margin": margin, "rule": rule,
                "certified_records": {"positive": positive_records, "negative": negative_records},
                "complexity_breakdown": parts,
                "objectives": {"information_coverage": len(positive_records) + len(negative_records),
                               "complexity": sum(parts.values())}})

        warrant = _warrant(q, n, metric, epsilon, False)
        positive_records = [i for i, b in enumerate(p) if subset_union(b, q)] if warrant["epsilon_safe"] else []
        append("original" if not prefix else "cue", "cue", q, warrant["epsilon_safe"],
               positive_records, [], len(q), 2, warrant["threshold"],
               "certain_true on region; no assertion elsewhere")
        if metric == "linf":
            eroded = subtract_union(q, [_expand_linf(b, epsilon) for b in n])
            erosion_warrant = _warrant(eroded, n, metric, epsilon, False)
            assert erosion_warrant["epsilon_safe"]
            positive_records = [i for i, b in enumerate(p) if subset_union(b, eroded)]
            append("erosion", "erosion", eroded, True, positive_records, [], len(eroded),
                   2, erosion_warrant["threshold"],
                   "certain_true on cue minus the closed-ball neighborhood of negative; no assertion elsewhere")
        positive_records = [i for i, b in enumerate(p) if _safe(distance_union([b], n, metric), epsilon)]
        negative_records = [i for i, b in enumerate(n) if _safe(distance_union([b], p, metric), epsilon)]
        append("uncertainty", "uncertainty_band", None, True, positive_records,
               negative_records, len(p) + len(n), 3, None,
               "possible_meanings(y)={true if a positive point is within epsilon; false if a negative point is within epsilon}; singleton=true/false, both=uncertain, empty=unreachable")
        binary = _binary(p, n, metric, epsilon)
        possible = binary["possible"]
        append("binary_total", "binary_total", None, possible,
               list(range(len(p))) if possible else [], list(range(len(n))) if possible else [],
               len(p), 2, None,
               "true on the closed-ball neighborhood of positive; false elsewhere; required correct for every reachable observation")
    return {
        "candidates": candidates, "pareto_ids": _pareto(candidates),
        "candidate_scales": list(map(str, dict.fromkeys([Q(1)] + chosen))),
        "scale_bound": bound,
        "objective_directions": {"information_coverage": "maximize", "complexity": "minimize"},
        "family_scope": "identity and the listed positive uniform scales, with centered translation when a viewport is given, applied to the entire input display before cue repair; each transform has original cue, L-infinity negative-aware erosion when supported, possible-meaning uncertainty channel, and total binary decoder; Pareto claims concern only these finite candidates",
        "coverage_definition": "number of entire truth-labelled input box records whose every nominal point receives a correct singleton assertion; a one-sided cue certifies only positive records; unsafe candidates certify zero records",
        "complexity_definition": "region predicate count plus number of visual labels plus d+1 affine parameters for a nonidentity transform",
        "erosion_supported": metric == "linf",
        "erosion_note": "exact cue minus union of expanded negative boxes" if metric == "linf" else
                        "Euclidean-ball erosion is not generally a finite axis-box union; no finite-box erosion candidate is claimed"}


def audit_geometry(raw):
    """Audit finite rational box unions and produce JSON-safe certificates.

    Input keys: metric, epsilon, positive, negative, cue, optional viewport
    and positive scales.  Rational numbers may be strings or integers.
    Empty box lists are allowed; a listed box itself must be nonempty.
    """
    if not isinstance(raw, dict):
        raise TypeError("geometry specification must be a dictionary")
    unknown = set(raw) - {"metric", "epsilon", "positive", "negative", "cue", "viewport", "scales"}
    if unknown:
        raise ValueError("unknown geometry keys: " + ", ".join(sorted(unknown)))
    metric = raw.get("metric", "linf")
    if metric not in ("linf", "l2_squared"):
        raise ValueError("metric must be linf or l2_squared")
    epsilon = rational(raw.get("epsilon", "0"))
    if epsilon < 0:
        raise ValueError("epsilon must be nonnegative")
    groups = []
    for key in ("positive", "negative", "cue"):
        value = raw.get(key, [])
        if not isinstance(value, list):
            raise TypeError(key + " must be a list of boxes")
        groups.append([parse_box(b) for b in value])
    positive, negative, cue = groups
    viewport = None if raw.get("viewport") is None else parse_box(raw["viewport"])
    all_boxes = positive + negative + cue + ([] if viewport is None else [viewport])
    dimensions = {b.dimension for b in all_boxes}
    if len(dimensions) > 1:
        raise ValueError("all geometric boxes must have the same dimension")
    dimension = next(iter(dimensions), 0)
    scale_values = raw.get("scales", ["1"])
    if not isinstance(scale_values, list):
        raise TypeError("scales must be a list")
    scales = [rational(value) for value in scale_values]
    if any(value <= 0 for value in scales):
        raise ValueError("uniform scales must be strictly positive")
    semantic = pair_witness(positive, negative, metric, Q(0))
    ambiguity = None if semantic is None else {
        "positive_index": semantic["left_index"], "negative_index": semantic["right_index"],
        "point": semantic["left_point"]}
    binary = _binary(positive, negative, metric, epsilon)
    binary["any_layout_viewport_obstruction"] = _any_layout_viewport_obstruction(
        positive, negative, metric, epsilon, viewport)
    return {
        "metric": metric, "epsilon": str(epsilon), "dimension": dimension,
        "convention": "epsilon is an L-infinity radius" if metric == "linf" else
                      "epsilon is a squared Euclidean radius; l2_squared is not a metric",
        "cue_warrant": _warrant(cue, negative, metric, epsilon),
        "semantic_ambiguity": ambiguity,
        "binary_decoder": binary,
        "repairs": _repair_candidates(positive, negative, cue, metric, epsilon,
                                      viewport, scales, dimension)}
