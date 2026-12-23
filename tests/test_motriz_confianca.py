import sys,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from meta import Metacognicao
from motriz_confianca import MotrizConfianca,_prior
class TestBridge(unittest.TestCase):
 def journal(self,n=24):
  return [dict(motor='mrc',origem_id=f'o{i}',dados_id=f'd{i}',bruto=.8 if i%2 else .2,confirmou=i%2) for i in range(n)]
 def test_prior_unique_excludes(self):
  j=self.journal();j+=j;self.assertEqual(len(_prior(j,'mrc','o1','d2')),22)
 def test_no_raw_current_proof(self):
  j=self.journal();received=[]
  def cer(e,p):received.append((e,p));return {'conjuntos':[[1]]}
  g,d='new','newdata';ok,r=MotrizConfianca(certeza=cer).avaliar(j,'mrc',g,d,.8)
  self.assertTrue(ok);self.assertEqual(set(received[0][0]),{'chances','certas','novas'})
  self.assertEqual(received[0][0]['novas'],[[1-.8,.8]])
  self.assertEqual(len(received[0][0]['certas']),24)
 def test_abstentions_and_errors(self):
  for fn in [lambda e,p:{'conjuntos':[[0,1]]},lambda e,p:{'conjuntos':[[0]]},lambda e,p:{'conjuntos':[]},lambda e,p:{'erro':'fixture'}]:
   ok,_=MotrizConfianca(certeza=fn).avaliar(self.journal(),'mrc','a','b',.8);self.assertFalse(ok)
  self.assertFalse(MotrizConfianca(certeza=lambda e,p:None).avaliar([],'mrc','a','b',.8)[0])
 def test_oraculo_interval_veto(self):
  for pred in [dict(sei=False,faixa=[.7,1],previsao=.9),dict(sei=True,faixa=[.3,1],previsao=.9),dict(sei=True,faixa=[.7,1],previsao=float('nan'))]:
   self.assertFalse(MotrizConfianca(oraculo=lambda e,p:{'previsoes':[pred]}).avaliar(self.journal(),'mrc','a','b',.8)[0])
  ok,_=MotrizConfianca(oraculo=lambda e,p:{'previsoes':[dict(sei=True,faixa=[.7,1],previsao=.9)]}).avaliar(self.journal(),'mrc','a','b',.8);self.assertTrue(ok)
 def test_real_mrc_default_vs_veto(self):
  ds=[(f'Xyz-{i:03}',f'xyz-{i:03}') for i in range(150)]
  a=Metacognicao(explorar=0);h,r=a.resolver('mrc',ds,'a',0);self.assertEqual(r['estado'],'validado_holdout')
  b=Metacognicao(explorar=0,motriz_confianca=MotrizConfianca(certeza=lambda e,p:{'conjuntos':[[0,1]]}))
  b.exp['calibracao_seletiva_v1']=self.journal()
  h,r=b.resolver('mrc',ds,'a',0);self.assertEqual(r['estado'],'nao_sei');self.assertIsNone(h);self.assertEqual(b.exp['biblioteca']['mrc'],[])
  self.assertEqual(r['motriz_confianca']['certeza']['estado'],'avaliado')
if __name__=='__main__':unittest.main()
