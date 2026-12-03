import json
import unittest
from dataclasses import replace
from itertools import product
from pathlib import Path
from xml.etree import ElementTree

from build import build
from check import check
from interface import read_source
from orders import Compiler
from render import render


def subject(letters, relations):
    return {"states": ["q"], "transitions": [["q", a, "q"] for a in letters],
            "equations": [{"start": "q", "left": list(l), "right": list(r)} for l, r in relations]}


def classes_within_weight(weights, relations, bound):
    """Connected components for literal equation replacements in all contexts."""
    words = {""}
    stack = [("", 0)]
    while stack:
        word, cost = stack.pop()
        for letter, increment in weights.items():
            if cost + increment <= bound:
                extension = word + letter
                words.add(extension)
                stack.append((extension, cost + increment))
    classes = {}
    for word in words:
        if word in classes:
            continue
        classes[word] = word
        pending = [word]
        while pending:
            current = pending.pop()
            for left, right in relations:
                for a, b in ((left, right), (right, left)):
                    for i in range(len(current)):
                        if current.startswith(a, i):
                            other = current[:i] + b + current[i + len(a):]
                            if other not in classes:
                                assert other in words
                                classes[other] = word
                                pending.append(other)
    return classes


class OrderTests(unittest.TestCase):
    def test_source_closure_and_gluing(self):
        rules = [("x", "ab"), ("y", "xc"), ("ba", "ab"), ("bc", "cb")]
        weights = {"a": 1, "b": 1, "c": 1, "x": 2, "y": 3}
        paths = classes_within_weight(weights, rules, 5)
        compiler = Compiler(subject(weights, rules))
        keys, classes = {}, {}
        for word, eqclass in paths.items():
            diagram = compiler.depict("q", word)
            key = compiler.key(diagram)
            self.assertEqual(keys.setdefault(eqclass, key), key)
            self.assertEqual(classes.setdefault(key, eqclass), eqclass)
            for split in range(len(word) + 1):
                pieces = [compiler.depict("q", part) for part in (word[:split], word[split:])]
                self.assertEqual(compiler.key(compiler.compose(*pieces)), key)
        self.assertNotEqual(compiler.key(compiler.depict("q", "ac")),
                            compiler.key(compiler.depict("q", "ca")))

    def test_intrinsic_validity_by_exhaustion(self):
        compiler = Compiler(subject("abc", [("ab", "ba"), ("bc", "cb")]))
        # For these three labels the two possible orders have one required a/c pair.
        # Enumerate every directed simple graph on three named vertices.
        allowed = {((0, 2),), ((2, 0),)}
        empty = compiler.depict("q", "abc")
        arcs = [(u, v) for u in range(3) for v in range(3) if u != v]
        for gates in product((False, True), repeat=len(arcs)):
            edges = tuple(arc for arc, take in zip(arcs, gates) if take)
            d = replace(empty, edges=frozenset(edges))
            if edges in allowed:
                compiler.verify(d)
            else:
                with self.assertRaises(ValueError):
                    compiler.verify(d)

    def test_relay_under_two_policies(self):
        compiler, source = read_source(Path(__file__).parent / "examples/relay.json")
        def exercise(compiler, expected_equal):
            report, panels = build(compiler, source)
            result = check(compiler, source, json.loads(json.dumps(report)))
            self.assertEqual(result["equal_to_comparison"], expected_equal)
            self.assertEqual(result["boundary"], ["odd", "sealed"])
            ElementTree.fromstring(render(compiler, panels))
        exercise(compiler, False)
        source["equations"].append({"start": "sealed", "left": ["pulse", "flip"], "right": ["flip", "pulse"]})
        exercise(Compiler(source), True)
        with self.assertRaises(ValueError):
            compiler.depict("odd", ["seal"])
        bad = compiler.depict("sealed", ["pulse", "flip"])
        with self.assertRaises(ValueError):
            compiler.verify(replace(bad, edges=frozenset()))

    def test_identity_and_obstruction(self):
        c = Compiler(subject("a", []))
        ident = c.depict("q", [])
        nonempty = c.depict("q", ["a"])
        self.assertEqual(c.key(c.compose(ident, nonempty)), c.key(nonempty))
        self.assertEqual(c.key(c.compose(nonempty, ident)), c.key(nonempty))
        self.assertNotEqual(c.key(ident), c.key(nonempty))
        with self.assertRaisesRegex(ValueError, "No admissible"):
            Compiler(subject("a", [("aa", "")]))


if __name__ == "__main__":
    unittest.main()
