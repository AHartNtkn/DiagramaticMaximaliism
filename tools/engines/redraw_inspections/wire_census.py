"""Read independent binary cycles from a connected, reroutable graph drawing."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
from xml.etree import ElementTree as ET

SVG = "{http://www.w3.org/2000/svg}"


def coefficients():
    """Solve the native disk, leaf-attachment and extra-edge laws for c + d V + p P."""
    # An extra edge contributes two ports and one cycle.
    port = Fraction(1, 2)
    # A leaf adds a disk and two ports and leaves the cycle space unchanged.
    disk = -2 * port
    # A single disk has no edges and cycle rank zero.
    constant = -disk
    return constant, disk, port


def read(path, *, connected):
    """Discard endpoint pairings. Connectedness is a promise from the native source."""
    if connected is not True:
        raise ValueError("The local census needs a nonempty connected native graph")
    root = ET.parse(path).getroot()
    if root.tag != SVG+"svg" or any("transform" in e.attrib for e in root.iter()):
        raise ValueError("Expected a flat native graph drawing")
    disks = [(Fraction(e.attrib["cx"]), Fraction(e.attrib["cy"]))
             for e in root.iter(SVG+"circle") if e.get("stroke") == "#1d78ae"]
    positions = set(disks)
    if not positions or len(positions) != len(disks):
        raise ValueError("Expected distinct, visible vertex disks")
    ports = 0
    for segment in root.iter(SVG+"line"):
        if segment.get("stroke") != "#334155":
            continue
        for end in ("1", "2"):
            point = (Fraction(segment.attrib["x"+end]), Fraction(segment.attrib["y"+end]))
            if point not in positions:
                raise ValueError("Each incident port must terminate at a disk")
            ports += 1
    constant, disk_weight, port_weight = coefficients()
    rank = constant + disk_weight*len(disks) + port_weight*ports
    if rank < 0 or rank.denominator != 1:
        raise ValueError("The drawing contradicts the connected graph promise")
    return {"disks":len(disks), "ports":ports, "cycle_rank":int(rank)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("drawing",type=Path)
    parser.add_argument("--connected", action="store_true",required=True,
                        help="Declare the source guarantee of one component")
    args = parser.parse_args()
    try:
        print(json.dumps(read(args.drawing, connected=args.connected)))
    except (OSError, KeyError, ValueError, ET.ParseError) as err:
        parser.exit(1, f"{err}\n")
