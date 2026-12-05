#!/usr/bin/env python3
"""Later replay of the completed resource control; reads 14 cached records only."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from finish_artifacts import begin,save_svg_png,txt

HERE=Path(__file__).resolve().parent


def render(output):
    records=[json.loads(line) for line in (HERE/'resource_evidence.jsonl').read_text().splitlines()]
    extra=json.loads((HERE/'records_resource_check.jsonl').read_text())
    records.append(extra)
    literal={(r['operation'],tuple(r['args'])):r['value'] for r in records}
    assert literal['inverse',('a03',)]=='a03'
    assert literal['inverse',('a06',)]=='a04'
    rows=[]
    for seed in ['a00','a03','a04','a05']:
        second=literal['compose',('a01',seed)]
        third=literal['compose',('a01',second)]
        assert literal['compose',('a01',third)]==seed
        rows.append([seed,second,third])
    p=begin(1500,1000)
    p += [txt(40,48,'LATER REPLAY · RESOURCE CONTROL AFTER THE EXTRA OBSERVATION',25,bold=True),
          txt(40,84,'The repeated request has already returned inverse(a06)=a04. No new native queries are made for this sheet.',18),
          txt(40,117,'The two relevant path rows were present before that observation:',19)]
    for i,row in [(1,rows[1]),(2,rows[2])]:
        y=213+(i-1)*175
        p.append(f'<rect x="28" y="{y-54}" width="1444" height="130" rx="8" fill="#f5f7f9" stroke="#a2afbb"/>')
        p.append(txt(50,y+8,f'C{i}',24,bold=True))
        for j,name in enumerate(row+[row[0]]):
            x=250+340*j
            p.append(f'<rect x="{x-56}" y="{y-26}" width="112" height="52" rx="8" fill="white" stroke="#718094"/>')
            p.append(txt(x,y+8,name,24,'middle'))
            if j<3:
                p.append(f'<path d="M{x+58},{y} L{x+280},{y}" stroke="#215a78" stroke-width="2.5" fill="none" marker-end="url(#arr)"/>')
                p.append(txt(x+170,y-15,'compose(a01,−)',15,'middle'))
    for left,title,arg,result,resultrow in [
            (28,'RETAINED RECORD','a03','a03','C1'),
            (775,'RESTORED BY THE PERFORMED REQUEST','a06','a04','C2')]:
        p.append(f'<rect x="{left}" y="527" width="697" height="245" rx="10" fill="#fff" stroke="#718094"/>')
        p.append(txt(left+20,562,title,20,bold=True))
        p.append(txt(left+348,618,'argument '+arg+' ∈ C1',25,'middle'))
        p.append(txt(left+348,667,'inverse ↓',22,'middle'))
        p.append(txt(left+348,721,'result '+result+' ∈ '+resultrow,25,'middle',True))
    p += [txt(40,830,'Same input row: C1.       Two inverse-result rows: C1 and C2.',25,bold=True),
          txt(40,878,'Therefore inverse does not define a function of row identity.',26,bold=True),
          txt(40,922,'The single extra observation rejects continuation P and supplies the missing counterexample to the reduced reader.',18),
          txt(40,960,'This is a later drawing of the completed control, not a new discovery or an additional native acquisition.',18)]
    save_svg_png(p,'resource_restored',output)
    return {'native_queries':0,'cached_records_read':14,'later_replay':True,'inquiry_finished':True}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=HERE)
    args=parser.parse_args()
    print(json.dumps(render(args.output_dir),indent=2))
