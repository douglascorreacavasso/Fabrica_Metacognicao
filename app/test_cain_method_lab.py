import json,tempfile,unittest,sqlite3
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from creative_core import execute
import cain_method_lab as C
class TestLab(unittest.TestCase):
    def test_normal(self):
        with patch.object(C,'plans',side_effect=AssertionError('not needed')):
            for s in (17,403,719):self.assertEqual(C.benchmark(s,'normal')['status'],'normal_sufficient')
    def test_positive_and_negative(self):
        for s in (17,403,719):
            a=C.benchmark(s,'complement');b=C.benchmark(s,'overlap')
            self.assertEqual(a['status'],'structural_candidate')
            self.assertTrue(all(e['covered']==6 for e in a['alternatives']))
            self.assertEqual(b['status'],'abstention')
            self.assertTrue(all(e['covered']==4 for e in b['alternatives']))
    def test_scope_and_profile(self):
        with tempfile.TemporaryDirectory() as d:
            run=lambda project,mode:execute('metacognicao',project,{'method_plan_lab':{'seed':17,'mode':mode}},Path(d))
            a=run('one','complement');b=run('one','overlap');c=run('one','overlap');other=run('two','complement')
            self.assertEqual(b['profile'],c['profile'])
            self.assertEqual((b['profile']['positive'],b['profile']['negative']),(2,2))
            self.assertEqual(other['profile']['samples'],2);self.assertTrue(b['profile']['restored'])
            self.assertFalse((Path(d)/'cain_r19').exists())
            with self.assertRaises(ValueError):execute('metacognicao','one',{'method_plan_lab':{'seed':17,'mode':'complement','url':'x'}},Path(d))
    def test_unavailable_and_foreign(self):
        with patch.object(C,'plans',side_effect=OSError):self.assertEqual(C.benchmark(17,'complement')['status'],'engine_unavailable')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'cain-r24-methods.sqlite'
            with closing(sqlite3.connect(p)) as c,c:c.execute('create table sentinel(x)')
            original=p.read_bytes()
            self.assertEqual(C.benchmark(17,'complement',p)['status'],'engine_unavailable');self.assertEqual(original,p.read_bytes())