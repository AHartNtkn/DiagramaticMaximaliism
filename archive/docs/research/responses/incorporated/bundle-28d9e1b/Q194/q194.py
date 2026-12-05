#!/usr/bin/env python3
"""Q194: exact native calculations, generated relations, and reproducible figures.

Run: python q194.py
Check without plotting: python q194.py --check-only
The only plotting dependency is matplotlib; the exact checks use the standard library.
No intended-use name or finished figure is read from q194_model.json.
The two quantifiers are general finite relational operations, not inferred human facts.
The report explicitly distinguishes simulated local replies from empirical observations.
"""
from __future__ import annotations

import argparse
from collections import defaultdict, deque
from itertools import permutations, product
import json
from pathlib import Path
import textwrap
from typing import Any

ROOT = Path(__file__).resolve().parent


def demand_domain(arity: int, bound: int) -> tuple[tuple[int, ...], ...]:
    return tuple(sorted((d for d in product(range(bound + 1), repeat=arity)
                         if sum(d) <= bound), key=lambda d: (sum(d), d)))


def assignment_witness(stock: list[str], demand: tuple[int, ...],
                       products: list[str], types: dict[str, list[str]]) -> tuple | None:
    """An injective assignment of request slots to distinct initial token indices."""
    requests = tuple(c for c, n in zip(products, demand) for _ in range(n))
    for indices in permutations(range(len(stock)), len(requests)):
        if all(c in types[stock[i]] for i, c in zip(indices, requests)):
            return tuple(zip(indices, requests))
    return None


def native_outcome_sets(model: dict) -> tuple[tuple, dict, dict]:
    products = model['products']
    bound = max(map(len, (s for outcomes in model['setups'].values() for s in outcomes)))
    domain = demand_domain(len(products), bound)
    outcome_sets, certificates = {}, {}
    for setup, outcomes in model['setups'].items():
        outcome_sets[setup] = []
        for k, stock in enumerate(outcomes):
            feasible = set()
            for d in domain:
                witness = assignment_witness(stock, d, products, model['token_types'])
                certificates[(setup, k, d)] = witness
                if witness is not None:
                    feasible.add(d)
            outcome_sets[setup].append(frozenset(feasible))
    return domain, outcome_sets, certificates


def relation_lift(outcome_sets: dict, quantifier: str) -> dict:
    """Finite existential/universal lifting of any outcome-indexed relation."""
    if quantifier not in ('exists', 'forall'):
        raise ValueError(quantifier)
    result = {}
    for name, rows in outcome_sets.items():
        if not rows:
            raise ValueError('A setup must have a nonempty outcome list.')
        result[name] = frozenset.union(*rows) if quantifier == 'exists' else frozenset.intersection(*rows)
    return result


def singleton_profiles(profiles: dict, products: list[str]) -> dict:
    units = {c: tuple(int(i == j) for j in range(len(products)))
             for i, c in enumerate(products)}
    return {name: frozenset(c for c, d in units.items() if d in values)
            for name, values in profiles.items()}


def coordinate_leq(a: tuple, b: tuple) -> bool:
    return all(x <= y for x, y in zip(a, b))


def frontier(values: frozenset) -> frozenset:
    return frozenset(d for d in values
                     if not any(d != e and coordinate_leq(d, e) for e in values))


def subset_graph(profiles: dict) -> dict:
    """Quotient equality; realize strict inclusion by its cover arrows.

    This operation accepts arbitrary finite sets. It has no branch-specific layout.
    Coordinates are calculated from the resulting relation, never supplied by a fixture.
    """
    classes = defaultdict(list)
    for name, values in profiles.items():
        classes[values].append(name)
    values = sorted(classes, key=lambda s: (len(s), repr(sorted(s))))
    labels = [tuple(sorted(classes[v])) for v in values]
    edges = [(i, j) for i, a in enumerate(values) for j, b in enumerate(values)
             if a < b and not any(a < c < b for c in values)]
    rank = [0] * len(values)
    for j in range(len(values)):
        parents = [i for i, k in edges if k == j]
        rank[j] = max((rank[i] + 1 for i in parents), default=0)
    by_rank = defaultdict(list)
    for i, r in enumerate(rank):
        by_rank[r].append(i)
    coordinates = {}
    maxrank = max(rank, default=0)
    for r, indices in by_rank.items():
        for k, i in enumerate(indices):
            coordinates[i] = ((k + 1) / (len(indices) + 1),
                              0.20 + 0.62 * r / max(1, maxrank))
    return dict(values=values, labels=labels, edges=edges, rank=rank, xy=coordinates)


def reachable_vertices(graph: dict, start: int) -> set[int]:
    reached, todo = {start}, [start]
    while todo:
        i = todo.pop()
        for a, b in graph['edges']:
            if a == i and b not in reached:
                reached.add(b)
                todo.append(b)
    return reached


def audit_graph(profiles: dict, graph: dict) -> int:
    checks = 0
    for name, expected in profiles.items():
        index = next(i for i, labels in enumerate(graph['labels']) if name in labels)
        assert graph['values'][index] == expected
        checks += 1
    for i, a in enumerate(graph['values']):
        reachable = reachable_vertices(graph, i)
        for j, b in enumerate(graph['values']):
            assert (j in reachable) == (a <= b)
            checks += 1
    for a, b in graph['edges']:
        g = dict(graph, edges=[e for e in graph['edges'] if e != (a, b)])
        assert b not in reachable_vertices(g, a)
        checks += 1
    return checks


def graph_json(graph: dict) -> dict:
    return {
        'vertices': [{'set': sorted(v), 'setup_labels': list(graph['labels'][i]),
                      'rank': graph['rank'][i], 'xy': graph['xy'][i]}
                     for i, v in enumerate(graph['values'])],
        'covers': [[list(graph['labels'][i]), list(graph['labels'][j])]
                   for i, j in graph['edges']]
    }


def graph_edges_as_labels(graph: dict) -> set:
    return {(graph['labels'][i], graph['labels'][j]) for i, j in graph['edges']}


def graph_file_sets(model: dict, changed: bool = False) -> dict:
    native = model['native_semantics']
    common = [tuple(e) for e in native['common_edges']]
    outputs = set(native['output_order'])
    configurations = {}
    for name, additions in native['configuration_extra_edges'].items():
        edges = common + [tuple(e) for e in additions]
        if changed and name == model['changed_law']['configuration']:
            edges.append(tuple(model['changed_law']['edge']))
        reached, todo = {native['start_vertex']}, deque([native['start_vertex']])
        while todo:
            a = todo.popleft()
            for u, v in edges:
                if u == a and v not in reached:
                    reached.add(v)
                    todo.append(v)
        configurations[name] = frozenset(reached & outputs)
    return {a: [configurations[n] for n in ns] for a, ns in native['modes'].items()}


def demand_label(d: tuple, products: list[str]) -> str:
    parts = [(str(n) if n != 1 else '') + c for c, n in zip(products, d) if n]
    return '+'.join(parts) if parts else '0'


def profile_label(values: frozenset, products: list[str], demands: bool) -> str:
    if demands:
        maxima = frontier(values)
        return ' | '.join(demand_label(d, products) for d in sorted(maxima, reverse=True))
    return '{' + ', '.join(c for c in products if c in values) + '}' if values else 'empty set'


def draw_graph(ax: Any, graph: dict, title: str, subtitle: str,
               products: list[str], demands: bool = False) -> None:
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    from matplotlib.path import Path as DrawPath
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    ax.set_title(title, loc='left', fontsize=17, fontweight='bold', color='#123047', pad=16)
    ax.text(0, 0.97, textwrap.fill(subtitle,66), ha='left', va='top', fontsize=10.2, color='#45586a')
    max_layer = max((graph['rank'].count(r) for r in set(graph['rank'])), default=1)
    width, height = min(0.26, 0.64 / max_layer), 0.13
    for i, j in graph['edges']:
        xa, ya = graph['xy'][i]
        xb, yb = graph['xy'][j]
        outgoing = sorted((b for a,b in graph['edges'] if a==i),key=lambda b:graph['xy'][b][0])
        incoming = sorted((a for a,b in graph['edges'] if b==j),key=lambda a:graph['xy'][a][0])
        source_x = xa + width*0.8*((outgoing.index(j)+1)/(len(outgoing)+1)-0.5)
        target_x = xb + width*0.8*((incoming.index(i)+1)/(len(incoming)+1)-0.5)
        start, finish = (source_x, ya + height / 2 + .008), (target_x, yb - height / 2 - .008)
        if graph['rank'][j] - graph['rank'][i] > 1:
            # Route past intermediate ranks outside every plate; do not hide an
            # unrelated arrow beneath a plate and suggest a false incidence.
            lane = 0.055 if xa <= xb else 0.945
            points = [start, (source_x,start[1]+0.035), (lane,start[1]+0.035),
                      (lane,finish[1]-0.035), (target_x,finish[1]-0.035), finish]
        else:
            points = [start,finish]
        for k,(xc,yc) in graph['xy'].items():
            if k in (i,j):
                continue
            for p0,p1 in zip(points,points[1:]):
                # Exact segment/interior-rectangle intersection via two slabs.
                lo,hi = 0.0,1.0
                for v0,v1,lower,upper in ((p0[0],p1[0],xc-width/2-.008,xc+width/2+.008),
                                          (p0[1],p1[1],yc-height/2-.008,yc+height/2+.008)):
                    delta=v1-v0
                    if abs(delta)<1e-12:
                        if not lower<v0<upper:
                            lo,hi=1.0,0.0
                            break
                    else:
                        a,b=sorted(((lower-v0)/delta,(upper-v0)/delta))
                        lo,hi=max(lo,a),min(hi,b)
                assert lo>=hi, ('An edge crosses an unrelated plate',i,j,k)
        path = DrawPath(points,[DrawPath.MOVETO]+[DrawPath.LINETO]*(len(points)-1))
        ax.add_patch(FancyArrowPatch(path=path,arrowstyle='-|>',mutation_scale=16,
                                    linewidth=1.7,color='#45687a',zorder=1))
    for i, values in enumerate(graph['values']):
        x, y = graph['xy'][i]
        ax.add_patch(FancyBboxPatch((x - width / 2, y - height / 2), width, height,
                                   boxstyle='round,pad=0.008,rounding_size=0.015',
                                   edgecolor='#365568', facecolor='#f0f6f8', linewidth=1.4,
                                   zorder=2))
        ax.text(x, y + 0.029, ' / '.join(graph['labels'][i]), ha='center', va='center',
                fontsize=13, fontweight='bold', color='#162f42', zorder=3)
        ax.text(x, y - 0.029, profile_label(values, products, demands),
                ha='center', va='center', fontsize=10.5 if max_layer >= 3 else 11.5,
                color='#26495a', zorder=3)
    ax.text(0, 0.045, f"{len(graph['values'])} plates; {len(graph['edges'])} arrows", fontsize=9.5,
            color='#526474')


def save_figure(fig: Any, out: Path, stem: str) -> None:
    fig.savefig(out / f'{stem}.svg', bbox_inches='tight', facecolor='white')
    fig.savefig(out / f'{stem}.png', dpi=170, bbox_inches='tight', facecolor='white')


def draw_pair(graphs: dict, products: list[str], out: Path, stem: str,
              heading: str, demands: bool = False, archive: bool = False) -> None:
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(14, 7.2))
    fig.subplots_adjust(top=0.80, bottom=0.27, wspace=0.12)
    fig.suptitle(heading, x=0.04, y=0.98, ha='left', fontsize=20, fontweight='bold', color='#102c42')
    subtitles = ('One successful outcome warrants each listed demand.' if demands else
                 'A listed item has a successful execution in some outcome.',
                 'Each outcome admits every listed demand, separately.' if demands else
                 'Each listed item remains attainable in every outcome.')
    draw_graph(axes[0], graphs['exists'], 'A. One outcome can suffice', subtitles[0], products, demands)
    draw_graph(axes[1], graphs['forall'], 'B. Every outcome must suffice', subtitles[1], products, demands)
    first = ('Each plate lists maximal feasible demand vectors. “|” separates alternatives; “+” adds deliveries.'
             if demands else 'Each plate lists individual offers. Repeated setup names on one plate mean equal displayed offers only.')
    fig.text(0.04, 0.19, first, fontsize=10.5, color='#263f50')
    fig.text(0.04, 0.15,
             'An upward path means inclusion. Equal height has no meaning. Plates do not identify native states.',
             fontsize=10.5, color='#263f50')
    if demands:
        check = 'Native check: v has one token; p has two. R+B requires two consumes. 0 denotes the empty demand.'
    elif archive and 'changed' in stem:
        check = 'Native change: adding a→b in n2 makes all four files reachable in that configuration.'
    elif archive:
        check = 'Native check: G may select n2. Its routes end at C or L; it has no route to I or M.'
    else:
        check = 'Native check: v yields one {R,B} token; w yields {R,B} or {B,G}. The {B,G} trial has no R move.'
    fig.text(0.04, 0.10, check, fontsize=10.3, color='#263f50')
    if not demands:
        fig.text(0.04, 0.059, 'Scope: one requested item per fresh run. The list makes no joint-delivery claim.',
                 fontsize=10.3, color='#263f50')
    save_figure(fig, out, stem)
    plt.close(fig)


def draw_probe(out: Path) -> None:
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 5.1))
    fig.subplots_adjust(top=0.72, bottom=0.25, wspace=0.14)
    fig.suptitle('Native evidence shown before any final diagram is designed', x=0.035, y=0.97,
                 ha='left', fontsize=19, fontweight='bold', color='#102c42')
    headings = ['Initial gesture', 'A successful trial', 'A blocked trial']
    descriptions = ['p supplies two distinct tokens.', 'u can supply a B-only token.', 'u can instead supply an R-only token.']
    for ax, heading, desc in zip(axes, headings, descriptions):
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
        ax.set_title(heading, loc='left', fontsize=15, color='#123047', fontweight='bold')
        ax.text(0, .96, desc, fontsize=10.5, va='top', color='#45586a')
    def plate(ax, x, y, text, color='#edf4f7'):
        ax.add_patch(FancyBboxPatch((x-.15,y-.10),.30,.20,
                                   boxstyle='round,pad=0.014',facecolor=color,edgecolor='#436273'))
        ax.text(x,y,text,ha='center',va='center',fontsize=12,color='#163447')
    def arrow(ax, start, end):
        ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=14,color='#426477',linewidth=1.5))
    plate(axes[0],.23,.62,'token 1: R')
    plate(axes[0],.75,.62,'token 2: B')
    arrow(axes[0],(.23,.49),(.23,.29)); arrow(axes[0],(.75,.49),(.75,.29))
    axes[0].text(.49,.18,'[ R   B ]',ha='center',fontsize=19,fontweight='bold')
    axes[0].text(.49,-.01,'“These can go together here.”',ha='center',fontsize=11)
    plate(axes[1],.18,.59,'setup u'); plate(axes[1],.77,.59,'token: B')
    arrow(axes[1],(.35,.59),(.58,.59)); arrow(axes[1],(.77,.47),(.77,.23))
    axes[1].text(.77,.12,'finish B',ha='center',fontsize=14,color='#196345')
    plate(axes[2],.18,.59,'setup u'); plate(axes[2],.77,.59,'token: R')
    arrow(axes[2],(.35,.59),(.58,.59)); arrow(axes[2],(.77,.47),(.77,.23))
    axes[2].text(.77,.12,'B: no legal move',ha='center',fontsize=13,color='#923e38')
    fig.text(.035,.12,'Question: Does the blocked trial require removing B from u’s bracket?',
             fontsize=13,fontweight='bold',color='#18374a')
    fig.text(.035,.065,'If it does not, point to what warrants keeping B. “Unclear”, “wrong concern”, and cue corrections remain allowed.',
             fontsize=10.6,color='#45586a')
    save_figure(fig,out,'Q194-probe')
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT / 'figures')
    args = parser.parse_args()
    model = json.loads((ROOT / 'q194_model.json').read_text())
    domain, outcome_sets, certificates = native_outcome_sets(model)
    products = model['products']
    assert len(domain) == 10
    full, singles, sg, dg = {}, {}, {}, {}
    checks = 0
    for quantifier in ('exists', 'forall'):
        full[quantifier] = relation_lift(outcome_sets, quantifier)
        singles[quantifier] = singleton_profiles(full[quantifier], products)
        sg[quantifier] = subset_graph(singles[quantifier])
        dg[quantifier] = subset_graph(full[quantifier])
        checks += audit_graph(singles[quantifier], sg[quantifier])
        checks += audit_graph(full[quantifier], dg[quantifier])
        for values in full[quantifier].values():
            maxima = frontier(values)
            reconstructed = frozenset(d for d in domain
                                      if any(coordinate_leq(d, m) for m in maxima))
            assert reconstructed == values
            checks += 1
    expected_singles = {
        'exists': {'u':'RB','v':'RB','w':'RBG','z':'RG','p':'RB'},
        'forall': {'u':'','v':'RB','w':'B','z':'RG','p':'RB'}
    }
    for quantifier, rows in expected_singles.items():
        assert singles[quantifier] == {k:frozenset(v) for k,v in rows.items()}
        checks += len(rows)
    assert graph_edges_as_labels(sg['exists']) == {(('p','u','v'),('w',)),(('z',),('w',))}
    assert graph_edges_as_labels(sg['forall']) == {(('u',),('w',)),(('w',),('p','v')),(('u',),('z',))}
    checks += 2
    # A source-derived separator: the least number of outcome/request inspections,
    # then source setup order, then product order. No policy label enters this search.
    candidates = []
    for a in model['setups']:
        for c in products:
            if (c in singles['exists'][a]) != (c in singles['forall'][a]):
                d = tuple(int(x == c) for x in products)
                successes = [k for k in range(len(outcome_sets[a])) if d in outcome_sets[a][k]]
                failures = [k for k in range(len(outcome_sets[a])) if d not in outcome_sets[a][k]]
                candidates.append((a,c,successes[0],failures[0]))
    assert ('u','B',1,0) in candidates
    assert len(candidates) == 4
    setup_order = list(model['setups'])
    selected = min(candidates, key=lambda t: (
        sum(len(model['setups'][t[0]][k]) for k in (t[2],t[3])),
        setup_order.index(t[0]), t[3], products.index(t[1])))
    assert selected == ('u','B',1,0)
    checks += 2
    rb = (1,1,0)
    assert assignment_witness(model['setups']['p'][0],rb,products,model['token_types']) is not None
    assert assignment_witness(model['setups']['v'][0],rb,products,model['token_types']) is None
    # Both singleton displays must split this old equality after the new demand.
    assert full['exists']['v'] < full['exists']['p']
    assert full['forall']['v'] < full['forall']['p']
    checks += 4
    # Restricted contact: p,v,z do not distinguish existential/universal policies.
    assert all(singles['exists'][a] == singles['forall'][a] for a in ('p','v','z'))
    assert ('B' in singles['exists']['u']) and ('B' not in singles['forall']['u'])
    checks += 2
    sessions = []
    for quantifier in ('exists','forall'):
        cards = []
        for a, outcomes in model['setups'].items():
            for c in products:
                d = tuple(int(x == c) for x in products)
                evidence = [{'outcome_index':k, 'stock':stock,
                             'successful_assignment':certificates[(a,k,d)],
                             'no_legal_assignment':certificates[(a,k,d)] is None}
                            for k, stock in enumerate(outcomes)]
                cards.append({'setup':a,'separate_request':c,'native_evidence':evidence,
                              'response':'keep' if c in singles[quantifier][a] else 'omit'})
        # The generic scene constructor consumes only these grounded finite replies.
        reviewed = {a:frozenset(card['separate_request'] for card in cards
                               if card['setup']==a and card['response']=='keep')
                    for a in model['setups']}
        assert reviewed == singles[quantifier]
        sg[quantifier] = subset_graph(reviewed)
        sessions.append({'first_response':
                         'The blocked trial does not remove B; the other trial supplies a B token.'
                         if quantifier=='exists' else
                         'Remove B: this permitted R-only outcome defeats the offer.',
                         'validated_scope':'One requested product per fresh run; no joint or common-outcome claim.',
                         'cards':cards})
    (ROOT/'Q194-transcripts.json').write_text(json.dumps({
        'evidence_status':'Constructed response policies; not recorded human encounters.',
        'initial_gesture':{'setup':'p','selected_requests':['R','B'],'words':'These can go together here.'},
        'selected_probe':{'setup':selected[0],'request':selected[1],
                          'successful_outcome_index':selected[2],'failed_outcome_index':selected[3]},
        'sessions':sessions},indent=2)+'\n')
    report = {
        'status': 'passed', 'native_model': model['name'],
        'scope': {'setups':5,'products':3,'singleton_pairs':15,'demand_vectors':10,'setup_demand_pairs':50},
        'separator_candidates': candidates,
        'selected_separator': selected,
        'singleton_profiles': {q:{a:sorted(s) for a,s in p.items()} for q,p in singles.items()},
        'demand_frontiers': {q:{a:[demand_label(d,products) for d in sorted(frontier(v),reverse=True)]
                                  for a,v in p.items()} for q,p in full.items()},
        'singleton_graphs': {q:graph_json(g) for q,g in sg.items()},
        'demand_graphs': {q:graph_json(g) for q,g in dg.items()},
        'human_observations': 0,
        'note': 'Simulated policy calculations and exact finite native checks; no empirical preference result.'
    }
    archive_graphs = {}
    fresh_path = ROOT / 'q194_fresh_case.json'
    if not fresh_path.exists():
        raise FileNotFoundError('Required independent fresh-case fixture: q194_fresh_case.json')
    fresh = json.loads(fresh_path.read_text())
    report['fresh'] = {}
    for changed in (False, True):
        stage = 'changed' if changed else 'original'
        outcomes = graph_file_sets(fresh,changed)
        archive_graphs[stage] = {}
        report['fresh'][stage] = {}
        for q in ('exists','forall'):
            profiles = relation_lift(outcomes,q)
            graph = subset_graph(profiles)
            checks += audit_graph(profiles,graph)
            expected = fresh['expected_' + stage][{'exists':'some_configuration',
                                                   'forall':'every_configuration'}[q]]
            assert profiles == {k:frozenset(v) for k,v in expected['profiles'].items()}
            assert graph_edges_as_labels(graph) == {(tuple(sorted(a)),tuple(sorted(b)))
                                                     for a,b in expected['covers']}
            checks += 2
            archive_graphs[stage][q] = graph
            report['fresh'][stage][q] = graph_json(graph)
    report['assertion_checks'] = checks
    (ROOT / 'Q194-verification.json').write_text(json.dumps(report,indent=2)+'\n')
    if not args.check_only:
        import matplotlib
        matplotlib.use('Agg')
        matplotlib.rcParams['svg.fonttype'] = 'none'
        matplotlib.rcParams['font.family'] = 'DejaVu Sans'
        args.output.mkdir(parents=True,exist_ok=True)
        draw_probe(args.output)
        draw_pair(sg,products,args.output,'Q194-singleton-figures','Two completed figures from the same initial gesture')
        draw_pair(dg,products,args.output,'Q194-demand-figures','A new correction changes the native demand and the drawing',True)
        draw_pair(archive_graphs['original'],fresh['native_semantics']['output_order'],args.output,'Q194-fresh-figures',
                  'Fresh subject: retrieving files through an uncertain routing graph',archive=True)
        draw_pair(archive_graphs['changed'],fresh['native_semantics']['output_order'],args.output,'Q194-changed-figures',
                  'One restored link changes equalities, arrows, and layout',archive=True)
    print(json.dumps({'status':report['status'],'assertion_checks':checks,
                      'setup_demand_pairs':50,'fresh_mode_file_pairs_per_law':20,
                      'human_observations':0,'figures_written':not args.check_only},indent=2))


if __name__ == '__main__':
    main()
