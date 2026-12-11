import numpy as np

def detrend(x):
    a = np.asarray(x, dtype=float)
    if a.ndim != 1 or not np.all(np.isfinite(a)):
        raise ValueError('Série unidimensional finita obrigatória')
    if len(a)<2: return a-a.mean() if len(a) else a.copy()
    t=np.arange(len(a),dtype=float); t-=t.mean(); a=a-a.mean()
    return a-t*(a@t)/(t@t)

def valid_corr(a,b):
    a,b=np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    if a.ndim!=1 or a.shape!=b.shape or len(a)<2 or not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)): return 0.0
    a=a-a.mean(); b=b-b.mean(); d=np.linalg.norm(a)*np.linalg.norm(b)
    return float(np.clip(a@b/d,-1,1)) if d>1e-15 else 0.0

def period_candidates(x,max_period=32):
    # Compatibilidade aproximada, não baseline histórico original.
    from mcr_melhorias import _candidatos
    return _candidatos(detrend(x),max_period,.7,.6)
