"""Exact finite operation-congruence and typed quotient calculations.

The complete lattice is enumerated by joins of principal congruences. Its
cardinality can be exponential. No size cutoff is interpreted as a theorem.
"""
from itertools import combinations, combinations_with_replacement, product
from math import prod


def canonical(labels):
    names = {}
    return tuple(names.setdefault(x, len(names)) for x in labels)


def finer(left, right):
    image = {}
    for a, b in zip(left, right):
        if a in image and image[a] != b:
            return False
        image[a] = b
    return True


def join(left, right):
    parent = list(range(len(left)))
    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for partition in (left, right):
        first = {}
        for a, c in enumerate(partition):
            if c in first:
                parent[root(a)] = root(first[c])
            else:
                first[c] = a
    return canonical(root(a) for a in range(len(left)))


def meet(partitions, n):
    return canonical(tuple(p[a] for p in partitions) for a in range(n))


def translations(n, operations):
    maps = set()
    for op in operations:
        arity, table = op['arity'], op['table']
        if arity == 1:
            maps.add(tuple(table))
        elif arity == 2:
            for fixed in range(n):
                maps.add(tuple(table[fixed*n+a] for a in range(n)))
                maps.add(tuple(table[a*n+fixed] for a in range(n)))
    return sorted(maps)


def principal(n, maps, a, b):
    parent = list(range(n))
    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    pending = [(a, b)]
    while pending:
        x, y = pending.pop()
        rx, ry = root(x), root(y)
        if rx == ry:
            continue
        parent[ry] = rx
        pending.extend((t[x], t[y]) for t in maps if root(t[x]) != root(t[y]))
    return canonical(root(x) for x in range(n))


def congruences(n, operations):
    maps = translations(n, operations)
    generators = sorted({principal(n, maps, a, b) for a, b in combinations(range(n), 2)})
    found = {tuple(range(n))}
    queue = list(found)
    while queue:
        theta = queue.pop()
        for p in generators:
            proposal = join(theta, p)
            if proposal not in found:
                found.add(proposal)
                queue.append(proposal)
    return sorted(found)


def local_spec(spec, sort, partition=None):
    record = next(s for s in spec['sorts'] if s['id'] == sort)
    n = len(record['elements'])
    partition = tuple(range(n)) if partition is None else tuple(partition)
    qsize = max(partition) + 1
    reps = [partition.index(i) for i in range(qsize)]
    operations = []
    for op in spec['operations']:
        if op['output'] != sort or any(s != sort for s in op['inputs']):
            continue
        table = []
        for args in product(reps, repeat=len(op['inputs'])):
            index = 0
            for a in args:
                index = index*n+a
            table.append(partition[op['table'][index]])
        operations.append({'symbol':op['id'], 'arity':len(op['inputs']), 'table':table})
    relations = []
    for rel in spec['relations']:
        if any(s != sort for s in rel['inputs']):
            continue
        r = len(rel['inputs'])
        table = [0]*(qsize**r)
        for args, value in zip(product(range(n), repeat=r), rel['table']):
            if value:
                index = 0
                for a in args:
                    index = index*qsize+partition[a]
                table[index] = 1
        relations.append({'symbol':rel['id'], 'arity':r, 'table':table})
    return {'n':qsize,'operations':operations,'relations':relations}


def relational_lift(spec, rel, partitions_by_sort):
    """Same quotient at repeated arguments; all choices across distinct sorts."""
    sizes = {s['id']:len(s['elements']) for s in spec['sorts']}
    sorts = list(dict.fromkeys(rel['inputs']))
    chosen_maps = []
    for choices in product(*(partitions_by_sort[s] for s in sorts)):
        selected = dict(zip(sorts, choices))
        chosen_maps.append([selected[s] for s in rel['inputs']])
    tuples = list(product(*(range(sizes[s]) for s in rel['inputs'])))
    positives, negatives = [], []
    for maps in chosen_maps:
        pos, neg = set(), set()
        for args, value in zip(tuples, rel['table']):
            key = tuple(p[a] for p, a in zip(maps, args))
            (pos if value else neg).add(key)
        positives.append(pos)
        negatives.append(neg)
    witness = next((list(args) for args, value in zip(tuples, rel['table'])
                    if not value and all(tuple(p[a] for p,a in zip(maps,args)) in pos
                                         for maps,pos in zip(chosen_maps,positives))), None)
    return {'id':rel['id'],'lifts':witness is None,
            'strong':[not bool(p & n) for p,n in zip(positives, negatives)],
            'image_sizes':[len(p) for p in positives],'witness':witness}


def descent(spec, op, input_partitions, output_partition):
    sizes = {s['id']:len(s['elements']) for s in spec['sorts']}
    seen = {}
    for args, value in zip(product(*(range(sizes[s]) for s in op['inputs'])), op['table']):
        key = tuple(p[a] for p,a in zip(input_partitions,args))
        target = output_partition[value]
        if key in seen and seen[key][1] != target:
            return [list(seen[key][0]), list(args)]
        seen.setdefault(key, (args,target))
    return None


def analyze(spec):
    limit = spec.get('policy',{}).get('max_factors',2)
    reports = []
    bysort = {}
    for sort in spec['sorts']:
        sid, n = sort['id'], len(sort['elements'])
        local = local_spec(spec,sid)
        parts = congruences(n,local['operations'])
        records = []
        for theta in parts:
            qsize = max(theta)+1
            reps = [theta.index(i) for i in range(qsize)]
            above = [p for p in parts if p != theta and finer(theta,p)]
            monolith = next(([a,b] for a,b in combinations(range(qsize),2)
                             if all(p[reps[a]]==p[reps[b]] for p in above)),None)
            records.append({'partition':list(theta),'quotient_size':qsize,
                            'si':monolith is not None,'monolith':monolith})
        decomps = []
        eligible = [i for i,p in enumerate(parts) if max(p)>0]
        choices = [(0,)] if n==1 else (choice for k in range(1,limit+1)
                    for choice in combinations_with_replacement(eligible,k)
                    if meet([parts[i] for i in choice],n)==tuple(range(n)))
        for choice in choices:
            selected = [parts[i] for i in choice]
            lifts = [relational_lift(spec,rel,{sid:selected}) for rel in spec['relations']
                     if all(s==sid for s in rel['inputs'])]
            decomps.append({'quotients':list(choice),
                            'direct':prod(max(p)+1 for p in selected)==n,'relations':lifts})
        report = {'id':sid,'congruences':records,'decompositions':decomps}
        reports.append(report)
        bysort[sid]=parts
    dependencies = set()
    descents = []
    for op in spec['operations']:
        if all(s==op['output'] for s in op['inputs']):
            continue
        for s in op['inputs']:
            dependencies.add((s,op['output']))
        choices = product(*(range(len(bysort[s])) for s in op['inputs']),
                          range(len(bysort[op['output']])))
        for indices in choices:
            inputs, output = indices[:-1], indices[-1]
            ps = [bysort[s][i] for s,i in zip(op['inputs'],inputs)]
            witness = descent(spec,op,ps,bysort[op['output']][output])
            descents.append({'id':op['id'],'inputs':list(inputs),'output':output,
                             'descends':witness is None,'witness':witness})
    return {'sorts':reports,'dependency_edges':[list(e) for e in sorted(dependencies)],
            'cross_descent':descents}
