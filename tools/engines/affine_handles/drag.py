"""Move one selected chart coordinate by an exact displacement."""

import argparse
import json
from pathlib import Path

from synthesize import fraction, interval, matvec, strings, synthesize, vector


def move(program, chart_id, displacement, current=None):
    """Use the inverse chart and check the bounds along the full segment."""
    chart = next((item for item in program["charts"] if item["id"] == chart_id), None)
    if chart is None:
        raise ValueError(f"Unknown chart {chart_id!r}")
    circuit = next(item for item in program["circuits"] if item["id"] == chart["circuit"])
    direction = vector(circuit["vector"])
    state = vector(program["initial"] if current is None else current)
    lower = [None if x is None else fraction(x) for x in program["lower_bounds"]]
    upper = [None if x is None else fraction(x) for x in program["upper_bounds"]]
    if len(state) != len(direction):
        raise ValueError("Wrong state dimension")
    for x, lo, hi in zip(state, lower, upper):
        if (lo is not None and x < lo) or (hi is not None and x > hi):
            raise ValueError("The starting state is outside its bounds")
    if matvec([vector(row) for row in program["matrix"]], state) != vector(program["initial_observations"]):
        raise ValueError("The starting state differs on a preserved observation")
    pivot = chart["pivot"]
    parameter = fraction(displacement) / direction[pivot]
    lo, hi = interval(state, direction, lower, upper)
    if (lo is not None and parameter < lo) or (hi is not None and parameter > hi):
        raise ValueError("This displacement leaves the legal interval")
    before = matvec([vector(row) for row in chart["rows"]], state)
    after = before.copy()
    after[pivot] += fraction(displacement)
    endpoint = matvec([vector(row) for row in chart["inverse"]], after)
    return {"selected": program["labels"][pivot], "picture_before": strings(before),
            "picture_after": strings(after), "source_after": strings(endpoint)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("chart")
    parser.add_argument("delta", help="Signed displacement of the selected point")
    parser.add_argument("--state", type=json.loads, help="Current state as a JSON list, defaulting to initial")
    args = parser.parse_args()
    try:
        program = synthesize(json.loads(args.spec.read_text()))
        result = move(program, args.chart, args.delta, args.state)
    except (KeyError, TypeError, ValueError, ZeroDivisionError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
