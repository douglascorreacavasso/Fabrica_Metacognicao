"""A/B on identical seeds, label-preserving selection/proof; output aggregate only.
Run with --bundle /path/to/tgz to evaluate user's original source privately.
No rows, source names, library entries, hashes of private data or labels are emitted.
"""
import sys,csv,json,copy,math,random,collections,tarfile,io,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from meta import Metacognicao as B
from meta_baseline import Metacognicao as A
from calibracao_seletiva import metricas
def ordered(ds):
    return sorted(ds,key=lambda p:json.dumps(p,sort_keys=True,allow_nan=False,ensure_ascii=False))
def suite():
    # Predeclared strong / ambiguous deterministic synthetic groups, unique source families.
    for k in range(3):
        yield 'mfo',[(i/8,(k+2)*i/8+3) for i in range(110)],f'synthetic-linear-{k}'
        yield 'mre',[({'a':bool(i&1),'b':bool(i&2),'c':bool(i&4),'d':bool(i&8),'e':bool(i&16),'f':bool(i&32),'g':bool(i&64)}, bool(i&(1<<k)) and not bool(i&(2<<k))) for i in range(128)],f'synthetic-rule-{k}'
        yield 'mrc',[(f'AbC-{k}-{i:03d}',f'abc-{k}-{i:03d}') for i in range(110)],f'synthetic-recipe-{k}'
    for k in range(3):
        rng=random.Random(121+k)
        yield 'mfo',[(i/8,rng.uniform(-50,50)) for i in range(4)],f'synthetic-insufficient-{k}'
        yield 'mre',[({'a':bool(i&1),'b':bool(i&2),'c':bool(i&4),'d':bool(i&8),'e':bool(i&16),'f':bool(i&32)},bool(rng.randrange(2))) for i in range(64)],f'synthetic-random-rule-{k}'
        yield 'mrc',[(f'AbC-{k}-{i:03d}',f'random-{rng.randrange(100000)}') for i in range(28)],f'synthetic-random-recipe-{k}'
def bundle_suite(path):
    with tarfile.open(path) as t:
        members=t.getmembers()
        if any(not(m.isfile() or m.isdir()) or m.name.startswith('/') or '..' in Path(m.name).parts for m in members):raise ValueError('unsafe archive')
        def csvrows(name):
            return list(csv.DictReader(io.StringIO(t.extractfile('nivel0-36-motores/fabricas/'+name+'.csv').read().decode())))
        for i,n in enumerate(('flecha_da_viga','flecha_forca','queda','plastico_do_quadrado')):
            ds=[tuple(map(float,r.values())) for r in csvrows(n)]
            yield 'mfo',ds,'private-group-'+str(i)
        ds=[]
        for r in csvrows('modulos'):
            label=r.pop('da_para_ativar')=='true';ds.append(({k:v=='true' for k,v in r.items()},label))
        yield 'mre',ds,'private-group-4'
        nomes=[json.load(t.extractfile(m))['nome'] for m in members if m.name.endswith('/motor.json')]
        yield 'mrc',[(n,n.lower()) for n in nomes], 'private-group-5'
def eval_one(C,tasks):
    r=[]
    for i,(motor,ds,group) in enumerate(tasks):
        m=C(explorar=0,semente=29)
        h,rel=m.resolver(motor,ordered(ds),group,0)
        conf=rel.get('confianca'); proof=rel.get('confirmou_prova', rel.get('estado')=='validado_holdout') if 'nota_holdout' in rel else None
        r.append(dict(motor=motor,estado=rel['estado'],respondeu=h is not None,aceitou=rel['estado']=='validado_holdout',
                     prova=int(proof) if proof is not None else None,p=conf,abst=m.exp['contagem']['nao_sei']))
    return r
def summarize(r):
    proved=[x for x in r if x['prova'] is not None and x['p'] is not None]
    accepted=sum(x['aceitou'] for x in r)
    return dict(tarefas=len(r),estados=dict(collections.Counter(x['estado'] for x in r)),respostas=sum(x['respondeu'] for x in r),
                contador_nao_sei=sum(x['abst'] for x in r),confirmadas=accepted,cobertura=accepted/max(1,len(r)),
                risco_dos_aceitos=sum(x['aceitou'] and not x['prova'] for x in r)/accepted if accepted else None,
                brier=sum((x['p']-x['prova'])**2 for x in proved)/len(proved) if proved else None,n_com_prova=len(proved))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bundle');p.add_argument('--synthetic',action='store_true');args=p.parse_args()
    tasksets={}
    if args.bundle:tasksets['bundle_cold']=list(bundle_suite(args.bundle))
    if args.synthetic:tasksets['synthetic_cold']=list(suite())
    for k,tasks in tasksets.items():
        r1,r2=eval_one(A,tasks),eval_one(B,tasks)
        print(json.dumps({k:{'A':summarize(r1),'B':summarize(r2),'mesmos_dados_semente':True,
                  'por_motor':{m:{'A':summarize([r for r in r1 if r['motor']==m]),'B':summarize([r for r in r2 if r['motor']==m])} for m in ('mfo','mre','mrc')}}},ensure_ascii=False),flush=True)
