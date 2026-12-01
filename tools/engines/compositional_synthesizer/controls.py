#!/usr/bin/env python3
"""Exact Q59 development controls and exhaustive finite proofs.

This module uses only the Python standard library.  It never selects a blind
transfer.  Named constructors here generate research inputs; the synthesis
engine must treat every generated input uniformly.

Pinned input source:
https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b228ca4f72f51c7c00e1a5df3b0aaa6cd00b42d3/tools/substrate_synthesizer/inputs
The seven JSON values below preserve the complete pinned input structures and
task ASTs.  Serialization whitespace and dictionary order are not semantic.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import itertools
import json
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

PINNED_COMMIT = "b228ca4f72f51c7c00e1a5df3b0aaa6cd00b42d3"
PINNED_BLOB_SHA1 = {
    "transfer_05": "de6ecf34cdb687acfdb9c0f83fa3de65bb64624b",
    "transfer_06": "e640b07bd1307fabb234db72455c6437bdf4ddd4",
    "circle": "94e95dd5697b4170b23f19ae04b23490522e8994",
    "loop5": "3929af341dc6e23991bb39b1838d1c3200f2d17d",
    "c5": "51777307b0a1422fd01cfcc8c4011acff43d16eb",
    "z4": "a118f28edb9f0fdf5e8f672904b6ee62a4ae2e89",
    "z6": "f166c65c25c08c867d16d11f4cff94ce463e5fa8",
}
PINNED_INPUTS = json.loads(r'''
{"transfer_05":{"operations":[{"id":"p2","inputs":["v3","v3"],"output":"v3","table":[{"args":["n9","n9"],"value":"n9"},{"args":["n9","r8"],"value":"n9"},{"args":["w4","n9"],"value":"w4"},{"args":["w4","r8"],"value":"w4"},{"args":["w4","j1"],"value":"c5"},{"args":["j1","w4"],"value":"n9"},{"args":["c5","c5"],"value":"c5"},{"args":["r8","j1"],"value":"j1"},{"args":["r8","n9"],"value":"n9"},{"args":["n9","j1"],"value":"j1"},{"args":["r8","r8"],"value":"r8"},{"args":["c5","w4"],"value":"w4"},{"args":["j1","c5"],"value":"j1"}]},{"id":"m6","inputs":["v3"],"output":"q7","table":[{"args":["r8"],"value":"u6"},{"args":["c5"],"value":"k2"},{"args":["j1"],"value":"u6"},{"args":["w4"],"value":"k2"},{"args":["n9"],"value":"u6"}]},{"id":"d8","inputs":["v3"],"output":"q7","table":[{"args":["w4"],"value":"u6"},{"args":["c5"],"value":"k2"},{"args":["n9"],"value":"u6"},{"args":["r8"],"value":"u6"},{"args":["j1"],"value":"k2"}]},{"id":"n4","inputs":["q7"],"output":"v3","table":[{"args":["k2"],"value":"c5"},{"args":["u6"],"value":"r8"}]}],"relations":[],"sorts":[{"elements":["j1","w4","c5","r8","n9"],"id":"v3"},{"elements":["k2","u6"],"id":"q7"}],"tasks":[{"expression":{"forall":{"body":{"exists":{"body":{"and":[{"eq":[{"op":{"args":[{"var":"a7"},{"var":"b4"}],"symbol":"p2"}},{"op":{"args":[{"op":{"args":[{"var":"a7"}],"symbol":"m6"}}],"symbol":"n4"}}]},{"eq":[{"op":{"args":[{"var":"b4"},{"var":"a7"}],"symbol":"p2"}},{"op":{"args":[{"op":{"args":[{"var":"a7"}],"symbol":"d8"}}],"symbol":"n4"}}]}]},"sort":"v3","var":"b4"}},"sort":"v3","var":"a7"}},"id":"t28","variables":[]},{"expression":{"and":[{"eq":[{"op":{"args":[{"var":"a7"},{"var":"a7"}],"symbol":"p2"}},{"var":"a7"}]},{"not":{"eq":[{"var":"a7"},{"op":{"args":[{"op":{"args":[{"var":"a7"}],"symbol":"d8"}}],"symbol":"n4"}}]}}]},"id":"t41","variables":[{"id":"a7","sort":"v3"}]},{"expression":{"eq":[{"op":{"args":[{"op":{"args":[{"op":{"args":[{"var":"a7"}],"symbol":"m6"}}],"symbol":"n4"}},{"var":"a7"}],"symbol":"p2"}},{"var":"a7"}]},"id":"t15","variables":[{"id":"a7","sort":"v3"}]},{"expression":{"op":{"args":[{"var":"a7"},{"var":"b2"}],"symbol":"p2"}},"id":"t46","variables":[{"id":"a7","sort":"v3"},{"id":"b2","sort":"v3"}]},{"expression":{"op":{"args":[{"var":"a7"}],"symbol":"m6"}},"id":"t23","variables":[{"id":"a7","sort":"v3"}]},{"expression":{"eq":[{"op":{"args":[{"var":"a7"},{"op":{"args":[{"op":{"args":[{"var":"a7"}],"symbol":"d8"}}],"symbol":"n4"}}],"symbol":"p2"}},{"var":"a7"}]},"id":"t72","variables":[{"id":"a7","sort":"v3"}]},{"expression":{"eq":[{"op":{"args":[{"op":{"args":[{"var":"a7"},{"var":"b2"}],"symbol":"p2"}},{"var":"c9"}],"symbol":"p2"}},{"op":{"args":[{"var":"a7"},{"op":{"args":[{"var":"b2"},{"var":"c9"}],"symbol":"p2"}}],"symbol":"p2"}}]},"id":"t87","variables":[{"id":"a7","sort":"v3"},{"id":"b2","sort":"v3"},{"id":"c9","sort":"v3"}]},{"expression":{"exists":{"body":{"and":[{"eq":[{"op":{"args":[{"var":"a7"},{"var":"b4"}],"symbol":"p2"}},{"op":{"args":[{"op":{"args":[{"var":"a7"}],"symbol":"m6"}}],"symbol":"n4"}}]},{"eq":[{"op":{"args":[{"var":"b4"},{"var":"a7"}],"symbol":"p2"}},{"op":{"args":[{"op":{"args":[{"var":"a7"}],"symbol":"d8"}}],"symbol":"n4"}}]}]},"sort":"v3","var":"b4"}},"id":"t06","variables":[{"id":"a7","sort":"v3"}]},{"expression":{"op":{"args":[{"var":"a7"}],"symbol":"d8"}},"id":"t68","variables":[{"id":"a7","sort":"v3"}]},{"expression":{"forall":{"body":{"or":[{"not":{"eq":[{"op":{"args":[{"var":"a7"},{"var":"a7"}],"symbol":"p2"}},{"var":"a7"}]}},{"exists":{"body":{"exists":{"body":{"exists":{"body":{"and":[{"eq":[{"op":{"args":[{"var":"g8"}],"symbol":"d8"}},{"var":"f1"}]},{"eq":[{"op":{"args":[{"var":"g8"}],"symbol":"m6"}},{"op":{"args":[{"var":"a7"}],"symbol":"d8"}}]},{"eq":[{"op":{"args":[{"var":"h5"}],"symbol":"d8"}},{"op":{"args":[{"var":"a7"}],"symbol":"d8"}}]},{"eq":[{"op":{"args":[{"var":"h5"}],"symbol":"m6"}},{"var":"f1"}]},{"eq":[{"op":{"args":[{"var":"g8"},{"var":"h5"}],"symbol":"p2"}},{"var":"a7"}]},{"eq":[{"op":{"args":[{"var":"h5"},{"var":"g8"}],"symbol":"p2"}},{"op":{"args":[{"var":"f1"}],"symbol":"n4"}}]}]},"sort":"v3","var":"h5"}},"sort":"v3","var":"g8"}},"sort":"q7","var":"f1"}}]},"sort":"v3","var":"a7"}},"id":"t97","variables":[]},{"expression":{"eq":[{"op":{"args":[{"var":"a7"},{"var":"a7"}],"symbol":"p2"}},{"var":"a7"}]},"id":"t52","variables":[{"id":"a7","sort":"v3"}]},{"expression":{"and":[{"eq":[{"op":{"args":[{"var":"a7"},{"var":"b2"}],"symbol":"p2"}},{"op":{"args":[{"op":{"args":[{"var":"a7"}],"symbol":"m6"}}],"symbol":"n4"}}]},{"not":{"eq":[{"op":{"args":[{"var":"b2"},{"var":"a7"}],"symbol":"p2"}},{"op":{"args":[{"op":{"args":[{"var":"b2"}],"symbol":"m6"}}],"symbol":"n4"}}]}}]},"id":"t79","variables":[{"id":"a7","sort":"v3"},{"id":"b2","sort":"v3"}]},{"expression":{"eq":[{"exists":{"body":{"eq":[{"op":{"args":[{"var":"a7"},{"var":"b2"}],"symbol":"p2"}},{"var":"e6"}]},"sort":"v3","var":"e6"}},{"eq":[{"op":{"args":[{"var":"a7"}],"symbol":"d8"}},{"op":{"args":[{"var":"b2"}],"symbol":"m6"}}]}]},"id":"t34","variables":[{"id":"a7","sort":"v3"},{"id":"b2","sort":"v3"}]},{"expression":{"op":{"args":[{"var":"d3"}],"symbol":"n4"}},"id":"t91","variables":[{"id":"d3","sort":"q7"}]}]},"transfer_06":{"sorts":[{"id":"k8","elements":["w8","q2","n7","b5"]}],"relations":[],"operations":[{"id":"r2","inputs":["k8","k8"],"output":"k8","table":[{"args":["w8","w8"],"value":"w8"},{"args":["w8","q2"],"value":"b5"},{"args":["w8","n7"],"value":"q2"},{"args":["w8","b5"],"value":"n7"},{"args":["q2","w8"],"value":"n7"},{"args":["q2","q2"],"value":"q2"},{"args":["q2","n7"],"value":"b5"},{"args":["q2","b5"],"value":"w8"},{"args":["n7","w8"],"value":"b5"},{"args":["n7","q2"],"value":"w8"},{"args":["n7","n7"],"value":"n7"},{"args":["n7","b5"],"value":"q2"},{"args":["b5","w8"],"value":"q2"},{"args":["b5","q2"],"value":"n7"},{"args":["b5","n7"],"value":"w8"},{"args":["b5","b5"],"value":"b5"}]}],"tasks":[{"id":"s0","variables":[{"id":"a","sort":"k8"},{"id":"b","sort":"k8"}],"expression":{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"b"}]}}},{"id":"s1","variables":[{"id":"a","sort":"k8"}],"expression":{"eq":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"a"}]}},{"var":"a"}]}},{"id":"s2","variables":[{"id":"a","sort":"k8"},{"id":"b","sort":"k8"}],"expression":{"exists":{"var":"c","sort":"k8","body":{"and":[{"eq":[{"op":{"symbol":"r2","args":[{"var":"c"},{"var":"a"}]}},{"var":"b"}]},{"forall":{"var":"d","sort":"k8","body":{"or":[{"not":{"eq":[{"op":{"symbol":"r2","args":[{"var":"d"},{"var":"a"}]}},{"var":"b"}]}},{"eq":[{"var":"d"},{"var":"c"}]}]}}}]}}}},{"id":"s3","variables":[{"id":"a","sort":"k8"},{"id":"b","sort":"k8"},{"id":"c","sort":"k8"}],"expression":{"eq":[{"op":{"symbol":"r2","args":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"b"}]}},{"var":"c"}]}},{"op":{"symbol":"r2","args":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"c"}]}},{"op":{"symbol":"r2","args":[{"var":"b"},{"var":"c"}]}}]}}]}},{"id":"s4","variables":[{"id":"a","sort":"k8"},{"id":"b","sort":"k8"},{"id":"c","sort":"k8"}],"expression":{"eq":[{"op":{"symbol":"r2","args":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"b"}]}},{"var":"c"}]}},{"op":{"symbol":"r2","args":[{"var":"a"},{"op":{"symbol":"r2","args":[{"var":"b"},{"var":"c"}]}}]}}]}},{"id":"s5","variables":[{"id":"a","sort":"k8"},{"id":"b","sort":"k8"}],"expression":{"eq":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"b"}]}},{"op":{"symbol":"r2","args":[{"var":"b"},{"var":"a"}]}}]}},{"id":"s6","variables":[{"id":"a","sort":"k8"},{"id":"b","sort":"k8"}],"expression":{"eq":[{"op":{"symbol":"r2","args":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"b"}]}},{"var":"b"}]}},{"var":"a"}]}},{"id":"s7","variables":[{"id":"a","sort":"k8"},{"id":"b","sort":"k8"}],"expression":{"eq":[{"op":{"symbol":"r2","args":[{"op":{"symbol":"r2","args":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"b"}]}},{"var":"b"}]}},{"var":"b"}]}},{"var":"a"}]}},{"id":"s8","variables":[],"expression":{"exists":{"var":"e","sort":"k8","body":{"forall":{"var":"a","sort":"k8","body":{"and":[{"eq":[{"op":{"symbol":"r2","args":[{"var":"e"},{"var":"a"}]}},{"var":"a"}]},{"eq":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"e"}]}},{"var":"a"}]}]}}}}}},{"id":"s9","variables":[{"id":"a","sort":"k8"},{"id":"b","sort":"k8"},{"id":"c","sort":"k8"}],"expression":{"and":[{"eq":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"b"}]}},{"var":"c"}]},{"eq":[{"op":{"symbol":"r2","args":[{"var":"b"},{"var":"c"}]}},{"var":"a"}]},{"eq":[{"op":{"symbol":"r2","args":[{"var":"c"},{"var":"a"}]}},{"var":"b"}]}]}},{"id":"s10","variables":[{"id":"a","sort":"k8"},{"id":"b","sort":"k8"},{"id":"c","sort":"k8"},{"id":"d","sort":"k8"}],"expression":{"eq":[{"op":{"symbol":"r2","args":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"b"}]}},{"op":{"symbol":"r2","args":[{"var":"c"},{"var":"d"}]}}]}},{"op":{"symbol":"r2","args":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"c"}]}},{"op":{"symbol":"r2","args":[{"var":"b"},{"var":"d"}]}}]}}]}},{"id":"s11","variables":[{"id":"a","sort":"k8"},{"id":"b","sort":"k8"}],"expression":{"eq":[{"eq":[{"op":{"symbol":"r2","args":[{"var":"a"},{"var":"b"}]}},{"var":"a"}]},{"eq":[{"var":"a"},{"var":"b"}]}]}}]},"circle":{"sorts":[{"id":"aa00","elements":["aa10","aa11","aa12","aa13"]},{"id":"aa01","elements":["ab00","ab01","ab02","ab03","ab04","ab05","ab06"]}],"relations":[{"id":"ad00","sorts":["aa00","aa01"],"tuples":[["aa10","ab04"],["aa10","ab06"],["aa11","ab05"],["aa11","ab06"],["aa12","ab01"],["aa12","ab03"],["aa12","ab04"],["aa12","ab05"],["aa12","ab06"],["aa13","ab02"],["aa13","ab03"],["aa13","ab04"],["aa13","ab05"],["aa13","ab06"]]}],"operations":[],"tasks":[{"id":"ae00","variables":[{"id":"af00","sort":"aa00"},{"id":"af01","sort":"aa01"}],"expression":{"rel":{"symbol":"ad00","args":[{"var":"af00"},{"var":"af01"}]}}},{"id":"ae01","variables":[{"id":"af00","sort":"aa00"},{"id":"af01","sort":"aa00"}],"expression":{"row_leq":{"symbol":"ad00","args":[{"var":"af00"},{"var":"af01"}]}}},{"id":"ae02","variables":[{"id":"af00","sort":"aa00"},{"id":"af02","subsets":"aa00"}],"expression":{"adherence":{"symbol":"ad00","args":[{"var":"af00"},{"var":"af02"}]}}}]},"loop5":{"sorts":[{"id":"aa00","elements":["aa10","aa11","aa12","aa13","aa14"]}],"relations":[],"operations":[{"id":"ac00","inputs":["aa00","aa00"],"output":"aa00","table":[{"args":["aa10","aa10"],"value":"aa10"},{"args":["aa10","aa11"],"value":"aa11"},{"args":["aa10","aa12"],"value":"aa12"},{"args":["aa10","aa13"],"value":"aa13"},{"args":["aa10","aa14"],"value":"aa14"},{"args":["aa11","aa10"],"value":"aa11"},{"args":["aa11","aa11"],"value":"aa10"},{"args":["aa11","aa12"],"value":"aa13"},{"args":["aa11","aa13"],"value":"aa14"},{"args":["aa11","aa14"],"value":"aa12"},{"args":["aa12","aa10"],"value":"aa12"},{"args":["aa12","aa11"],"value":"aa13"},{"args":["aa12","aa12"],"value":"aa14"},{"args":["aa12","aa13"],"value":"aa10"},{"args":["aa12","aa14"],"value":"aa11"},{"args":["aa13","aa10"],"value":"aa13"},{"args":["aa13","aa11"],"value":"aa14"},{"args":["aa13","aa12"],"value":"aa11"},{"args":["aa13","aa13"],"value":"aa12"},{"args":["aa13","aa14"],"value":"aa10"},{"args":["aa14","aa10"],"value":"aa14"},{"args":["aa14","aa11"],"value":"aa12"},{"args":["aa14","aa12"],"value":"aa10"},{"args":["aa14","aa13"],"value":"aa11"},{"args":["aa14","aa14"],"value":"aa13"}]}],"tasks":[{"id":"ae00","variables":[{"id":"af00","sort":"aa00"},{"id":"af01","sort":"aa00"}],"expression":{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af01"}]}}},{"id":"ae01","variables":[],"expression":{"forall":{"var":"af00","sort":"aa00","body":{"forall":{"var":"af01","sort":"aa00","body":{"forall":{"var":"af02","sort":"aa00","body":{"or":[{"not":{"eq":[{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af01"}]}},{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af02"}]}}]}},{"eq":[{"var":"af01"},{"var":"af02"}]}]}}}}}}}},{"id":"ae02","variables":[],"expression":{"forall":{"var":"af00","sort":"aa00","body":{"forall":{"var":"af01","sort":"aa00","body":{"forall":{"var":"af02","sort":"aa00","body":{"or":[{"not":{"eq":[{"op":{"symbol":"ac00","args":[{"var":"af01"},{"var":"af00"}]}},{"op":{"symbol":"ac00","args":[{"var":"af02"},{"var":"af00"}]}}]}},{"eq":[{"var":"af01"},{"var":"af02"}]}]}}}}}}}},{"id":"ae03","variables":[{"id":"af00","sort":"aa00"},{"id":"af01","sort":"aa00"},{"id":"af02","sort":"aa00"}],"expression":{"eq":[{"op":{"symbol":"ac00","args":[{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af01"}]}},{"var":"af02"}]}},{"op":{"symbol":"ac00","args":[{"var":"af00"},{"op":{"symbol":"ac00","args":[{"var":"af01"},{"var":"af02"}]}}]}}]}},{"id":"ae04","variables":[],"expression":{"forall":{"var":"af00","sort":"aa00","body":{"forall":{"var":"af01","sort":"aa00","body":{"forall":{"var":"af02","sort":"aa00","body":{"eq":[{"op":{"symbol":"ac00","args":[{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af01"}]}},{"var":"af02"}]}},{"op":{"symbol":"ac00","args":[{"var":"af00"},{"op":{"symbol":"ac00","args":[{"var":"af01"},{"var":"af02"}]}}]}}]}}}}}}}},{"id":"ae05","variables":[],"expression":{"exists":{"var":"af03","sort":"aa00","body":{"forall":{"var":"af04","sort":"aa00","body":{"and":[{"eq":[{"op":{"symbol":"ac00","args":[{"var":"af03"},{"var":"af04"}]}},{"var":"af04"}]},{"eq":[{"op":{"symbol":"ac00","args":[{"var":"af04"},{"var":"af03"}]}},{"var":"af04"}]}]}}}}}}]},"c5":{"sorts":[{"id":"aa00","elements":["aa10","aa11","aa12","aa13","aa14"]}],"relations":[],"operations":[{"id":"ac00","inputs":["aa00","aa00"],"output":"aa00","table":[{"args":["aa10","aa10"],"value":"aa10"},{"args":["aa10","aa11"],"value":"aa11"},{"args":["aa10","aa12"],"value":"aa12"},{"args":["aa10","aa13"],"value":"aa13"},{"args":["aa10","aa14"],"value":"aa14"},{"args":["aa11","aa10"],"value":"aa11"},{"args":["aa11","aa11"],"value":"aa12"},{"args":["aa11","aa12"],"value":"aa13"},{"args":["aa11","aa13"],"value":"aa14"},{"args":["aa11","aa14"],"value":"aa10"},{"args":["aa12","aa10"],"value":"aa12"},{"args":["aa12","aa11"],"value":"aa13"},{"args":["aa12","aa12"],"value":"aa14"},{"args":["aa12","aa13"],"value":"aa10"},{"args":["aa12","aa14"],"value":"aa11"},{"args":["aa13","aa10"],"value":"aa13"},{"args":["aa13","aa11"],"value":"aa14"},{"args":["aa13","aa12"],"value":"aa10"},{"args":["aa13","aa13"],"value":"aa11"},{"args":["aa13","aa14"],"value":"aa12"},{"args":["aa14","aa10"],"value":"aa14"},{"args":["aa14","aa11"],"value":"aa10"},{"args":["aa14","aa12"],"value":"aa11"},{"args":["aa14","aa13"],"value":"aa12"},{"args":["aa14","aa14"],"value":"aa13"}]}],"tasks":[{"id":"ae00","variables":[{"id":"af00","sort":"aa00"},{"id":"af01","sort":"aa00"}],"expression":{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af01"}]}}},{"id":"ae01","variables":[],"expression":{"forall":{"var":"af00","sort":"aa00","body":{"forall":{"var":"af01","sort":"aa00","body":{"forall":{"var":"af02","sort":"aa00","body":{"or":[{"not":{"eq":[{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af01"}]}},{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af02"}]}}]}},{"eq":[{"var":"af01"},{"var":"af02"}]}]}}}}}}}},{"id":"ae02","variables":[],"expression":{"forall":{"var":"af00","sort":"aa00","body":{"forall":{"var":"af01","sort":"aa00","body":{"forall":{"var":"af02","sort":"aa00","body":{"or":[{"not":{"eq":[{"op":{"symbol":"ac00","args":[{"var":"af01"},{"var":"af00"}]}},{"op":{"symbol":"ac00","args":[{"var":"af02"},{"var":"af00"}]}}]}},{"eq":[{"var":"af01"},{"var":"af02"}]}]}}}}}}}},{"id":"ae03","variables":[{"id":"af00","sort":"aa00"},{"id":"af01","sort":"aa00"},{"id":"af02","sort":"aa00"}],"expression":{"eq":[{"op":{"symbol":"ac00","args":[{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af01"}]}},{"var":"af02"}]}},{"op":{"symbol":"ac00","args":[{"var":"af00"},{"op":{"symbol":"ac00","args":[{"var":"af01"},{"var":"af02"}]}}]}}]}},{"id":"ae04","variables":[],"expression":{"forall":{"var":"af00","sort":"aa00","body":{"forall":{"var":"af01","sort":"aa00","body":{"forall":{"var":"af02","sort":"aa00","body":{"eq":[{"op":{"symbol":"ac00","args":[{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af01"}]}},{"var":"af02"}]}},{"op":{"symbol":"ac00","args":[{"var":"af00"},{"op":{"symbol":"ac00","args":[{"var":"af01"},{"var":"af02"}]}}]}}]}}}}}}}},{"id":"ae05","variables":[],"expression":{"exists":{"var":"af03","sort":"aa00","body":{"forall":{"var":"af04","sort":"aa00","body":{"and":[{"eq":[{"op":{"symbol":"ac00","args":[{"var":"af03"},{"var":"af04"}]}},{"var":"af04"}]},{"eq":[{"op":{"symbol":"ac00","args":[{"var":"af04"},{"var":"af03"}]}},{"var":"af04"}]}]}}}}}}]},"z4":{"sorts":[{"id":"aa00","elements":["aa10","aa11","aa12","aa13"]}],"relations":[],"operations":[{"id":"ac00","inputs":["aa00","aa00"],"output":"aa00","table":[{"args":["aa10","aa10"],"value":"aa10"},{"args":["aa10","aa11"],"value":"aa11"},{"args":["aa10","aa12"],"value":"aa12"},{"args":["aa10","aa13"],"value":"aa13"},{"args":["aa11","aa10"],"value":"aa11"},{"args":["aa11","aa11"],"value":"aa12"},{"args":["aa11","aa12"],"value":"aa13"},{"args":["aa11","aa13"],"value":"aa10"},{"args":["aa12","aa10"],"value":"aa12"},{"args":["aa12","aa11"],"value":"aa13"},{"args":["aa12","aa12"],"value":"aa10"},{"args":["aa12","aa13"],"value":"aa11"},{"args":["aa13","aa10"],"value":"aa13"},{"args":["aa13","aa11"],"value":"aa10"},{"args":["aa13","aa12"],"value":"aa11"},{"args":["aa13","aa13"],"value":"aa12"}]},{"id":"ac01","inputs":["aa00","aa00"],"output":"aa00","table":[{"args":["aa10","aa10"],"value":"aa10"},{"args":["aa10","aa11"],"value":"aa10"},{"args":["aa10","aa12"],"value":"aa10"},{"args":["aa10","aa13"],"value":"aa10"},{"args":["aa11","aa10"],"value":"aa10"},{"args":["aa11","aa11"],"value":"aa11"},{"args":["aa11","aa12"],"value":"aa12"},{"args":["aa11","aa13"],"value":"aa13"},{"args":["aa12","aa10"],"value":"aa10"},{"args":["aa12","aa11"],"value":"aa12"},{"args":["aa12","aa12"],"value":"aa10"},{"args":["aa12","aa13"],"value":"aa12"},{"args":["aa13","aa10"],"value":"aa10"},{"args":["aa13","aa11"],"value":"aa13"},{"args":["aa13","aa12"],"value":"aa12"},{"args":["aa13","aa13"],"value":"aa11"}]}],"tasks":[{"id":"ae00","variables":[{"id":"af00","sort":"aa00"},{"id":"af01","sort":"aa00"}],"expression":{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af01"}]}}},{"id":"ae01","variables":[{"id":"af00","sort":"aa00"},{"id":"af01","sort":"aa00"}],"expression":{"op":{"symbol":"ac01","args":[{"var":"af00"},{"var":"af01"}]}}},{"id":"ae02","variables":[{"id":"af02","sort":"aa00"}],"expression":{"exists":{"var":"af03","sort":"aa00","body":{"and":[{"forall":{"var":"af05","sort":"aa00","body":{"and":[{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af03"},{"var":"af05"}]}},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af05"},{"var":"af03"}]}},{"var":"af03"}]}]}}},{"not":{"eq":[{"var":"af02"},{"var":"af03"}]}},{"exists":{"var":"af04","sort":"aa00","body":{"and":[{"not":{"eq":[{"var":"af04"},{"var":"af03"}]}},{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af02"},{"var":"af04"}]}},{"var":"af03"}]}]}}}]}}}},{"id":"ae03","variables":[{"id":"af02","sort":"aa00"}],"expression":{"exists":{"var":"af03","sort":"aa00","body":{"and":[{"forall":{"var":"af05","sort":"aa00","body":{"and":[{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af03"},{"var":"af05"}]}},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af05"},{"var":"af03"}]}},{"var":"af03"}]}]}}},{"not":{"eq":[{"var":"af02"},{"var":"af03"}]}},{"or":[{"eq":[{"var":"af02"},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af02"},{"var":"af02"}]}},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"var":"af02"},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"var":"af02"},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af03"}]}]}]}}}}]},"z6":{"sorts":[{"id":"aa00","elements":["aa10","aa11","aa12","aa13","aa14","aa15"]}],"relations":[],"operations":[{"id":"ac00","inputs":["aa00","aa00"],"output":"aa00","table":[{"args":["aa10","aa10"],"value":"aa10"},{"args":["aa10","aa11"],"value":"aa11"},{"args":["aa10","aa12"],"value":"aa12"},{"args":["aa10","aa13"],"value":"aa13"},{"args":["aa10","aa14"],"value":"aa14"},{"args":["aa10","aa15"],"value":"aa15"},{"args":["aa11","aa10"],"value":"aa11"},{"args":["aa11","aa11"],"value":"aa12"},{"args":["aa11","aa12"],"value":"aa13"},{"args":["aa11","aa13"],"value":"aa14"},{"args":["aa11","aa14"],"value":"aa15"},{"args":["aa11","aa15"],"value":"aa10"},{"args":["aa12","aa10"],"value":"aa12"},{"args":["aa12","aa11"],"value":"aa13"},{"args":["aa12","aa12"],"value":"aa14"},{"args":["aa12","aa13"],"value":"aa15"},{"args":["aa12","aa14"],"value":"aa10"},{"args":["aa12","aa15"],"value":"aa11"},{"args":["aa13","aa10"],"value":"aa13"},{"args":["aa13","aa11"],"value":"aa14"},{"args":["aa13","aa12"],"value":"aa15"},{"args":["aa13","aa13"],"value":"aa10"},{"args":["aa13","aa14"],"value":"aa11"},{"args":["aa13","aa15"],"value":"aa12"},{"args":["aa14","aa10"],"value":"aa14"},{"args":["aa14","aa11"],"value":"aa15"},{"args":["aa14","aa12"],"value":"aa10"},{"args":["aa14","aa13"],"value":"aa11"},{"args":["aa14","aa14"],"value":"aa12"},{"args":["aa14","aa15"],"value":"aa13"},{"args":["aa15","aa10"],"value":"aa15"},{"args":["aa15","aa11"],"value":"aa10"},{"args":["aa15","aa12"],"value":"aa11"},{"args":["aa15","aa13"],"value":"aa12"},{"args":["aa15","aa14"],"value":"aa13"},{"args":["aa15","aa15"],"value":"aa14"}]},{"id":"ac01","inputs":["aa00","aa00"],"output":"aa00","table":[{"args":["aa10","aa10"],"value":"aa10"},{"args":["aa10","aa11"],"value":"aa10"},{"args":["aa10","aa12"],"value":"aa10"},{"args":["aa10","aa13"],"value":"aa10"},{"args":["aa10","aa14"],"value":"aa10"},{"args":["aa10","aa15"],"value":"aa10"},{"args":["aa11","aa10"],"value":"aa10"},{"args":["aa11","aa11"],"value":"aa11"},{"args":["aa11","aa12"],"value":"aa12"},{"args":["aa11","aa13"],"value":"aa13"},{"args":["aa11","aa14"],"value":"aa14"},{"args":["aa11","aa15"],"value":"aa15"},{"args":["aa12","aa10"],"value":"aa10"},{"args":["aa12","aa11"],"value":"aa12"},{"args":["aa12","aa12"],"value":"aa14"},{"args":["aa12","aa13"],"value":"aa10"},{"args":["aa12","aa14"],"value":"aa12"},{"args":["aa12","aa15"],"value":"aa14"},{"args":["aa13","aa10"],"value":"aa10"},{"args":["aa13","aa11"],"value":"aa13"},{"args":["aa13","aa12"],"value":"aa10"},{"args":["aa13","aa13"],"value":"aa13"},{"args":["aa13","aa14"],"value":"aa10"},{"args":["aa13","aa15"],"value":"aa13"},{"args":["aa14","aa10"],"value":"aa10"},{"args":["aa14","aa11"],"value":"aa14"},{"args":["aa14","aa12"],"value":"aa12"},{"args":["aa14","aa13"],"value":"aa10"},{"args":["aa14","aa14"],"value":"aa14"},{"args":["aa14","aa15"],"value":"aa12"},{"args":["aa15","aa10"],"value":"aa10"},{"args":["aa15","aa11"],"value":"aa15"},{"args":["aa15","aa12"],"value":"aa14"},{"args":["aa15","aa13"],"value":"aa13"},{"args":["aa15","aa14"],"value":"aa12"},{"args":["aa15","aa15"],"value":"aa11"}]}],"tasks":[{"id":"ae00","variables":[{"id":"af00","sort":"aa00"},{"id":"af01","sort":"aa00"}],"expression":{"op":{"symbol":"ac00","args":[{"var":"af00"},{"var":"af01"}]}}},{"id":"ae01","variables":[{"id":"af00","sort":"aa00"},{"id":"af01","sort":"aa00"}],"expression":{"op":{"symbol":"ac01","args":[{"var":"af00"},{"var":"af01"}]}}},{"id":"ae02","variables":[{"id":"af02","sort":"aa00"}],"expression":{"exists":{"var":"af03","sort":"aa00","body":{"and":[{"forall":{"var":"af05","sort":"aa00","body":{"and":[{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af03"},{"var":"af05"}]}},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af05"},{"var":"af03"}]}},{"var":"af03"}]}]}}},{"not":{"eq":[{"var":"af02"},{"var":"af03"}]}},{"exists":{"var":"af04","sort":"aa00","body":{"and":[{"not":{"eq":[{"var":"af04"},{"var":"af03"}]}},{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af02"},{"var":"af04"}]}},{"var":"af03"}]}]}}}]}}}},{"id":"ae03","variables":[{"id":"af02","sort":"aa00"}],"expression":{"exists":{"var":"af03","sort":"aa00","body":{"and":[{"forall":{"var":"af05","sort":"aa00","body":{"and":[{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af03"},{"var":"af05"}]}},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af05"},{"var":"af03"}]}},{"var":"af03"}]}]}}},{"not":{"eq":[{"var":"af02"},{"var":"af03"}]}},{"or":[{"eq":[{"var":"af02"},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"var":"af02"},{"var":"af02"}]}},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"var":"af02"},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"var":"af02"},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"var":"af02"},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af03"}]},{"eq":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"op":{"symbol":"ac01","args":[{"var":"af02"},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af02"}]}},{"var":"af03"}]}]}]}}}}]}}
''')

TETRAHEDRAL_TABLE = (
    (0, 3, 1, 2),
    (2, 1, 3, 0),
    (3, 0, 2, 1),
    (1, 2, 0, 3),
)
LATIN5_NON_SD_TABLE = (
    (0, 2, 1, 4, 3),
    (3, 1, 4, 2, 0),
    (4, 3, 2, 0, 1),
    (1, 4, 0, 3, 2),
    (2, 0, 3, 1, 4),
)


class SchemaError(ValueError):
    """A finite-table input is not well typed."""


def pinned_controls(base_directory=None):
    """Read pinned Q55 inputs locally when available, otherwise use literal copies.

    The optional argument names the directory of the seven input JSON files.
    All parsed values must agree with the exact literals fetched from the pin.
    """
    directory = (Path(base_directory) if base_directory is not None else
                 ((Path(__file__).resolve().parent / "baseline" / "inputs") if (Path(__file__).resolve().parent / "baseline" / "inputs").exists() else (Path(__file__).resolve().parent.parent.parent / "substrate_synthesizer" / "inputs")))
    if not directory.is_dir():
        if base_directory is not None:
            raise FileNotFoundError(directory)
        return copy.deepcopy(PINNED_INPUTS)
    values = {}
    for name, expected in PINNED_INPUTS.items():
        actual = json.loads((directory / (name + ".json")).read_text(encoding="utf-8"))
        if actual != expected:
            raise ValueError("The local pinned baseline input differs: " + name)
        values[name] = actual
    return values


def validate_tables(raw):
    """Check Q55 signature/table syntax; this is not a task type checker."""
    if not isinstance(raw, dict) or set(raw) != {"sorts", "relations", "operations", "tasks"}:
        raise SchemaError("The input must have exactly the four Q55 keys")
    if not isinstance(raw["sorts"], list) or not raw["sorts"]:
        raise SchemaError("A nonempty sorts array is required")
    sorts = {}
    for sort in raw["sorts"]:
        if set(sort) != {"id", "elements"} or not isinstance(sort["id"], str) or not sort["id"]:
            raise SchemaError("Malformed sort")
        elements = sort["elements"]
        if (sort["id"] in sorts or not isinstance(elements, list) or not elements
                or any(not isinstance(x, str) or not x for x in elements)
                or len(set(elements)) != len(elements)):
            raise SchemaError("Invalid sort identifiers or elements")
        sorts[sort["id"]] = set(elements)
    for collection, arity_field, rows_field in (
        ("relations", "sorts", "tuples"), ("operations", "inputs", "table")
    ):
        if not isinstance(raw[collection], list):
            raise SchemaError("Signatures must be arrays")
        symbols = set()
        for symbol in raw[collection]:
            required = {"id", arity_field, rows_field}
            if collection == "operations":
                required.add("output")
            if set(symbol) != required:
                raise SchemaError("Malformed signature entry")
            if not isinstance(symbol["id"], str) or not symbol["id"] or symbol["id"] in symbols:
                raise SchemaError("Invalid symbol identifier")
            symbols.add(symbol["id"])
            if not isinstance(symbol[arity_field], list) or any(s not in sorts for s in symbol[arity_field]):
                raise SchemaError("Unknown argument sort")
            if collection == "operations" and symbol["output"] not in sorts:
                raise SchemaError("Unknown result sort")
            if not isinstance(symbol[rows_field], list):
                raise SchemaError("Rows must be arrays")
            seen = set()
            for row in symbol[rows_field]:
                if collection == "operations":
                    if not isinstance(row, dict) or set(row) != {"args", "value"}:
                        raise SchemaError("Malformed operation row")
                    args = row["args"]
                    if row["value"] not in sorts[symbol["output"]]:
                        raise SchemaError("Operation result has the wrong sort")
                else:
                    args = row
                if (not isinstance(args, list) or len(args) != len(symbol[arity_field])
                        or any(a not in sorts[s] for a, s in zip(args, symbol[arity_field]))):
                    raise SchemaError("Argument tuple has the wrong sort")
                if tuple(args) in seen:
                    raise SchemaError("Repeated argument tuple")
                seen.add(tuple(args))
    if not isinstance(raw["tasks"], list) or not raw["tasks"]:
        raise SchemaError("A nonempty tasks array is required")
    task_ids = set()
    for task in raw["tasks"]:
        if set(task) != {"id", "variables", "expression"} or task["id"] in task_ids:
            raise SchemaError("Malformed or repeated task")
        task_ids.add(task["id"])
    return True


def op_record(raw, symbol):
    matches = [x for x in raw["operations"] if x["id"] == symbol]
    if len(matches) != 1:
        raise ValueError("Expected one operation with the supplied identifier")
    return matches[0]


def operation_dict(raw, symbol):
    return {tuple(r["args"]): r["value"] for r in op_record(raw, symbol)["table"]}


def binary_table(raw, symbol):
    record = op_record(raw, symbol)
    if len(record["inputs"]) != 2 or record["inputs"] != [record["output"]] * 2:
        raise ValueError("Expected a homogeneous binary operation")
    elements = next(s["elements"] for s in raw["sorts"] if s["id"] == record["output"])
    index = {e: i for i, e in enumerate(elements)}
    table = operation_dict(raw, symbol)
    if len(table) != len(elements) ** 2:
        raise ValueError("Expected a total binary operation")
    return tuple(tuple(index[table[a, b]] for b in elements) for a in elements)


def replace_binary_table(raw, symbol, table):
    result = copy.deepcopy(raw)
    record = op_record(result, symbol)
    elements = next(s["elements"] for s in result["sorts"] if s["id"] == record["output"])
    n = len(elements)
    if len(table) != n or any(len(row) != n or any(x not in range(n) for x in row) for row in table):
        raise ValueError("The replacement table has the wrong finite type")
    record["table"] = [
        {"args": [a, b], "value": elements[table[i][j]]}
        for i, a in enumerate(elements) for j, b in enumerate(elements)
    ]
    return result


def transpose(table):
    return tuple(tuple(row) for row in zip(*table))


def hamming_distance(first, second):
    if len(first) != len(second) or any(len(a) != len(b) for a, b in zip(first, second)):
        raise ValueError("Hamming distance requires equal shapes")
    return sum(a != b for row_a, row_b in zip(first, second) for a, b in zip(row_a, row_b))


def table_edits(first, second):
    return [
        {"args": [a, b], "before": first[a][b], "after": second[a][b]}
        for a in range(len(first)) for b in range(len(first[a])) if first[a][b] != second[a][b]
    ]


def first_failure(table, law):
    n = len(table)
    points = range(n)
    if law == "row_bijective":
        for a in points:
            for b, c in itertools.combinations(points, 2):
                if table[a][b] == table[a][c]:
                    return {"args": [a, b, c], "equal_value": table[a][b]}
    elif law == "column_bijective":
        for a in points:
            for b, c in itertools.combinations(points, 2):
                if table[b][a] == table[c][a]:
                    return {"args": [a, b, c], "equal_value": table[b][a]}
    elif law == "idempotent":
        for a in points:
            if table[a][a] != a:
                return {"args": [a], "lhs": table[a][a], "rhs": a}
    elif law == "commutative":
        for a, b in itertools.product(points, repeat=2):
            if table[a][b] != table[b][a]:
                return {"args": [a, b], "lhs": table[a][b], "rhs": table[b][a]}
    elif law == "two_sided_identity":
        if not any(all(table[e][a] == a == table[a][e] for a in points) for e in points):
            return {"excluded_identity_candidates": list(points)}
    elif law in {"left_self_distributive", "right_self_distributive", "associative"}:
        for a, b, c in itertools.product(points, repeat=3):
            if law == "left_self_distributive":
                lhs, rhs = table[a][table[b][c]], table[table[a][b]][table[a][c]]
            elif law == "right_self_distributive":
                lhs, rhs = table[table[a][b]][c], table[table[a][c]][table[b][c]]
            else:
                lhs, rhs = table[table[a][b]][c], table[a][table[b][c]]
            if lhs != rhs:
                return {"args": [a, b, c], "lhs": lhs, "rhs": rhs}
    else:
        raise ValueError("Unknown law: " + law)
    return None


BINARY_LAWS = (
    "row_bijective", "column_bijective", "idempotent",
    "left_self_distributive", "right_self_distributive",
    "associative", "commutative", "two_sided_identity",
)


def law_profile(table):
    n = len(table)
    if not n or any(len(row) != n or any(x not in range(n) for x in row) for row in table):
        raise ValueError("Expected a nonempty total homogeneous table on range(n)")
    return {law: first_failure(table, law) is None for law in BINARY_LAWS}


def failure_witnesses(table):
    return {law: witness for law in BINARY_LAWS if (witness := first_failure(table, law)) is not None}


def is_left_self_distributive(table):
    n = len(table)
    return all(
        table[a][table[b][c]] == table[table[a][b]][table[a][c]]
        for a in range(n) for b in range(n) for c in range(n)
    )


def gf4_multiply(first, second):
    """Polynomial-bit multiplication modulo x^2+x+1, for the four values 0..3."""
    if first not in range(4) or second not in range(4):
        raise ValueError("GF(4) polynomial bits must be 0, 1, 2, or 3")
    result = 0
    while second:
        if second & 1:
            result ^= first
        second >>= 1
        first <<= 1
        if first & 4:
            first ^= 7
    return result


@lru_cache(maxsize=1)
def enumerate_racks4():
    """Exhaust all 24^4 labelled row-permutation tables, with no isomorphism pruning."""
    target = TETRAHEDRAL_TABLE
    transposed_target = transpose(target)
    permutations = tuple(itertools.permutations(range(4)))
    counts = Counter()
    left_histogram, right_histogram = Counter(), Counter()
    left_minimum, right_minimum = 17, 17
    nearest_left, nearest_right, idempotent_latin = [], [], []
    for table in itertools.product(permutations, repeat=4):
        counts["row_permutation_tables"] += 1
        idempotent = all(table[a][a] == a for a in range(4))
        latin = all(len({table[a][b] for a in range(4)}) == 4 for b in range(4))
        if latin:
            counts["latin_tables"] += 1
            if idempotent:
                idempotent_latin.append(table)
        self_distributive = is_left_self_distributive(table)
        if latin and idempotent and not self_distributive:
            counts["idempotent_latin_non_self_distributive"] += 1
        if not self_distributive:
            continue
        counts["left_racks"] += 1
        if idempotent:
            counts["left_quandles"] += 1
            continue
        counts["nonquandle_left_racks"] += 1
        if latin:
            counts["nonquandle_latin_left_racks"] += 1
        distance = hamming_distance(table, target)
        left_histogram[distance] += 1
        if distance < left_minimum:
            left_minimum, nearest_left = distance, [table]
        elif distance == left_minimum:
            nearest_left.append(table)
        distance = hamming_distance(table, transposed_target)
        right_histogram[distance] += 1
        right_table = transpose(table)
        if distance < right_minimum:
            right_minimum, nearest_right = distance, [right_table]
        elif distance == right_minimum:
            nearest_right.append(right_table)
    for name in ("idempotent_latin_non_self_distributive", "nonquandle_latin_left_racks"):
        counts.setdefault(name, 0)
    nearest_left.sort()
    nearest_right.sort()
    return {
        "universe": "All labelled 4 by 4 tables whose rows are permutations of range(4)",
        "universe_size": 24 ** 4,
        "counts": dict(sorted(counts.items())),
        "idempotent_latin_tables": idempotent_latin,
        "left": {
            "minimum_hamming_distance": left_minimum,
            "minimizers": nearest_left,
            "distance_histogram": [[d, left_histogram[d]] for d in sorted(left_histogram)],
            "edits_for_first_minimizer": table_edits(target, nearest_left[0]),
        },
        "right": {
            "minimum_hamming_distance": right_minimum,
            "minimizers": nearest_right,
            "distance_histogram": [[d, right_histogram[d]] for d in sorted(right_histogram)],
            "edits_for_first_minimizer": table_edits(target, nearest_right[0]),
        },
    }


def idempotent_latin_tables(n):
    """Enumerate Latin tables with fixed diagonal by an exact backtracking search."""
    permutations = tuple(itertools.permutations(range(n)))
    candidate_rows = tuple(tuple(row for row in permutations if row[i] == i) for i in range(n))

    def visit(rows, used):
        i = len(rows)
        if i == n:
            yield tuple(rows)
            return
        for row in candidate_rows[i]:
            if any(row[j] in used[j] for j in range(n)):
                continue
            next_used = tuple(used[j] | {row[j]} for j in range(n))
            yield from visit(rows + [row], next_used)

    yield from visit([], tuple(frozenset() for _ in range(n)))


def single_entry_quandle_certificate():
    base_profile = law_profile(TETRAHEDRAL_TABLE)
    baseline_true = {law for law, holds in base_profile.items() if holds}
    profiles = Counter()
    edits = []
    for a, b, value in itertools.product(range(4), repeat=3):
        if value == TETRAHEDRAL_TABLE[a][b]:
            continue
        table = [list(row) for row in TETRAHEDRAL_TABLE]
        table[a][b] = value
        profile = law_profile(table)
        destroyed = tuple(sorted(law for law in baseline_true if not profile[law]))
        profiles[destroyed] += 1
        edits.append({
            "args": [a, b], "before": TETRAHEDRAL_TABLE[a][b], "after": value,
            "destroyed_previously_true_laws": list(destroyed),
            "profile": profile, "first_failure_witnesses": failure_witnesses(table),
        })
    return {
        "edit_count": len(edits),
        "baseline_profile": base_profile,
        "profiles": [{"destroyed_previously_true_laws": list(p), "count": profiles[p]}
                     for p in sorted(profiles)],
        "edits": edits,
    }


def var(name):
    return {"var": name}


def const(sort, element):
    return {"const": {"sort": sort, "element": element}}


def app(symbol, *args):
    return {"op": {"symbol": symbol, "args": list(args)}}


def equal(first, second):
    return {"eq": [first, second]}


def exists(variable, sort, body):
    return {"exists": {"var": variable, "sort": sort, "body": body}}


def task(identifier, declarations, expression):
    return {"id": identifier, "variables": [{"id": x, "sort": s} for x, s in declarations],
            "expression": expression}


def homogeneous_binary_input(table):
    """A generic Q55-schema input with explicit tasks for both SD conventions."""
    n = len(table)
    law_profile(table)
    elements = ["x" + str(i) for i in range(n)]
    a, b, c = var("v0"), var("v1"), var("v2")
    multiply = lambda x, y: app("r2", x, y)
    declarations = [("v0", "k8"), ("v1", "k8"), ("v2", "k8")]
    row_cancel = {"or": [{"not": equal(multiply(a, b), multiply(a, c))}, equal(b, c)]}
    column_cancel = {"or": [{"not": equal(multiply(b, a), multiply(c, a))}, equal(b, c)]}
    identity = exists("v3", "k8", {"forall": {"var": "v0", "sort": "k8", "body": {
        "and": [equal(multiply(var("v3"), a), a), equal(multiply(a, var("v3")), a)]}}})
    return {
        "sorts": [{"id": "k8", "elements": elements}], "relations": [],
        "operations": [{"id": "r2", "inputs": ["k8", "k8"], "output": "k8",
                        "table": [{"args": [elements[i], elements[j]], "value": elements[table[i][j]]}
                                  for i in range(n) for j in range(n)]}],
        "tasks": [
            task("t0", declarations[:2], multiply(a, b)),
            task("t1", declarations[:1], equal(multiply(a, a), a)),
            task("t2", declarations, row_cancel),
            task("t3", declarations, column_cancel),
            task("t4", declarations,
                 equal(multiply(a, multiply(b, c)), multiply(multiply(a, b), multiply(a, c)))),
            task("t5", declarations,
                 equal(multiply(multiply(a, b), c), multiply(multiply(a, c), multiply(b, c)))),
            task("t6", declarations, equal(multiply(multiply(a, b), c), multiply(a, multiply(b, c)))),
            task("t7", declarations[:2], equal(multiply(a, b), multiply(b, a))),
            task("t8", [], identity),
        ],
    }


@dataclass(frozen=True)
class Arrow:
    identifier: str
    source: str
    target: str
    values: tuple


def category_from_maps(objects, arrows, object_sort="s7", arrow_sort="s9",
                       source_symbol="r0", target_symbol="r1", identity_symbol="r2",
                       composition_symbol="r3"):
    """Generate comp(g,f)=g after f from a composition-closed finite map list."""
    sizes = dict(objects)
    if len(sizes) != len(objects) or any(n < 1 for n in sizes.values()):
        raise ValueError("Object indices must specify distinct nonempty finite sets")
    if len({a.identifier for a in arrows}) != len(arrows):
        raise ValueError("Arrow identifiers must be distinct")
    maps = {}
    for arrow in arrows:
        if arrow.source not in sizes or arrow.target not in sizes:
            raise ValueError("Arrow endpoint is not an object index")
        if (len(arrow.values) != sizes[arrow.source]
                or any(x not in range(sizes[arrow.target]) for x in arrow.values)):
            raise ValueError("Arrow values do not define a total typed finite map")
        key = (arrow.source, arrow.target, arrow.values)
        if key in maps:
            raise ValueError("This concrete-map category requires extensional arrow equality")
        maps[key] = arrow.identifier
    identity = {}
    for obj, n in objects:
        key = (obj, obj, tuple(range(n)))
        if key not in maps:
            raise ValueError("The identity finite map is missing")
        identity[obj] = maps[key]
    composition = []
    for after, before in itertools.product(arrows, repeat=2):
        if after.source != before.target:
            continue
        values = tuple(after.values[x] for x in before.values)
        key = (before.source, after.target, values)
        if key not in maps:
            raise ValueError("The supplied arrow list is not closed under composition")
        composition.append({"args": [after.identifier, before.identifier], "value": maps[key]})
    raw = {
        "sorts": [
            {"id": object_sort, "elements": [o for o, _ in objects]},
            {"id": arrow_sort, "elements": [a.identifier for a in arrows]},
        ],
        "relations": [],
        "operations": [
            {"id": source_symbol, "inputs": [arrow_sort], "output": object_sort,
             "table": [{"args": [a.identifier], "value": a.source} for a in arrows]},
            {"id": target_symbol, "inputs": [arrow_sort], "output": object_sort,
             "table": [{"args": [a.identifier], "value": a.target} for a in arrows]},
            {"id": identity_symbol, "inputs": [object_sort], "output": arrow_sort,
             "table": [{"args": [o], "value": identity[o]} for o, _ in objects]},
            {"id": composition_symbol, "inputs": [arrow_sort, arrow_sort], "output": arrow_sort,
             "table": composition},
        ],
        "tasks": [],
    }
    a, b, c = var("x0"), var("x1"), var("x2")
    source = lambda x: app(source_symbol, x)
    target = lambda x: app(target_symbol, x)
    unit = lambda x: app(identity_symbol, x)
    comp = lambda x, y: app(composition_symbol, x, y)
    defined = exists("x3", arrow_sort, equal(comp(a, b), var("x3")))
    raw["tasks"] = [
        task("t00", [("x0", arrow_sort), ("x1", arrow_sort)], comp(a, b)),
        task("t01", [("x0", arrow_sort)], source(a)),
        task("t02", [("x0", arrow_sort)], target(a)),
        task("t03", [("x0", object_sort)], unit(a)),
        task("t04", [("x0", arrow_sort), ("x1", arrow_sort)],
             equal(defined, equal(source(a), target(b)))),
        task("t05", [("x0", arrow_sort)], equal(comp(unit(target(a)), a), a)),
        task("t06", [("x0", arrow_sort)], equal(comp(a, unit(source(a))), a)),
        task("t07", [("x0", arrow_sort), ("x1", arrow_sort), ("x2", arrow_sort)],
             equal(comp(comp(a, b), c), comp(a, comp(b, c)))),
    ]
    validate_tables(raw)
    return raw


def independently_generated_split_retraction():
    objects = (("u6", 2), ("k2", 1))
    arrows = (
        Arrow("r8", "u6", "u6", (0, 1)),
        Arrow("c5", "k2", "k2", (0,)),
        Arrow("j1", "k2", "u6", (0,)),
        Arrow("w4", "u6", "k2", (0, 0)),
        Arrow("n9", "u6", "u6", (0, 0)),
    )
    return category_from_maps(objects, arrows, "q7", "v3", "d8", "m6", "n4", "p2")


def three_object_category(parallel=True, switched=False):
    """The v5 triangle commutes unless switched; parallel v6 gives the other answer."""
    if switched and not parallel:
        raise ValueError("A switched result needs the second parallel arrow")
    objects = (("u0", 1), ("u1", 1), ("u2", 2))
    arrows = [
        Arrow("v0", "u0", "u0", (0,)),
        Arrow("v1", "u1", "u1", (0,)),
        Arrow("v2", "u2", "u2", (0, 1)),
        Arrow("v3", "u0", "u1", (0,)),
        Arrow("v4", "u1", "u2", (1 if switched else 0,)),
        Arrow("v5", "u0", "u2", (0,)),
    ]
    if parallel:
        arrows.append(Arrow("v6", "u0", "u2", (1,)))
    raw = category_from_maps(objects, arrows)
    composite = app("r3", const("s9", "v4"), const("s9", "v3"))
    raw["tasks"].append(task("t08", [], equal(composite, const("s9", "v5"))))
    if parallel:
        raw["tasks"].append(task("t09", [], equal(composite, const("s9", "v6"))))
    return raw


def category_profile(raw, composition, source, target, identity):
    """Report both categorical chain associativity and strict partial associativity."""
    validate_tables(raw)
    comp_record = op_record(raw, composition)
    arrow_sort = comp_record["output"]
    object_sort = op_record(raw, source)["output"]
    arrows = next(s["elements"] for s in raw["sorts"] if s["id"] == arrow_sort)
    objects = next(s["elements"] for s in raw["sorts"] if s["id"] == object_sort)
    multiplication = operation_dict(raw, composition)
    src = {a[0]: b for a, b in operation_dict(raw, source).items()}
    tgt = {a[0]: b for a, b in operation_dict(raw, target).items()}
    ids = {a[0]: b for a, b in operation_dict(raw, identity).items()}
    unary_total = set(src) == set(tgt) == set(arrows) and set(ids) == set(objects)
    if not unary_total:
        raise ValueError("Category profiling requires total endpoint and identity maps")
    failures = {
        "domain_exact": [],
        "endpoint_typed": [],
        "identity_endpoints": [],
        "left_identity": [],
        "right_identity": [],
        "associative_on_endpoint_chains": [],
        "associative_as_partial_operation": [],
    }

    def compose(after, before):
        if after is None or before is None:
            return None
        return multiplication.get((after, before))

    for after, before in itertools.product(arrows, repeat=2):
        actual = (after, before) in multiplication
        expected = src[after] == tgt[before]
        if actual != expected:
            failures["domain_exact"].append({"args": [after, before], "defined": actual,
                                             "endpoints_match": expected})
        if actual:
            value = multiplication[after, before]
            if src[value] != src[before] or tgt[value] != tgt[after]:
                failures["endpoint_typed"].append({"args": [after, before], "value": value})
    for obj in objects:
        if src[ids[obj]] != obj or tgt[ids[obj]] != obj:
            failures["identity_endpoints"].append({"object": obj, "value": ids[obj]})
    for arrow in arrows:
        if compose(ids[tgt[arrow]], arrow) != arrow:
            failures["left_identity"].append({"arrow": arrow})
        if compose(arrow, ids[src[arrow]]) != arrow:
            failures["right_identity"].append({"arrow": arrow})
    for after, middle, before in itertools.product(arrows, repeat=3):
        lhs = compose(compose(after, middle), before)
        rhs = compose(after, compose(middle, before))
        witness = {"args": [after, middle, before], "lhs": lhs, "rhs": rhs}
        if lhs != rhs:
            failures["associative_as_partial_operation"].append(witness)
        if src[after] == tgt[middle] and src[middle] == tgt[before]:
            if lhs is None or rhs is None or lhs != rhs:
                failures["associative_on_endpoint_chains"].append(witness)
    return {
        "convention": "composition(after,before) = after composed with before",
        "objects": len(objects), "arrows": len(arrows), "defined_pairs": len(multiplication),
        "laws": {law: not rows for law, rows in failures.items()},
        "failure_counts": {law: len(rows) for law, rows in failures.items()},
        "first_failures": {law: rows[0] for law, rows in failures.items() if rows},
    }


def replace_entry(raw, symbol, args, value):
    result = copy.deepcopy(raw)
    rows = op_record(result, symbol)["table"]
    matches = [row for row in rows if row["args"] == list(args)]
    if len(matches) != 1 or matches[0]["value"] == value:
        raise ValueError("Expected an existing row and a distinct replacement value")
    matches[0]["value"] = value
    return result


def add_entry(raw, symbol, args, value):
    result = copy.deepcopy(raw)
    record = op_record(result, symbol)
    if any(row["args"] == list(args) for row in record["table"]):
        raise ValueError("Cannot insert an already defined argument tuple")
    record["table"].append({"args": list(args), "value": value})
    return result


def remove_entry(raw, symbol, args):
    result = copy.deepcopy(raw)
    record = op_record(result, symbol)
    rows = [row for row in record["table"] if row["args"] != list(args)]
    if len(rows) != len(record["table"]) - 1:
        raise ValueError("Expected exactly one row to remove")
    record["table"] = rows
    return result


def operation_entry_edits(before, after):
    first = {s["id"]: {tuple(r["args"]): r["value"] for r in s["table"]} for s in before["operations"]}
    second = {s["id"]: {tuple(r["args"]): r["value"] for r in s["table"]} for s in after["operations"]}
    if set(first) != set(second):
        raise ValueError("Operation symbols differ")
    changes = []
    for symbol in sorted(first):
        for args in sorted(set(first[symbol]) | set(second[symbol])):
            old, new = first[symbol].get(args), second[symbol].get(args)
            if old != new:
                changes.append({"symbol": symbol, "args": list(args), "before": old, "after": new})
    return changes


def additional_controls(base_directory=None):
    baseline = pinned_controls(base_directory)
    category = baseline["transfer_05"]
    quandle = baseline["transfer_06"]
    enumeration = enumerate_racks4()
    two_edit = [list(row) for row in TETRAHEDRAL_TABLE]
    two_edit[0][1], two_edit[0][2] = two_edit[0][2], two_edit[0][1]
    controls = {
        "category3_parallel": three_object_category(),
        "category3_thin": three_object_category(parallel=False),
        "category3_switched": three_object_category(switched=True),
        "rack4_left_minimal": replace_binary_table(quandle, "r2", enumeration["left"]["minimizers"][0]),
        "rack4_right_minimal": replace_binary_table(quandle, "r2", enumeration["right"]["minimizers"][0]),
        "tetra_idempotence_edit": replace_entry(quandle, "r2", ["w8", "w8"], "q2"),
        "tetra_sd_edit": replace_entry(quandle, "r2", ["w8", "q2"], "w8"),
        "tetra_cancellation_edit": replace_entry(quandle, "r2", ["q2", "w8"], "q2"),
        "tetra_row_swap": replace_binary_table(quandle, "r2", two_edit),
        "latin5_non_sd": homogeneous_binary_input(LATIN5_NON_SD_TABLE),
        "category_domain_add": add_entry(category, "p2", ["c5", "r8"], "w4"),
        "category_domain_remove": remove_entry(category, "p2", ["w4", "j1"]),
        "category_endpoint_edit": replace_entry(category, "p2", ["c5", "c5"], "r8"),
        "category_source_edit": replace_entry(category, "d8", ["j1"], "u6"),
        "category_identity_edit": replace_entry(category, "n4", ["u6"], "n9"),
        "category_associativity_edit": replace_entry(category, "p2", ["n9", "n9"], "r8"),
        "loop5_cancellation_edit": replace_entry(baseline["loop5"], "ac00", ["aa11", "aa11"], "aa11"),
    }
    for raw in controls.values():
        validate_tables(raw)
    return controls


def invalid_controls(base_directory=None):
    """A schema-invalid sort edit must be rejected before any synthesis ledger."""
    return {
        "category_wrong_output_sort":
            replace_entry(pinned_controls(base_directory)["transfer_05"], "p2", ["c5", "c5"], "k2")
    }


def all_controls(base_directory=None):
    controls = pinned_controls(base_directory)
    controls.update(additional_controls(base_directory))
    return controls


def restricted_growth_partitions(n):
    """Each partition of range(n), exactly once, as canonical block indices."""
    if n < 1:
        raise ValueError("A nonempty finite set is required")

    def visit(prefix, largest):
        if len(prefix) == n:
            yield tuple(prefix)
        else:
            for label in range(largest + 2):
                yield from visit(prefix + [label], max(largest, label))

    yield from visit([0], 0)


def is_congruence(partition, tables):
    for table in tables:
        values = {}
        for a, b in itertools.product(range(len(partition)), repeat=2):
            key = (partition[a], partition[b])
            output = partition[table[a][b]]
            if key in values and values[key] != output:
                return False
            values[key] = output
    return True


def quotient_table(partition, table):
    if not is_congruence(partition, [table]):
        raise ValueError("The partition is not a congruence")
    representatives = {label: partition.index(label) for label in set(partition)}
    return [
        [partition[table[representatives[a]][representatives[b]]] for b in range(len(representatives))]
        for a in range(len(representatives))
    ]


def ring_decompositions(modulus):
    tables = (
        tuple(tuple((a + b) % modulus for b in range(modulus)) for a in range(modulus)),
        tuple(tuple((a * b) % modulus for b in range(modulus)) for a in range(modulus)),
    )
    congruences = [
        partition for partition in restricted_growth_partitions(modulus)
        if is_congruence(partition, tables)
    ]
    proper = [p for p in congruences if 1 < len(set(p)) < modulus]
    products = []
    for first, second in itertools.combinations(proper, 2):
        coordinates = [(first[x], second[x]) for x in range(modulus)]
        if len(set(first)) * len(set(second)) == modulus and len(set(coordinates)) == modulus:
            products.append({"first_partition": first, "second_partition": second,
                             "coordinates": coordinates})
    return {
        "congruences": congruences,
        "proper_nontrivial_congruences": proper,
        "nontrivial_product_decompositions": products,
        "square_zero_nonzero_elements": [a for a in range(1, modulus) if a * a % modulus == 0],
        "nilpotent_nonzero_elements": [
            a for a in range(1, modulus) if any(pow(a, k, modulus) == 0 for k in range(1, modulus + 1))
        ],
        "additive_orders": [
            next(k for k in range(1, modulus + 1) if k * a % modulus == 0)
            for a in range(modulus)
        ],
    }


def circle_topology_certificate():
    raw = PINNED_INPUTS["circle"]
    point_sort, open_sort = raw["relations"][0]["sorts"]
    points = next(s["elements"] for s in raw["sorts"] if s["id"] == point_sort)
    opens = next(s["elements"] for s in raw["sorts"] if s["id"] == open_sort)
    relation = {tuple(pair) for pair in raw["relations"][0]["tuples"]}
    open_sets = [frozenset(i for i, p in enumerate(points) if (p, o) in relation) for o in opens]
    neighborhoods = [frozenset(j for j, o in enumerate(opens) if (p, o) in relation) for p in points]
    specialization = {(a, b) for a, b in itertools.product(range(4), repeat=2)
                      if neighborhoods[a] <= neighborhoods[b]}
    covers = sorted((a, b) for a, b in specialization if a != b and not any(
        c not in (a, b) and (a, c) in specialization and (c, b) in specialization for c in range(4)
    ))
    powerset = [frozenset(i for i in range(4) if mask & (1 << i)) for mask in range(16)]
    upper_sets = [u for u in powerset if all(a not in u or b in u for a, b in specialization)]
    full = frozenset(range(4))
    topology = (frozenset() in open_sets and full in open_sets
                and all(a | b in open_sets and a & b in open_sets for a, b in itertools.product(open_sets, repeat=2)))
    connected = {0}
    while True:
        updated = connected | {b for a, b in covers if a in connected} | {a for a, b in covers if b in connected}
        if updated == connected:
            break
        connected = updated
    no_chains_of_length_three = not any(
        a != b and b != c and a != c and (a, b) in specialization and (b, c) in specialization
        for a, b, c in itertools.product(range(4), repeat=3)
    )
    return {
        "open_sets": [sorted(u) for u in open_sets],
        "is_topology": topology,
        "specialization": [list(pair) for pair in sorted(specialization)],
        "hasse_covers": [list(pair) for pair in covers],
        "opens_equal_all_upper_sets": set(open_sets) == set(upper_sets),
        "order_complex_vertices": 4,
        "order_complex_edges": len(covers),
        "order_complex_connected": len(connected) == 4,
        "order_complex_has_no_higher_simplices": no_chains_of_length_three,
        "order_complex_first_betti_number": len(covers) - 4 + 1 if len(connected) == 4 else None,
    }


def mathematical_part(raw):
    """A named-table normal form only for equality with the pinned source."""
    return {
        "sorts": sorted((s["id"], tuple(sorted(s["elements"]))) for s in raw["sorts"]),
        "relations": sorted((r["id"], tuple(r["sorts"]), tuple(sorted(tuple(t) for t in r["tuples"])))
                            for r in raw["relations"]),
        "operations": sorted((o["id"], tuple(o["inputs"]), o["output"],
                              tuple(sorted((tuple(r["args"]), r["value"]) for r in o["table"])))
                             for o in raw["operations"]),
    }


def report():
    controls = all_controls()
    category_names = ("transfer_05", "category_domain_add", "category_domain_remove",
                      "category_endpoint_edit", "category_source_edit", "category_identity_edit",
                      "category_associativity_edit")
    binary_names = ("transfer_06", "rack4_left_minimal", "rack4_right_minimal",
                    "tetra_idempotence_edit", "tetra_sd_edit", "tetra_cancellation_edit", "tetra_row_swap",
                    "latin5_non_sd")
    mutation_names = ("tetra_idempotence_edit", "tetra_sd_edit", "tetra_cancellation_edit",
                      "category_domain_add", "category_domain_remove", "category_endpoint_edit",
                      "category_source_edit", "category_identity_edit", "category_associativity_edit",
                      "loop5_cancellation_edit")
    bases = {name: ("transfer_06" if name.startswith("tetra_") else
                    "loop5" if name.startswith("loop5_") else "transfer_05") for name in mutation_names}
    latin5 = list(idempotent_latin_tables(5))
    return {
        "source_commit": PINNED_COMMIT,
        "pinned_blob_sha1": PINNED_BLOB_SHA1,
        "valid_control_count": len(controls),
        "valid_control_names": list(controls),
        "invalid_control_names": list(invalid_controls()),
        "split_retraction_matches_pinned_mathematical_tables":
            mathematical_part(independently_generated_split_retraction()) == mathematical_part(controls["transfer_05"]),
        "category_profiles": {
            **{name: category_profile(controls[name], "p2", "d8", "m6", "n4") for name in category_names},
            **{name: category_profile(controls[name], "r3", "r0", "r1", "r2")
               for name in ("category3_parallel", "category3_thin", "category3_switched")},
        },
        "binary_profiles": {
            **{name: {"table": binary_table(controls[name], "r2"),
                      "laws": law_profile(binary_table(controls[name], "r2")),
                      "first_failures": failure_witnesses(binary_table(controls[name], "r2"))}
               for name in binary_names},
            **{name: {"table": binary_table(controls[name], "ac00"),
                      "laws": law_profile(binary_table(controls[name], "ac00")),
                      "first_failures": failure_witnesses(binary_table(controls[name], "ac00"))}
               for name in ("loop5", "c5", "loop5_cancellation_edit")},
        },
        "single_entry_mutations": {
            name: {"base": bases[name], "edits": operation_entry_edits(controls[bases[name]], controls[name])}
            for name in mutation_names
        },
        "rack_minimality": enumerate_racks4(),
        "all_single_entry_quandle_edits": single_entry_quandle_certificate(),
        "latin5_countercode": {
            "table": LATIN5_NON_SD_TABLE,
            "profile": law_profile(LATIN5_NON_SD_TABLE),
            "first_failures": failure_witnesses(LATIN5_NON_SD_TABLE),
            "enumeration_count": len(latin5),
            "left_self_distributive_count": sum(is_left_self_distributive(t) for t in latin5),
            "explicit_table_enumerated": LATIN5_NON_SD_TABLE in latin5,
        },
        "ring_controls": {"z6": ring_decompositions(6), "z4": ring_decompositions(4)},
        "circle": circle_topology_certificate(),
        "blind_transfer_selected": False,
    }


def self_test():
    controls = all_controls()
    for raw in controls.values():
        assert validate_tables(raw)
    for raw in invalid_controls().values():
        try:
            validate_tables(raw)
        except SchemaError:
            pass
        else:
            raise AssertionError("A wrong-sort output was not rejected")
    assert mathematical_part(independently_generated_split_retraction()) == mathematical_part(controls["transfer_05"])
    assert binary_table(controls["transfer_06"], "r2") == TETRAHEDRAL_TABLE
    assert tuple(tuple(gf4_multiply(2, a) ^ gf4_multiply(3, b) for b in range(4))
                 for a in range(4)) == TETRAHEDRAL_TABLE
    split = category_profile(controls["transfer_05"], "p2", "d8", "m6", "n4")
    assert split["defined_pairs"] == 13 and all(split["laws"].values())
    expected_category_failures = {
        "category_domain_add": {"domain_exact", "associative_as_partial_operation"},
        "category_domain_remove": {"domain_exact", "associative_on_endpoint_chains", "associative_as_partial_operation"},
        "category_endpoint_edit": {"endpoint_typed", "left_identity", "right_identity",
                                   "associative_on_endpoint_chains", "associative_as_partial_operation"},
        "category_source_edit": {"domain_exact", "endpoint_typed", "right_identity", "associative_on_endpoint_chains"},
        "category_identity_edit": {"left_identity", "right_identity"},
        "category_associativity_edit": {"associative_on_endpoint_chains", "associative_as_partial_operation"},
    }
    for name, expected in expected_category_failures.items():
        profile = category_profile(controls[name], "p2", "d8", "m6", "n4")
        assert {law for law, holds in profile["laws"].items() if not holds} == expected
    for name, arrow_count, pair_count in (("category3_parallel", 7, 12),
                                         ("category3_thin", 6, 10),
                                         ("category3_switched", 7, 12)):
        profile = category_profile(controls[name], "r3", "r0", "r1", "r2")
        assert profile["arrows"] == arrow_count and profile["defined_pairs"] == pair_count
        assert all(profile["laws"].values())
    parallel = operation_dict(controls["category3_parallel"], "r3")
    switched = operation_dict(controls["category3_switched"], "r3")
    assert parallel["v4", "v3"] == "v5"
    assert switched["v4", "v3"] == "v6"
    assert len(operation_entry_edits(controls["category3_parallel"], controls["category3_switched"])) == 1
    enumeration = enumerate_racks4()
    counts = enumeration["counts"]
    assert counts["row_permutation_tables"] == 331776
    assert counts["latin_tables"] == 576
    assert counts["left_racks"] == 114 and counts["left_quandles"] == 36
    assert counts["nonquandle_left_racks"] == 78
    assert counts["nonquandle_latin_left_racks"] == 0
    assert len(enumeration["idempotent_latin_tables"]) == 2
    assert counts["idempotent_latin_non_self_distributive"] == 0
    for side in ("left", "right"):
        assert enumeration[side]["minimum_hamming_distance"] == 9
        assert len(enumeration[side]["minimizers"]) == 4
        table = enumeration[side]["minimizers"][0]
        assert hamming_distance(TETRAHEDRAL_TABLE, table) == 9
        profile = law_profile(table)
        assert not profile["idempotent"] and profile[side + "_self_distributive"]
        assert profile["row_bijective" if side == "left" else "column_bijective"]
    one_entry = single_entry_quandle_certificate()
    assert one_entry["edit_count"] == 48
    for mutation in one_entry["edits"]:
        assert not mutation["profile"]["row_bijective"]
        assert not mutation["profile"]["column_bijective"]
        assert not mutation["profile"]["left_self_distributive"]
        assert not mutation["profile"]["right_self_distributive"]
        assert mutation["profile"]["idempotent"] == (mutation["args"][0] != mutation["args"][1])
    latin5 = list(idempotent_latin_tables(5))
    assert len(latin5) == 48 and sum(is_left_self_distributive(t) for t in latin5) == 18
    assert LATIN5_NON_SD_TABLE in latin5
    profile = law_profile(LATIN5_NON_SD_TABLE)
    assert profile["row_bijective"] and profile["column_bijective"] and profile["idempotent"]
    assert not profile["left_self_distributive"]
    for name in ("z4", "z6"):
        modulus = int(name[1:])
        assert binary_table(controls[name], "ac00") == tuple(tuple((a+b) % modulus for b in range(modulus)) for a in range(modulus))
        assert binary_table(controls[name], "ac01") == tuple(tuple((a*b) % modulus for b in range(modulus)) for a in range(modulus))
    z6, z4 = ring_decompositions(6), ring_decompositions(4)
    assert len(z6["proper_nontrivial_congruences"]) == 2
    assert len(z6["nontrivial_product_decompositions"]) == 1
    assert z6["nilpotent_nonzero_elements"] == []
    assert len(z4["proper_nontrivial_congruences"]) == 1
    assert z4["nontrivial_product_decompositions"] == []
    assert z4["nilpotent_nonzero_elements"] == [2]
    circle = circle_topology_certificate()
    assert circle["is_topology"] and circle["opens_equal_all_upper_sets"]
    assert circle["hasse_covers"] == [[0, 2], [0, 3], [1, 2], [1, 3]]
    assert circle["order_complex_first_betti_number"] == 1
    loop, group = binary_table(controls["loop5"], "ac00"), binary_table(controls["c5"], "ac00")
    loop_profile, group_profile = law_profile(loop), law_profile(group)
    assert loop_profile["row_bijective"] and loop_profile["column_bijective"] and loop_profile["two_sided_identity"]
    assert not loop_profile["associative"]
    assert group_profile["associative"]
    result = report()
    assert all(len(row["edits"]) == 1 for row in result["single_entry_mutations"].values())
    return {
        "passed": True,
        "valid_controls": len(controls),
        "schema_invalid_controls_rejected": len(invalid_controls()),
        "row_permutation_tables_exhausted": counts["row_permutation_tables"],
        "minimum_nonquandle_rack_distance_left": enumeration["left"]["minimum_hamming_distance"],
        "minimum_nonquandle_rack_distance_right": enumeration["right"]["minimum_hamming_distance"],
        "all_48_single_entry_quandle_edits_checked": True,
        "blind_transfer_selected": False,
    }


def canonical_json(value):
    return json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def write_controls(directory):
    destination = Path(directory)
    destination.mkdir(parents=True, exist_ok=True)
    valid, invalid = all_controls(), invalid_controls()
    manifest = {"valid": {}, "invalid": {}, "source_commit": PINNED_COMMIT}
    for status, inputs in (("valid", valid), ("invalid", invalid)):
        parent = destination if status == "valid" else destination / "invalid"
        parent.mkdir(parents=True, exist_ok=True)
        for name, raw in inputs.items():
            content = canonical_json(raw).encode("utf-8")
            path = parent / (name + ".json")
            path.write_bytes(content)
            manifest[status][name] = {"file": str(path.relative_to(destination)),
                                      "sha256": hashlib.sha256(content).hexdigest()}
    evidence = destination / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    (evidence / "control_report.json").write_text(canonical_json(report()), encoding="utf-8")
    (evidence / "control_manifest.json").write_text(canonical_json(manifest), encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run exact assertions and exhaustive enumerations")
    parser.add_argument("--report", action="store_true", help="print the complete finite proof report")
    parser.add_argument("--write", metavar="DIRECTORY", help="write all controls, invalid controls, reports and hashes")
    arguments = parser.parse_args()
    if arguments.self_test:
        print(canonical_json(self_test()), end="")
    if arguments.write:
        print(canonical_json(write_controls(arguments.write)), end="")
    if arguments.report:
        print(canonical_json(report()), end="")
    if not (arguments.self_test or arguments.write or arguments.report):
        print(canonical_json(self_test()), end="")


if __name__ == "__main__":
    main()

