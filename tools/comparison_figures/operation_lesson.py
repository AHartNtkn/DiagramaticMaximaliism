"""Draw a shortest identifying meet lesson on a derived one- or two-dimensional grid."""
import argparse
from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engines.instance_languages.lattice_native import analyze_lattice


def chain_partitions(values, order):
    if not values:
        yield ()
        return
    v, *rest = values
    for chains in chain_partitions(rest, order):
        yield ((v,),) + chains
        for i, chain in enumerate(chains):
            if all(order[v][w] or order[w][v] for w in chain):
                yield chains[:i] + ((v,) + chain,) + chains[i+1:]


def derive(source, anchor_names):
    names = source["elements"]
    if not isinstance(names, list) or not 1 <= len(names) <= 6 or any(
        not isinstance(x, str) or not x for x in names
    ) or len(set(names)) != len(names):
        raise ValueError("Supply one to six distinct nonempty names.")
    meet, join = source["meet"], source["join"]
    if len(meet) != len(names):
        raise ValueError("The elements and operations must have the same size.")
    native = analyze_lattice(meet, join)
    states = range(len(names))
    order = native["leq"]
    chains = min(chain_partitions(native["join_irreducibles"], order), key=lambda c: (len(c), c))
    if len(chains) > 2:
        raise ValueError("This grid needs at most two irreducible chains.")
    positions = [tuple(sum(order[c][v] for c in chain) for chain in chains) for v in states]
    if any(positions[meet[x][y]] != tuple(map(min, zip(positions[x], positions[y]))) or
           positions[join[x][y]] != tuple(map(max, zip(positions[x], positions[y])))
           for x,y in product(states, repeat=2)) or len(set(positions)) != len(names):
        raise ValueError("Componentwise minimum and maximum would misrepresent this source.")
    anchors = [names.index(name) for name in anchor_names]
    intended = tuple(sorted(states, key=lambda i: positions[i][::-1]))
    rivals = [p for p in permutations(states) if p != intended and
              all(p[intended.index(i)] == i for i in anchors)]
    events = []
    for i,j in combinations(states, 2):
        k = intended.index(meet[intended[i]][intended[j]])
        # The surviving bit for a rival records the equality actually observed.
        survivors = sum(1 << r for r,p in enumerate(rivals) if meet[p[i]][p[j]] == p[k])
        events.append(((i,j,k), survivors))
    def survivors(probes):
        remaining = (1 << len(rivals)) - 1
        for _, mask in probes:
            remaining &= mask
        return remaining
    if residual := survivors(events):
        raise ValueError(f"{residual.bit_count()+1} dictionaries survive every meet observation; "
                         "supply a native label with --anchor if the use requires names.")
    for k in range(len(events)+1):
        for lesson in combinations(events,k):
            if not survivors(lesson):
                return intended, [(positions[v]+(0,0))[:2] for v in intended], [e for e,_ in lesson], anchors


def figure(source, order, coordinates, events, anchors):
    labels = [chr(ord("A")+i) for i in range(len(order))]
    width = max(600, 120 + 65 * max(x for x, _ in coordinates))
    height_panel = 85 + max(y for _,y in coordinates)*46
    height = 132 + max(1,len(events))*height_panel
    svg = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg", "role":"img",
                              "viewBox":f"0 0 {width} {height}"})
    ET.SubElement(svg, "title").text = "Infer the value of each dot"
    ET.SubElement(svg, "rect", width="100%", height="100%", fill="white")
    def text(x, y, s, size=14):
        ET.SubElement(svg,"text", {"x":str(x),"y":str(y),"font-family":"sans-serif",
                                   "font-size":str(size),"fill":"#153244"}).text = s
    text(20,29,"What does each dot mean?",22)
    text(20,53,"Each row of dots below is the same display. Rings select two inputs.")
    text(20,74,"The solid teal dot is their meet. Position alone promises no numerical meaning.")
    anchors_text = ", ".join(f"{labels[order.index(a)]} = {source['elements'][a]}" for a in anchors)
    text(20,95, "Given anchors: " + anchors_text if anchors else "No value labels are supplied.")
    for row,event in enumerate(events or [None]):
        i,j,k = event if event else (None,None,None)
        for v,(x,y) in enumerate(coordinates):
            cx = 50+65*x
            cy = 138+row*height_panel+(max(t[1] for t in coordinates)-y)*46
            if v in (i,j):
                ET.SubElement(svg,"circle",cx=str(cx),cy=str(cy),r="13",fill="none",stroke="#a44a06",
                              attrib={"stroke-width":"3"})
            ET.SubElement(svg,"circle",cx=str(cx),cy=str(cy),r="8",fill="#077f79" if v==k else "white",
                          stroke="#204050")
            text(cx+16,cy+5,labels[v])
    return ET.ElementTree(svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--anchor", action="append", default=[], metavar="NATIVE_NAME")
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError("Choose an output distinct from the source.")
        data = json.loads(args.source.read_text())
        order,coords,events,anchors = derive(data,args.anchor)
        figure(data,order,coords,events,anchors).write(args.output,encoding="utf-8",xml_declaration=True)
        print(json.dumps({"observations":len(events), "answer_key":dict(zip("ABCDEF", (data["elements"][i] for i in order)))},ensure_ascii=False))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.exit(1,f"{exc}\n")


if __name__ == "__main__":
    main()
