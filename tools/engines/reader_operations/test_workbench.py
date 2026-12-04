import json
import unittest
from itertools import product
from pathlib import Path

from workbench import derive, check
from mechanisms import MechanismReader


class NativeReaders(unittest.TestCase):
    def setUp(self):
        self.source = json.loads((Path(__file__).parent/"examples"/"panels.json").read_text())

    def test_assembly_with_every_unary_change(self):
        names = self.source["labels"]
        grid = [s.split("-") for s in names]
        legal = 0
        for move in product(names, repeat=4):
            spec = {**self.source, "operations": self.source["operations"] + [{"name":"move","arity":1,"values":list(move)}]}
            result = derive(spec)
            check(spec, result)
            directions = [s.split("-") for s in move]
            coordinatewise = all(grid[i][k] != grid[j][k] or directions[i][k] == directions[j][k]
                                 for i, j, k in product(range(4), range(4), range(2)))
            self.assertEqual(result["status"] == "derived", coordinatewise)
            if coordinatewise:
                legal += 1
                reader = MechanismReader(result["machine"], "reader")
                for left, right in product(names, repeat=2):
                    native = left.split("-")[0]+"-"+right.split("-")[1]
                    composite = reader.apply("move", [reader.apply("combine", [left, right])])
                    self.assertEqual(composite, move[names.index(native)])
        self.assertEqual(legal, 16)

    def test_changed_access_and_names(self):
        names = ["f","b","a","e","c","d"]
        targets = names[2:] + names[:2]
        with self.assertRaises(ValueError):
            derive({"labels":names, "operations":[{"name":"step","arity":1,"values":targets}],
                    "construction":"orbit","generator":"step"})
        spec = {"labels": names, "operations":[{"name":"step","arity":1,"values":names[1:]+names[:1]}],
                "construction":"orbit","generator":"step","anchor":"a"}
        result = derive(spec)
        check(spec, result)
        read = MechanismReader(result["machine"], "reader")
        for i, label in enumerate(names):
            self.assertEqual(read.apply("step",[label]), names[(i+1)%6])

    def test_rank_three_and_singleton(self):
        names = [str(i) for i in range(8)]
        spec = {"labels":names,"operations":[{"name":name, "arity":2, "values":[str(fn(i,j)) for i,j in product(range(8), repeat=2)]}
                                             for name,fn in [("toggle",int.__xor__),("common",int.__and__)]]}
        for method, generator in [("binary","toggle"),("atoms","common"),("basis","toggle")]:
            query = {**spec, "construction":method, "generator":generator}
            check(query, derive(query))
        single={"labels":["one"],"operations":[{"name":"keep","arity":1,"values":["one"]}]}
        check(single, derive(single))
