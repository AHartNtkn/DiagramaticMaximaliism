#!/usr/bin/env python3
"""Emit the post-freeze deferred-acceptance specification using the frozen DSL."""
import json
from pathlib import Path

from build_specs import (
    And, G, I, L, Not, O, Or, S, V, add, all_, any_, append, assertion, base, cat,
    eq, fil, ge, gt, iff, label, le, length, lt, member, mp, mul, ne, node, pred,
    rng, sub, text,
)


def bind(bindings, body):
    return O('let', bindings, body)


def replace(array, index, value):
    return O('setat', array, index, value)


def flatten_map(name, domain, body):
    return O('fold', 'nodes_' + name, name, domain, L(), cat(V('nodes_' + name), body))


def ranks(preferences):
    """Invert each permutation once for O(1) preference comparisons in the DSL."""
    return mp('row', preferences, O('fold', 'rank', 'k', V('ids'), V('ids'),
              replace(V('rank'), G(V('row'), V('k')), V('k'))))


def at(matrix, i, j):
    return G(G(matrix, i), j)


def valid_id(index):
    return member(index, V('ids'))


def zeros(value):
    return mp('unused', rng(length(I('proposer_prefs'))), value)


def receiver_prefers(receiver, proposer, incumbent):
    return Or(eq(incumbent, -1), lt(at(V('receiver_ranks'), receiver, proposer),
                                    at(V('receiver_ranks'), receiver, incumbent)))


def history_proves(log, expected_next, expected_held):
    """Reconstruct choices and outcomes solely from the input and proposal events."""
    h, event, p, r = V('h'), V('event'), V('ep'), V('er')
    hn, hh = G(h, 'next'), G(h, 'held')
    k = G(hn, p)
    valid_event = And(valid_id(p), valid_id(r), eq(event, L(p, r)),
                      Not(member(p, hh)), lt(k, V('n')), eq(r, at(I('proposer_prefs'), p, k)))
    after = {'ok': True, 'next': replace(hn, p, add(k, 1)),
             'held': iff(receiver_prefers(r, p, G(hh, r)), replace(hh, r, p), hh)}
    failed = O('merge', h, {'ok':False})
    advance = iff(And(G(h, 'ok'), eq(length(event), 2)),
                  bind([['ep', G(event, 0)], ['er', G(event, 1)]],
                       iff(valid_event, after, failed)), failed)
    reconstructed = O('fold', 'h', 'event', log,
                      {'ok':True, 'next':zeros(0), 'held':zeros(-1)}, advance)
    result = V('reconstructed')
    return bind([['reconstructed', reconstructed]],
                And(G(result, 'ok'), eq(expected_next, G(result, 'next')),
                    eq(expected_held, G(result, 'held'))))


def scene():
    n, ids, p, r, k = V('n'), V('ids'), V('p'), V('r'), V('k')
    def row(i):
        return add(104, mul(44, i))
    def col(i):
        return add(80, mul(44, i))
    left = V('links_left')
    right = add(left, 200)
    grid_nodes = flatten_map('p', ids, cat(
        L(label(22, add(row(p), 5), text('P', p), 14)),
        flatten_map('k', ids, L(
            node('rect', {'x': col(k), 'y': sub(row(p), 19), 'width':42, 'height':38,
                          'fill':iff(lt(k, G(S('next'), p)), '#31848a', '#edb465')}),
            label(add(col(k), 4), add(row(p), 5), text('R', at(I('proposer_prefs'), p, k)), 14, '#071d2c')))))
    held = G(S('held'), r)
    links = mp('r', fil('r', ids, ge(held, 0)), node('line', {
        'x1': left, 'y1': row(held), 'x2': right, 'y2': row(r),
        'stroke':'#7cd8d9','stroke-width':3}))
    endpoints = flatten_map('p', ids, L(
        node('circle', {'cx':left, 'cy':row(p), 'r':6, 'fill':'#7cd8d9'}),
        node('circle', {'cx':right, 'cy':row(p), 'r':6, 'fill':'#7cd8d9'}),
        label(sub(left, 54), add(row(p), 5), text('P', p), 14),
        label(add(right, 12), add(row(p), 5), text('R', p), 14)))
    footer = add(134, mul(44, n))
    return bind([['links_left', O('max', L(440, add(col(n), 96)))]], {
        'width': O('max', L(850, add(right, 90))), 'height': add(footer, 98),
        'nodes': cat(L(label(22, 27, 'Proposals in preference order'), label(sub(left, 54), 27, 'Held pairs')),
                     mp('k', ids, label(add(col(k), 5), 68, text('#', add(k, 1)), 13)),
                     grid_nodes, links, endpoints, L(
            label(22, footer, 'Teal = proposed prefix. Gold = untried receiver.', 15),
            label(22, add(footer, 25), text('Untried cells = ', sub(mul(n, n), length(S('proposals')))),15),
            label(22, add(footer, 50), 'Work counts marked cells plus held links inserted or deleted.', 14)))
    })


def illegal_actions():
    ids, n, p = V('ids'), V('n'), V('p')
    k = G(S('next'), p)
    def one_candidate(name, pool, receiver):
        first = G(V(name), 0)
        return bind([[name, pool]], iff(gt(length(V(name)), 0),
                    bind([['p', first]], L({'p': p, 'r': receiver})), L()))
    return cat(
        L({'p':n, 'r':0}),
        one_candidate('repeaters', fil('p', ids, And(gt(k, 0), lt(k, n))),
                      at(I('proposer_prefs'), p, 0)),
        one_candidate('engaged', fil('p', ids, And(member(p, S('held')), lt(k, n))),
                      at(I('proposer_prefs'), p, k)),
        one_candidate('exhausted', fil('p', ids, eq(k, n)), 0))


def deferred_acceptance():
    spec = base('deferred-acceptance', 'Deferred acceptance — proposals and held pairs')
    ranks_p, ranks_r = I('proposer_prefs'), I('receiver_prefs')
    n0 = length(ranks_p)
    strict = lambda matrix: all_('order', matrix, eq(O('sort', V('order')), rng(n0)))
    spec['pre'] = [
        assertion('balanced_sides', eq(length(ranks_r), n0)),
        assertion('strict_complete_proposer_preferences', strict(ranks_p)),
        assertion('strict_complete_receiver_preferences', strict(ranks_r))]
    spec['initial'] = {'next':zeros(0), 'held':zeros(-1), 'proposals':L()}
    spec['derived'] = [['n', n0], ['ids', rng(V('n'))],
                       ['receiver_ranks', ranks(ranks_r)], ['proposer_ranks', ranks(ranks_p)]]
    p, r, k, n, ids = V('p'), V('r'), V('k'), V('n'), V('ids')
    held, nxt, proposals = S('held'), S('next'), S('proposals')
    apt = fil('p', ids, And(Not(member(p, held)), lt(G(nxt, p), n)))
    spec['choices'] = mp('p', apt, {'p':p, 'r':at(ranks_p, p, G(nxt, p))})
    ap, ar = G(V('a'), 'p'), G(V('a'), 'r')
    ak, incumbent = G(nxt, ap), G(held, ar)
    accepted = receiver_prefers(ar, ap, incumbent)
    spec['guards'] = [
        assertion('proposer_domain', valid_id(ap)), assertion('receiver_domain', valid_id(ar)),
        assertion('untried_receiver_available', lt(ak, n)),
        assertion('receiver_not_previously_tried', ge(at(V('proposer_ranks'), ap, ar), ak)),
        assertion('free_proposer', Not(member(ap, held))),
        assertion('next_receiver_in_order', eq(ar, at(ranks_p, ap, ak)))]
    spec['ops'] = L({'op':'assign', 'values':{
        'next':replace(nxt, ap, add(ak, 1)), 'held':iff(accepted, replace(held, ar, ap), held),
        'proposals':append(proposals, L(ap, ar))}})
    held_ids = fil('p', held, ne(p, -1))
    partial_matching = And(eq(length(held), n),
                           all_('p', held, Or(eq(p, -1), valid_id(p))),
                           eq(length(held_ids), length(O('unique', held_ids))))
    event = V('event')
    valid_pair = And(eq(length(event), 2), valid_id(G(event, 0)), valid_id(G(event, 1)))
    listed = mp('event', fil('event', proposals, eq(G(event, 0), p)), G(event, 1))
    explicit_prefix = mp('k', rng(G(nxt, p)), at(ranks_p, p, k))
    proposal_prefixes = And(eq(length(nxt), n), all_('event', proposals, valid_pair),
                            all_('p', ids, And(ge(G(nxt, p), 0), le(G(nxt, p), n),
                                               eq(listed, explicit_prefix))))
    spec['invariants'] = [
        pred('partial_matching', partial_matching), pred('proposal_prefixes', proposal_prefixes),
        pred('lawful_proposal_history', history_proves(proposals, nxt, held))]
    spec['potential'] = sub(mul(n, n), length(proposals))
    spec['terminal'] = Not(member(-1, held))
    spec['work'] = add(1, iff(eq(incumbent, -1), 1, iff(accepted, 2, 0)))
    spec['certificate'] = {'receiver_partners':held, 'proposal_prefix_lengths':nxt,
                           'proposal_log':proposals, 'proposal_count':length(proposals)}
    c = V('c')
    pairs, log, counts = G(c, 'receiver_partners'), G(c, 'proposal_log'), G(c, 'proposal_prefix_lengths')
    # Enumerate pairs (challenging receiver r, proposer's current receiver j).
    j = V('j')
    proposer = G(pairs, j)
    blocks = And(lt(at(V('proposer_ranks'), proposer, r), at(V('proposer_ranks'), proposer, j)),
                 lt(at(V('receiver_ranks'), r, proposer), at(V('receiver_ranks'), r, G(pairs, r))))
    spec['post'] = [
        assertion('perfect_matching', And(eq(pairs, held), eq(O('sort', pairs), ids))),
        assertion('no_blocking_pair', all_('j', ids, all_('r', ids, Not(blocks)))),
        assertion('proposer_optimality_proposal_witness',
                  And(eq(log, proposals), eq(counts, nxt), eq(G(c, 'proposal_count'), length(log)),
                      history_proves(log, counts, pairs)))]
    spec['scene'] = scene()
    spec['illegal'] = illegal_actions()
    bump = {'proposer_prefs':[[0,1], [0,1]], 'receiver_prefs':[[1,0],[1,0]]}
    two = {'proposer_prefs':[[0,1],[1,0]], 'receiver_prefs':[[1,0],[0,1]]}
    long = {'proposer_prefs':[[0,1,2],[1,0,2],[0,1,2]],
            'receiver_prefs':[[1,2,0],[0,1,2],[0,1,2]]}
    spec['examples'] = [{'name':name, 'input':profile, 'policy':policy} for name,profile,policy in [
        ('matching-empty', {'proposer_prefs':[], 'receiver_prefs':[]}, 'first'),
        ('matching-singleton', {'proposer_prefs':[[0]], 'receiver_prefs':[[0]]}, 'first'),
        ('matching-first', bump, 'first'), ('matching-last', bump, 'last'),
        ('matching-two-stable', two, 'first'), ('matching-rejections', long, 'first')]]
    return spec


if __name__ == '__main__':
    output = Path(__file__).resolve().parent / 'specs' / 'deferred_acceptance.json'
    output.write_text(json.dumps(deferred_acceptance(), indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
