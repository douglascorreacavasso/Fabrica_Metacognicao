"""Confidence BEFORE external proof; selective policy; no I/O or external dependencies."""
from __future__ import annotations
import hashlib, json, math

LIMIAR_CONFIANCA = 0.50  # maioria preditiva; prova externa de 90% continua obrigatória
LIMIAR_ACERTO = 0.90
MIN_GRUPOS_CALIBRACAO = 8

def fingerprint(motor, origem, dados):
    """Local-only digest, no raw inputs/labels in the calibration journal."""
    payload = json.dumps(dados, sort_keys=True, allow_nan=False, ensure_ascii=False)
    digest = hashlib.sha256((motor + "|" + payload).encode()).hexdigest()
    source = hashlib.sha256((motor + "|" + origem).encode()).hexdigest() if origem else digest
    return source, digest

def beta_binomial_tail(sucessos, n, prova, alvo=LIMIAR_ACERTO):
    """Posterior predictive chance of meeting the case-accuracy target on proof.
    Uniform Beta prior, not a certified guarantee; selected hypothesis can be optimistic.
    """
    if n < 1 or prova < 1 or not 0 <= sucessos <= n:
        return 0.0
    a, b = sucessos + 1, n - sucessos + 1
    kmin = math.ceil(alvo * prova - 1e-12)
    lb = lambda x,y: math.lgamma(x)+math.lgamma(y)-math.lgamma(x+y)
    z = lb(a,b)
    p = sum(math.exp(math.lgamma(prova+1)-math.lgamma(k+1)-math.lgamma(prova-k+1)+lb(a+k,b+prova-k)-z) for k in range(kmin, prova+1))
    return min(1.0,max(0.0,p))

def probabilidade(registros, motor, origem_id, dados_id, bruto):
    """A single past group contributes once; same source or identical data excluded.
    Shrink only when enough independent groups exist. Fall back to explicit estimate.
    """
    if not math.isfinite(bruto) or not 0<=bruto<=1:
        return 0.0,0,"invalida"
    bin_id=min(4,int(bruto*5))
    vistos=set(); dados_vistos=set(); ys=[]
    for r in reversed(registros):
        if r.get("motor")!=motor or r.get("origem_id")==origem_id or r.get("dados_id")==dados_id:
            continue
        g,d=r.get("origem_id"),r.get("dados_id")
        if not g or not d or g in vistos or d in dados_vistos:
            continue
        p=r.get("bruto"); y=r.get("confirmou")
        if type(p) not in (float,int) or not math.isfinite(p) or not 0<=p<=1 or y not in (0,1):
            continue
        vistos.add(g); dados_vistos.add(d)
        if min(4,int(p*5))==bin_id:
            ys.append(y)
    n=len(ys)
    if n<MIN_GRUPOS_CALIBRACAO:
        return bruto,n,"estimativa_beta_sem_calibracao_empirica"
    # Beta shrinkage toward raw score (4 pseudocases), then cap at raw:
    # uncertainty cannot manufacture acceptance.
    p=min(bruto,(sum(ys)+4*bruto)/(n+4))
    return p,n,"calibracao_grupos_anteriores"

def metricas(registros):
    r=list(registros); n=len(r)
    aceita=[x for x in r if x.get("aceitou")]
    com_prova=[x for x in r if x.get("confirmou") in (0,1)]
    erro=sum(not x["confirmou"] for x in aceita)
    return {"n":n,"abstencoes":n-len(aceita),"cobertura":len(aceita)/n if n else None,
            "acerto_dos_aceitos":1-erro/len(aceita) if aceita else None,
            "brier":sum((x["p"]-x["confirmou"])**2 for x in com_prova)/len(com_prova) if com_prova else None,
            "n_com_prova":len(com_prova)}
