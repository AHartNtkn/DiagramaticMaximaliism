"""Render the six unary-rule examples from inputs.json, then rasterize with Inkscape."""
import json
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET

from geometry import Compiler

BASE = Path(__file__).resolve().parent
PAPER, INK, QUIET = "#f7f6f1", "#152e32", "#405b5e"
PROTECTED, MERGEABLE = "#155b81", "#9c491b"
SVG = "http://www.w3.org/2000/svg"


def mark(parent, name, **attrs):
    return ET.SubElement(parent, name, {k.replace("_", "-"): str(v) for k,v in attrs.items()})


def label(parent, x, y, text, size=16, weight=400, fill=INK, anchor="start"):
    node = mark(parent, "text", x=x, y=y, fill=fill, font_size=size, font_weight=weight,
                text_anchor=anchor, font_family="DejaVu Sans, sans-serif")
    node.text = text


def positions(count, center=136, spacing=51):
    return [center + (j-(count-1)/2)*spacing for j in range(count)]


def wire(group, x1, y1, x2, y2):
    mid = (x1+x2)/2
    mark(group,"path",d=f"M{x1} {y1} C{mid} {y1} {mid} {y2} {x2} {y2}",
         fill="none",stroke="#527072",stroke_width=2.25,marker_end="url(#arrow)")


def samples(data):
    proofs = data["proofs"]
    def build(policy):
        return Compiler(dict(signature=data["signature"], **data["specifications"][policy]))
    sensitive, merged = build("sensitive"),build("merge_h")
    s,t = [sensitive.depict(proofs[name]) for name in ("shared","separate")]
    projection = sensitive.depict(proofs["first_projection"])
    pr = sensitive.compose(t,projection)
    m = merged.depict(proofs["separate"])
    h_k = sensitive.depict(proofs["hk"])
    u = merged.depict(proofs["two_distinct_premises"])
    checks = [(sensitive,pr,sensitive.compose(s,projection)), (merged,m,merged.depict(proofs["shared"])),
              (sensitive,h_k,sensitive.depict(proofs["kh_same_returns"])),
              (merged,m,merged.compose(merged.depict(proofs["copy_input"]),u))]
    for c,a,b in checks:
        if c.key(a) != c.key(b):
            raise ValueError("Compiled diagrams disagree on an illustrated equality")
    return [
        (sensitive,s,"S · One invocation","Sensitive policy","Both returns refer to one invocation of h."),
        (sensitive,t,"T · Two invocations","Sensitive policy","Each return refers to a different invocation of h."),
        (sensitive,pr,"First projection of S or T","Sensitive policy","Only the invocation supplying return 1 survives."),
        (merged,m,"S and T after merging","Merge h","Both h calls have the same premise and merge."),
        (sensitive,h_k,"Two schedules, fixed returns","Sensitive policy","Either schedule returns h first and k second."),
        (merged,u,"U · Distinct premises","Merge h","Copying one input into both slots before U enables a merge.")
    ]


def draw_panel(root, col, row, sample):
    c,d,title,policy,note = sample
    g = mark(root,"g",transform=f"translate({24+col*557} {121+row*237})")
    mark(g,"rect",x=0,y=0,width=543,height=222,rx=11,fill="#ffffff",stroke="#d0d9d5")
    label(g,20,27,policy.upper(),13,650,MERGEABLE if c.mergeable else PROTECTED)
    label(g,20,58,title,24,650)
    input_ys=positions(len(d.inputs))
    op_ys=positions(len(d.operations))
    output_ys=positions(len(d.outputs))
    sources = [(128,y) for y in input_ys]+[(335,y) for y in op_ys]
    for j,(_,args) in enumerate(d.operations):
        if len(args)!=1 or args[0]>=len(d.inputs):
            raise ValueError("These six figure layouts require one layer of unary applications")
        wire(g,*sources[args[0]],238,op_ys[j])
    for y,r in zip(output_ys,d.outputs):
        wire(g,*sources[r],420,y)
    for i,(y,t) in enumerate(zip(input_ys,d.inputs),1):
        mark(g,"circle",cx=123,cy=y,r=5,fill=INK)
        label(g,107,y+6,f"Input {i} · {t}",16,500,anchor="end")
    for (op,_),y in zip(d.operations,op_ys):
        merge = op in c.mergeable
        color = MERGEABLE if merge else PROTECTED
        mark(g,"rect",x=240,y=y-18,width=94,height=36,rx=6,fill="#fff1e4" if merge else "#e9f3fa",
             stroke=color,stroke_width=2)
        mark(g,"line",x1=264,y1=y-16,x2=264,y2=y+16,stroke=color,stroke_width=1)
        label(g,252,y+5,"1",14,600,color,"middle")
        label(g,298,y+6,("M" if merge else "P")+" · "+op,18,650,color,"middle")
    for i,(t,y) in enumerate(zip(c.output_types(d),output_ys),1):
        mark(g,"rect",x=423,y=y-9,width=19,height=19,fill=PAPER,stroke=INK,stroke_width=1.6)
        label(g,432.5,y+5,str(i),13,650,anchor="middle")
        label(g,451,y+6,t,16,500)
    label(g,20,206,note,14,400,QUIET)


def main():
    data=json.loads((BASE/"inputs.json").read_text())
    panels=samples(data)
    root=ET.Element("svg",{"xmlns":SVG,"width":"1130","height":"840","viewBox":"0 0 1130 840",
                           "role":"img","aria-labelledby":"t descr"})
    mark(root,"title",id="t").text="Invocation identity and ordered returns"
    mark(root,"desc",id="descr").text="Six compiled proof graphs illustrate sharing, projection, merging and schedule exchange."
    meta=mark(root,"metadata",id="graph-data")
    meta.text=json.dumps([dict(title=title,policy=policy,mergeable=sorted(c.mergeable),
                               inputs=d.inputs,operations=d.operations,outputs=d.outputs,
                               output_types=c.output_types(d),specification=json.loads(d.policy))
                          for c,d,title,policy,_ in panels])
    defs=mark(root,"defs")
    arrow=mark(defs,"marker",id="arrow",viewBox="0 0 8 8",refX=8,refY=4,markerWidth=6,
               markerHeight=6,orient="auto")
    mark(arrow,"path",d="M0 0 L8 4 L0 8 Z",fill="#527072")
    mark(root,"rect",x=0,y=0,width=1130,height=840,fill=PAPER)
    label(root,24,47,"Invocation identity and ordered returns",34,650)
    label(root,25,82,"P = protected invocation",16,600,PROTECTED)
    label(root,286,82,"M = mergeable invocation",16,600,MERGEABLE)
    label(root,575,82,"Left port number = premise slot",16,500)
    label(root,894,82,"Square = return slot",16,500)
    for i,sample in enumerate(panels):
        draw_panel(root,i%2,i//2,sample)
    path=BASE/"figures.svg"
    ET.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)
    inkscape = shutil.which("inkscape")
    if inkscape is None:
        print(f"Wrote {path.name}. Install Inkscape to also regenerate figures.png.")
    else:
        subprocess.run([inkscape,str(path),"--export-type=png","--export-width=1695",
                        f"--export-filename={BASE/'figures.png'}"],check=True,
                       capture_output=True,text=True)
        print("Wrote figures.svg and figures.png from the compiled diagrams.")


if __name__=="__main__":
    main()
