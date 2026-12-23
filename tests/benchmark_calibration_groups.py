"""Real MRC solver learns an aggregate calibration history on disjoint source families.
Evaluation does not update/freeze prior calibrator between test groups.
"""
import sys,copy,random,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from meta import Metacognicao
from meta_baseline import Metacognicao as Baseline
from calibracao_seletiva import metricas
def data(k):
    # Real registered lower-case operation, controlled label noise distinct families
    r=random.Random(20261223+k)
    return [(f'ABC-{k:03d}-{i:03d}', (f'abc-{k:03d}-{i:03d}' if r.random()>.05 else f'err-{k:03d}-{i:03d}')) for i in range(150)]
m=Metacognicao(explorar=0)
for k in range(20):
    m.resolver('mrc',data(k),f'train-{k}',0)
hist=copy.deepcopy(m.exp)
results=[];base=[]
for k in range(100,110):
    # Holdout groups never seen during calibration; copy frozen training state.
    b=Metacognicao(explorar=0);b.exp=copy.deepcopy(hist)
    a=Baseline(explorar=0)
    a.exp=copy.deepcopy({key:v for key,v in hist.items() if key!='calibracao_seletiva_v1'})
    _,r=b.resolver('mrc',data(k),f'eval-{k}',0)
    _,q=a.resolver('mrc',data(k),f'eval-{k}',0)
    results.append(dict(aceitou=r['estado']=='validado_holdout',p=r.get('confianca',0),confirmou=int(r['confirmou_prova']) if 'confirmou_prova' in r else None,empirica=r.get('metodo_calibracao')=='calibracao_grupos_anteriores'))
    base.append(dict(aceitou=q['estado']=='validado_holdout',p=q.get('confianca',0),confirmou=int(q['estado']=='validado_holdout') if 'nota_holdout' in q else None))
assert len({r['origem_id'] for r in hist['calibracao_seletiva_v1']})==20
print(json.dumps(dict(n_grupos_calibracao=20,n_holdout=10,metodo_empirico_usado=sum(r['empirica'] for r in results),A=metricas(base),B=metricas(results)),ensure_ascii=False))
