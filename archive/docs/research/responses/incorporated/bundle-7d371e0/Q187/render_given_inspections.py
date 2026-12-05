#!/usr/bin/env python3
"""Baseline renderer whose input already supplies the winning affine inspections.

This program does not infer native quantified roles, derive inspections, prove
sufficiency, name a native concept or invent a native witness rule. Its input
supplies two axes, an exact inspection list, a viewport, optional native query
points and explanatory labels. It clips and draws their conjunction exactly
before converting coordinates to SVG decimal positions.
"""
from __future__ import annotations
import argparse
from fractions import Fraction as F
import html
import json
from pathlib import Path
from time import perf_counter

def esc(x):return html.escape(str(x))

def rational(value):
    if type(value) not in (int,str):raise ValueError("Exact values must be integer JSON numbers or rational strings")
    return F(value)

def render(data):
    start=perf_counter();counts={"edge_side_tests":0,"line_intersections":0}
    names=data["quantities"]
    if len(names)!=2 or names[0]==names[1]:raise ValueError("Exactly two distinct axis names required")
    if len(data["inspections"])>6:raise ValueError("This one-page baseline permits at most six supplied inspections")
    xmin,xmax,ymin,ymax=map(rational,data["viewport"])
    if not xmin<xmax or not ymin<ymax:raise ValueError("Invalid viewport")
    polygon=[(xmin,ymin),(xmax,ymin),(xmax,ymax),(xmin,ymax)]
    for row in data["inspections"]:
        a,b=map(rational,row["coefficients"]);bound=rational(row["bound"])
        new=[]
        if polygon:
            for p,q in zip(polygon,polygon[1:]+polygon[:1]):
                rp=bound-a*p[0]-b*p[1];rq=bound-a*q[0]-b*q[1]
                counts["edge_side_tests"]+=2
                if rp>=0:new.append(p)
                if (rp>=0)!=(rq>=0):
                    t=rp/(rp-rq)
                    new.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
                    counts["line_intersections"]+=1
        polygon=[]
        for p in new:
            if not polygon or p!=polygon[-1]:polygon.append(p)
        if len(polygon)>1 and polygon[0]==polygon[-1]:polygon.pop()
    x0,y0,width,height=90,535,550,330
    def point(p):return (x0+float((p[0]-xmin)/(xmax-xmin))*width,y0-float((p[1]-ymin)/(ymax-ymin))*height)
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 1122.52 793.70">',
      '<rect width="100%" height="100%" fill="white"/>',
      '<style>text{font-family:DejaVu Sans,sans-serif;fill:#182633;font-size:16px}.small{font-size:14px}.title{font-size:25px;font-weight:bold}.heading{font-size:20px;font-weight:bold}</style>']
    def text(x,y,s,cls=""):
        parts.append(f'<text x="{x}" y="{y}" class="{cls}">{esc(s)}</text>')
    def line(x1,y1,x2,y2,stroke="#182633",sw=1.5):
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"/>')
    text(45,48,data["title"],"title")
    text(45,82,"Baseline: the decisive inspections and their native interpretation are supplied to this renderer.")
    text(45,119,"Every printed test must pass. The shaded region is their conjunction within the stated window.")
    if len(polygon)>2:
        ps=" ".join(f"{x:.6f},{y:.6f}" for x,y in map(point,polygon))
        parts.append(f'<polygon points="{ps}" fill="#d8eee5" stroke="#235e91" stroke-width="2.5"/>')
    elif len(polygon)==2:
        (x1,y1),(x2,y2)=map(point,polygon);line(x1,y1,x2,y2,"#235e91",4)
    elif len(polygon)==1:
        x,y=point(polygon[0]);parts.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#235e91"/>')
    else:text(220,355,"Empty permitted intersection")
    line(x0,y0,x0+width,y0);line(x0,y0,x0,y0-height)
    for axis,lo,hi,n in [(0,xmin,xmax,5),(1,ymin,ymax,5)]:
        for i in range(n+1):
            value=lo+(hi-lo)*F(i,n)
            if axis==0:
                x,y=point((value,ymin));line(x,y-4,x,y+4);text(x-6,y+25,str(value),"small")
            else:
                x,y=point((xmin,value));line(x-4,y,x+4,y);text(x-34,y+5,str(value),"small")
    text(x0+width+16,y0+5,names[0]);text(x0-7,y0-height-18,names[1])
    for item in data.get("points",[]):
        p=tuple(map(rational,item["values"]));x,y=point(p)
        parts.append(f'<circle cx="{x:.6f}" cy="{y:.6f}" r="5" fill="#a43136" stroke="white" stroke-width="1.5"/>')
        text(x+12,y-12,item["label"])
    text(700,192,"Supplied inspection dictionary","heading")
    for i,row in enumerate(data["inspections"]):
        text(700,230+40*i,row["label"])
    text(45,597,"Axis names: "+data["axis_meanings"])
    text(45,628,"Window: "+data["viewport_meaning"])
    for i,s in enumerate(data.get("provided_instructions",[])):text(45,665+27*i,s)
    text(45,765,"Q187-03 | Given-inspection baseline. Its preprocessing is charged separately.","small")
    parts.append('</svg>')
    return "\n".join(parts)+"\n",{"provided_inspections":len(data["inspections"]),"provided_points":len(data.get("points",[])),
      "provided_instruction_lines":len(data.get("provided_instructions",[])),"output_polygon_vertices":[[str(x),str(y)] for x,y in polygon],
      **counts,"renderer_elapsed_seconds":perf_counter()-start,"native_inspections_discovered":0,
      "minimum_text_pt":10.5,"page_mm":[297,210]}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path);parser.add_argument("output",type=Path)
    args=parser.parse_args();data=json.loads(args.input.read_text())
    svg,counts=render(data);args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(svg)
    args.output.with_suffix(".counts.json").write_text(json.dumps(counts,indent=2)+"\n")
    print(json.dumps(counts,indent=2))

if __name__=="__main__":main()
