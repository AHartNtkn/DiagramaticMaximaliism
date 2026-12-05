#!/usr/bin/env python3
"""Render and decode the decision diagram from checked native derivations.

Every visible edge has geometric endpoints and a solid/barred style. Verification
recovers those endpoints from the SVG and reconstructs all sixteen decisions,
rather than trusting a parallel feasibility label.
"""
from __future__ import annotations
import argparse
import hashlib
import html
import itertools as it
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
NS="http://www.w3.org/2000/svg"
CASES=("transfer","worker_unavailable","willow_response_01","willow_response_10")
INK="#183447"
RED="#a13b47"
POSITIONS=((258,104),(105,178),(411,178),(258,248))


def text(x,y,value,size=17,anchor="start",fill=INK,weight="normal",extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{fill}" font-weight="{weight}" {extra}>{html.escape(str(value))}</text>')


def policy_heading(result,policy):
    worlds=[result["interpretations"][i]["mapping"] for i in policy["world_ids"]]
    common={c:worlds[0][c] for c in result["clients"] if all(w[c]==worlds[0][c] for w in worlds)}
    silver=[c for c,v in common.items() if v=="silver"]
    if len(silver)==1:
        return "Telemetry: if "+silver[0]+" uses silver"
    return "Telemetry: candidate class "+str(policy["world_ids"])


def ordered_policies(result):
    return sorted(result["policy_classes"],key=lambda p:policy_heading(result,p))


def panels_for(result):
    panels=[{"heading":"Staffing", "subheading":"Two named workers; whole jobs in one window",
             "feasible":result["staffing"]["feasible_requests"],"kind":"staffing","world_ids":[]}]
    for p in ordered_policies(result):
        panels.append({"heading":policy_heading(result,p),
                       "subheading":str(len(p["world_ids"]))+" possible dictionaries; same request decisions",
                       "feasible":p["feasible_requests"],"kind":"telemetry","world_ids":p["world_ids"]})
    return panels


def diagram(result,case="transfer"):
    clients=result["clients"]
    assert len(clients)==4
    panels=panels_for(result)
    nrows=(len(panels)+1)//2
    bottom=178+350*nrows
    height=bottom+238
    out=[f'<svg xmlns="{NS}" viewBox="0 0 1120 {height}" role="img" aria-labelledby="title desc">',
         '<title id="title">Whole-request comparison with unresolved installation</title>',
         '<desc id="desc">Four client roles in each conditional panel. Solid edges admit two-client requests; barred dashed edges reject them. Explicit group limits govern larger requests.</desc>',
         '<rect width="1120" height="100%" fill="#f8fafb"/>',
         '<g font-family="DejaVu Sans, sans-serif">',
         text(32,40,"Whole-request promises",28,weight="bold"),
         text(32,70,"Read the same named request in each panel. Telemetry panels are alternative installations, not probabilities.",16),
         text(32,101,"Staffing mark: some admissible worker assignment completes every requested job.",16),
         text(32,126,"Telemetry mark: the received pair and active list determine every active bit, for all possible bit values.",16)]
    status={"transfer":"Evidence: Birch alone at known bit 1 gave (L,R) = (1,1). Other installation facts remain unknown.",
            "worker_unavailable":"Changed premise: Sable cannot work. Original installation evidence is retained.",
            "willow_response_01":"Hypothetical added record: Willow alone at known bit 1 gives (0,1). This observation has not been made.",
            "willow_response_10":"Hypothetical added record: Willow alone at known bit 1 gives (1,0). This observation has not been made."}[case]
    out.append(text(32,154,status,15,weight="bold"))
    for index,p in enumerate(panels):
        x=24+552*(index%2)
        y=176+350*(index//2)
        feas=set(p["feasible"])
        cap=max(q.bit_count() for q in feas)
        out.extend([f'<g class="native-panel" data-panel="{index}" transform="translate({x} {y})">',
                    '<rect x="0" y="0" width="536" height="334" rx="12" fill="white" stroke="#cad6df"/>',
                    text(20,32,p["heading"],20,weight="bold",extra='class="panel-heading"'),
                    text(20,57,p["subheading"],14,fill="#526674")])
        for i,j in it.combinations(range(4),2):
            a,b=POSITIONS[i],POSITIONS[j]
            good=(1<<i | 1<<j) in feas
            cls="pair-line admitted" if good else "pair-line rejected"
            dash="" if good else ' stroke-dasharray="8 7"'
            out.append(f'<line class="{cls}" x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{INK if good else RED}" stroke-width="3"{dash}/>')
            if not good:
                fraction=.39 if (i,j)==(1,2) else .5
                mx=a[0]+fraction*(b[0]-a[0]); my=a[1]+fraction*(b[1]-a[1])
                dx=b[0]-a[0]; dy=b[1]-a[1]; length=(dx*dx+dy*dy)**.5
                bx=-dy/length*11; by=dx/length*11
                out.append(f'<line class="rejection-bar" x1="{mx-bx}" y1="{my-by}" x2="{mx+bx}" y2="{my+by}" stroke="{RED}" stroke-width="4"/>')
        for i,(cx,cy) in enumerate(POSITIONS):
            good=(1<<i) in feas
            out.append(f'<circle class="client-vertex" cx="{cx}" cy="{cy}" r="7" fill="{INK if good else RED}" data-client="{html.escape(clients[i])}"/>')
            lx,ly,anchor=((cx,cy-15,"middle") if i==0 else (cx-14,cy+6,"end") if i==1 else
                          (cx+14,cy+6,"start") if i==2 else (cx,cy+24,"middle"))
            out.append(text(lx,ly,clients[i],17,anchor,weight="bold",extra='class="client-label"'))
        out.extend([text(20,301,"Empty request and every singleton: admitted.",14,extra='class="empty-singletons"'),
                    text(20,321,f"Maximum group size: {cap}. Larger requests are infeasible.",14,weight="bold",extra='class="capacity-rule"'),'</g>'])
    out.extend([text(32,bottom+22,"MARKS AND READING RULE",16,weight="bold"),
                f'<line x1="34" y1="{bottom+48}" x2="91" y2="{bottom+48}" stroke="{INK}" stroke-width="3"/>',
                text(107,bottom+54,"Solid line: this pair receives the full native guarantee.",15),
                f'<line x1="626" y1="{bottom+48}" x2="683" y2="{bottom+48}" stroke="{RED}" stroke-width="3" stroke-dasharray="8 7"/>',
                f'<line x1="654" y1="{bottom+37}" x2="654" y2="{bottom+59}" stroke="{RED}" stroke-width="4"/>',
                text(699,bottom+54,"Barred line: this pair cannot receive it.",15),
                text(32,bottom+82,"Circles name clients. Crossings are not clients. A triangle of solid lines does not admit a three-client request.",15),
                text(32,bottom+118,"GROUNDING AND AVAILABLE OBSERVATION",16,weight="bold"),
                text(32,bottom+145,"Birch uses gold. In each telemetry panel, the two other non-silver clients use copper and iron in either order.",15),
                text(32,bottom+172,"Only one client active, known bit 1:  copper → (1,0)   silver → (0,1)   gold → (1,1)   iron → (1,0).",15),
                text(32,bottom+199,"Permitted future test: choose one named client, activate it alone at known bit 1, and record (L,R).",15),
                '</g></svg>'])
    return "\n".join(out)+"\n"


def decode_svg(svg,clients):
    root=ET.fromstring(svg)
    tag=lambda name:"{"+NS+"}"+name
    decoded=[]
    for panel in root.iter(tag("g")):
        if panel.get("class")!="native-panel":
            continue
        vertices={}
        visible_labels=[e for e in panel.findall(tag("text")) if e.get("class")=="client-label"]
        for circle in panel.findall(tag("circle")):
            position=(float(circle.get("cx")),float(circle.get("cy")))
            i=POSITIONS.index(position)
            cx,cy=position
            lx,ly,anchor=((cx,cy-15,"middle") if i==0 else (cx-14,cy+6,"end") if i==1 else
                          (cx+14,cy+6,"start") if i==2 else (cx,cy+24,"middle"))
            labels=[e.text for e in visible_labels if float(e.get("x"))==lx and float(e.get("y"))==ly and e.get("text-anchor")==anchor]
            assert len(labels)==1
            vertices[position]=clients.index(labels[0])
            assert circle.get("data-client")==labels[0]
        assert len(vertices)==4
        labels=[e.text for e in panel.findall(tag("text")) if e.get("class")=="client-label"]
        assert labels==clients
        admitted_pairs=set()
        edges=[]
        rejected=0
        bars=[e for e in panel.findall(tag("line")) if e.get("class")=="rejection-bar"]
        for line in panel.findall(tag("line")):
            cls=line.get("class","")
            if not cls.startswith("pair-line "):
                continue
            ends=[(float(line.get("x"+str(j))),float(line.get("y"+str(j)))) for j in (1,2)]
            i,j=[vertices[e] for e in ends]
            pair=(1<<i)|(1<<j)
            edges.append(pair)
            if line.get("stroke-dasharray") is None:
                assert line.get("stroke")==INK
                admitted_pairs.add(pair)
            else:
                assert line.get("stroke")==RED
                a,b=ends
                dx,dy=b[0]-a[0],b[1]-a[1]
                attached=[]
                for bar in bars:
                    p=(float(bar.get("x1")),float(bar.get("y1")))
                    z=(float(bar.get("x2")),float(bar.get("y2")))
                    mx,my=(p[0]+z[0])/2,(p[1]+z[1])/2
                    along=((mx-a[0])*dx+(my-a[1])*dy)/(dx*dx+dy*dy)
                    cross=(mx-a[0])*dy-(my-a[1])*dx
                    perpendicular=(z[0]-p[0])*dx+(z[1]-p[1])*dy
                    if 0<along<1 and abs(cross)<1e-6 and abs(perpendicular)<1e-6:
                        attached.append(bar)
                assert len(attached)==1 and attached[0].get("stroke")==RED
                rejected+=1
        assert len(edges)==6 and len(set(edges))==6
        assert sum(e.get("class")=="rejection-bar" for e in panel.findall(tag("line")))==rejected
        rule=[e.text for e in panel.findall(tag("text")) if e.get("class")=="capacity-rule"]
        assert len(rule)==1
        capacity=int(rule[0].split(": ")[1].split(".")[0])
        assert capacity<=2
        assert any(e.text=="Empty request and every singleton: admitted." for e in panel.findall(tag("text")))
        feasible={0,1,2,4,8}|admitted_pairs
        feasible={q for q in feasible if q.bit_count()<=capacity}
        decoded.append(sorted(feasible))
    return decoded


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--png",action="store_true",help="Also render a PNG using PyMuPDF")
    args=parser.parse_args()
    folder=ROOT/"figures"
    folder.mkdir(exist_ok=True)
    checks=[]
    for case in CASES:
        r=json.loads((ROOT/"results"/(case+".json")).read_text())
        svg=diagram(r,case)
        got=decode_svg(svg,r["clients"])
        expected=[sorted(p["feasible"]) for p in panels_for(r)]
        assert got==expected,(case,got,expected)
        path=folder/(case+".svg")
        path.write_text(svg)
        if args.png:
            import fitz
            document=fitz.open(path)
            document[0].get_pixmap(matrix=fitz.Matrix(1.4,1.4)).save(folder/(case+".png"))
        checks.append({"case":case,"panels":len(got),"decoded_request_decisions":16*len(got),
                       "svg_sha256":hashlib.sha256(svg.encode()).hexdigest(),"geometry_and_style_decode_matches":True})
    (ROOT/"figure-verification.json").write_text(json.dumps(checks,indent=2)+"\n")
    print(json.dumps(checks,indent=2))


if __name__=="__main__":
    main()
