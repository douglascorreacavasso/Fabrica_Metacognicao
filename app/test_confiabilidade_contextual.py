"""Blind families, real MRE inference through the existing MMC engine."""
import itertools,random,tempfile,json,subprocess,sys,unittest
from pathlib import Path
import cognicao31 as c31
import fabrica, meta, mre

TRAIN={
 "projeto_a":lambda a:a["a"],
 "projeto_b":lambda a:a["a"] or a["b"],
 "projeto_c":lambda a:a["c"] and a["d"],
 "projeto_d":lambda a:(a["a"] and a["b"]) or (a["c"] and a["d"]),
 "projeto_e":lambda a:a["a"]!=a["c"],
 "projeto_f":lambda a:sum(a[x] for x in "abc")>=2}
HOLD={
 "manual_g":lambda a:not a["e"],
 "manual_h":lambda a:a["c"] and a["e"],
 "manual_i":lambda a:(a["b"] and not a["e"]) or (a["d"] and a["f"]),
 "manual_j":lambda a:(a["d"]!=a["e"]) != a["f"]}
CFG={"mre_curta":{"custo_literal":.9,"max_termos":1},"mre_longa":{"custo_literal":.35,"max_termos":3}}

def dados(seed,sample,func):
    xs=[dict(zip("abcdef",p)) for p in itertools.product((False,True),repeat=6)]
    random.Random(seed).shuffle(xs)
    return [(a,func(a)) for a in xs[:sample]],[(a,func(a)) for a in xs[sample:]]

def oraculo_com_baseline(strategy,train,test,seed):
    h=meta.Metacognicao._rodar("mre",CFG[strategy],train,seed)
    if not h or not h.regra or h.estado=="rejeitado":return False,0.0
    f=mre.MotorRegras.funcao(h.regra)
    baseline=meta.Metacognicao._confianca(sum(f(a)==y for a,y in train)/len(train),len(train))
    return sum(f(a)==y for a,y in test)/len(test)>=.90,baseline

def run(p):
    m=fabrica.Memory(p); reg=m.laboratorio_confiabilidade
    s=dict(laboratorio=True,conflitos=0)
    rows=[]
    try:
        for i,(family,func) in enumerate(TRAIN.items()):
            for n,sample in enumerate((16,20,34,44,40,48)):
                ds,check=dados(i*71+n,sample,func)
                for strategy in CFG:
                    verdict,_=oraculo_com_baseline(strategy,ds,check,i*71+n)
                    ev=c31.record(m.db,f'{i+1:064x}',"grafo",f"controle-{n}-{strategy}","Revisão sintética de regra booleana.",entity=family)
                    q=dict(s,acao="registrar",estrategia=strategy,evidencia=ev,familia=family,amostras=sample,util=verdict)
                    first=reg(q);assert reg(q)==first
        old=reg(dict(s,acao="congelar",reservadas=list(HOLD)))["versao"]
        assert reg(dict(s,acao="congelar",reservadas=list(HOLD)))["versao"]==old
        frozen=m.db.execute("SELECT model FROM mmc_context_snapshot_v1 WHERE id=?",(old,)).fetchone()[0]
        raw_stats=json.loads(frozen)["sinais"]
        global_prob={st:(sum(z["uteis"] for z in raw_stats if z["estrategia"]==st)+2)/
                        (sum(z["n"] for z in raw_stats if z["estrategia"]==st)+4) for st in CFG}
        for i,(family,func) in enumerate(HOLD.items()):
            for n,sample in enumerate((18,22,35,43)):
                ds,check=dados(1000+i*71+n,sample,func)
                for strategy in CFG:
                    q=dict(s,acao="consultar",familia=family,estrategia=strategy,amostras=sample,versao=old)
                    p0=reg(q)
                    assert not p0["familia_vista"] and not p0["execucao"] and not p0["promocao"]
                    y,base=oraculo_com_baseline(strategy,ds,check,1000+i*71+n)
                    rows.append(dict(familia=family,estrategia=strategy,real=y,confianca_nativa=base,beta_sem_contexto=global_prob[strategy],
                         confiabilidade=p0["confiabilidade"],aceita=not p0["abster"],regra_aceita=not p0["regra_deterministica_abster"]))
        r=dict(s,acao="registrar",familia="projeto_a",estrategia="mre_curta",amostras=35,util=True)
        r["evidencia"]=c31.record(m.db,"0"*64,"grafo","extra","Segunda revisão sintética.")
        reg(r)
        new=reg(dict(s,acao="congelar",reservadas=list(HOLD),pai=old))["versao"]
        assert new!=old and m.db.execute("SELECT model FROM mmc_context_snapshot_v1 WHERE id=?",(old,)).fetchone()[0]==frozen
        q=dict(s,acao="consultar",familia="controle",estrategia="mre_longa",amostras=40,conflitos=1,versao=new)
        assert reg(q)["abster"]
        for bad in [dict(r,util=False),dict(r,evidencia="1"*64),dict(q,laboratorio=False)]:
            try:reg(bad);raise AssertionError("guardas aceitam inválido")
            except ValueError:pass
        assert m.db.execute("SELECT count(*) FROM mmc31_evidence").fetchone()[0]==73
        with m.db:m.db.execute("DELETE FROM mmc31_evidence WHERE id=?",(r["evidencia"],))
        assert m.db.execute("SELECT count(*) FROM mmc_context_feedback_v1").fetchone()[0]==73
        after=reg(dict(s,acao="congelar",reservadas=list(HOLD),pai=new))["versao"]
        assert json.loads(m.db.execute("SELECT model FROM mmc_context_snapshot_v1 WHERE id=?",(after,)).fetchone()[0])["n"]==72
    finally:m.close()
    def stats(k):
        ys=[x["real"] for x in rows if x[k]]
        return {"cobertura":len(ys)/len(rows),"aceitos":len(ys),"falhas_aceitas":sum(not z for z in ys),
                "risco_seletivo":round(sum(not z for z in ys)/len(ys),6) if ys else None}
    raw=json.loads(frozen)
    k=stats("aceita")["aceitos"]
    same_cov=sorted((x for x in rows if x["regra_aceita"]),key=lambda x:-x["confianca_nativa"])[:k]
    return dict(treino_familias=len(TRAIN),treino_casos=raw["n"],holdout_familias=len(HOLD),holdout_casos=len(rows),
                corpo_versionado=old,segunda_versao=new,baseline=stats("regra_aceita"),candidato=stats("aceita"),
                brier={z:sum((x[z]-x["real"])**2 for x in rows)/len(rows) for z in
                       ("confiabilidade","confianca_nativa","beta_sem_contexto")},
                baseline_nativo_mesma_cobertura={"aceitos":len(same_cov),"falhas_aceitas":sum(not x["real"] for x in same_cov)},
                feedback_versionado=True,fontes_sinteticas=True,linhas=rows)

class Reliability(unittest.TestCase):
    def test_native_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);db=p/"mem.sqlite";m=fabrica.Memory(db)
            try:
                evid=c31.record(m.db,"0"*64,"grafo","cn","Síntese de teste fictício.")
                m.db.commit()
            finally:m.close()
            cmd=[sys.executable,str(Path(fabrica.__file__)),"--db",str(db),"--saida",str(p/"out.json"),"--lab-confiabilidade",str(p/"req.json")]
            q=dict(acao="registrar",laboratorio=True,familia="cli",estrategia="integridade_referencial",amostras=80,conflitos=0,util=True,evidencia=evid)
            def call(req):
                (p/"req.json").write_text(json.dumps(req),encoding="utf8");subprocess.run(cmd,check=True,capture_output=True)
                return json.loads((p/"out.json").read_text(encoding="utf8"))
            self.assertIn("feedback_id",call(q))
            v=call(dict(acao="congelar",laboratorio=True))["versao"]
            self.assertTrue(call(dict(q,acao="consultar",versao=v))["abster"])
    def test_blind_versioned(self):
        with tempfile.TemporaryDirectory() as tmp:r=run(Path(tmp)/"audit.sqlite")
        self.assertEqual((r["treino_casos"],r["holdout_casos"]),(72,32))
        self.assertLessEqual(r["candidato"]["aceitos"],r["baseline"]["aceitos"])

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:print(json.dumps(run(Path(tmp)/"audit.sqlite"),ensure_ascii=False,indent=2))
