#!/usr/bin/env python3
"""Exact calibration semantics and a checked, finite-candidate inquiry language.

All setting values in this executable are rational.  The accompanying proof
separately describes the real setting model; this program never substitutes a
real interval image for the image of its rational points.

Run ``python3 sensors.py selftest`` for checks and source-size metrics.
Run ``python3 sensors.py table --panel u`` for a finite diagnostic model in the
generic engine schema.  A finite diagnostic table is not a uniform certificate.
Run ``python3 sensors.py run INPUT.json`` for a checked script.  INPUT has a
``model`` record and a ``commands`` list.  See ``example_script`` for a complete
input.  No arbitrary Python is evaluated.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
import json
from math import isqrt
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence


def rational(value: Any) -> Fraction:
    """Accept exact rational input, deliberately rejecting binary floats."""
    if isinstance(value, bool) or isinstance(value, float):
        raise TypeError("An exact rational must be an integer or fraction string")
    if isinstance(value, (int, str, Fraction)):
        return Fraction(value)
    raise TypeError(f"Unsupported exact rational input: {type(value).__name__}")


def rational_root(value: Any) -> Fraction | None:
    """The nonnegative rational square root, or None if it does not exist."""
    q = rational(value)
    if q < 0:
        return None
    p = isqrt(q.numerator)
    r = isqrt(q.denominator)
    if p * p == q.numerator and r * r == q.denominator:
        return Fraction(p, r)
    return None


@dataclass(frozen=True)
class SensorModel:
    a: Fraction = Fraction(0)
    b: Fraction = Fraction(1)
    lower: Fraction = Fraction(-2)
    upper: Fraction = Fraction(2)

    def __post_init__(self) -> None:
        for field in ("a", "b", "lower", "upper"):
            object.__setattr__(self, field, rational(getattr(self, field)))
        if self.lower > self.upper:
            raise ValueError("The interval lower endpoint exceeds its upper endpoint")

    def legal(self, setting: Any) -> bool:
        x = rational(setting)
        return self.lower <= x <= self.upper

    def center(self, sensor: str) -> Fraction:
        if sensor == "u":
            return self.a
        if sensor == "v":
            return self.b
        raise ValueError(f"Unknown sensor: {sensor!r}")

    def read(self, sensor: str, setting: Any) -> Fraction:
        x = rational(setting)
        if not self.legal(x):
            raise ValueError("The selected setting is outside the source interval")
        return (x - self.center(sensor)) ** 2

    def pair(self, setting: Any) -> tuple[Fraction, Fraction]:
        return self.read("u", setting), self.read("v", setting)

    def single_fiber(self, sensor: str, reading: Any) -> tuple[Fraction, ...]:
        c = self.center(sensor)
        root = rational_root(reading)
        if root is None:
            return ()
        return tuple(sorted({x for x in (c - root, c + root) if self.legal(x)}))

    def linked_fiber(
        self, equalities: Sequence[tuple[str, Any]]
    ) -> tuple[Fraction, ...]:
        """All rational settings satisfying a nonempty conjunction of readings."""
        if not equalities:
            raise ValueError("A finite-candidate inverse requires a nonempty equality anchor")
        data = [(s, rational(v)) for s, v in equalities]
        for s, _ in data:
            self.center(s)
        first_sensor, first_reading = data[0]
        first_center = self.center(first_sensor)
        distinct = next(
            ((s, v) for s, v in data if self.center(s) != first_center), None
        )
        if distinct is None:
            candidates = self.single_fiber(first_sensor, first_reading)
        else:
            second_sensor, second_reading = distinct
            second_center = self.center(second_sensor)
            x = (
                first_reading - second_reading
                + second_center**2 - first_center**2
            ) / (2 * (second_center - first_center))
            candidates = (x,) if self.legal(x) else ()
        return tuple(
            x for x in candidates
            if all(self.read(sensor, x) == reading for sensor, reading in data)
        )

    def joint_fiber(self, u: Any, v: Any) -> tuple[Fraction, ...]:
        return self.linked_fiber((("u", u), ("v", v)))

    def independent_fiber(
        self, u: Any, v: Any
    ) -> tuple[tuple[Fraction, Fraction], ...]:
        return tuple(product(self.single_fiber("u", u), self.single_fiber("v", v)))

    def globally_recovers(self, sensors: Sequence[str]) -> bool:
        """Whether the named exact sensors distinguish every setting in I."""
        if not sensors:
            return self.lower == self.upper
        centers = {self.center(sensor) for sensor in sensors}
        if len(centers) > 1:
            return True
        center = next(iter(centers))
        return self.upper <= center or self.lower >= center

    def joint_certificate(self, u: Any, v: Any) -> dict[str, Any]:
        u, v = rational(u), rational(v)
        d = self.b - self.a
        fiber = self.joint_fiber(u, v)
        if d == 0:
            return {
                "rule": "equal_center_rational_square_fiber",
                "diagonal": u == v,
                "rational_square": rational_root(u) is not None,
                "alternatives": [str(x) for x in fiber],
            }
        x = (u - v + self.b**2 - self.a**2) / (2 * d)
        residual = (u - v + d**2)**2 - 4 * d**2 * u
        return {
            "rule": "linked_conic_and_interval",
            "residual": str(residual),
            "candidate": str(x),
            "candidate_in_interval": self.legal(x),
            "alternatives": [str(y) for y in fiber],
        }


# A small sparse-polynomial checker.  Variables are x, y, a, b.  Equality is
# coefficient equality, not evaluation on a finite sample of variable values.
Powers = tuple[int, int, int, int]
Polynomial = dict[Powers, Fraction]


def pc(value: int) -> Polynomial:
    return {} if value == 0 else {(0, 0, 0, 0): Fraction(value)}


def pv(index: int) -> Polynomial:
    powers = [0, 0, 0, 0]
    powers[index] = 1
    return {tuple(powers): Fraction(1)}  # type: ignore[return-value]


def padd(*polynomials: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for polynomial in polynomials:
        for powers, coefficient in polynomial.items():
            result[powers] = result.get(powers, Fraction(0)) + coefficient
    return {powers: coefficient for powers, coefficient in result.items() if coefficient}


def pneg(polynomial: Polynomial) -> Polynomial:
    return {powers: -coefficient for powers, coefficient in polynomial.items()}


def psub(left: Polynomial, right: Polynomial) -> Polynomial:
    return padd(left, pneg(right))


def pmul(*polynomials: Polynomial) -> Polynomial:
    result = pc(1)
    for polynomial in polynomials:
        following: Polynomial = {}
        for p, cp in result.items():
            for q, cq in polynomial.items():
                powers = tuple(i + j for i, j in zip(p, q))
                following[powers] = following.get(powers, Fraction(0)) + cp * cq
        result = {p: c for p, c in following.items() if c}
    return result


def psquare(polynomial: Polynomial) -> Polynomial:
    return pmul(polynomial, polynomial)


def check_polynomial_identities() -> dict[str, Any]:
    x, y, a, b = (pv(i) for i in range(4))
    u, v, d = psquare(psub(x, a)), psquare(psub(x, b)), psub(b, a)
    inverse = psub(
        padd(u, pneg(v), psquare(b), pneg(psquare(a))),
        pmul(pc(2), d, x),
    )
    conic = psub(
        psquare(padd(u, pneg(v), psquare(d))),
        pmul(pc(4), psquare(d), u),
    )
    reflection = psub(
        psub(psquare(psub(x, a)), psquare(psub(y, a))),
        pmul(psub(x, y), padd(x, y, pmul(pc(-2), a))),
    )
    checks = {"inverse_identity": inverse, "conic_identity": conic,
              "reflection_factorization": reflection}
    for name, residual in checks.items():
        if residual:
            raise AssertionError(f"Nonzero polynomial residual: {name}: {residual}")
    return {name: {"checked_by": "exact_sparse_polynomial_normalization",
                   "residual_terms": 0} for name in checks}


@dataclass(frozen=True)
class Selection:
    """A saved selection has a value, provenance, and an alias identity.

    'actual' is available only from an explicit source-witness declaration.
    An inverse or a choice never promotes 'possible' to 'actual'.
    """
    value: Fraction
    provenance: str
    identity: str


World = dict[str, Selection | Fraction]


def _selection(world: World, name: str) -> Selection:
    value = world[name]
    if not isinstance(value, Selection):
        raise TypeError(f"{name!r} is a reading, not a selected setting")
    return value


def _expression(expression: Any, world: World, model: SensorModel) -> Fraction:
    if not isinstance(expression, dict):
        return rational(expression)
    if set(expression) == {"handle"}:
        return _selection(world, expression["handle"]).value
    if set(expression) == {"reading"}:
        value = world[expression["reading"]]
        if isinstance(value, Selection):
            raise TypeError("A setting handle was used as a reading")
        return value
    if set(expression) == {"sensor", "at"}:
        return model.read(expression["sensor"], _selection(world, expression["at"]).value)
    raise ValueError("Unknown expression form")


def _predicate(predicate: Any, world: World, model: SensorModel) -> bool:
    if isinstance(predicate, bool):
        return predicate
    operation, argument = next(iter(predicate.items()))
    if operation == "not":
        return not _predicate(argument, world, model)
    if operation == "and":
        return all(_predicate(p, world, model) for p in argument)
    if operation == "or":
        return any(_predicate(p, world, model) for p in argument)
    if operation in {"eq", "lt", "le"}:
        left, right = (_expression(e, world, model) for e in argument)
        return {"eq": left == right, "lt": left < right, "le": left <= right}[operation]
    if operation == "range":
        value = _expression(argument["value"], world, model)
        return rational(argument["lower"]) <= value <= rational(argument["upper"])
    raise ValueError("Unknown predicate form")


def validate_script(model: SensorModel, commands: Sequence[Mapping[str, Any]]) -> None:
    """Recognize the inquiry scope before running it or inspecting any repair."""
    if not isinstance(commands, (list, tuple)):
        raise TypeError("commands must be a finite list")
    names: dict[str, str] = {}

    def require(name: str, kind: str) -> None:
        if names.get(name) != kind:
            raise ValueError(f"{name!r} is not a defined {kind}")

    def fresh(name: str, kind: str) -> None:
        if not isinstance(name, str) or not name or name in names:
            raise ValueError("Each target must be a fresh nonempty name")
        names[name] = kind

    def expression(e: Any) -> None:
        if not isinstance(e, dict):
            rational(e)
        elif set(e) == {"handle"}:
            require(e["handle"], "handle")
        elif set(e) == {"reading"}:
            require(e["reading"], "reading")
        elif set(e) == {"sensor", "at"}:
            require(e["at"], "handle")
            model.center(e["sensor"])
        else:
            raise ValueError("Unknown expression syntax")

    def predicate(p: Any) -> None:
        if isinstance(p, bool):
            return
        if not isinstance(p, dict) or len(p) != 1:
            raise ValueError("Each predicate must have one constructor")
        op, arg = next(iter(p.items()))
        if op == "not":
            predicate(arg)
        elif op in {"and", "or"}:
            if not isinstance(arg, list):
                raise ValueError("Boolean conjunction/disjunction requires a list")
            for child in arg:
                predicate(child)
        elif op in {"eq", "lt", "le"}:
            if not isinstance(arg, list) or len(arg) != 2:
                raise ValueError("A comparison requires two expressions")
            for e in arg:
                expression(e)
        elif op == "range" and isinstance(arg, dict) and set(arg) == {"value", "lower", "upper"}:
            expression(arg["value"])
            if rational(arg["lower"]) > rational(arg["upper"]):
                raise ValueError("An interval predicate has reversed endpoints")
        else:
            raise ValueError(f"Unknown predicate constructor: {op!r}")

    for command in commands:
        if not isinstance(command, dict) or "op" not in command:
            raise ValueError("Each command must be a record with an op")
        op = command["op"]
        if op == "actual":
            if not model.legal(command["value"]):
                raise ValueError("The declared actual source witness is illegal")
            fresh(command["target"], "handle")
        elif op == "inverse":
            equalities = command["equalities"]
            if not isinstance(equalities, list) or not equalities:
                raise ValueError("Inverse requires a nonempty list of sensor equalities")
            for equality in equalities:
                if set(equality) != {"sensor", "value"}:
                    raise ValueError("Each inverse equality specifies sensor and value")
                model.center(equality["sensor"])
                expression(equality["value"])
            fresh(command["target"], "handle")
        elif op in {"save", "affine", "choose"}:
            require(command["source"], "handle")
            if op == "affine":
                rational(command["c"])
                rational(command["d"])
            if op == "choose":
                rational(command["value"])
            fresh(command["target"], "handle")
        elif op == "read":
            require(command["source"], "handle")
            model.center(command["sensor"])
            fresh(command["target"], "reading")
        elif op in {"filter", "may", "must"}:
            predicate(command["predicate"])
        elif op == "report":
            require(command["source"], "handle")
        elif op == "recover":
            require(command["source"], "handle")
            sensors = command["sensors"]
            if not isinstance(sensors, list) or not sensors:
                raise ValueError("Recover requires a nonempty sensor list")
            for sensor in sensors:
                model.center(sensor)
        else:
            raise ValueError(f"Unknown script operation: {op!r}")


def execute_script(
    model: SensorModel, commands: Sequence[Mapping[str, Any]]
) -> dict[str, Any]:
    """Exact source semantics for all admitted finite candidate scripts.

    Rows retain dependent earlier handles, so affine continuation cannot turn
    a correlated pair into an independent product.  Independent inverse
    commands explicitly extend the rows by their candidate alternatives.

    This is an executable symbolic decoder, not a claim that every operation
    is a bounded unaided glance at a raster image.  Actual declarations are
    additional source witnesses; they are never inferred merely by 'choose'.
    """
    validate_script(model, commands)
    worlds: list[World] = [{}]
    trace: list[dict[str, Any]] = []
    row_visits = 0
    peak_worlds = 1
    for index, command in enumerate(commands):
        op = command["op"]
        item: dict[str, Any] = {"step": index, "op": op}
        row_visits += len(worlds)
        if op == "actual":
            token = Selection(rational(command["value"]), "actual", f"actual:{index}")
            worlds = [{**w, command["target"]: token} for w in worlds]
        elif op == "inverse":
            following: list[World] = []
            for world in worlds:
                equalities = [
                    (e["sensor"], _expression(e["value"], world, model))
                    for e in command["equalities"]
                ]
                for x in model.linked_fiber(equalities):
                    selection = Selection(x, "possible", f"inverse:{index}")
                    following.append({**world, command["target"]: selection})
            worlds = following
        elif op == "save":
            worlds = [{**w, command["target"]: _selection(w, command["source"])} for w in worlds]
        elif op == "affine":
            c, d = rational(command["c"]), rational(command["d"])
            following = []
            for world in worlds:
                old = _selection(world, command["source"])
                x = c * old.value + d
                if model.legal(x):
                    token = Selection(x, old.provenance, f"affine:{index}:{old.identity}")
                    following.append({**world, command["target"]: token})
            worlds = following
        elif op == "choose":
            value = rational(command["value"])
            following = []
            for world in worlds:
                old = _selection(world, command["source"])
                if old.value == value:
                    # A selected explanation stays possible, and a saved actual
                    # handle stays actual only because it was supplied as such.
                    following.append({**world, command["target"]: old})
            worlds = following
        elif op == "read":
            worlds = [
                {**w, command["target"]: model.read(command["sensor"], _selection(w, command["source"]).value)}
                for w in worlds
            ]
            item["possible_readings"] = sorted({str(w[command["target"]]) for w in worlds})
        elif op == "filter":
            worlds = [w for w in worlds if _predicate(command["predicate"], w, model)]
        elif op in {"may", "must"}:
            outcomes = [_predicate(command["predicate"], w, model) for w in worlds]
            item.update({"truth": any(outcomes) if op == "may" else all(outcomes),
                         "nonempty": bool(worlds),
                         "vacuous": op == "must" and not worlds})
        elif op == "report":
            selections = [_selection(w, command["source"]) for w in worlds]
            item.update({"possible_values": [str(x) for x in sorted({s.value for s in selections})],
                         "provenances": sorted({s.provenance for s in selections})})
        elif op == "recover":
            recoveries = []
            for world in worlds:
                selected = _selection(world, command["source"])
                fiber = model.linked_fiber([
                    (s, model.read(s, selected.value)) for s in command["sensors"]
                ])
                recoveries.append({
                    "alternatives": [str(x) for x in fiber],
                    "unique": len(fiber) == 1,
                    "source_provenance": selected.provenance,
                })
            item["recoveries"] = recoveries
        item["worlds"] = len(worlds)
        peak_worlds = max(peak_worlds, len(worlds))
        trace.append(item)
    return {"scope": "anchored_rational_finite_candidate_scripts_v1",
            "trace": trace, "final_worlds": len(worlds),
            "metrics": {"commands": len(commands), "row_visits": row_visits,
                        "peak_worlds": peak_worlds}}


def source_table(
    model: SensorModel, settings: Iterable[Any], panel: str = "u"
) -> dict[str, Any]:
    """Native evaluation only; requirement generation belongs to the engine.

    Actions are domain-restricted translations on the explicitly listed
    rational settings.  Missing targets are omitted from this finite model;
    therefore it is a diagnostic model, not an exact truncation theorem.
    """
    values = tuple(sorted({rational(x) for x in settings}))
    if any(not model.legal(x) for x in values):
        raise ValueError("A diagnostic setting is outside the source interval")
    if panel not in {"u", "pair", "equal_pair", "square_rescaled"}:
        raise ValueError("Unknown diagnostic panel")
    ids = {x: f"x={x}" for x in values}
    portfolio: dict[str, Any] = {}
    for x, name in ids.items():
        u, v = model.pair(x)
        portfolio[name] = {
            "u": [str(u)], "pair": [str(u), str(v)],
            "equal_pair": [str(u), str(u)], "square_rescaled": [str(u), str(3*u+2)],
        }[panel]
    actions: dict[str, dict[str, list[str]]] = {}
    for label, c, d in (("reflect", -1, 0), ("shift_plus_one", 1, 1),
                        ("shift_minus_one", 1, -1)):
        actions[label] = {name: [ids[c*x+d]] if c*x+d in ids else [] for x, name in ids.items()}
    return {
        "name": f"sensor-diagnostic-a={model.a}-b={model.b}-panel={panel}",
        "states": list(ids.values()),
        "observations": {name: {"setting": str(x), "u": str(model.read("u", x)),
                                "v": str(model.read("v", x))} for x, name in ids.items()},
        "actions": actions,
        "named_predicates": {"nonnegative": [name for x, name in ids.items() if x >= 0]},
        "portfolio": portfolio,
        "diagnostic_only": True,
    }


def example_script() -> dict[str, Any]:
    return {
        "model": {"a": "0", "b": "1", "lower": "-2", "upper": "2"},
        "commands": [
            {"op": "inverse", "target": "h", "equalities": [{"sensor": "u", "value": "1/4"}]},
            {"op": "save", "source": "h", "target": "saved"},
            {"op": "read", "source": "h", "sensor": "v", "target": "v_reading"},
            {"op": "may", "predicate": {"eq": [{"reading": "v_reading"}, "1/4"]}},
            {"op": "must", "predicate": {"eq": [{"reading": "v_reading"}, "1/4"]}},
            {"op": "choose", "source": "h", "target": "picked", "value": "1/2"},
            {"op": "affine", "source": "picked", "target": "next", "c": "2", "d": "-1/3"},
            {"op": "read", "source": "next", "sensor": "u", "target": "next_u"},
            {"op": "read", "source": "next", "sensor": "v", "target": "next_v"},
            {"op": "report", "source": "saved"},
            {"op": "recover", "source": "next", "sensors": ["u", "v"]},
        ],
    }


def selftest() -> dict[str, Any]:
    checks = 0

    def check(condition: bool, message: str) -> None:
        nonlocal checks
        if not condition:
            raise AssertionError(message)
        checks += 1

    model = SensorModel()
    check(model.single_fiber("u", "1/4") == (Fraction(-1, 2), Fraction(1, 2)), "u ambiguity")
    check(model.single_fiber("v", "1/4") == (Fraction(1, 2), Fraction(3, 2)), "v ambiguity")
    check(model.joint_fiber("1/4", "1/4") == (Fraction(1, 2),), "joint uniqueness")
    check(model.joint_fiber(0, 0) == (), "linked refusal")
    check(model.independent_fiber(0, 0) == ((Fraction(0), Fraction(1)),), "independent witness")
    check(model.joint_fiber("4/9", "1/9") == (Fraction(2, 3),), "unfamiliar linked witness")
    check(model.joint_fiber("4/9", "4/9") == (), "unfamiliar linked refusal")
    check(model.joint_certificate("4/9", "1/9")["residual"] == "0", "conic incidence")
    check(model.single_fiber("u", 2) == (), "rational square restriction")
    check(model.joint_fiber(9, 4) == (), "interval clipping")
    second = SensorModel(a=-1, b=2)
    check(second.joint_fiber("25/4", "1/4") == (Fraction(3, 2),), "second model")
    equal = SensorModel(a=0, b=0)
    check(equal.joint_fiber(1, 1) == (Fraction(-1), Fraction(1)), "equal-center ambiguity")
    check(equal.joint_fiber(2, 2) == (), "equal-center nonsquare refusal")
    check(equal.joint_fiber(1, 4) == (), "equal-center unequal readings")
    nonnegative = SensorModel(a=0, b=0, lower=0, upper=2)
    check(nonnegative.joint_fiber(1, 1) == (Fraction(1),), "nonnegative inverse")
    check(model.globally_recovers(["u", "v"]) and not model.globally_recovers(["u"]), "global distinct-center criterion")
    check(not equal.globally_recovers(["u", "v"]) and nonnegative.globally_recovers(["u"]), "global reflected-pair criterion")
    check(equal.pair(-1) == equal.pair(1), "shift separator initial observation")
    check(equal.read("u", -1+1) != equal.read("u", 1+1), "shift separator continuation")
    example = example_script()
    result = execute_script(SensorModel(**example["model"]), example["commands"])
    check(result["trace"][3]["truth"] is True, "possible explanation")
    check(result["trace"][4]["truth"] is False, "not every explanation")
    check(result["trace"][7]["possible_readings"] == ["4/9"], "affine continuation u")
    check(result["trace"][8]["possible_readings"] == ["1/9"], "affine continuation v")
    check(result["trace"][9]["possible_values"] == ["1/2"], "retained correlated selection")
    check(result["trace"][9]["provenances"] == ["possible"], "choice is not actual history")
    check(result["trace"][10]["recoveries"][0]["unique"] is True, "recover after continuation")
    impossible = execute_script(model, [
        {"op": "inverse", "target": "h", "equalities": [{"sensor": "u", "value": "2"}]},
        {"op": "may", "predicate": True}, {"op": "must", "predicate": False},
    ])
    check(impossible["trace"][1]["truth"] is False, "empty possibility")
    check(impossible["trace"][2]["truth"] is True and impossible["trace"][2]["vacuous"], "vacuous universal marked")
    independent = execute_script(model, [
        {"op": "inverse", "target": "left", "equalities": [{"sensor": "u", "value": "1/4"}]},
        {"op": "inverse", "target": "right", "equalities": [{"sensor": "v", "value": "1/4"}]},
    ])
    check(independent["final_worlds"] == 4, "independent choices multiply")
    zero_affine = execute_script(model, [
        {"op": "inverse", "target": "h", "equalities": [{"sensor": "u", "value": "1"}]},
        {"op": "save", "source": "h", "target": "old"},
        {"op": "affine", "source": "h", "target": "z", "c": "0", "d": "0"},
        {"op": "report", "source": "old"},
    ])
    check(zero_affine["trace"][-1]["possible_values"] == ["-1", "1"], "noninjective action retains old selection")
    try:
        validate_script(model, [{"op": "inverse", "target": "h", "equalities": []}])
    except ValueError:
        check(True, "scope rejects unanchored infinite inverse")
    else:
        check(False, "scope rejects unanchored infinite inverse")
    table = source_table(model, (Fraction(i, 2) for i in range(-4, 5)))
    check(len(table["states"]) == 9, "diagnostic table size")
    identities = check_polynomial_identities()
    return {
        "status": "passed", "assertions": checks,
        "uniform_algebra_certificates": identities,
        "finite_script_example": result,
        "source": {"setting_sort": "rationals_in_closed_rational_interval",
                   "sensor_equations": 2, "rational_parameters": 4,
                   "preprocessing": "constant number of exact rational operations",
                   "diagnostic_states": len(table["states"]),
                   "program_bytes": Path(__file__).stat().st_size},
        "limits": ["Finite diagnostic states are not a uniform test of the rational source.",
                   "Polynomial normalization certifies identities; the domain and fiber proof is in the report.",
                   "A source actual-witness declaration is extra information, not an inverse inference."]
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("selftest")
    subparsers.add_parser("example")
    table_parser = subparsers.add_parser("table")
    table_parser.add_argument("--panel", choices=("u", "pair", "equal_pair", "square_rescaled"), default="u")
    table_parser.add_argument("--a", default="0")
    table_parser.add_argument("--b", default="1")
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("input", type=Path)
    args = parser.parse_args()
    if args.command == "selftest":
        output = selftest()
    elif args.command == "example":
        output = example_script()
    elif args.command == "table":
        output = source_table(SensorModel(a=args.a, b=args.b), (Fraction(i, 2) for i in range(-4, 5)), args.panel)
    else:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        output = execute_script(SensorModel(**payload.get("model", {})), payload["commands"])
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
