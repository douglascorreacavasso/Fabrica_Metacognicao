"""Run only audited source 0.1.0, exact six SHA-256, supplied by owner.
No motors copied into repo; synthetic numerical inputs only; isolated Python subprocess.
"""
import sys,os,json,hashlib,subprocess,argparse,copy,random,collections,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from meta import Metacognicao
from motriz_confianca import MotrizConfianca
SHA={
'certeza/0.1.0/motor.py':'99e3185cfa831a3551e9596e71ecd658809d93f43abe50360294a9a7f92e0b79',
'certeza/0.1.0/p_util.py':'a3147a7f25fc29d6c6950bb3060e55f71909201a1dbe140c347c7b52aa4d05cd',
'oraculo/0.1.0/motor.py':'36739eb4ccf0a669d9659793b3b62d09d50130d937f7d169e05edebc9ff888b5',
'oraculo/0.1.0/p_util.py':'a3147a7f25fc29d6c6950bb3060e55f71909201a1dbe140c347c7b52aa4d05cd',
'oraculo/0.1.0/p_neuronio.py':'ca9c305681c003ea87b57313f08f68c2330e9a55097c96833ce3e49fad888646',
'oraculo/0.1.0/p_certeza.py':'29d86188774aaf9292f0b0ea86756fe75c326bb306ef276e57a10630759ecacb'}
def load_verified(root):
 for name,h in SHA.items():
  p=root/name
  if not p.is_file() or p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise RuntimeError("Motor ausente ou hash diferente: "+name)
 def executor(name):
  directory=(root/name/'0.1.0').resolve()
  def run(e,p):
   # -I and explicit pin path, -B means no module bytecode written.
   script='import sys,json;sys.path.insert(0,sys.argv[1]);import motor;r=json.load(sys.stdin);print(json.dumps(motor.executar(r["entrada"],r["parametros"])))'
   r=subprocess.run([sys.executable,'-I','-B','-c',script,str(directory)],input=json.dumps(dict(entrada=e,parametros=p)),text=True,capture_output=True,timeout=30,cwd=directory,env={'PATH':os.defpath,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
   if r.returncode:raise RuntimeError("Motor retornou erro")
   return json.loads(r.stdout)
  return run
 return executor('certeza'),executor('oraculo')
def dataset(k):
 # Distinct groups with pre-declared varied noise; held-out groups use new seeds.
 r=random.Random(74001+k);noise=(.0,.02,.05,.08,.12,.16)[k%6]
 return [(f'ABC-{k:03}-{i:03}',f'abc-{k:03}-{i:03}' if r.random()>=noise else f'err-{k:03}-{i:03}') for i in range(150)]
def summarize(rows):
 acc=[r for r in rows if r['estado']=='validado_holdout']
 cert=[r for r in rows if r.get('motriz_confianca',{}).get('certeza',{}).get('estado')=='avaliado' and 'confirmou_prova' in r]
 ora=[r for r in rows if r.get('motriz_confianca',{}).get('oraculo',{}).get('estado')=='avaliado' and 'confirmou_prova' in r]
 cs=lambda r:r['motriz_confianca']['certeza']['conjunto']
 of=lambda r:r['motriz_confianca']['oraculo']['faixa_regressao']
 return dict(certeza_cobertura_conjunto=sum(int(r['confirmou_prova']) in cs(r) for r in cert)/len(cert) if cert else None,
     oraculo_cobertura_faixa=sum(of(r)[0]<=int(r['confirmou_prova'])<=of(r)[1] for r in ora)/len(ora) if ora else None,n=len(rows),confirmadas=len(acc),abstencoes=len(rows)-len(acc),
     cobertura=len(acc)/len(rows),risco_entre_aceitas=(sum(not r.get('confirmou_prova') for r in acc)/len(acc) if acc else None),
     estados_certeza=dict(collections.Counter(r.get('motriz_confianca',{}).get('certeza',{}).get('estado','não ligado') for r in rows)),
     estados_oraculo=dict(collections.Counter(r.get('motriz_confianca',{}).get('oraculo',{}).get('estado','não ligado') for r in rows)))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--motores',type=Path,required=True);args=a.parse_args()
 C,O=load_verified(args.motores)
 # Direct proof of actual public contract functions on entirely synthetic numerical examples.
 c=C({'chances':[[.9,.1],[.1,.9]]*15,'certas':[0,1]*15,'novas':[[.05,.95],[.5,.5]]},{'acerto':.9})
 assert c.get('conjuntos')==[[1],[]],c
 o=O({'exemplos':[[i/80] for i in range(80)],'respostas':[float(i>=40) for i in range(80)],'prever':[[.88],[2.0]]},{'acerto':.9,'semente':1})
 assert len(o.get('previsoes',[]))==2 and o['previsoes'][1]['sei'] is False,o
 print(json.dumps({'contrato_certeza':True,'contrato_oraculo':True,'oraculo_recusou_entrada_fora':True,'versoes_motores':'0.1.0','edicao_origem':'MOTRIZ 0.5.0 teste-2'},ensure_ascii=False),flush=True)
 # Fit calibration history only with source groups disjoint from next 12 tasks.
 m=Metacognicao(explorar=0)
 for k in range(72):m.resolver('mrc',dataset(k),f'train-{k}',0)
 frozen=copy.deepcopy(m.exp);j=[x for x in frozen['calibracao_seletiva_v1'] if x.get('confirmou') in (0,1)]
 print(json.dumps({'grupos_treino':72,'grupos_com_prova':len(j),'positivos':sum(x['confirmou'] for x in j),'negativos':sum(not x['confirmou'] for x in j)},ensure_ascii=False),flush=True)
 results={}
 for name,bridge in [('A_R1',None),('B_CERTEZA',MotrizConfianca(certeza=C)),('C_ORACULO',MotrizConfianca(oraculo=O)),('D_ambos',MotrizConfianca(certeza=C,oraculo=O))]:
  rows=[]
  for k in range(100,112):
   x=Metacognicao(explorar=0,motriz_confianca=bridge);x.exp=copy.deepcopy(frozen)
   _,r=x.resolver('mrc',dataset(k),f'holdout-{k}',0);rows.append(r)
  results[name]=summarize(rows);print(json.dumps({name:results[name]},ensure_ascii=False),flush=True)
 print(json.dumps({'resultado':results,'historico_congelado':True,'holdout_grupos_ineditos':12},ensure_ascii=False),flush=True)
