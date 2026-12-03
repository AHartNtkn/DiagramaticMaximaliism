#!/usr/bin/env python3
"""Check a consequence and its witness against the original allowed tuples."""
import argparse
import json
from pathlib import Path

from engine import Instance, verify_certificate, verify_metadata
from evidence import verify_bundle


def verify(raw, result):
    try:
        source = Instance.from_dict(raw)
        selected = result['selected']
        owner = source.owner[selected]
        commitments = result['commitments']
        domain = result['domain']
        feasible = result['feasible']
        if (not isinstance(commitments, dict) or not isinstance(domain, list)
                or any(type(bit) is not int or bit not in (0, 1) for bit in domain)
                or type(feasible) is not bool or feasible != bool(domain)):
            return False
        if not verify_metadata(source, result['metadata']):
            return False
        proof = result['evidence']
        if result['mode'] == 'ruler':
            bundle = dict(proof, source=raw, commitments=commitments, selected=selected, domain=domain)
            if not verify_bundle(bundle) or proof['certificate']['feasible'] != feasible:
                return False
        elif result['mode'] == 'joint_separator_dp':
            if proof['root'] != owner or not verify_certificate(source, commitments, proof):
                return False
            bag = source.nodes[owner]
            column = bag.variables.index(selected)
            allowed = sorted({bag.rows[i][column] for i in proof['root_rows']})
            if domain != allowed:
                return False
        else:
            return False
        witness = result['one_witness']
        if not feasible:
            return witness is None
        return (isinstance(witness, dict) and set(witness) == set(source.variables)
                and all(type(b) is int and b in (0, 1) for b in witness.values())
                and all(witness[v] == b for v, b in commitments.items())
                and all(tuple(witness[v] for v in bag.variables) in bag.rows
                        for bag in source.nodes.values()))
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('result', type=Path)
    args = parser.parse_args()
    try:
        valid = verify(json.loads(args.source.read_text()), json.loads(args.result.read_text()))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps({'verified': valid}))
    return 0 if valid else 1


if __name__ == '__main__':
    raise SystemExit(main())
