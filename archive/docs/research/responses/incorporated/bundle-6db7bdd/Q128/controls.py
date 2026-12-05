#!/usr/bin/env python3
"""Disclosed conformance controls; none is the independently chosen subject."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path


def controls():
    sorts = [{"id": "W" + str(n), "values": ["".join(x) for x in product("AB", repeat=n)]} for n in range(1, 5)]
    domains = {x["id"]: x["values"] for x in sorts}
    ops = []
    for i in range(1, 4):
        for j in range(1, 5-i):
            ops.append({"id": "concat_" + str(i) + "_" + str(j), "arguments": ["W"+str(i), "W"+str(j)],
                        "result": "W"+str(i+j),
                        "table": [{"arguments": [a,b], "value": a+b} for a,b in product(domains["W"+str(i)],domains["W"+str(j)])]})
    word = {"schema":"q128-04.native-circuit/1", "name":"Disclosed four-letter word control",
            "sorts":sorts,"operations":ops,
            "inputs":[{"id":"position"+str(i),"sort":"W1","value":value,"editable":True} for i,value in enumerate("ABAB")],
            "nodes":[{"id":"whole","operation":"concat_2_2","arguments":[{"node":"left"},{"node":"right"}]},
                     {"id":"right","operation":"concat_1_1","arguments":[{"input":"position2"},{"input":"position3"}]},
                     {"id":"left","operation":"concat_1_1","arguments":[{"input":"position0"},{"input":"position1"}]}],
            "output":{"node":"whole"},"use":{"scope_permission":"uniform_equal_inputs"}}
    single=deepcopy(word);single["name"]="Disclosed word under single-record permission";single["use"]["scope_permission"]="single_only"
    mask={"schema":"q128-04.native-circuit/1","name":"Constant whole masks distinct native updates",
          "sorts":[{"id":"Bit","values":["0","1"]}],
          "operations":[{"id":"mask","arguments":["Bit"],"result":"Bit","table":[{"arguments":[x],"value":"0"} for x in ("0","1")]}],
          "inputs":[{"id":x,"sort":"Bit","value":"0","editable":True} for x in ("x","y")],
          "nodes":[{"id":"whole","operation":"mask","arguments":[{"input":"x"}]}],
          "output":{"node":"whole"},"use":{"scope_permission":"uniform_equal_inputs"}}
    law=deepcopy(mask);law["name"]="Changed law retains the command but changes the effect"
    law["operations"][0]["table"]=[{"arguments":[x],"value":x} for x in ("0","1")]
    multi={"schema":"q128-04.native-circuit/1","name":"Typed DAG, repeated reference and tagged identity collision",
           "sorts":[{"id":"Bit","values":["0","1"]},{"id":"Color","values":["red","green","blue"]}],
           "operations":[{"id":"xor","arguments":["Bit","Bit"],"result":"Bit","table":[{"arguments":[a,b],"value":str(int(a)^int(b))} for a,b in product(("0","1"),repeat=2)]},
                         {"id":"test","arguments":["Color"],"result":"Bit","table":[{"arguments":[x],"value":str(int(x=="green"))} for x in ("red","green","blue")]},
                         {"id":"zero","arguments":[],"result":"Bit","table":[{"arguments":[],"value":"0"}]}],
           "inputs":[{"id":"a","sort":"Bit","value":"0","editable":True},{"id":"b","sort":"Color","value":"red","editable":True},
                     {"id":"locked","sort":"Color","value":"blue","editable":False}],
           "nodes":[{"id":"whole","operation":"xor","arguments":[{"node":"a"},{"node":"doubled"}]},
                    {"id":"doubled","operation":"xor","arguments":[{"node":"converted"},{"node":"converted"}]},
                    {"id":"a","operation":"xor","arguments":[{"input":"a"},{"node":"z"}]},
                    {"id":"converted","operation":"test","arguments":[{"input":"b"}]},
                    {"id":"z","operation":"zero","arguments":[]},
                    {"id":"unused","operation":"test","arguments":[{"constant":{"sort":"Color","value":"green"}}]}],
           "output":{"node":"whole"},"use":{"scope_permission":"uniform_equal_inputs"}}
    nullary={"schema":"q128-04.native-circuit/1","name":"Nullary whole with no editable inputs",
             "sorts":[{"id":"","values":["","one"]}],
             "operations":[{"id":"","arguments":[],"result":"","table":[{"arguments":[],"value":""},{"arguments":[],"value":""}]}],
             "inputs":[],"nodes":[{"id":"","operation":"","arguments":[]}],"output":{"node":""},
             "use":{"scope_permission":"uniform_equal_inputs"}}
    return {"word":word,"word-single":single,"mask":mask,"mask-law":law,"multisort-dag":multi,"nullary":nullary}


def main():
    root=Path(__file__).resolve().parent/"controls"
    root.mkdir(exist_ok=True)
    for name,source in controls().items():
        (root/(name+".json")).write_text(json.dumps(source,indent=2)+"\n")
    print(json.dumps({"controls":len(controls()),"directory":str(root)}))


if __name__=="__main__":
    main()
