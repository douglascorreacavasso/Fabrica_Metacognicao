import unittest, tempfile
from pathlib import Path
from tutorial import SCENARIOS,generate,execute,self_test_all
class TutorialTests(unittest.TestCase):
    def test_all_scenarios(self):
        for key,r in self_test_all().items():
            with self.subTest(key=key): self.assertTrue(r['aprovado'],r['verificacoes'])
    def test_detection_not_hardcoded(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);files=generate('texto',p/'fontes');files[0].write_text('outra anotação',encoding='utf-8')
            r=execute('texto',files,p/'lab.sqlite');self.assertFalse(r['aprovado']);self.assertFalse(next(c for c in r['verificacoes'] if c['teste']=='Recuperação na memória')['aprovado'])
    def test_unknown(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):generate('fake',d)
