import sys,os,json,unittest,tempfile,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from meta import Metacognicao
from calibracao_seletiva import beta_binomial_tail,probabilidade,metricas,fingerprint

class Tests(unittest.TestCase):
 def test_beta_tail(self):
  self.assertAlmostEqual(beta_binomial_tail(6,6,6),7/13)
  self.assertGreater(beta_binomial_tail(18,18,18),beta_binomial_tail(8,18,18))
 def test_group_exclusion(self):
  r=[dict(motor='mfo',origem_id='x',dados_id='d',bruto=.88,confirmou=0)]*30
  self.assertEqual(probabilidade(r,'mfo','x','d',.88)[1],0)
  self.assertEqual(probabilidade(r,'mfo','y','e',.88)[1],1)
 def test_empirical_calibration_shrinks(self):
  r=[dict(motor='mfo',origem_id=str(i),dados_id=str(i),bruto=.88,confirmou=0) for i in range(8)]
  p,n,mode=probabilidade(r,'mfo','other','other',.88)
  self.assertEqual(n,8);self.assertLess(p,.50);self.assertEqual(mode,'calibracao_grupos_anteriores')
 def test_calibration_not_optimistic(self):
  r=[dict(motor='mfo',origem_id=str(i),dados_id=str(i),bruto=.88,confirmou=1) for i in range(8)]
  self.assertLessEqual(probabilidade(r,'mfo','other','other',.88)[0],.88)
 def test_short_and_conflict_abstain(self):
  m=Metacognicao()
  h,r=m.resolver('mrc',[('ab','AB')]*30,'duplicados')
  self.assertIsNone(h);self.assertEqual(r['estado'],'nao_sei')
  h,r=m.resolver('mrc',[(str(i),str(i)) for i in range(10)],'pequena')
  self.assertIsNone(h);self.assertEqual(r['estado'],'nao_sei')
  self.assertEqual(m.resumo()['contagem']['nao_sei'],2)
  self.assertEqual(m.resumo()['calibracao_seletiva']['abstencoes'],2)
 def test_confirmed_large_real_engine(self):
  m=Metacognicao(explorar=0)
  h,r=m.resolver('mrc',[(f'Xyz-{i:03d}',f'xyz-{i:03d}') for i in range(150)],'text-strong',0)
  self.assertEqual(r['estado'],'validado_holdout')
  self.assertTrue(r['preaceitou']);self.assertTrue(r['confirmou_prova'])
  self.assertEqual(len(m.exp['biblioteca']['mrc']),1)
 def test_conflicts_no_library_write(self):
  m=Metacognicao(explorar=0)
  dados=[(f'Xyz-{i:03d}',f'xyz-{i:03d}') for i in range(150)]+[('Xyz-001','INCORRETO')]
  h,r=m.resolver('mrc',dados,'conflito',0)
  self.assertIsNone(h);self.assertEqual(r['estado'],'nao_sei');self.assertEqual(m.exp['biblioteca']['mrc'],[])
 def test_preserve_legacy(self):
  m=Metacognicao(); legacy=copy.deepcopy(m.exp);legacy.pop('calibracao_seletiva_v1');legacy['biblioteca']['mrc']=[dict(passos=['minuscula'],texto='minuscula',usos=2,origens=['legacy'])]
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'exp.json';f.write_text(json.dumps(legacy))
   n=Metacognicao(f);n.salvar();v=json.loads(f.read_text())
   self.assertEqual({k:v[k] for k in legacy},legacy)
 def test_abstention_undefined_accuracy(self):
  self.assertIsNone(metricas([dict(aceitou=False,p=.2,confirmou=0)])['acerto_dos_aceitos'])

if __name__=='__main__':unittest.main()
