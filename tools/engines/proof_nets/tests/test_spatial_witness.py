import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from mll_engine import synthesize
from render import render


class SpatialWitnessGeometry(unittest.TestCase):
    def test_exact_segments_for_separation_and_cut_cycle(self):
        pairs = {"A":["a","b"], "C":["c","f"], "D":["d","e"]}
        nodes = {v:{"op":"atom","name":name,"pol":pol} for name,ends in pairs.items()
                 for v,pol in zip(ends,("+","-"))}
        separated = dict(synthesize({"nodes":nodes,"axioms":pairs,"cuts":{},
                                      "conclusions":sorted(nodes)}), name="three-disjoint-axioms")
        cycle = dict(synthesize({"nodes":{k:nodes[k] for k in ("a","b")},
                                "axioms":{"A":["a","b"]},"cuts":{"K":["b","a"]},
                                "conclusions":[]}),name="two-edge-cut-cycle")
        self.assertEqual(separated["certificate"]["witness"]["vertices"],["a","b"])
        with tempfile.TemporaryDirectory() as output:
            evidence, page = Path(output)/"evidence.json", Path(output)/"inspector.html"
            evidence.write_text(json.dumps({"schema":"q65-v1","records":[separated,cycle]}))
            render(evidence,page)
            script = Path(__file__).resolve().parents[1] / "dom_agreement.js"
            for width in (375,1171):
                result = subprocess.run(["node",str(script),str(page),str(width)],
                                        capture_output=True,text=True)
                self.assertEqual(result.returncode,0,result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["separation_segment_pairs"],6)
                self.assertEqual(report["separation_proper_crossings"],0)
                self.assertEqual(report["cycle_junction_segments"],3)
