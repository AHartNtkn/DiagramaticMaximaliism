"""Read a complete finite experiment and bind every rendering to its source and answer."""
from fractions import Fraction

from model import Case, Raster, area_cases, wire_cases


def explicit_modes(spec):
    pitches, rows = spec["pitches"], spec["cases"]
    if not isinstance(pitches, dict) or not pitches or not isinstance(rows, list) or not rows:
        raise ValueError("Specify at least one acquisition mode and one source/layout case")
    modes = {name: [] for name in pitches}
    pairs = set()
    answers = {}
    answer_length = None
    for row in rows:
        source, layout = row["source"], row["layout"]
        if not isinstance(source, str) or not isinstance(layout, str) or (source, layout) in pairs:
            raise ValueError("Each pair of source and layout names must be distinct")
        pairs.add((source, layout))
        answer = row["answer"]
        if isinstance(answer, list) and all(type(a) is int for a in answer):
            answer = tuple(answer)
        if type(answer) not in (int, tuple):
            raise ValueError("Answers must be integers or integer vectors")
        length = -1 if type(answer) is int else len(answer)
        if answer_length is not None and length != answer_length:
            raise ValueError("Every answer must have the same type and arity")
        answer_length = length
        if answers.setdefault(source, answer) != answer:
            raise ValueError("Layouts of the same source must share its task answer")
        if set(row["renders"]) != set(modes):
            raise ValueError("Every case needs one raster for each mode")
        for name, pitch in pitches.items():
            if type(pitch) not in (int, str):
                raise ValueError("Use an integer or rational string for pitch")
            lines = row["renders"][name]
            if not isinstance(lines, list) or not lines or not all(isinstance(s, str) and s for s in lines):
                raise ValueError("A raster is a nonempty list of nonempty strings of digits 0..3")
            width = len(lines[0])
            if any(len(s) != width or set(s) - set("0123") for s in lines):
                raise ValueError("Each row needs the same number of palette digits")
            raster = Raster(width, len(lines), Fraction(pitch), tuple(int(v) for s in lines for v in s))
            if modes[name] and (width, len(lines)) != (modes[name][0].raster.width, modes[name][0].raster.height):
                raise ValueError("Every case for a mode must use the same grid")
            modes[name].append(Case(source, layout, answer, raster))
    return modes


def parse(spec):
    family = spec["family"]
    if family == "explicit":
        modes = explicit_modes(spec)
    elif family == "wires":
        modes = {"cells": wire_cases(spec["n"], spec["question"])}
    elif family == "tiles":
        modes = {"coarse": area_cases(spec["n"], Fraction(1)),
                 "fine": area_cases(spec["n"], Fraction(1, 4))}
        if "orders" in spec:
            if spec["orders"] != "AB":
                raise ValueError("Use AB to fix all row layouts, or omit orders")
            modes = {name: [case for case in cases if not any(case.layout)]
                     for name, cases in modes.items()}
    else:
        raise ValueError("Choose explicit, wires or tiles as the family")
    actual = spec.get("actual", 0)
    if type(actual) is not int or not 0 <= actual < len(next(iter(modes.values()))):
        raise ValueError("actual must name a valid zero-based case index")
    bound = spec.get("support_bound", 6)
    if type(bound) is not int or bound < 1:
        raise ValueError("support_bound must be a positive integer")
    baseline = spec.get("baseline")
    if baseline is not None and baseline not in modes:
        raise ValueError("baseline must name an acquisition mode")
    return modes, actual, bound, baseline
