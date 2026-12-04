"""Compare cut certification with a direct finite Hamming-embedding search."""
from itertools import combinations
from collections import deque,Counter
from pathlib import Path
import sys
sys.path.insert(0,sys.argv[1])
from engine import derive,verify
def metric(n,edges):
    graph=[[] for _ in range(n)]
    for i,j in edges: graph[i].append(j);graph[j].append(i)
    out=[]
    for s in range(n):
        seen={s:0}; q=deque([s])
        while q:
            i=q.popleft()
            for j in graph[i]:
                if j not in seen: seen[j]=seen[i]+1;q.append(j)
        if len(seen)<n: return None
        out.append([seen[i] for i in range(n)])
    return out
def possible(ds):
    n=len(ds)
    def match(xs):
        b=len(xs)
        if b==n: return True
        for v in range(1<<(n-1)):
            if all((x^v).bit_count()==ds[a][b] for a,x in enumerate(xs)) and match(xs+[v]): return True
        return False
    return match([0])
def antichain_width(ss):
    return max(len(sub) for k in range(len(ss)+1) for sub in combinations(ss,k)
               if all(not (a<=b or b<=a) for a,b in combinations(sub,2)))
count=Counter()
for n in range(1,6):
    possible_edges=list(combinations(range(n),2))
    for k in range(len(possible_edges)+1):
        for edges in combinations(possible_edges,k):
            ds=metric(n,edges)
            if not ds: continue
            count['graphs']+=1
            actual=possible(ds)
            try: design=derive({'distance':ds,'orientation':'all'})
            except ValueError:
                assert not actual,(n,edges)
                continue
            assert actual
            count['admitted']+=1
            count['ordered_answers']+=verify({'distance':ds,'orientation':'all'},design)
            s=[frozenset(i for i,row in enumerate(ds) if row[a]<row[b]) for a,b in (r['nearer'] for r in design['roles'])]
            full=frozenset(range(n))
            width=min(antichain_width([x if not(p>>j)&1 else full-x for j,x in enumerate(s)]) for p in range(1<<len(s)))
            assert width==len(design['rulers'])
print(dict(count))
