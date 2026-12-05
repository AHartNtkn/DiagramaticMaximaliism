#!/usr/bin/env python3
"""Exact arithmetic for the Q196-r2 simplex/positive-sphere control.

This is a supplied diagnostic, not a new discovery test. No external packages.
The report's continuous-domain implications have elementary algebraic proofs;
the finite grid below is an additional executable check, not their proof.
"""
from fractions import Fraction as F
from math import isqrt
import json


def q(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def root(x):
    x = F(x)
    if x < 0:
        return None
    n, d = isqrt(x.numerator), isqrt(x.denominator)
    if n*n == x.numerator and d*d == x.denominator:
        return q(F(n,d))
    return "sqrt(" + q(x) + ")"


def portions(x, y):
    x,y = F(x), F(y)
    w = 1-x-y
    feasible = x >= 0 and y >= 0 and w >= 0
    return {"feasible": feasible, "u": q(x), "v": q(y),
            "required_w": q(w), "budget_sum_of_first_two": q(x+y)}


def amplitudes(x, y):
    x,y = F(x), F(y)
    c2 = 1-x*x-y*y
    feasible = x >= 0 and y >= 0 and c2 >= 0
    return {"feasible": feasible, "a": q(x), "b": q(y),
            "required_c_squared": q(c2), "required_c": root(c2) if feasible else None,
            "squared_sum_of_first_two": q(x*x+y*y)}


def amplitude_contributions(x, y):
    """Here x,y denote requested a^2,b^2, not requested a,b."""
    x,y = F(x),F(y)
    z=1-x-y
    feasible=x >= 0 and y >= 0 and z >= 0
    return {"feasible": feasible, "requested_a_squared":q(x), "requested_b_squared":q(y),
            "native_a":root(x) if feasible else None,
            "native_b":root(y) if feasible else None,
            "native_c":root(z) if feasible else None,
            "required_c_squared":q(z)}


def main():
    x=y=F(2,3)
    raw={"portion_account":portions(x,y), "amplitude_account":amplitudes(x,y)}
    contribution={"portion_account":portions(x,y),
                  "amplitude_account":amplitude_contributions(x,y)}
    assert raw["portion_account"]["feasible"] is False
    assert raw["amplitude_account"]["feasible"] is True
    assert raw["amplitude_account"]["required_c"] == "1/3"
    assert contribution["portion_account"]["feasible"] is False
    assert contribution["amplitude_account"]["feasible"] is False

    native_b=(F(2,3),F(2,3),F(1,3))
    squared=tuple(t*t for t in native_b)
    assert sum(squared)==1
    assert squared==(F(4,9),F(4,9),F(1,9))
    assert portions(squared[0],squared[1])["feasible"]

    counts={"both":0,"only_portions":0,"only_amplitudes":0,"neither":0}
    denominator=48
    for i in range(denominator+1):
        for j in range(denominator+1):
            a,b=F(i,denominator),F(j,denominator)
            pa=portions(a,b)["feasible"]
            pb=amplitudes(a,b)["feasible"]
            pc=amplitude_contributions(a,b)["feasible"]
            assert not pa or pb
            assert pa==pc
            status="both" if pa and pb else "only_portions" if pa else "only_amplitudes" if pb else "neither"
            counts[status]+=1
    assert counts["only_portions"]==0

    calibration=F(1,2)
    assert calibration != calibration*calibration
    print(json.dumps({
        "control_only": True,
        "same_requested_pair": [q(x),q(y)],
        "reported_magnitude_interpretation": raw,
        "contribution_interpretation": contribution,
        "known_native_sphere_state": [q(t) for t in native_b],
        "its_exact_portion_correspondent": [q(t) for t in squared],
        "interior_calibration_predictions": {"native_amplitude":q(calibration),
                                             "identity_reading":q(calibration),
                                             "squared_contribution":q(calibration*calibration)},
        "grid": {"denominator": denominator,"queries":(denominator+1)**2,"counts":counts},
        "scope_of_grid": "Finite additional check. The exact continuous-domain inclusion and equivalence are proved algebraically."
    },indent=2))


if __name__=="__main__":
    main()
