"""Discover minimum-cost parity readings from measured depictions."""
import argparse
from html import escape
from itertools import combinations
import json
from pathlib import Path
from xml.etree.ElementTree import ParseError

from atlas import load, observations


def solve(addresses, values, variables, target, fresh):
    dimension = len(variables)
    # Calibrate at zero and each independent native direction.
    base = values[0]
    rows = [sum((values[1<<i][j]^b)<<i for i in range(dimension)) for j,b in enumerate(base)]
    for u,reading in enumerate(values):
        if any(b != (c ^ ((r&u).bit_count()%2)) for b,c,r in zip(reading,base,rows)):
            raise ValueError(f"Response outside the affine class at assignment {u}")
    for h,reading in enumerate(values):
        if reading == base and (h&target).bit_count()%2:
            return {
                "ambiguous": [0, h],
                "native_cases": [[], [name for i, name in enumerate(variables) if h & (1 << i)]],
            }
    for n in range(len(rows)+1):
        for indices in combinations(range(len(rows)),n):
            task, constant = 0,0
            for j in indices:
                task ^= rows[j]
                constant ^= base[j]
            if task == target:
                equations = [
                    {"offset": base[j],
                     "terms": [name for i, name in enumerate(variables) if rows[j] & (1 << i)]}
                    for j in indices
                ]
                return {
                    "sites": [addresses[j] for j in indices],
                    "equations": equations,
                    "constant": constant,
                    "values": [values[fresh][j] for j in indices],
                    "answer": (fresh & target).bit_count() % 2,
                }
    raise ValueError("Observation kernel and row span disagree")


def build(data, variables, target, fresh):
    results={}
    for name,design in data["designs"].items():
        addresses, values = observations(design)
        results[name] = solve(addresses, values, variables, target, fresh)
    return results


def draw(data, results, fresh):
    html = ['<!doctype html><meta charset="utf-8"><title>Reading selected observations</title>',
            '<main style="max-width:900px;margin:3em auto;font:17px system-ui"><h1>Reading selected observations</h1>',
            "<p>Odd parity of "+escape(", ".join(data["query"]) or "no source bits")+"</p>"]
    for name, relation in results.items():
        design=data["designs"][name]
        shown=relation.get("ambiguous",[fresh])
        html.append("<h2>"+escape(name)+"</h2>")
        for u in shown:
            from atlas import parse_ppm, parse_disks
            if design["medium"]=="patches":
                shapes=parse_ppm(design["samples"][u])
                width=max((a[2] for a in shapes), default=0)+2
                height=max((a[3] for a in shapes), default=0)+2
            else:
                shapes=parse_disks(design["samples"][u])
                width=max((a[0] for a in shapes),default=0)+10
                height=max(design["levels"])+10
            html.append(f'<svg viewBox="0 0 {width} {height}" style="width:100%;max-height:150px;background:white">')
            for address,symbol in shapes.items():
                selected = list(address) in relation.get("sites",[])
                if design["medium"]=="patches":
                    x,y,r,b=address
                    html.append(f'<rect x="{x}" y="{y}" width="{r-x+1}" height="{b-y+1}" fill="rgb{symbol}"/>')
                    if selected: html.append(f'<rect x="{x-0.2}" y="{y-0.2}" width="{r-x+1.4}" height="{b-y+1.4}" fill="none" stroke="#a22" stroke-width=".25"/>')
                else:
                    x=address[0]
                    html.append(f'<circle cx="{x}" cy="{symbol}" r="1.5"/>')
                    if selected: html.append(f'<circle cx="{x}" cy="{symbol}" r="3" fill="none" stroke="#a22" stroke-width=".6"/>')
            html.append('</svg>')
        if "sites" in relation:
            html.append("<ul>")
            for address, equation in zip(relation["sites"], relation["equations"]):
                terms = list(map(escape, equation["terms"]))
                if equation["offset"]:
                    terms.append("1")
                expression = " ⊕ ".join(terms) or "0"
                html.append(f"<li>Site {address} reads {expression}.</li>")
            html.append("</ul>")
            html.append(f'<p>Read {len(relation["sites"])} highlighted sites. Observed bits {relation["values"]}, XOR correction {relation["constant"]}, native answer {relation["answer"]}.</p>')
        else:
            named = [" + ".join(case) or "all zero" for case in relation["native_cases"]]
            html.append(f'<p>Active parameters {escape(named[0])} and {escape(named[1])} yield identical site observations and opposite answers.</p>')
    return "\n".join(html+["</main>"])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("--out",required=True,type=Path)
    args=p.parse_args()
    try:
        data,variables,target,fresh=load(args.source)
        results=build(data,variables,target,fresh)
        page=draw(data,results,fresh)
        args.out.mkdir(parents=True,exist_ok=False)
        (args.out/"readings.json").write_text(json.dumps(results,indent=2)+"\n")
        (args.out/"diagram.html").write_text(page)
    except (ValueError, OSError, TypeError, KeyError, ParseError) as e: p.exit(2,str(e)+"\n")


if __name__=="__main__": main()
