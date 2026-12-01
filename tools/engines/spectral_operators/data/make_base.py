"""Deterministic public examples, fixed before the blind experiment."""
import json
from pathlib import Path

def rec(id,world,label,a,v,epsilon='1/4',grid=True,probes=None):
    r={'id':id,'world':world,'label':label,'A':[[str(x) for x in row] for row in a],'v0':[str(x) for x in v],'steps':8,'epsilon':epsilon,'probes':probes or [['3/2','0'],['1/2','1/2']]}
    if grid: r['grid']={'xmin':'-2','xmax':'3','ymin':'-2','ymax':'2','nx':32,'ny':32}
    return r

def terms(*items): return [list(t) for t in items]
z=[]; one=terms((0,0,'1','0')); u=terms((1,0,'1','0')); v=terms((0,1,'1','0')); negu=terms((1,0,'-1','0'))
loop=[['1','1'],['-1','1'],['-1','-1'],['1','-1'],['1','1']]
samples=[['1','0'],['0','1'],['0','0'],['0','-1'],['1/2','-1/4'],['1/4','1/4'],['-1/2','1/4']]
data={'schema':'q80.input.v1','matrices':[
rec('normal2',1,'Normal contraction, repeated eigenvalue',[['1/2',0],[0,'1/2']],[0,1]),
rec('jordan2',1,'Isospectral Jordan shear M = 8',[['1/2',8],[0,'1/2']],[0,1]),
rec('normal3',1,'Normal contraction in three dimensions',[['1/2',0,0],[0,'1/2',0],[0,0,'-1/4']],[0,1,0]),
rec('jordan3',1,'Isospectral defective three-dimensional operator',[['1/2',8,0],[0,'1/2',0],[0,0,'-1/4']],[0,1,0]),
rec('nilpotent3',2,'Length-three nilpotent flag',[[0,2,0],[0,0,3],[0,0,0]],[0,0,1]),
rec('small_shear',2,'Nonnormal control with numerical range inside unit disk',[['1/2','1/4'],[0,'1/2']],[0,1],grid=False),
rec('rotation',2,'Normal rotation with nonreal eigenvalues',[[0,'-1/2'],['1/2',0]],[1,0],grid=False),
rec('rank_one',2,'Rank-one action and zero singular value',[[1,2],[0,0]],[0,1],grid=False),
rec('cubic',2,'Irreducible cubic spectral data',[[0,0,'1/8'],['1/2',0,0],[0,'1/2',0]],[1,0,0],grid=False)
], 'families':[
{'id':'symmetric_cone','world':3,'label':'Real symmetric diabolic point','matrix':[[u,v],[v,negu]],'vertices':loop,'samples':samples},
{'id':'real_wall','world':3,'label':'Real Jordan wall: loop meets degeneracy','matrix':[[u,one],[v,negu]],'vertices':loop,'samples':samples},
{'id':'complex_ep','world':3,'label':'Complex EP: odd winding exchanges roots','matrix':[[z,one],[terms((1,0,'1','0'),(0,1,'0','1')),z]],'vertices':loop,'samples':samples}
]}
Path(__file__).with_name('base-input.json').write_text(json.dumps(data,indent=2)+'\n')
