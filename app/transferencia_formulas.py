"""Transferência quarantinada Fábrica de Fórmulas → Meta (sem promoção)."""
from __future__ import annotations

import ast
import copy
import hashlib
import json
import math
import numbers
import re
import struct

import numpy as np
import mfo

CHAVE = "transferencias_formulas_v1"
SCHEMA = "formula-transfer-v1"
PIN = ("douglascorreacavasso/FABRICA_DE_FORMULAS",
       "4f2e3ee768d7a4a01d87fa3456dcbf25fafff5f1",
       "2e489d39592aa8963d2493abc5d04e5d4c0c9892")
PINS_AUDITADOS = frozenset([PIN])
SHA256 = re.compile(r"^[0-9a-f]{64}$")
MAX_REGISTROS = 500
MAX_PONTOS = 1000

def _canon(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":"))

def _digest(value):
    return hashlib.sha256(_canon(value).encode("utf-8")).hexdigest()

def _numero(x):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,numbers.Real) or not math.isfinite(float(x)):
        raise ValueError("número real finito exigido")
    return float(x)

def _fp(x):
    x=_numero(x)
    return hashlib.sha256(b"formula-input-v1:"+struct.pack("!d",x if x else 0.0)).hexdigest()

def _texto(v,lim=120):
    if not isinstance(v,str) or not 1<=len(v)<=lim or any(ord(c)<32 for c in v):
        raise ValueError("texto inválido")
    return v

def _contexto(v):
    # A context is declarative, not a command. No conversion, paths or inference.
    if not isinstance(v,dict) or not 1<=len(v)<=16:
        raise ValueError("contexto explícito exigido")
    for k,x in v.items():
        _texto(k,64)
        if isinstance(x,str): _texto(x)
        elif isinstance(x,(list,tuple)):
            if not 1<=len(x)<=8:raise ValueError("contexto muito longo")
            for y in x:_numero(y)
        else:_numero(x)
    return json.loads(_canon(v))

def _unidades(u):
    if not isinstance(u,dict) or set(u)!={"x","y"}:
        raise ValueError("unidades x e y explícitas exigidas")
    return {k:_texto(v,24) for k,v in u.items()}

def _expr(expr,var):
    """Polynomial DSL only. Exact MFO Expr, no eval, bounded tree/power."""
    if not isinstance(expr,str) or not 1<=len(expr)<=2048:
        raise ValueError("expressão inválida")
    if not isinstance(var,str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}",var):
        raise ValueError("variável inválida")
    try: root=ast.parse(expr,mode="eval")
    except (SyntaxError,RecursionError) as e:raise ValueError("sintaxe inválida") from e
    if sum(1 for _ in ast.walk(root))>96:raise ValueError("expressão complexa demais")
    def walk(n):
        if isinstance(n,ast.Constant) and type(n.value) in (float,int):return mfo.C(_numero(n.value)),0
        if isinstance(n,ast.Name) and n.id==var:return mfo.X(),1
        if isinstance(n,ast.UnaryOp) and type(n.op) in (ast.USub,ast.UAdd):
            e,d=walk(n.operand)
            return (mfo.Expr("*",(mfo.C(-1.),e)),d) if isinstance(n.op,ast.USub) else (e,d)
        if isinstance(n,ast.BinOp):
            a,da=walk(n.left)
            if isinstance(n.op,ast.Pow):
                if not isinstance(n.right,ast.Constant) or type(n.right.value) is not int or not 0<=n.right.value<=3 or da*n.right.value>3:
                    raise ValueError("potência não permitida (grau máximo 3)")
                out=mfo.C(1.) if n.right.value==0 else a
                for _ in range(1,n.right.value):out=mfo.Expr("*",(out,a))
                return out,da*n.right.value
            b,db=walk(n.right)
            if isinstance(n.op,ast.Add):return mfo.Expr("+",(a,b)),max(da,db)
            if isinstance(n.op,ast.Sub):return mfo.Expr("-",(a,b)),max(da,db)
            if isinstance(n.op,ast.Mult) and da+db<=3:return mfo.Expr("*",(a,b)),da+db
            if isinstance(n.op,ast.Div) and isinstance(n.right,ast.Constant) and abs(_numero(n.right.value))>=1e-12:
                return mfo.Expr("/",(a,b)),da
        raise ValueError("somente polinômio univariado de grau até 3")
    e,d=walk(root.body)
    if e.tamanho>128:raise ValueError("AST convertido excede limite")
    return e,d

def _mfo_json(e):
    return {"op":e.op,"val":e.val,"args":[_mfo_json(a) for a in e.args]}

def _mfo_from_json(d):
    return mfo.Expr(d["op"],tuple(_mfo_from_json(a) for a in d["args"]),d["val"])

def _metricas(m,minimos):
    if not isinstance(m,dict):raise ValueError("métricas ausentes")
    n=m.get("distintos")
    if type(n) is not int or not minimos<=n<=MAX_PONTOS:
        raise ValueError("prova independente insuficiente")
    hit=_numero(m.get("acerto"))
    mae=_numero(m.get("mae"))
    invalidos=m.get("invalidos")
    if not .95<=hit<=1 or mae<0 or type(invalidos) is not int or invalidos!=0:
        raise ValueError("evidência não confirmada")
    return {"distintos":n,"acerto":hit,"mae":mae,"invalidos":0}

def _validar(packet,pins):
    if not isinstance(packet,dict) or set(packet)!={"schema","origem","variavel","expressao","familia","dominio","unidades","contexto","tolerancias","metricas","fingerprints","id"}:
        raise ValueError("contrato de transferência inválido")
    body={k:v for k,v in packet.items() if k!="id"}
    if packet["schema"]!=SCHEMA or packet["id"]!=_digest(body):
        raise ValueError("identidade do candidato inválida")
    src=packet["origem"]
    if not isinstance(src,dict) or set(src)!={"repo","commit","engine_blob"} or tuple(src[k] for k in ("repo","commit","engine_blob")) not in pins:
        raise ValueError("origem sem pin auditado")
    e,degree=_expr(packet["expressao"],packet["variavel"])
    if {1:"linear",2:"quadrática",3:"cúbica"}.get(degree,"constante")!=packet["familia"]:
        raise ValueError("família incompatível com expressão")
    domain=packet["dominio"]
    if not isinstance(domain,list) or len(domain)!=2:
        raise ValueError("domínio explícito exigido")
    lo,hi=map(_numero,domain)
    if not lo<hi or max(abs(lo),abs(hi))>1e9:raise ValueError("domínio inválido")
    _unidades(packet["unidades"]);_contexto(packet["contexto"])
    tol=packet["tolerancias"]
    if not isinstance(tol,dict) or set(tol)!={"abs","rel"}:raise ValueError("tolerâncias ausentes")
    ab,rl=map(_numero,(tol["abs"],tol["rel"]))
    if ab<0 or not 0<=rl<=.05:raise ValueError("tolerâncias permissivas ou inválidas")
    met=packet["metricas"]
    if not isinstance(met,dict) or set(met)!={"treino","selecao","teste"}:raise ValueError("partições ausentes")
    sizes=[_metricas(met[k],m)["distintos"] for k,m in (("treino",6),("selecao",3),("teste",3))]
    f=packet["fingerprints"]
    if not isinstance(f,list) or len(f)!=sum(sizes) or len(f)>MAX_PONTOS or any(not isinstance(x,str) or not SHA256.fullmatch(x) for x in f) or len(set(f))!=len(f):
        raise ValueError("identidades das entradas do doador insuficientes")
    preds=e.avaliar([lo,(hi+lo)/2,hi])
    if not np.isfinite(preds).all():raise ValueError("previsões inválidas")
    return e

def preparar_candidato(resultado, entradas_doador,*,unidades,contexto,pin=PIN):
    """Recebe resultado da Fábrica e entradas observadas localmente.
    Não inclui respostas/linhas nem grava disco, não aceita candidato não provado.
    Os hashes numéricos são controles de reutilização locais, não anonimização.
    """
    if resultado.get("estado")!="validada_empiricamente" or len(resultado.get("variaveis",[]))!=1:
        raise ValueError("doador não confirmado ou não univariado")
    var=resultado["variaveis"][0]
    inputs=[_numero(x) for x in entradas_doador]
    if not inputs or len(inputs)>MAX_PONTOS:raise ValueError("entradas do doador inválidas")
    dom=[_numero(x) for x in resultado["dominio_observado"][var]]
    if [min(inputs),max(inputs)]!=dom:
        raise ValueError("domínio não coincide com entradas do doador")
    body={"schema":SCHEMA,"origem":dict(zip(("repo","commit","engine_blob"),pin)),
          "variavel":var,"expressao":resultado["expressao"],"familia":resultado["familia"],
          "dominio":dom,"unidades":_unidades(unidades),"contexto":_contexto(contexto),
          "tolerancias":{k:_numero(resultado["tolerancias"][k]) for k in ("abs","rel")},
          "metricas":{k:_metricas(resultado[k],m) for k,m in (("treino",6),("selecao",3),("teste",3))},
          "fingerprints":sorted({_fp(x) for x in inputs})}
    packet={**body,"id":_digest(body)}
    _validar(packet,PINS_AUDITADOS)
    return packet

def importar_candidato(meta,packet,*,pins=PINS_AUDITADOS):
    """Registra unicamente na quarentena real do objeto Meta; idempotente."""
    e=_validar(packet,pins)
    reg=meta.exp.get(CHAVE,{})
    if not isinstance(reg,dict):raise ValueError("quarentena incompatível")
    ident=packet["id"]
    if ident in reg:return ident
    if len(reg)>=MAX_REGISTROS:raise ValueError("quarentena cheia")
    reg[ident]={"estado":"candidata","packet":copy.deepcopy(packet),"expr_mfo":_mfo_json(e),"avaliacoes":[],"usadas":[]}
    meta.exp[CHAVE]=reg
    return ident

def avaliar_candidato(meta,ident,dados,*,unidades,contexto,pins=PINS_AUDITADOS):
    """Prova local inédita; jamais promove para biblioteca ativa."""
    reg=meta.exp.get(CHAVE,{})
    if ident not in reg:raise ValueError("candidato não encontrado")
    item=reg[ident];pkt=item["packet"]
    # Reconstruct from immutable validated packet (rather than trusting stored AST).
    e=_validar(pkt,pins)
    def concluir(estado,motivo,**kw):
        r={"estado":estado,"motivo":motivo,"candidato":ident,"promovido":False,**kw}
        item["avaliacoes"]=(item["avaliacoes"]+[r])[-50:]
        return r
    try:
        if _unidades(unidades)!=pkt["unidades"]:return concluir("nao_sei","unidades_incompativeis")
        if _contexto(contexto)!=pkt["contexto"]:return concluir("nao_sei","contexto_incompativel")
        if not isinstance(dados,(list,tuple)) or not 6<=len(dados)<=MAX_PONTOS:return concluir("nao_sei","amostra_insuficiente")
        X=[];Y=[]
        for row in dados:
            if not isinstance(row,(list,tuple)) or len(row)!=2:raise ValueError("par inválido")
            x,y=map(_numero,row);X.append(x);Y.append(y)
        f=[_fp(x) for x in X]
        if len(f)!=len(set(f)):return concluir("nao_sei","entradas_duplicadas")
        if set(f)&(set(pkt["fingerprints"])|set(item["usadas"])):return concluir("nao_sei","entradas_ja_utilizadas")
        lo,hi=pkt["dominio"]
        if min(X)<lo or max(X)>hi:return concluir("nao_sei","fora_do_dominio")
        if max(X)-min(X)<.25*(hi-lo):return concluir("nao_sei","cobertura_insuficiente")
        y=np.array(Y,float); ab,rl=pkt["tolerancias"]["abs"],pkt["tolerancias"]["rel"]
        p=e.avaliar(X)
        if not np.isfinite(p).all() or not np.isfinite(np.abs(p-y)).all():return concluir("nao_sei","previsoes_invalidas")
        spread=float(np.ptp(y)); max_tol=float(ab+rl*np.max(np.abs(y)))
        if not math.isfinite(spread) or not math.isfinite(max_tol) or spread<=0 or max_tol>=.2*spread:
            return concluir("nao_sei","tolerancia_sem_poder_discriminante")
        if len(item["usadas"])+len(f)>MAX_PONTOS:return concluir("nao_sei","limite_provas")
        item["usadas"].extend(f)
        hit=float(mfo._bate(p,y,ab,rl).mean()); mae=float(np.mean(np.abs(p-y)))
        m={"n":len(X),"acerto":hit,"mae":mae,"intervalo":[float(min(X)),float(max(X))]}
        return concluir("apta_para_revisao" if hit>=.95 else "nao_sei",
                       "confirmada_em_amostras_locais" if hit>=.95 else "contraevidencia_local",metricas=m)
    except (ValueError,TypeError,OverflowError):return concluir("nao_sei","dados_invalidos")

def rascunho_para_revisao(meta,ident):
    """Retorna cópia da fórmula e evidência positiva, nunca a importa na biblioteca."""
    item=meta.exp.get(CHAVE,{}).get(ident)
    if not item or not item["avaliacoes"] or item["avaliacoes"][-1]["estado"]!="apta_para_revisao":
        raise ValueError("prova local recente ausente")
    e=_validar(item["packet"],PINS_AUDITADOS)
    return copy.deepcopy({"estado":"candidata","expr":_mfo_json(e),"texto":item["packet"]["expressao"],"evidencia":item["avaliacoes"][-1],
                          "unidades":item["packet"]["unidades"],"contexto":item["packet"]["contexto"],"dominio":item["packet"]["dominio"],"promovido":False})
