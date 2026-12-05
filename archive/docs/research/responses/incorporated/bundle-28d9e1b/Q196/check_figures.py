#!/usr/bin/env python3
"""Decode the figure marks and compare them with the independently checked certificates."""
import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path


def coordinate(node, x="cx", y="cy"):
    return float(node.attrib[x]), float(node.attrib[y])


def visible_text(node):
    return "".join(node.itertext())


def label_at(nodes, center, text):
    return [n for n in nodes if n.tag.endswith("}text") and
            coordinate(n, "x", "y") == (center[0], center[1] + 5) and
            visible_text(n) == text]


NUMBER = r"-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
SEGMENT = re.compile(rf"M({NUMBER}),({NUMBER})\s+L({NUMBER}),({NUMBER})")


def check(reader, results):
    text=reader.read_text()
    data=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',text,re.S).group(1))
    total=0
    names={(True,):"equal for every lift",(False,):"unequal for every lift",(False,True):"depends on the lift"}
    for case in data:
        result=json.loads((results/case["result_name"]).read_text())
        assert len(case["bridges"]) == max(1, len(result["bridges"]))
        for bi, bridge_frames in enumerate(case["bridges"]):
            if result["bridges"]:
                bridge = result["bridges"][bi]
                expected = {(pi, li, ri) for pi, probe in enumerate(bridge["probes"])
                            for li in range(len(probe["left_lifts"]))
                            for ri in range(len(probe["right_lifts"]))}
                actual = {(f["selection"]["probe"], f["selection"]["left_lift"],
                           f["selection"]["right_lift"])
                          for f in bridge_frames["frames"] if "selection" in f}
                assert actual == expected
                assert len(bridge_frames["frames"]) == max(1, len(expected))
            else:
                assert len(bridge_frames["frames"]) == 1
            for frame in bridge_frames["frames"]:
                root=ET.fromstring(frame["svg"])
                nodes=list(root.iter())
                if not result["bridges"]:
                    assert not [n for n in nodes if "data-native" in n.attrib]
                    total+=1
                    continue
                bridge=result["bridges"][bi]
                target_nodes = [n for n in nodes if "data-target" in n.attrib]
                assert len(target_nodes) == bridge["size"]
                targets = {int(n.attrib["data-target"]): coordinate(n) for n in target_nodes}
                assert set(targets) == set(range(bridge["size"]))
                assert len(set(targets.values())) == len(targets)
                for c, position in targets.items():
                    assert len(label_at(nodes, position, "q" + str(c))) == 1
                expected_segments = set()
                all_native_positions = []
                for side in ["left","right"]:
                    native_nodes=[n for n in nodes if n.attrib.get("data-native")==side]
                    assert len(native_nodes)==result[side]["size"]
                    decoded={int(n.attrib["data-effect"]):int(n.attrib["data-quotient"]) for n in native_nodes}
                    assert decoded==dict(enumerate(bridge[side+"_map"]))
                    positions = {int(n.attrib["data-effect"]): coordinate(n) for n in native_nodes}
                    assert len(set(positions.values())) == len(positions)
                    all_native_positions.extend(positions.values())
                    for a, position in positions.items():
                        common_position = targets[decoded[a]]
                        assert position[1] == common_position[1]
                        expected_segments.add((position, common_position))
                        assert len(label_at(nodes, position, ("A" if side == "left" else "B") + str(a))) == 1
                    prefix=[n for n in nodes if n.attrib.get("data-prefix")==side]
                    full=[n for n in nodes if n.attrib.get("data-full")==side]
                    if "selection" not in frame:
                        assert not prefix and not full
                        continue
                    selection=frame["selection"]
                    assert selection["bridge"]==bi
                    probe=bridge["probes"][selection["probe"]]
                    rec=probe[side+"_lifts"][selection[side+"_lift"]]
                    assert len(prefix)==len(full)==1
                    assert int(prefix[0].attrib["data-effect"])==rec["prefix_effect"]
                    assert int(full[0].attrib["data-effect"])==rec["full_effect"]
                    assert coordinate(prefix[0]) == positions[rec["prefix_effect"]]
                    assert coordinate(full[0]) == positions[rec["full_effect"]]
                    assert prefix[0].attrib["fill"] == "none" and float(prefix[0].attrib["r"]) > 20
                    assert full[0].attrib["fill"] == "#e89460" and 0 < float(full[0].attrib["r"]) < 20
                    same_point=all(prefix[0].attrib[x]==full[0].attrib[x] for x in ["cx","cy"])
                    assert same_point==rec["equal"]
                    assert frame[side]["status"]==names[tuple(probe[side+"_answers"])]
                    caption = ("A" if side == "left" else "B") + ": " + frame[side]["status"]
                    assert sum(visible_text(n) == caption for n in nodes if n.tag.endswith("}text")) == 1
                assert len(set(all_native_positions)) == len(all_native_positions)
                assert not set(all_native_positions).intersection(targets.values())
                actual_segments = []
                for n in nodes:
                    if n.tag.endswith("}path"):
                        match = SEGMENT.fullmatch(n.attrib.get("d", ""))
                        if match:
                            a, b, c, d = map(float, match.groups())
                            actual_segments.append(((a, b), (c, d)))
                assert len(actual_segments) == len(expected_segments)
                assert set(actual_segments) == expected_segments
                if "selection" in frame:
                    selection = frame["selection"]
                    probe = bridge["probes"][selection["probe"]]
                    prefix_word = " · ".join("q" + str(c) for c in probe["word"][:probe["cut"]]) or "unit"
                    full_word = " · ".join("q" + str(c) for c in probe["word"])
                    equation = prefix_word + " = " + full_word + " in the common quotient"
                    assert sum(visible_text(n) == equation for n in nodes if n.tag.endswith("}text")) == 1
                total+=1
    return {"valid":True,"frames_decoded":total,"scope":"Complete bridge/probe/lift frame coverage; actual quotient-edge endpoints and row positions; visible node labels; marker coincidence with the named native nodes; selected equations and three-valued captions."}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reader",type=Path)
    parser.add_argument("results",type=Path)
    args=parser.parse_args()
    print(json.dumps(check(args.reader,args.results)))
