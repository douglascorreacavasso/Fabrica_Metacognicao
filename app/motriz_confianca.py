"""Bridge optional to VERIFIED, user-provided CERTEZA/ORÁCULO 0.1.0.
No imports/discovery/execution from paths; host explicitly injects verified executors.
Each sends only numerical previous proof outcomes, never current proof or raw inputs.
"""
from __future__ import annotations
import math

def _prior(journal,motor,origem_id,dados_id):
    seen_source=set();seen_data=set();rows=[]
    for r in reversed(journal):
        if r.get('motor')!=motor or r.get('origem_id')==origem_id or r.get('dados_id')==dados_id:continue
        g,d=r.get('origem_id'),r.get('dados_id')
        p,y=r.get('bruto'),r.get('confirmou')
        if not g or not d or g in seen_source or d in seen_data or type(p) not in (float,int) or not math.isfinite(p) or not 0<=p<=1 or type(y) is not int or y not in (0,1):continue
        seen_source.add(g);seen_data.add(d);rows.append((float(p),y))
        if len(rows)>=300:break
    return list(reversed(rows))

class MotrizConfianca:
    """Opt-in conservative veto only. Unknown/malformed callback -> no new confirmation.
    With no selected callback the main R1 policy stays unchanged.
    """
    def __init__(self,certeza=None,oraculo=None):
        if certeza is not None and not callable(certeza):raise ValueError("CERTEZA precisa executor aprovado")
        if oraculo is not None and not callable(oraculo):raise ValueError("ORÁCULO precisa executor aprovado")
        self.certeza=certeza;self.oraculo=oraculo
    def avaliar(self, journal, motor, origem_id, dados_id, bruto):
        if not math.isfinite(bruto) or not 0<=bruto<=1: return False,{'estado':'score_invalido'}
        rows=_prior(journal,motor,origem_id,dados_id)
        out={'grupos':len(rows),'certeza':{'estado':'desligado'},'oraculo':{'estado':'desligado'}}
        permitir=True
        if self.certeza:
            if len(rows)<9:
                out['certeza']={'estado':'grupos_insuficientes','versao':'0.1.0'}
                permitir=False
            else:
                try:
                    v=self.certeza({'chances':[[1-p,p] for p,y in rows],
                        'certas':[y for p,y in rows],'novas':[[1-bruto,bruto]]},{'acerto':.9})
                    cs=v.get('conjuntos') if isinstance(v,dict) else None
                    if not isinstance(cs,list) or len(cs)!=1 or not isinstance(cs[0],list) or any(type(i)is not int or i not in (0,1) for i in cs[0]) or len(set(cs[0]))!=len(cs[0]):
                        raise ValueError('contrato')
                    c=cs[0];permitir=permitir and c==[1]
                    out['certeza']={'estado':'avaliado','versao':'0.1.0','conjunto':c,'alvo_cobertura':.9}
                except Exception:
                    out['certeza']={'estado':'erro_contrato','versao':'0.1.0'}
                    permitir=False
        if self.oraculo:
            if len(rows)<20 or len({y for p,y in rows})<2:
                out['oraculo']={'estado':'grupos_ou_classes_insuficientes','versao':'0.1.0'}
                permitir=False
            else:
                try:
                    v=self.oraculo({'exemplos':[[p] for p,y in rows],
                        'respostas':[y for p,y in rows],'prever':[[bruto]],'em_ordem_no_tempo':False},{'acerto':.9,'semente':1})
                    pred=v.get('previsoes') if isinstance(v,dict) else None
                    if not isinstance(pred,list) or len(pred)!=1 or not isinstance(pred[0],dict):raise ValueError('contrato')
                    a=pred[0];f=a.get('faixa');s=a.get('sei');p=a.get('previsao')
                    if type(s)is not bool or not isinstance(f,list) or len(f)!=2 or any(type(x) not in (int,float) or not math.isfinite(x) for x in [p,*f]) or f[0]>f[1]:raise ValueError('contrato')
                    # ORÁCULO is regression on binary outcomes, not a calibrated class probability.
                    permitir=permitir and s and f[0]>=.5
                    out['oraculo']={'estado':'avaliado','versao':'0.1.0','sei':s,'faixa_regressao':f,'estimativa_regressao':p}
                except Exception:
                    out['oraculo']={'estado':'erro_contrato','versao':'0.1.0'}
                    permitir=False
        return bool(permitir),out
