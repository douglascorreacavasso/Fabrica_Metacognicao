"""MMC/NOS: shadow calibration, contextual abstention and frozen review versions."""
import hashlib,json,math,re
from collections import defaultdict

SCHEMA="mmc-confiabilidade/1"
HEX=re.compile(r"[a-f0-9]{64}\Z")
ID=re.compile(r"[a-z0-9_]{1,64}\Z")
MAX=6000
PRIOR_ALPHA=2
PRIOR_BETA=2
STRATEGIES={
    "mre_curta":"grafo",
    "mre_longa":"grafo",
    "recuperacao_lexical":"texto",
    "sintese_limitada":"grafo",
    "integridade_referencial":"grafo",
}
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(",",":"))
def fingerprint(x):return hashlib.sha256(canonical(x).encode()).hexdigest()

def setup(db):
    db.execute("""CREATE TABLE IF NOT EXISTS mmc_context_feedback_v1(
      id TEXT PRIMARY KEY, evidence TEXT NOT NULL,
      entry TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS mmc_context_snapshot_v1(
      id TEXT PRIMARY KEY, parent TEXT REFERENCES mmc_context_snapshot_v1(id),
      model TEXT NOT NULL)""")

def _context(q):
    if not isinstance(q,dict) or q.get("laboratorio") is not True:
        raise ValueError("Modo experimental exige fonte sintética ou controlada verificada")
    st=q.get("estrategia"); group=q.get("familia")
    if not isinstance(st,str) or st not in STRATEGIES or not isinstance(group,str) or not ID.fullmatch(group):
        raise ValueError("Estratégia ou família inválida")
    n=q.get("amostras"); conflicts=q.get("conflitos")
    if type(n) is not int or not 1<=n<=10000 or type(conflicts) is not int or not 0<=conflicts<=n:
        raise ValueError("Amostras/conflitos inválidos")
    ca=('baixo' if n<24 else 'adequado')+('conflito' if conflicts else '_limpo')
    return st,group,ca

def register(db,q):
    strategy,family,bucket=_context(q)
    evid=q.get("evidencia"); verdict=q.get("util")
    if not isinstance(evid,str) or not HEX.fullmatch(evid) or type(verdict) is not bool:
        raise ValueError("Exige ID de evidência e julgamento booleano explícito")
    if not db.execute("SELECT 1 FROM mmc31_evidence WHERE id=? AND modality=?",(evid,STRATEGIES[strategy])).fetchone():
        raise ValueError("Evidência não encontrada para a modalidade desta estratégia")
    key=fingerprint([evid,strategy])
    entry=canonical({"evidencia":evid,"familia":family,"estrategia":strategy,"contexto":bucket,"util":verdict})
    old=db.execute("SELECT entry FROM mmc_context_feedback_v1 WHERE id=?",(key,)).fetchone()
    if old and old[0]!=entry:raise ValueError("Contradição no mesmo registro; preserve o histórico e revise a evidência")
    if old:return key
    if db.execute("SELECT count(*) FROM mmc_context_feedback_v1").fetchone()[0]>=MAX:raise ValueError("Limite de experiências")
    db.execute("INSERT INTO mmc_context_feedback_v1 VALUES(?,?,?)",(key,evid,entry))
    return key

def freeze(db,parent=None,exclude=()):
    if not isinstance(exclude,(list,tuple)) or len(exclude)>200 or any(not isinstance(x,str) or not ID.fullmatch(x) for x in exclude):
        raise ValueError("Famílias reservadas inválidas")
    if parent is not None: load(db,parent)
    rows=[(k,json.loads(raw)) for k,raw in db.execute("SELECT f.id,f.entry FROM mmc_context_feedback_v1 f JOIN mmc31_evidence e ON e.id=f.evidence ORDER BY f.id")]
    rows=[(k,p) for k,p in rows if p["familia"] not in exclude]
    stats=defaultdict(lambda:[set(),0,0])
    for _,r in rows:
        x=stats[(r["estrategia"],r["contexto"])];x[0].add(r["familia"]);x[1]+=1;x[2]+=int(r["util"])
    model={"schema":SCHEMA,"parent":parent,"exclude":sorted(set(exclude)),"familias":sorted({r["familia"] for _,r in rows}),
           "feedback_sha256":fingerprint(rows),"n":len(rows),"sinais":[dict(estrategia=a,contexto=b,familias=len(g),n=n,uteis=y)
                                            for (a,b),(g,n,y) in sorted(stats.items())]}
    k=fingerprint(model)
    db.execute("INSERT OR IGNORE INTO mmc_context_snapshot_v1 VALUES(?,?,?)",(k,parent,canonical(model)))
    return k

def load(db,version):
    if not isinstance(version,str) or not HEX.fullmatch(version):raise ValueError("Versão inválida")
    r=db.execute("SELECT model FROM mmc_context_snapshot_v1 WHERE id=?",(version,)).fetchone()
    if not r:raise ValueError("Versão inexistente")
    m=json.loads(r[0])
    if m.get("schema")!=SCHEMA or fingerprint(m)!=version:raise ValueError("Integridade da versão inválida")
    return m

def advise(db,q,version):
    strategy,family,bucket=_context(q); model=load(db,version)
    by={(x["estrategia"],x["contexto"]):x for x in model["sinais"]}
    support=by.get((strategy,bucket),{"n":0,"uteis":0,"familias":0})
    n=support["n"]; success=support["uteis"]
    score=(success+PRIOR_ALPHA)/(n+PRIOR_ALPHA+PRIOR_BETA)
    # Lower one-sided Wilson bound from observed successes, not from training priors.
    z=1.282
    p=success/n if n else 0
    bound=(p+z*z/(2*n)-z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n) if n else 0
    hard=q["conflitos"]>0 or q["amostras"]<24
    abstain=hard or support["familias"]<2 or n<6 or bound<.65
    return {"schema":SCHEMA,"estrategia":strategy,"contexto":bucket,"versao":version,
            "confiabilidade":round(score,6),"limite_inferior":round(bound,6),"amostras_feedback":n,
            "familias_feedback":support["familias"],"familia_vista":family in model["familias"],
            "abster":abstain,"regra_deterministica_abster":hard,
            "motivo":"limite de suporte ou conflito" if abstain else "sugestão consultiva em laboratório",
            "execucao":False,"promocao":False}
