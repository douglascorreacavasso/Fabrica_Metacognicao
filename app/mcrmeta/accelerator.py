import numpy as np
from .signals import valid_corr
class Accelerator:
    def __init__(self,device='cpu'):
        if device not in ('cpu','cuda'): raise ValueError('Dispositivo inválido')
        self.device=device
    def window_correlation(self,x,p):
        x,p=np.asarray(x,float),np.asarray(p,float)
        if len(p)<2 or len(x)<len(p): return np.zeros(max(0,len(x)-len(p)+1))
        if self.device=='cuda':
            import torch
            if not torch.cuda.is_available(): raise RuntimeError('CUDA indisponível')
            a=torch.as_tensor(x,device='cuda',dtype=torch.float64); b=torch.as_tensor(p,device='cuda',dtype=torch.float64); b=b-b.mean(); out=[]
            for start in range(0,len(x)-len(p)+1,16384):
                w=a[start:min(len(x),start+16384+len(p)-1)].unfold(0,len(p),1); w=w-w.mean(dim=1,keepdim=True); den=torch.linalg.vector_norm(w,dim=1)*torch.linalg.vector_norm(b); out.append(torch.where(den>1e-15,(w@b)/den,0).clamp(-1,1).cpu().numpy())
            return np.concatenate(out)
        return np.array([valid_corr(x[i:i+len(p)],p) for i in range(len(x)-len(p)+1)])
