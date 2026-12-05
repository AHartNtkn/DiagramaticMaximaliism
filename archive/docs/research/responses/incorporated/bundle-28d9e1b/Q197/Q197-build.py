#!/usr/bin/env python3
"""Derive the Q197 grid and its lesson from the finite gcd table; draw the lesson.

Run: python3 Q197-build.py
The mathematical synthesis uses only the standard library. Rendering requires
Matplotlib. All outputs are written beside this file. This is the complete
constructor for the specified D12 brief, not a universal human-teaching model.
"""

from __future__ import annotations

from itertools import combinations, permutations, product
from math import gcd
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parent


def partitions(items):
    if not items:
        yield ()
        return
    first, *rest = items
    for partition in partitions(tuple(rest)):
        yield ((first,),) + partition
        for i in range(len(partition)):
            yield partition[:i] + ((first,) + partition[i],) + partition[i + 1 :]


def derive():
    modulus = 12
    states = tuple(x for x in range(1, modulus + 1) if modulus % x == 0)
    meet = {(x, y): gcd(x, y) for x, y in product(states, repeat=2)}
    leq = lambda x, y: meet[x, y] == x
    minimum = next(x for x in states if all(leq(x, y) for y in states))
    join = {}
    for x, y in product(states, repeat=2):
        uppers = [z for z in states if leq(x, z) and leq(y, z)]
        least = [z for z in uppers if all(leq(z, t) for t in uppers)]
        if len(least) != 1:
            raise ValueError('The native meet order does not have every join.')
        join[x, y] = least[0]
    if any(meet[x, join[y, z]] != join[meet[x, y], meet[x, z]]
           for x, y, z in product(states, repeat=3)):
        raise ValueError('The distributive-lattice construction does not apply.')
    lower_covers = {
        x: tuple(y for y in states if y != x and leq(y, x)
                 and not any(z != x and z != y and leq(y, z) and leq(z, x)
                             for z in states))
        for x in states
    }
    irreducibles = tuple(x for x in states if x != minimum and len(lower_covers[x]) == 1)
    covers = []
    for partition in partitions(irreducibles):
        if all(all(leq(x, y) or leq(y, x) for x, y in combinations(chain, 2))
               for chain in partition):
            canonical = tuple(sorted((tuple(sorted(chain)) for chain in partition),
                                     key=lambda chain: (-len(chain), chain)))
            covers.append(canonical)
    chains = min(covers, key=lambda c: (len(c), c))
    coordinates = {x: tuple(sum(leq(j, x) for j in chain) for chain in chains) for x in states}
    if len(chains) != 2 or len(set(coordinates.values())) != len(states):
        raise ValueError('This Q197 renderer requires two injective coordinates.')
    ordered_states = tuple(sorted(states, key=lambda x: tuple(reversed(coordinates[x]))))
    points = tuple({'id': chr(65 + i), 'x': coordinates[x][0], 'y': coordinates[x][1], 'value': x}
                   for i, x in enumerate(ordered_states))
    for x, y in product(states, repeat=2):
        if coordinates[meet[x, y]] != tuple(map(min, zip(coordinates[x], coordinates[y]))):
            raise AssertionError('Meet coordinates are incorrect.')
        if coordinates[join[x, y]] != tuple(map(max, zip(coordinates[x], coordinates[y]))):
            raise AssertionError('Join coordinates are incorrect.')
    # The learner is allowed every bijection, not just the derived embeddings.
    candidates = tuple(permutations(states))
    queries = tuple(combinations(range(len(states)), 2))
    intended_outputs = tuple(ordered_states.index(meet[ordered_states[i], ordered_states[j]])
                             for i, j in queries)
    compatible = [
        {h for h, p in enumerate(candidates) if gcd(p[i], p[j]) == p[result]}
        for (i, j), result in zip(queries, intended_outputs)
    ]
    chosen = None
    search_counts = []
    for size in range(len(queries) + 1):
        feasible = []
        considered = 0
        for subset in combinations(range(len(queries)), size):
            remaining = set(range(len(candidates)))
            for q in subset:
                remaining &= compatible[q]
            considered += 1
            if len(remaining) == 1:
                feasible.append(subset)
        search_counts.append({'size': size, 'subsets_checked': considered, 'successful': len(feasible)})
        if feasible:
            chosen = feasible[0]
            break
    if chosen is None:
        raise ValueError('Gcd behavior cannot identify the intended native names.')
    observations = [
        {'inputs': [points[i]['id'] for i in queries[q]], 'output': points[intended_outputs[q]]['id']}
        for q in chosen
    ]
    return {'modulus': modulus, 'native_states': states, 'lower_covers': lower_covers,
            'join_irreducibles': irreducibles, 'chains': chains,
            'points': points, 'observations': observations,
            'initial_candidate_count': len(candidates), 'teaching_search': search_counts}


def draw(data):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle

    ink, teal, amber, paper = '#182f40', '#006f73', '#aa5b00', '#f5f3ed'
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 13, 'svg.fonttype': 'none'})
    fig, axes = plt.subplots(1, 3, figsize=(13.6, 5.5), facecolor=paper)
    fig.subplots_adjust(left=.045, right=.97, top=.71, bottom=.22, wspace=.26)
    fig.text(.045, .92, 'THREE OBSERVATIONS · NO NATIVE VALUE LABELS',
             fontsize=16, fontweight='bold', color=ink)
    fig.text(.045, .84, 'Rings select the two inputs. Teal fill identifies the returned GCD.',
             fontsize=13, color='#526577')
    for n, (ax, obs) in enumerate(zip(axes, data['observations']), 1):
        ax.set_aspect('equal')
        ax.set_xlim(-.42, 2.42)
        ax.set_ylim(-.46, 1.4)
        ax.axis('off')
        ax.set_title(f"{n}.  {obs['inputs'][0]}, {obs['inputs'][1]} → {obs['output']}",
                     loc='left', pad=12, fontsize=15, color=ink, fontweight='bold')
        for p in data['points']:
            xy = (p['x'], p['y'])
            if p['id'] in obs['inputs']:
                ax.add_patch(Circle(xy, .135, fill=False, linewidth=2.6, edgecolor=amber))
            filled = p['id'] == obs['output']
            if filled:
                ax.add_patch(Circle(xy, .09, fill=False, linewidth=1.8, edgecolor=teal))
            ax.add_patch(Circle(xy, .052, facecolor=teal if filled else ink,
                                edgecolor=teal if filled else ink))
            ax.text(p['x'], p['y'] - .24, p['id'], ha='center', va='center',
                    color=ink, fontsize=15, fontweight='bold')
    fig.text(.045, .115, 'All three panels record the same six dots. Letters identify locations only.',
             color='#526577', fontsize=12)
    fig.text(.045, .055, 'F is never selected or returned. Infer its native value before checking the solution.',
             color=ink, fontsize=12, fontweight='bold')
    for suffix in ('svg', 'png'):
        fig.savefig(ROOT / f'Q197-figure.{suffix}', facecolor=paper, dpi=180)
    plt.close(fig)


def main():
    data = derive()
    (ROOT / 'Q197-synthesis.json').write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
    materials = json.loads((ROOT / 'Q197-materials.json').read_text(encoding='utf-8'))
    if [(p['id'], p['x'], p['y']) for p in data['points']] != [
        (p['id'], p['x'], p['y']) for p in materials['points']
    ] or [p['value'] for p in data['points']] != materials['intended_values']:
        raise AssertionError('The derived drawing differs from the reader materials.')
    if data['observations'] != materials['observations']:
        raise AssertionError('The synthesized lesson differs from the reader materials.')
    draw(data)
    print(json.dumps({'derived_chains': data['chains'], 'observations': data['observations'],
                      'figure_png': str(ROOT / 'Q197-figure.png'),
                      'figure_svg': str(ROOT / 'Q197-figure.svg')}, indent=2))


if __name__ == '__main__':
    main()
