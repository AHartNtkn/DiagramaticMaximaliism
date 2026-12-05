#!/usr/bin/env python3
"""Draw the explicitly derived row action, without solving the native table."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
IDS = [f'a{i:02d}' for i in range(12)]
REPS = ['a00','a03','a04','a05']
FILES = ['records_initial.jsonl','records_test01.jsonl',
         'records_completion.jsonl','records_action.jsonl']


def load_records():
    return [json.loads(line) for name in FILES for line in (HERE/name).read_text().splitlines()]


def derive_action(records):
    literal = {(r['operation'],tuple(r['args'])):r['value'] for r in records}
    rows = []
    for rep in REPS:
        second = literal['compose',('a01',rep)]
        third = literal['compose',('a01',second)]
        assert literal['compose',('a01',third)] == rep
        rows.append([rep,second,third])
    membership = {x:i for i,row in enumerate(rows) for x in row}
    assert len(membership) == 12
    products = {x:[literal['compose',(rep,x)] for rep in REPS] for x in IDS}
    actions = {x:[membership[y] for y in products[x]] for x in IDS}
    return {'rows':rows,'representatives':REPS,'literal_products':products,
            'right_actions':actions,
            'meaning':'right_actions[y][i] is the row index of compose(representatives[i],y)',
            'composition_order':'right_actions[compose(x,y)] = right_actions[y] after right_actions[x]'}


def txt(x,y,s,size=17,anchor='start',fill='#182638',bold=False):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{"bold" if bold else "normal"}">{escape(s)}</text>'


def render(data,out):
    p=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1920" viewBox="0 0 1600 1920">',
       '<rect width="1600" height="1920" fill="#fffdf8"/>',
       '<style>text{font-family:DejaVu Sans,sans-serif}</style>',
       '<defs><marker id="arr" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="#215a78"/></marker></defs>',
       txt(40,47,'SOURCE A · FOUR-STATE RIGHT-ACTION CARDS',27,bold=True),
       txt(40,80,'New derived marks: C0…C3 name the four proved compose(a01,−) rows. They are not native elements.',19),
       txt(40,110,'Each card applies right composition by its native name. Native representative products are printed below.',18)]
    for i,row in enumerate(data['rows']):
        p.append(txt(40+i*390,148,f'C{i}: '+', '.join(row),18,bold=True))
    for j,name in enumerate(IDS):
        col,row=j%3,j//3
        left,top=28+col*524,177+row*416
        p.append(f'<rect x="{left}" y="{top}" width="508" height="398" rx="9" fill="#f5f7f9" stroke="#a2afbb"/>')
        p.append(txt(left+18,top+32,'right argument '+name,23,bold=True))
        p.append(txt(left+18,top+58,'Ci ↦ row of compose(representative(Ci), '+name+')',13))
        xs=[left+65+126*i for i in range(4)]
        y1,y2=top+98,top+204
        for i,destination in enumerate(data['right_actions'][name]):
            p.append(f'<path d="M{xs[i]},{y1+19} L{xs[destination]},{y2-19}" stroke="#215a78" stroke-width="2" opacity="0.85" fill="none" marker-end="url(#arr)"/>')
        for i,x in enumerate(xs):
            for y in [y1,y2]:
                p.append(f'<rect x="{x-25}" y="{y-18}" width="50" height="36" rx="5" fill="white" stroke="#718094"/>')
                p.append(txt(x,y+6,f'C{i}',19,'middle'))
        for i,(rep,result,dest) in enumerate(zip(REPS,data['literal_products'][name],data['right_actions'][name])):
            p.append(txt(left+22,top+258+29*i,f'compose({rep}, {name}) = {result}  ∈ C{dest}',17))
    p += [txt(40,1870,'Working move: copy two cards; follow the first arrow, match its C-name to the second input, then follow again.',18),
          txt(40,1900,'For compose(x,y), use x first, y second. To decode, find the native card with the same four destinations.',18),'</svg>']
    out.write_text('\n'.join(p)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=HERE)
    args=parser.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    data=derive_action(load_records())
    (args.output_dir/'action_data.json').write_text(json.dumps(data,indent=2)+'\n')
    svg=args.output_dir/'action_cards.svg'
    render(data,svg)
    subprocess.run(['inkscape',str(svg),'--export-type=png',
                    '--export-filename='+str(svg.with_suffix('.png'))],check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    print(json.dumps({'native_queries':0,'artifacts_saved':True,'output_dir':str(args.output_dir)}))


if __name__=='__main__':
    main()
