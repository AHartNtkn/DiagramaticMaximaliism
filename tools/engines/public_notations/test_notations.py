import itertools
import tempfile
import unittest
from pathlib import Path

import networks
import signs
from workbench import apply, check, derive, load, read

EXAMPLES = Path(__file__).parent / "examples"


class PublicNotations(unittest.TestCase):
    def test_all_three_state_laws_with_one_physical_rotation(self):
        source = load(EXAMPLES / "dial.json")
        for table in itertools.product(range(3), repeat=3):
            source["native"]["operations"][0]["table"] = list(table)
            report = derive(source)
            expected = len(set(table)) == 3 and all(i != j for i, j in enumerate(table))
            self.assertEqual(report["status"] == "feasible", expected, table)
            check(source, report)
            if expected:
                self.assertEqual(report["optimal_decoder_count"], 3)
                for page in source["medium"]["pages"]:
                    current = read(source, report, page)["representative"]
                    index = source["native"]["states"].index(current)
                    result = apply(source, report, "advance", [page])["received"]
                    self.assertEqual(result["representative"], source["native"]["states"][table[index]])

    def test_received_strips_preserve_future_edits(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            for name, values, coefficients, gaps in [
                ("left", [5, -4, 7], [1,-1,1], [1,2,0,1]),
                ("right", [2, 3], [1,-1], [2,0,2]),
            ]:
                signs.save_pbm(path/name, signs.make_grid(values, coefficients, gaps=gaps))
            signs.combine(path/"left", path/"right", path/"combined")
            for i in range(5):
                for new in [-12, 0, 48]:
                    values = [5, -4, 7, 2, 3]
                    values[i] = new
                    a, b, c, d, e = values
                    signs.replace_page(path/"combined", i, new, path/"edited")
                    result = signs.read_page(path/"edited")
                    self.assertEqual(result["value"], (a - (b - c)) - (d - e))
                    self.assertEqual(signs.native_eval(result["native_witness"]), result["value"])

    def test_join_hidden_ports_through_three_authors(self):
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)
            pages = []
            for i, v in enumerate((1, None, 0)):
                page = networks.partition_board([[0,1]], 2)
                if v is not None:
                    page = networks.repin(page, ("N", 0 if i == 0 else 1), v)
                pages.append(d / f"input{i}.pbm")
                networks.write_board(pages[-1], page)
            pairs = [[[0,"N1"], [1,"N0"]], [[1,"N1"], [2,"N0"]]]
            request = {"pairs": pairs, "hide": [p for pair in pairs for p in pair]}
            output = d / "output.pbm"
            result = networks.compose_files(pages, output, request)["result"]
            self.assertFalse(result["feasible"])
            self.assertTrue(result["conflict_path"])
            self.assertEqual(result, networks.inspect_file(output, False))
            # Remove the second identification. Both opposite pins can now survive.
            request["pairs"] = pairs[:1]
            clear = networks.compose_files(pages, output, request)["result"]
            self.assertTrue(clear["feasible"])
            self.assertEqual(sorted(clear["boundary_witness"].values()), [0,1])
