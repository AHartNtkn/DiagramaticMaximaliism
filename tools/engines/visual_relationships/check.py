"""Verify native readback, legal ambiguity and minimum support on a complete atlas."""
import argparse
import json
from itertools import combinations
from pathlib import Path
from xml.etree.ElementTree import ParseError

from atlas import load, observations


def check(source, readings):
    data, variables, target, fresh = load(source)
    report = json.loads(Path(readings).read_text())
    if set(report) != set(data["designs"]):
        raise ValueError("A design is missing or misidentified")
    for name, design in data["designs"].items():
        addresses, values = observations(design)
        # Addition in the native cube must be preserved along every basis direction.
        base = values[0]
        for i in range(len(variables)):
            direction = 1<<i
            expected = tuple(a^b for a,b in zip(base, values[direction]))
            for u,row in enumerate(values):
                if tuple(a^b for a,b in zip(row,values[u^direction])) != expected:
                    raise ValueError("Rendering does not have an affine response")
        cert = report[name]
        if set(cert) == {"ambiguous", "native_cases"}:
            a,b=cert["ambiguous"]
            if (any(type(u) is not int or not 0<=u<len(values) for u in (a,b))
                    or values[a]!=values[b] or ((a^b)&target).bit_count()%2!=1):
                raise ValueError("Invalid pair of ambiguous source assignments")
            cases = [[name for i, name in enumerate(variables) if u & (1 << i)] for u in (a, b)]
            if cert["native_cases"] != cases:
                raise ValueError("Native parameter names disagree with ambiguity witnesses")
            continue
        if set(cert) != {"sites", "constant", "values", "answer", "equations"}:
            raise ValueError("Incomplete relation")
        if not isinstance(cert["sites"],list) or any(
            not isinstance(a,list) or any(type(i) is not int for i in a) for a in cert["sites"]
        ):
            raise ValueError("Invalid physical locator")
        indices=[addresses.index(a) for a in cert["sites"]]
        if len(set(indices))!=len(indices) or type(cert["constant"]) is not int or cert["constant"] not in (0,1):
            raise ValueError("Invalid support or XOR correction")
        equations = cert["equations"]
        if not isinstance(equations, list) or len(equations) != len(indices):
            raise ValueError("Missing native site equations")
        for site, equation in zip(indices, equations):
            terms = [name for i, name in enumerate(variables) if values[1 << i][site] != base[site]]
            if (not isinstance(equation, dict) or type(equation.get("offset")) is not int
                    or equation.get("offset") != base[site] or equation.get("terms") != terms):
                raise ValueError("Native site equation disagrees with source variation")
        bits=cert["values"]
        if (not isinstance(bits,list) or any(type(b) is not int for b in bits)
                or bits!=[values[fresh][j] for j in indices] or type(cert["answer"]) is not int
                or cert["answer"]!=(fresh&target).bit_count()%2):
            raise ValueError("Fresh reading disagrees with the native task")
        opposite=[]
        for u,row in enumerate(values):
            answer=(u&target).bit_count()%2
            if (sum(row[j] for j in indices)+cert["constant"])%2 != answer:
                raise ValueError("Proposed reading fails on a legal assignment")
            if answer:
                opposite.append(row)
        # A cheaper exact adaptive reader would have a shorter path from the zero input.
        # An opposite-answer case must agree with it on every probed site on that path.
        size=len(indices)
        if size:
            for subset in combinations(range(len(addresses)),size-1):
                if not any(all(row[j]==base[j] for j in subset) for row in opposite):
                    raise ValueError("A shorter zero-input certificate exists")
    return len(report)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("directory",type=Path)
    args=p.parse_args()
    try:
        count=check(args.source,args.directory/"readings.json")
        print(f"Verified {count} design(s) against all supplied native assignments.")
    except (TypeError, KeyError, ValueError, OSError, ParseError) as e: p.exit(2,str(e)+"\n")


if __name__=="__main__": main()
