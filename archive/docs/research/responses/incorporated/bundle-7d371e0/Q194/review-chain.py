"""Check an adjacent-toggle chain; pass the unpacked response directory to compare its solver."""
import argparse
from collections import deque
from itertools import combinations
from pathlib import Path
import sys

parser = argparse.ArgumentParser()
parser.add_argument("package", type=Path, help="Directory containing q194_r2.py from the original zip")
args = parser.parse_args()
sys.path.insert(0, str(args.package.resolve()))
from q194_r2 import solve_word

target = 0b10001
for changed in (False, True):
    masks = [24, 12, 6, 3] + ([target] if changed else [])
    model = dict(n=5, initial="00000", actions=[
        dict(kind="xor", name=str(i), value=f"{mask:05b}") for i, mask in enumerate(masks)])

    def reachable(goal=None):
        seen = {0}
        pending = deque([0])
        while pending:
            x = pending.popleft()
            for mask in masks:
                y = x ^ mask
                if goal is not None and any(y >> i & 1 != goal >> i & 1
                                            for i in range(5) if x >> i & 1 == goal >> i & 1):
                    continue
                if y not in seen:
                    seen.add(y)
                    pending.append(y)
        return seen

    states = reachable()
    assert states == {x for x in range(32) if x.bit_count() % 2 == 0}
    for positions in combinations(range(5), 4):
        assert len({tuple(x >> i & 1 for i in positions) for x in states}) == 16
    for goal in range(32):
        for cover in (False, True):
            possible = goal in (reachable(goal) if cover else states)
            word = solve_word(model, goal, cover)
            assert possible == (word is not None)
            if word is not None:
                x = 0
                for button in word:
                    mask = masks[int(button)]
                    if cover:
                        assert (goal ^ x) & mask == mask
                    x ^= mask
                assert x == goal
    assert (target in reachable(target)) == changed
    print("extra boundary pair:", changed, "reachable states:", len(states),
          "reach 10001 without losing a correct coordinate:", changed)
