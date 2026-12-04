"""Register a complete native atlas of two-symbol samples."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET


def parse_ppm(raw):
    from collections import deque
    tokens = " ".join(line.split("#", 1)[0] for line in raw.splitlines()).split()
    if len(tokens) < 4 or tokens[0] != "P3" or tokens[3] != "255":
        raise ValueError("Expected a P3 image with maximum 255")
    w, h = map(int, tokens[1:3])
    data = tuple(map(int, tokens[4:]))
    if min(w, h) < 1 or len(data) != 3*w*h or any(not 0 <= v <= 255 for v in data):
        raise ValueError("Invalid image dimensions or samples")
    colors = list(zip(data[::3], data[1::3], data[2::3]))
    sites = {}
    unseen = {i for i, c in enumerate(colors) if c != (255, 255, 255)}
    while unseen:
        start = unseen.pop()
        color = colors[start]
        queue, region = deque([start]), [start]
        while queue:
            i = queue.popleft()
            for j in (i-1, i+1, i-w, i+w):
                if j in unseen and abs(i%w-j%w) + abs(i//w-j//w) == 1:
                    if colors[j] != color:
                        raise ValueError("Touching patches must form one solid rectangle")
                    unseen.remove(j)
                    region.append(j)
                    queue.append(j)
        xs = [i%w for i in region]
        ys = [i//w for i in region]
        if (max(xs)-min(xs)+1)*(max(ys)-min(ys)+1) != len(region):
            raise ValueError("Nonrectangular patch")
        sites[(min(xs), min(ys), max(xs), max(ys))] = color
    return sites


def integer(value):
    if type(value) is not int:
        raise ValueError("Expected integer calibration")
    return value


def parse_disks(raw):
    svg = ET.fromstring(raw)
    tag = "{http://www.w3.org/2000/svg}"
    if svg.tag != tag+"svg" or set(svg.attrib) != {"width", "height"}:
        raise ValueError("Use a plain SVG canvas with integer width and height")
    width, height = (int(svg.attrib[k]) for k in ("width", "height"))
    if min(width, height) < 1:
        raise ValueError("Invalid canvas size")
    sites, extents = {}, []
    for circle in svg:
        if circle.tag != tag+"circle" or len(circle) or set(circle.attrib) != {"cx","cy","r"}:
            raise ValueError("Use plain circles with integer cx, cy and r")
        x,y,r = (int(circle.attrib[k]) for k in ("cx","cy","r"))
        if r <= 0 or x-r < 0 or y-r < 0 or x+r > width or y+r > height:
            raise ValueError("Clipped or empty disk")
        sites[(x,)] = y
        extents.append((x-r,x+r))
    extents.sort()
    if any(a[1] >= b[0] for a,b in zip(extents,extents[1:])):
        raise ValueError("Disks require disjoint horizontal slots")
    return sites


def observations(design):
    medium = design["medium"]
    levels = design["levels"]
    if not isinstance(levels,list) or len(levels)!=2 or levels[0]==levels[1]:
        raise ValueError("Give two distinct calibrated levels")
    if medium == "patches":
        levels = [tuple(map(integer,color)) for color in levels]
        if any(len(c)!=3 or min(c)<0 or max(c)>255 or c==(255,255,255) for c in levels):
            raise ValueError("Give two nonwhite RGB triples")
        extract = parse_ppm
    elif medium == "disks":
        levels = list(map(integer,levels))
        extract = parse_disks
    else:
        raise ValueError("Unknown medium")
    addresses, readings = None, []
    for sample in design["samples"]:
        sites = extract(sample)
        current = sorted(sites)
        if addresses is not None and current != addresses:
            raise ValueError("Physical addresses vary with the source")
        addresses = current
        readings.append(tuple(levels.index(sites[key]) for key in addresses))
    return [list(a) for a in addresses], readings


def mask(names, variables):
    if not isinstance(names, list) or len(set(names)) != len(names) or not set(names)<=set(variables):
        raise ValueError("Unknown or repeated variable in selection")
    return sum(1 << variables.index(n) for n in names)


def load(path):
    data = json.loads(Path(path).read_text())
    source, nuisance = data["source"], data["nuisance"]
    if not isinstance(source,list) or not isinstance(nuisance,list):
        raise ValueError("Give lists of source and nuisance parameters")
    variables = source + nuisance
    if any(not isinstance(n,str) or not n for n in variables) or len(set(variables)) != len(variables):
        raise ValueError("Source and nuisance names must be distinct strings")
    target = mask(data["query"], source)
    fresh = mask(data["active"], variables)
    displays = data["designs"]
    if not isinstance(displays,dict) or not displays:
        raise ValueError("Give at least one rendering")
    for design in displays.values():
        if not isinstance(design["samples"],list) or len(design["samples"]) != 1<<len(variables):
            raise ValueError("One raw depiction per native assignment is required in mask order")
    return data, variables, target, fresh
