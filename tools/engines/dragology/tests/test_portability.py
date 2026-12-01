import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('analyzer_portability',ROOT/'analyzer.py')
analyzer=importlib.util.module_from_spec(spec);spec.loader.exec_module(analyzer)


def sample():
    return dict(version=1,kind='finite',id='portable',world='test',states=['a','b'],initial='a',handles=['h'],
        transitions=[dict(source=s,handle='h',target=t) for s in ['a','b'] for t in ['a','b']],
        layouts=[dict(id='g',renders={'a':{'h':dict(x='0',y='0')},'b':{'h':dict(x='1',y='0')}})],
        views=[dict(id='semantic',values={'a':1,'b':2})])


class PortableJSON(unittest.TestCase):
    def assert_rejected(self,data):
        with self.assertRaises(ValueError):analyzer.analyze(data)
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)/'input.json';p.write_text(json.dumps(data))
            r=subprocess.run([sys.executable,'-I',str(ROOT/'checker.py'),'--validate',str(p)],capture_output=True,text=True)
            self.assertNotEqual(r.returncode,0)

    def test_float_semantic_alias_is_rejected(self):
        d=sample();d['views'][0]['values']['b']=1.0
        self.assert_rejected(d)

    def test_unsafe_integer_semantic_alias_is_rejected(self):
        d=sample();d['views'][0]['values'].update(a=9007199254740992,b=9007199254740993)
        self.assert_rejected(d)

    def test_unsafe_integer_coordinate_must_be_a_string(self):
        d=sample();d['layouts'][0]['renders']['a']['h']['x']=9007199254740993
        self.assert_rejected(d)
        d['layouts'][0]['renders']['a']['h']['x']='9007199254740993'
        self.assertEqual(analyzer.pointer(d,'g','a','h','9007199254740993','0')['winner'],'a')

    def test_safe_boundary_integer_and_large_symbolic_values(self):
        d=sample();d['views'][0]['values'].update(a=-9007199254740991,b=9007199254740991)
        analyzer.analyze(d)
        d['views'][0]['values'].update(a='9007199254740992',b='9007199254740993')
        r=analyzer.analyze(d)
        self.assertEqual(len(r['candidates'][0]['views'][0]['fibres']),2)


if __name__=='__main__':unittest.main()
