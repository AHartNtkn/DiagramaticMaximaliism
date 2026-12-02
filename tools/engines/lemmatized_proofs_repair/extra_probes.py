"""Scope controls and exact arithmetic probes beyond the required families."""
from copy import deepcopy
from itertools import combinations


HIGH_DEGREE_CONTROL = {
    'kind': 'semialgebraic', 'variables': ['r', 's', 't'],
    'constraints': [
        {'polynomial': [{'powers': [8, 0, 0], 'coefficient': 1},
                        {'powers': [0, 10, 0], 'coefficient': 1},
                        {'powers': [0, 0, 12], 'coefficient': 1},
                        {'powers': [0, 0, 0], 'coefficient': -1}], 'relation': '<='},
        {'polynomial': [{'powers': [3, 2, 1], 'coefficient': 1},
                        {'powers': [1, 0, 0], 'coefficient': -1}], 'relation': '>='},
    ],
    'task': 'continuous_retraction',
}


def torsion_control():
    triangles = [[1,2,3], [1,2,5], [1,3,4], [1,4,6], [1,5,6],
                 [2,3,6], [2,4,5], [2,4,6], [3,4,5], [3,5,6]]
    return {'kind': 'topology', 'simplices': [[0]+t for t in triangles],
            'subcomplex': triangles}


def mod_two_betti(facets):
    """Small independent witness that rational Betti tests are insufficient."""
    faces = set()
    for facet in facets:
        for size in range(1, len(facet)+1):
            faces.update(combinations(sorted(facet), size))
    layers = [sorted(s for s in faces if len(s) == k)
              for k in range(1, max(map(len, faces))+1)]
    ranks = [0]
    for degree in range(1, len(layers)):
        indices = {s:i for i, s in enumerate(layers[degree-1])}
        pivots = {}
        for simplex in layers[degree]:
            vector = 0
            for face in combinations(simplex, degree):
                vector ^= 1 << indices[face]
            while vector:
                lead = vector.bit_length()-1
                if lead not in pivots:
                    pivots[lead] = vector
                    break
                vector ^= pivots[lead]
        ranks.append(len(pivots))
    ranks.append(0)
    return [len(layer)-ranks[k]-ranks[k+1] for k, layer in enumerate(layers)]


PROBES = {'general_high_degree_control': deepcopy(HIGH_DEGREE_CONTROL),
          'rational_homology_limitation': torsion_control()}
