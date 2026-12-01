"""Rebuild the three disclosed Q64 control families from defining presentations."""
import json
from fractions import Fraction
from pathlib import Path


def ident(number):
    return f'n{number:04d}'


def labels(start, count):
    return [ident(start + i) for i in range(count)]


def rational_vector(values):
    return [str(Fraction(v)) for v in values]


def basis_vector(dim, i, coefficient=1):
    return [coefficient if j == i else 0 for j in range(dim)]


def operation(number, size, product):
    return dict(id=ident(number), elements=labels(number + 1, size),
                table=[[product(i, j) for j in range(size)] for i in range(size)])


def dihedral(n):
    # Index k+n*b denotes the map x -> k+(-1)^b*x mod n.
    return lambda i, j: (i % n + (-1)**(i // n) * (j % n)) % n + n*((i//n) ^ (j//n))


def action(number, group, rows, points=None):
    return dict(id=ident(number), operation=group['id'],
                points=points if points is not None else labels(number+1, len(rows[0])), table=rows)


def field_blocks(quartic_group, sextic_group):
    def assemble(number, group, n, multiplication, images, primitive, roots, polynomial):
        return dict(id=ident(number), operation=group['id'], basis=labels(number+1,n),
                    unit=rational_vector(basis_vector(n, 0)),
                    product=[[rational_vector(multiplication(i,j)) for j in range(n)] for i in range(n)],
                    matrices=[[rational_vector(row) for row in zip(*(images(g,j) for j in range(n)))]
                              for g in range(n)], primitive=rational_vector(primitive),
                    roots=list(map(rational_vector, roots)),
                    root_polynomial=[rational_vector(basis_vector(n, 0, c)) for c in polynomial])

    def quartic_product(i,j):
        overlap = i & j
        return basis_vector(4, i ^ j, (2 if overlap & 1 else 1)*(3 if overlap & 2 else 1))

    def quartic_image(g,j):
        return basis_vector(4, j, (-1)**((g & j).bit_count()))

    quartic = assemble(200, quartic_group, 4, quartic_product, quartic_image,
                       [0,1,1,0], [basis_vector(4,i,c) for i in (1,2) for c in (1,-1)],
                       [6,0,-5,0,1])

    def monomial(t,w):
        # Slot i+3*j denotes t^i w^j. Reduce t^3=2, w^2=-1-w, w^3=1.
        coefficient = 2**(t//3)
        i,j = t % 3, w % 3
        if j != 2:
            return basis_vector(6, i+3*j, coefficient)
        return [-coefficient if k in (i,i+3) else 0 for k in range(6)]

    def sextic_product(i,j):
        return monomial(i%3+j%3, i//3+j//3)

    def sextic_image(g,j):
        return monomial(j%3, (g%3)*(j%3) + (-1)**(g//3)*(j//3))

    sextic = assemble(220, sextic_group, 6, sextic_product, sextic_image,
                      [0,1,0,1,0,0], [monomial(1,w) for w in range(3)], [-2,0,0,1])
    return [quartic, sextic]


def zeta(power):
    # Multiply by z in the power basis of Q[z]/(z^4-z^2+1).
    v = [1,0,0,0]
    for _ in range(power%12):
        a,b,c,d = v
        v = [-d,a,b+d,c]
    return rational_vector(v)


def scalar(value):
    return rational_vector([value,0,0,0])


def integer_matrix(matrix):
    return [[scalar(x) for x in row] for row in matrix]


def pairing(number, group, class_map, representations, action_samples):
    labels_count = max(class_map)+1
    classes = [class_map.index(i) for i in range(labels_count)]
    def trace(matrix):
        return rational_vector(sum(Fraction(matrix[i][i][c]) for i in range(len(matrix)))
                               for c in range(4))
    def fixed(row):
        return sum(i == j for i,j in enumerate(row))
    return dict(id=ident(number), operation=group['id'], rows=labels(number+1,len(representations)),
                cols=labels(number+11,labels_count), cyclotomic=12,
                values=[[trace(rep[g]) for g in classes] for rep in representations],
                weights=rational_vector(Fraction(class_map.count(i),len(class_map))
                                        for i in range(labels_count)), class_map=class_map,
                representations=representations, samples=[
                    dict(id=ident(number+21+j), action=a['id'],
                         values=[scalar(fixed(a['table'][g])) for g in classes])
                    for j,a in enumerate(action_samples)])


def dihedral_reps(n, vertex_action):
    reps = []
    signs = [(1,1),(1,-1)] if n == 3 else [(1,1),(1,-1),(-1,1),(-1,-1)]
    for a,b in signs:
        reps.append([integer_matrix([[a**(g%n)*b**(g//n)]]) for g in range(2*n)])
    planar = []
    if n == 3:
        for perm in vertex_action['table']:
            # Columns are images of e0-e2 and e1-e2, in that ordered basis.
            planar.append(integer_matrix([[int(perm[j] == i)-int(perm[2] == i)
                                           for j in range(2)] for i in range(2)]))
    else:
        corners = [(1,0),(0,1),(-1,0),(0,-1)]
        for perm in vertex_action['table']:
            planar.append(integer_matrix(zip(corners[perm[0]],corners[perm[1]])))
    return reps+[planar]


def restriction(number, source, target, embedding):
    rows = []
    for b in range(len(target['cols'])):
        g = target['class_map'].index(b)
        a = source['class_map'][embedding[g]]
        rows.append([scalar(int(j == a)) for j in range(len(source['cols']))])
    return dict(id=ident(number), source=source['id'], target=target['id'],
                matrix=rows, embedding=embedding)


def topology(number, edges):
    opens = [u for u in range(16) if all(not u & (1<<i) or u & (1<<j) for i,j in edges)]
    return dict(id=ident(number), left=labels(number+1,4), right=labels(number+11,len(opens)),
                matrix=[[int(bool(u & (1<<i))) for u in opens] for i in range(4)])


def controls():
    ops = [operation(10,4,lambda i,j:i^j), operation(30,6,dihedral(3)),
           operation(50,8,dihedral(4))]
    ops.extend(operation(70+i*20,n,lambda a,b:(a+b)%n) for i,n in enumerate((2,3,4)))
    quartic,sextic = field_blocks(ops[0],ops[1])
    sign_actions = [[j ^ ((g//(1<<(j//2)))%2) for j in range(4)] for g in range(4)]
    root_action = action(250,ops[0],sign_actions)
    actions = [root_action]
    vertices = []
    for i,n in enumerate((3,4)):
        vertices.append(action(270+20*i,ops[1+i],
                               [[(g%n+(-1)**(g//n)*j)%n for j in range(n)] for g in range(2*n)]))
    actions.extend(vertices)
    regular = [action(310+20*i,group,group['table']) for i,group in enumerate(ops[1:])]
    actions.extend(regular)
    embeddings = [[0,3],[0,1,2],[0,1,2,3]]
    cyclic_actions = [action(410+20*i,ops[i+3],[vertices[i//2]['table'][g] for g in emb])
                      for i,emb in enumerate(embeddings)]
    actions.extend(cyclic_actions)
    pairs = []
    for i,(n,classes) in enumerate([(3,[0,2,2,1,1,1]), (4,[0,2,1,2,3,4,3,4])]):
        pairs.append(pairing(500+30*i,ops[i+1],classes,dihedral_reps(n,vertices[i]),
                             [regular[i],vertices[i]]))
    for i,n in enumerate((2,3,4)):
        reps = [[[[zeta((12//n)*a*g)]] for g in range(n)] for a in range(n)]
        pairs.append(pairing(560+30*i,ops[i+3],list(range(n)),reps,[regular[i+2],cyclic_actions[i]]))
    linear = [restriction(670+i,pairs[i//2],pairs[i+2],emb) for i,emb in enumerate(embeddings)]
    edges = [(0,1),(2,1),(2,3)]
    crown,path = topology(700, edges+[(0,3)]),topology(730,edges)
    maps = [dict(id=ident(760+i),source=crown['id'],target=path['id'],table=t)
            for i,t in enumerate([[2,1,2,3],[0,1,2,3]])]
    return dict(version=1, relations=[crown,path], operations=ops, actions=actions,
                algebras=[quartic,sextic], pairings=pairs, linear_maps=linear, maps=maps)


if __name__ == '__main__':
    dest = Path(__file__).with_name('fixtures') / 'controls.json'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(controls(),sort_keys=True,separators=(',',':'))+'\n')
