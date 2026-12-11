"""100k cycles across disjoint ranges; fail-fast per shard. Deterministic code profiles."""
import argparse,random,sqlite3,time,json,traceback
from pathlib import Path
from collections import Counter
import bancada,bancada30,evolucao as e,cognicao31 as c,fabrica

def retrieval(i,r,db):
    db.execute('DELETE FROM mmc31_terms');db.execute('DELETE FROM mmc31_evidence');h=f'{i:064x}';x=f'item{i}';k=c.record(db,h,'texto','linha:1',f'{x} comum','e');c.record(db,h,'texto','linha:1',f'{x} comum','e');c.record(db,h,'audio','amostra','comum diferente','e');assert c.retrieve(db,x)[0]['id']==k;assert len(c.retrieve(db,x))==1;assert not c.retrieve(db,'ausente');assert len(c.links(db,'e')['evidencias'])==2

def provenance(i,r,db):
    for h in ('x','0'*63,'G'*64):
        try:c.record(db,h,'texto','linha','teste')
        except ValueError:pass
        else:raise AssertionError('hash inválido')
    assert c.tokens('AÇÃO ação')==['ação']

def causal(i,r,db):
    nodes=['c','x','y','z'];edges=[('c','x'),('c','y'),('x','z'),('z','y')];r.shuffle(nodes);r.shuffle(edges);a=c.causal_graph(nodes,edges,'x','y');assert a['ancestrais_comuns']==['c'] and a['caminho_dirigido'] and a['efeito_estimado'] is None
    try:c.causal_graph(nodes,edges+[('y','x')],'x','y')
    except ValueError:pass
    else:raise AssertionError('ciclo')

def synthesis(i,r,db):
    lim=bool(i%2);p=c.plan(limited=lim);assert e.validate(p['passos'])[0];assert ('extrair_limitado' in p['passos'])==lim;assert p['custo']==(7 if lim else 6);b=r.randint(1,3);q=c.plan(budget=b);assert q['estados']<=b and not q['passos'];assert c.plan('impossivel')['estado']=='sem_plano'

def typed_edge(i,r,db):
    n=r.randrange(1000);nodes=[n,n+1];edges=[{'source':str(n),'target':n+1},{'source':n,'target':n+1}];x=fabrica.graph_profile({'nodes':nodes,'edges':edges});assert x['arestas_invalidas']==1 and x['componentes_fracas']==1

def pagination(i,r,db):
    db.execute('DELETE FROM mmc31_terms');db.execute('DELETE FROM mmc31_evidence');h=f'{i:064x}';keys=[c.record(db,h,'texto',str(j),f'x{j}') for j in range(3)];a=c.export(db,2);b=c.export(db,2,a['proximo']);assert [x['id'] for x in a['evidencias']+b['evidencias']]==sorted(keys) and b['proximo'] is None
NEW=[retrieval,provenance,causal,synthesis,typed_edge,pagination]
ALL=bancada.AGENTS+bancada30.NEW+NEW

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--ciclos',type=int,default=100000);ap.add_argument('--offset',type=int,default=0);ap.add_argument('--seed',type=int,default=311211);ap.add_argument('--saida',default='RESULTADOS/bancada_mmc31.json');a=ap.parse_args();db=sqlite3.connect(':memory:');db.execute('PRAGMA foreign_keys=ON');e.setup(db);c.setup(db);counts=Counter();fails=[];done=0;start=time.perf_counter()
    for i in range(a.offset,a.offset+a.ciclos):
        for j,f in enumerate(ALL):
            try:
                r=random.Random(a.seed+i*101+j)
                if j<len(bancada.AGENTS):f(i,r)
                else:f(i,r,db)
                counts[f.__name__]+=1
            except Exception as ex:fails.append({'ciclo':i+1,'perfil':f.__name__,'erro':repr(ex),'trace':traceback.format_exc()});break
        if fails:break
        done+=1
    out={'offset':a.offset,'ciclos_solicitados':a.ciclos,'ciclos_concluidos':done,'perfis':len(ALL),'execucoes_aprovadas':sum(counts.values()),'por_perfil':dict(counts),'falhas':fails,'seed':a.seed,'segundos':round(time.perf_counter()-start,3),'metodo':'perfis determinísticos; não LLMs; interrompe na primeira falha por partição'};Path(a.saida).write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(out,ensure_ascii=False));db.close();raise SystemExit(bool(fails))
if __name__=='__main__':main()
