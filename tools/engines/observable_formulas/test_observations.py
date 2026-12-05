import unittest
from itertools import product
from observation_compiler import compile_spec, make_powerset_native
from vector_adapter import make_native
from access_runtime import run_reader


class Observations(unittest.TestCase):
    def test_intermediate_above_set(self):
        form = {"exists":["b", {"and":[{"leq":["a","b"]}, {"neq":["a","b"]}, {"neq":["b","one"]}]}]}
        source = {"source":{"kind":"powerset"},"variables":["a"],"question":form,
                  "access":{"kind":"complete_elements"}}
        report = compile_spec(source)
        for size in range(5):
            for mask in range(1 << size):
                native = make_powerset_native(size, {"a":mask})
                self.assertEqual(run_reader(report, native)["answer"], size - mask.bit_count() >= 2)
        native = make_powerset_native(3, {"a":1})
        source["access"]["kind"] = "set_stream"
        stream = compile_spec(source)
        self.assertIsNone(run_reader(stream,native,[])["answer"])
        self.assertTrue(run_reader(stream,native,[3])["answer"])

    def test_extra_vector_over_three_element_field(self):
        question = {"exists":["z", {"and":[{"neq":["z","zero"]},{"neq":["z","a"]},
                                            {"neq":["z",["scale",2,"a"]]}]}]}
        spec = {"source":{"kind":"vector","p":3},"variables":["a"],"question":question,
                "access":{"kind":"coordinates"}}
        report = compile_spec(spec)
        for dimension in range(3):
            for value in product(range(3), repeat=dimension):
                native = make_native(3, {"a":list(value)},dimension)
                self.assertEqual(run_reader(report,native)["answer"],3**dimension > (3 if any(value) else 1))
        native = make_native(3,{"a":[1,0]},2)
        spec["access"]["kind"] = "named"
        self.assertIsNone(run_reader(compile_spec(spec),native)["answer"])
