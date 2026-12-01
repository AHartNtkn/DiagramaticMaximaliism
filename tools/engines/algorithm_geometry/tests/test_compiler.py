import importlib.util
import json
import copy
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class CompilerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exists = (ROOT / 'compiler.py').exists()
        if cls.exists:
            spec = importlib.util.spec_from_file_location('q76_producer', ROOT / 'compiler.py')
            cls.m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.m)

    def require(self):
        self.assertTrue(self.exists, 'The producer interpreter has not been implemented')

    def test_exact_arithmetic_and_floor_division(self):
        self.require()
        e = self.m.evaluate
        self.assertEqual(e(['mul', 10**70, 10**70], {}), 10**140)
        self.assertEqual(e(['div', -7, 3], {}), -3)
        self.assertEqual(e(['mod', -7, 3], {}), 2)
        self.assertFalse(e(['eq', True, 1], {}))
        with self.assertRaises(self.m.Rejected):
            e(['add', True, 1], {})

    def test_bounded_fold_and_scopes(self):
        self.require()
        expression = ['fold', 'z', 'x', ['range', 1, 6], 1, ['mul', ['var', 'z'], ['var', 'x']]]
        self.assertEqual(self.m.evaluate(expression, {}), 120)
        self.assertEqual(self.m.evaluate(['let', [['x', 9], ['y', ['add', ['var', 'x'], 1]]], ['var', 'y']], {}), 10)

    def test_unknown_or_malformed_expressions_reject(self):
        self.require()
        for expression in [['shell', 'true'], ['get', ['lit', [1]], -1], ['div', 1, 0], ['if', 1, 2, 3]]:
            with self.subTest(expression=expression), self.assertRaises(self.m.Rejected):
                self.m.evaluate(expression, {})

    def test_codec_round_trip_and_boolean_separation(self):
        self.require()
        value = {'x': 2**100, 'y': [-2, True, None, '3']}
        self.assertEqual(self.m.decode(self.m.encode(value)), value)
        self.assertEqual(self.m.encode(value)['x'], {'$z': str(2**100)})
        for text in ['{"x":1,"x":2}', '{"x":1.5}', '{"x":9007199254740992}', '{"$z":"01"}']:
            with self.subTest(text=text), self.assertRaises(self.m.Rejected):
                self.m.loads(text)

    def test_native_edits_do_not_mutate_aliased_protected_field(self):
        self.require()
        shared = [0]
        state = {'p': shared, 'scratch': shared}
        specification = {'invariants': [{'id': 'tokens', 'kind': 'permutation', 'field': 'p', 'reference': ['var', 'i']}]}
        operation = {'op': 'chain_add', 'field': 'scratch', 'edges': [[0, 1, 1]],
                     'source': 0, 'sink': 1, 'path': [1], 'amount': 1}
        after = self.m.apply_operations(specification, [0], state, [operation])
        self.assertEqual(after['p'], [0])
        self.assertEqual(after['scratch'], [1])
        self.assertEqual(state, {'p': [0], 'scratch': [0]})

    def test_untraversed_flow_entries_must_still_be_integers(self):
        self.require()
        operation = {'op': 'chain_add', 'field': 'f', 'edges': [[0,1,1],[2,3,1]],
                     'source': 0, 'sink': 1, 'path': [1], 'amount': 1}
        with self.assertRaises(self.m.Rejected):
            self.m.apply_operations({'invariants': []}, {}, {'f': [0, False]}, [operation])

    def test_nonempty_names_and_numeric_svg_attributes(self):
        self.require()
        base = self.m.loads((ROOT/'specs/sorting.json').read_text())
        for changed in [dict(base,id=''),dict(base,title=''),dict(base,derived=[['',1]])]:
            with self.subTest(changed=changed), self.assertRaises(self.m.Rejected):
                self.m.validate_spec(changed)
        for attrs in [{'font-size':'12'},{'stroke':'https://example.com'},{'fill':'a&b'}]:
            with self.subTest(attrs=attrs), self.assertRaises(self.m.Rejected):
                self.m.validate_scene({'width':1,'height':1,'nodes':[{'tag':'rect','attrs':attrs}]})
        with self.assertRaises(self.m.Rejected):
            self.m.validate_scene({'width':1,'height':1,'nodes':[{'tag':[],'attrs':{}}]})

    def test_public_evaluator_validates_unselected_expression_syntax(self):
        self.require()
        with self.assertRaises(self.m.Rejected):
            self.m.evaluate(['if',True,1,['unimplemented']],{})


if __name__ == '__main__':
    unittest.main()
