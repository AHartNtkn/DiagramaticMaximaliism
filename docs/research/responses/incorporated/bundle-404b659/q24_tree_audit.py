"""Check the Q24 tree lemma at budget eight on 63 small table pairs."""

from itertools import product
from collections import defaultdict

def witness(d, frozen, k=8):
    q = len(next(iter(frozen)))
    full = (1 << d) - 1
    diag = {tuple([a] * q) for a in range(d)}
    free = frozen | diag
    rules = []
    def add_tables(table, relaxation=None):
        s = len(next(iter(table)))
        for p in range(s):
            positions = [j for j in range(s) if j != p]
            for masks in product(range(full + 1), repeat=s-1):
                def fits(row):
                    return all(mask & 1 << row[j] for j, mask in zip(positions, masks))
                possible = sum(1 << a for a in {row[p] for row in table if fits(row)})
                for outside in range(full+1):
                    if outside & possible:
                        continue
                    if relaxation is not None and not any(outside & (1 << row[p]) and fits(row) for row in relaxation):
                        continue
                    cs = []
                    for i in positions:
                        vals = {row[i] for row in table if outside & 1 << row[p] and all(j == i or m & 1 << row[j] for j,m in zip(positions,masks))}
                        cs.append(sum(1 << a for a in vals))
                    rules.append(((possible,outside), tuple(zip(masks,cs)), int(relaxation is not None)))
    add_tables(free)
    add_tables(frozen, free)
    add_tables({(a,a,a) for a in range(d)})
    weights = {(full,0):0}
    for a in range(d):
        for outside in range(1,full+1):
            if not outside & 1 << a:
                weights[(1 << a, outside)] = 1
    while True:
        changed=False
        for parent,children,soft in rules:
            if all(ch in weights for ch in children):
                result = min(k+1,soft+sum(weights[ch] for ch in children))
                if result > weights.get(parent,-1):
                    weights[parent]=result
                    changed=True
        if weights.get((0,full),0)>k:
            return True
        if not changed:
            return False

def check(d, table):
    assert all({row[i] for row in table} == set(range(d)) for i in range(len(next(iter(table)))))
    assert all(len(set(row))>1 for row in table)
    assert witness(d, table), (d,table)

for d,q in [(2,2),(2,3),(3,2)]:
    rows=[r for r in product(range(d),repeat=q) if len(set(r))>1]
    n=0
    for mask in range(1,1<<len(rows)):
        f={r for i,r in enumerate(rows) if mask & 1<<i}
        if all(len({r[i] for r in f})==d for i in range(q)):
            check(d,f)
            n+=1
    print('subdirect loopless',d,q,n,flush=True)

# Equality, a one-way connected projection, and a disconnected projection.
for f in [{(a,a,(a+1)%3) for a in range(3)},
          {(0,0,1),(1,1,2),(2,2,0),(0,1,0),(1,2,1)},
          {(0,0,1),(1,1,2),(2,2,0),(0,1,0)}]:
    check(3,f)
print('three additional ternary templates passed')

check(3, {(a, (a + 1) % 3, a, (a + 2) % 3) for a in range(3)})
check(4, {(a, a, (a + 2) % 4) for a in range(4)} | {(0, 1, 2), (2, 3, 0)})
print('alternating four-port and four-color component examples passed')
