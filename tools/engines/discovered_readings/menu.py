"""Read a state-cap profile and the combined action from a discovery result."""
import argparse
import json
from pathlib import Path


def show(result, cap):
    n = result['source']['n']
    if not 1 <= cap <= n:
        raise ValueError(f'state cap must be between 1 and {n}')
    profile = result['budget_profiles'][cap - 1]
    lines = [f'Finest operation-preserving alternatives with at most {cap} states:']
    for i in profile['maximal_information']:
        q = result['quotients'][i]
        lines.append(f"  View {i}: {q['blocks']} ({len(q['lost_pairs'])} indistinguishable pairs).")
        lines.append(f"    After imposing source equalities {q['seeds']}, read their consequences by label equality.")
    lines.append(f"The {n} source states fall into {profile['joint_classes']} distinguishable classes "
                 f"using view indices {profile['joint_witness']}.")
    actions = result['actions']
    if actions:
        combined = max(actions, key=lambda action: len(action['maps']))
        labels = combined['mutual_labels']
        blocks = [[x for x, v in enumerate(labels) if v == label] for label in dict.fromkeys(labels)]
        lines.append(f'Arbitrary one-slot source operations give mutual-reachability classes {blocks}.')
    return '\n'.join(lines)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result', type=Path)
    parser.add_argument('--cap', type=int, required=True)
    args = parser.parse_args()
    print(show(json.loads(args.result.read_text()), args.cap))
