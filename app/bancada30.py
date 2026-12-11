"""Bancada reproduzível: nove perfis anteriores e seis novos, sem LLMs."""
import argparse, random, time, json, sqlite3, traceback
from collections import Counter
from pathlib import Path
import bancada, evolucao as e, fabrica

def recipe(i,r,db):
    limited=bool(i%2); x=e.choose_recipe(limited); p=x['escolhida']; assert p and e.validate(p['passos'])[0]; assert not limited or 'extrair_limitado' in p['passos']; assert len(x['variacoes'])==6
    bad=p['passos'][:]; bad.insert(r.randrange(len(bad)+1),'nao_permitido'); assert not e.validate(bad)[0]
    bad=p['passos'][:];bad.remove('identificar');assert not e.validate(bad)[0]
def temporal(i,r,db):
    s='s'; p='estado'; a=r.randrange(-10000,10000); b=a+r.randrange(1,100);c=b+r.randrange(1,100)
    db.execute('DELETE FROM mmc30_afirmacoes'); e.assertion(db,s,p,'a',a,b,'f1');e.assertion(db,s,p,'b',b,c,'f2'); assert e.at(db,s,p,a)['valores']==['a'];assert e.at(db,s,p,b)['valores']==['b'];assert e.at(db,s,p,c)['estado']=='desconhecido'
    e.assertion(db,s,p,'c',a,c,'f3');assert e.at(db,s,p,b)['estado']=='conflito'
def memory(i,r,db):
    db.execute('DELETE FROM mmc30_falhas'); payload={'n':r.randrange(100000)};e.reflect(db,'grafo','grafo',payload);e.reflect(db,'grafo','grafo',payload);assert db.execute('SELECT contagem FROM mmc30_falhas').fetchone()[0]==2
    assert e.fingerprint({'a':1,'b':2})==e.fingerprint({'b':2,'a':1})
def identity(i,r,db):
    v=r.randrange(100000); bad={'nodes':[v,str(v)],'edges':[]}
    try:fabrica.graph_profile(bad)
    except ValueError:pass
    else:raise AssertionError('colisão de tipos')
    nodes=list(range(r.randrange(2,15)));edges=[{'source':j,'target':j+1} for j in nodes[:-1]];g=fabrica.graph_profile({'nodes':nodes,'edges':edges});r.shuffle(nodes);r.shuffle(edges);h=fabrica.graph_profile({'nodes':nodes,'edges':edges});assert all(g[k]==h[k] for k in g if k!='graus_top')
def batch(i,r,db):
    for t in ('mmc30_episodios','mmc30_receitas','mmc30_falhas'):db.execute('DELETE FROM '+t)
    rows=[{'sha256':str(i),'modalidade':'texto','estado':'observado','observacoes':{}},{'sha256':str(i+1),'modalidade':'texto','estado':'falha_extracao','observacoes':{}}];r.shuffle(rows);x=e.process(db,rows);assert 'extrair_limitado' in x['receitas']['texto']['escolhida']['passos'];assert len(x['reflexoes'])==1;assert not x['conhecimentos_promovidos'];e.process(db,rows);assert db.execute('SELECT COUNT(*) FROM mmc30_episodios').fetchone()[0]==2
    assert e.export(db)['falhas'][0]['ocorrencias']==2

def interval(i,r,db):
    x=r.choice([float('nan'),float('inf'),True,'1']);
    try:e.assertion(db,'x','y',0,x,None,'f')
    except ValueError:pass
    else:raise AssertionError('tempo inválido')
NEW=[recipe,temporal,memory,identity,batch,interval]
def main():
    p=argparse.ArgumentParser();p.add_argument('--ciclos',type=int,default=50000);p.add_argument('--seed',type=int,default=301211);p.add_argument('--saida',default='RESULTADOS/bancada_mmc30.json');a=p.parse_args();db=sqlite3.connect(':memory:');e.setup(db);counts=Counter();fails=[];start=time.perf_counter();complete=0
    for i in range(a.ciclos):
        for j,f in enumerate(bancada.AGENTS+NEW):
            try:
                r=random.Random(a.seed+i*101+j)
                if j<len(bancada.AGENTS):f(i,r)
                else:f(i,r,db)
                counts[f.__name__]+=1
            except Exception as ex:fails.append({'ciclo':i+1,'perfil':f.__name__,'erro':repr(ex),'trace':traceback.format_exc()});break
        if fails:break
        complete+=1
    report={'ciclos_solicitados':a.ciclos,'ciclos_concluidos':complete,'perfis':len(bancada.AGENTS+NEW),'execucoes_aprovadas':sum(counts.values()),'por_perfil':dict(counts),'falhas':fails,'seed':a.seed,'segundos':round(time.perf_counter()-start,3),'metodo':'perfis de testes determinísticos; não LLMs independentes; interrompe ao detectar falha'};Path(a.saida).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(report,ensure_ascii=False));db.close();raise SystemExit(bool(fails))
if __name__=='__main__':main()
