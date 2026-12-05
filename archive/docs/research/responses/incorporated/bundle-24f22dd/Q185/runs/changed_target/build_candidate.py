#!/usr/bin/env python3
"""Reconstruct the runtime-chosen sign geometry from the committed equations."""
from fractions import Fraction
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
PACKET = Path('/workspace/scratch/19391672f94f/q185r2/target/public/changed.json')
FORMS = ((1, 0), (0, 1), (1, 1), (1, -1))


def clip(poly, a, b, c):
    """Intersect a cyclic convex polygon with a*u + b*v >= c exactly."""
    result = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        fp, fq = a*p[0]+b*p[1]-c, a*q[0]+b*q[1]-c
        if fp >= 0:
            result.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp-fq)
            result.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
    cleaned = []
    for point in result:
        if not cleaned or point != cleaned[-1]:
            cleaned.append(point)
    if len(cleaned) > 1 and cleaned[0] == cleaned[-1]:
        cleaned.pop()
    return cleaned


def number(x):
    return x.numerator if x.denominator == 1 else str(x)


def primitive(poly):
    xs, ys = sorted({p[0] for p in poly}), sorted({p[1] for p in poly})
    if len(poly) == 4 and len(xs) == len(ys) == 2 and set(poly) == {(x,y) for x in xs for y in ys}:
        return {'kind': 'rect', 'bounds': list(map(number, (xs[0], ys[0], xs[-1], ys[-1])))}
    return {'kind': 'polygon', 'vertices': [[number(x), number(y)] for x, y in poly]}


def main():
    packet = json.loads(PACKET.read_text())
    assert packet['variables'] == {f'x{i}':[0,1] for i in range(4)}
    marks = []
    for index, item in enumerate(packet['items']):
        formula = item['formula']
        assert formula[0] == 'eq' and formula[2] == 0
        assert formula[1][0] == 'mod' and formula[1][2] == 2
        summed = formula[1][1]
        assert summed[0] == 'add' and len(summed) == 3
        names = [term[1] for term in summed[1:] if term[0] == 'var']
        assert len(names) == 2
        pair = [int(name[1:]) for name in names]
        assert pair == [index, (index+1) % 4]
        pieces = []
        for sign in (1, -1):
            polygon = [(Fraction(-4),Fraction(-4)), (Fraction(4),Fraction(-4)),
                       (Fraction(4),Fraction(4)), (Fraction(-4),Fraction(4))]
            for variable in pair:
                a,b = FORMS[variable]
                polygon = clip(polygon, sign*a, sign*b, Fraction(1))
            assert len(polygon) >= 3
            pieces.append(primitive(polygon))
        marks.append({'id':f'equality{index}', 'owner':item['id'], 'pieces':pieces})
    scene = {'marks':marks, 'reader':['ge',['dimension',['common','selected']],0]}
    (OUT/'proposal1.json').write_text(json.dumps(scene, indent=2)+'\n')
    print(json.dumps({'output':str(OUT/'proposal1.json'), 'owned_marks':len(marks),
                      'primitive_pieces':sum(len(m['pieces']) for m in marks)}, indent=2))


if __name__ == '__main__':
    main()
