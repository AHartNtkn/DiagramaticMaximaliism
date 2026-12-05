"""Draw a window on the joint feasible requests derived from native affine laws."""
import argparse
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree as ET

from inspect_affine import derive, read_json


def clip(poly, a, b, bound):
    result = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        rp = bound - a*p[0] - b*p[1]
        rq = bound - a*q[0] - b*q[1]
        if rp >= 0:
            result.append(p)
        if (rp >= 0) != (rq >= 0):
            t = rp / (rp - rq)
            result.append((p[0] + t*(q[0]-p[0]), p[1] + t*(q[1]-p[1])))
    return list(dict.fromkeys(result))


def figure(source, window):
    certificate = derive(source)
    vary = source['purpose']['vary']
    if len(vary) != 2:
        raise ValueError("The figure requires exactly two varying native request quantities.")
    xname, yname = vary
    left,right,bottom,top = window
    if left >= right or bottom >= top:
        raise ValueError("Window bounds must strictly increase on both axes.")
    polygon = [(left,bottom),(right,bottom),(right,top),(left,top)]
    rows = []
    for item in certificate['inspections']:
        a,b = (F(item['coefficients'][name]) for name in vary)
        h = F(item['bound'])
        polygon = clip(polygon, a, b, h)
        rows.append(f"{item['id']}    ({a}) {xname} + ({b}) {yname} ≤ {h}")
    width = max(790, max((10*len(s)+48 for s in rows), default=0))
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', viewBox=f'0 0 {width} {470+24*len(rows)}',
                     role='img')
    ET.SubElement(svg,'title').text = f'Jointly feasible requests for {xname} and {yname}'
    ET.SubElement(svg,'rect',width='100%',height='100%',fill='#fffcf7')
    def text(x,y,s,size=16):
        ET.SubElement(svg,'text',x=str(x),y=str(y),fill='#193842',
                      attrib={'font-family':'sans-serif','font-size':str(size)}).text = s
    def loc(p):
        return 95+500*float((p[0]-left)/(right-left)),345-240*float((p[1]-bottom)/(top-bottom))
    text(24,35,'Which two requests can be satisfied together?',23)
    text(24,62,'Filled region and boundary: one native choice satisfies all constraints.')
    ET.SubElement(svg,'rect',x='95',y='105',width='500',height='240',fill='white',stroke='#829293')
    if len(polygon) > 1:
        points=' '.join(f'{x:.8f},{y:.8f}' for x,y in map(loc,polygon))
        ET.SubElement(svg,'polygon',points=points,fill='#b6dace',stroke='#1c6453',attrib={'stroke-width':'2'})
    if not polygon:
        text(120,220,'No feasible request inside this window.')
    for p in polygon:
        x,y=loc(p)
        node=ET.SubElement(svg,'circle',cx=str(x),cy=str(y),r='4',fill='#1c6453')
        ET.SubElement(node,'title').text=f'({p[0]}, {p[1]})'
    text(92,370,str(left));text(588,370,str(right))
    text(12,110,str(top));text(12,346,str(bottom))
    text(300,395,xname);text(25,85,yname)
    text(24,427,'Exact derived tests in native coordinates (the displayed window only clips the drawing).',16)
    for i,row in enumerate(rows):
        text(24,456+24*i,row)
    return ET.ElementTree(svg)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path);parser.add_argument('output',type=Path)
    parser.add_argument('--window',nargs=4,required=True,metavar=('XMIN','XMAX','YMIN','YMAX'))
    args=parser.parse_args()
    try:
        if args.source.resolve()==args.output.resolve():
            raise ValueError("Choose output distinct from the native input.")
        figure(read_json(args.source),tuple(map(F,args.window))).write(args.output,encoding='utf-8',xml_declaration=True)
    except (ValueError,OSError,ZeroDivisionError) as e:
        parser.exit(2,f'{e}\n')
