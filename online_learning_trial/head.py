"""A network that keeps learning. The autoencoder of the detector is trained once on days 0-149; its last layer then continues to learn for every employee, one step a day.
Output = W_u f(x), f(x) scaled to length 1. Step: W_u <- W_u + rate (x - W_u f) f'  (normalised gradient step). Limit: ||W_u - W_u0|| <= R_u (projection after each step).
Certificate: for any earlier activity the error ||x - W_u f|| is at least ||x - W_u0 f|| - R_u."""
import numpy as np,torch,pandas as pd
from sklearn.preprocessing import StandardScaler
def network(X,train,seed=42):
    s=StandardScaler().fit(X[train]); a=torch.from_numpy(np.clip(s.transform(X),-10,10).astype('float32')); torch.manual_seed(seed); A=torch.nn; n=X.shape[1]
    f=A.Sequential(A.Linear(n,128),A.GELU(),A.Linear(128,32),A.Linear(32,128),A.GELU()); W=A.Linear(128,n,bias=False); o=torch.optim.AdamW([*f.parameters(),*W.parameters()],lr=.001); ids=torch.from_numpy(np.flatnonzero(train)); N=torch.nn.functional.normalize
    for _ in range(10):
        for i in ids[torch.randperm(len(ids))].split(512): o.zero_grad(); (W(N(f(a[i]),dim=1))-a[i]).square().mean().backward(); o.step()
    return lambda x:torch.from_numpy(np.clip(s.transform(x),-10,10).astype('float32')),(lambda b:N(f(b),dim=1)),W.weight.detach()
def personal(a,F,W,d,ui,n,rate0=.1):
    """Start of each employee: the same steps on days 0-149. Returns the offsets and the typical error (median of days 100-149)."""
    D=torch.zeros(n,W.shape[0],W.shape[1]); E=np.full(len(d),np.nan,'float32')
    for q in range(150):
        j=np.flatnonzero(d==q)
        if not len(j): continue
        i=torch.from_numpy(ui[j]); f=F[j]; e=a[j]-f@W.T-(D[i]@f[:,:,None])[:,:,0]; E[j]=e.norm(dim=1).numpy(); D[i]+=rate0*e[:,:,None]*f[:,None,:]
    k=(d>=100)&(d<150); g=pd.Series(E[k]).groupby(ui[k]).median().reindex(range(n)); return D,g.fillna(g.median()).to_numpy('float32')
def online(a,F,W,D0,R,d,ui,rate,limit):
    """limit: multiple of the typical error, 0 = frozen, None = no limit. Returns the error of each day (scored before the update), the lower bound and the distance moved."""
    D=D0.clone(); s=np.full(len(d),np.nan,'float32'); s0=s.copy(); mv=s.copy(); R=torch.from_numpy(R)
    for q in np.unique(d[d>=150]):
        j=np.flatnonzero(d==q); i=torch.from_numpy(ui[j]); f=F[j]; b=a[j]-f@W.T; M=D[i]; e=b-(M@f[:,:,None])[:,:,0]; s[j]=e.norm(dim=1).numpy(); G=M-D0[i]; r=G.flatten(1).norm(dim=1); mv[j]=r.numpy(); s0[j]=(b-(D0[i]@f[:,:,None])[:,:,0]).norm(dim=1).numpy()
        if limit==0: continue
        G=G+rate*e[:,:,None]*f[:,None,:]
        if limit is not None: r=G.flatten(1).norm(dim=1); G=G*torch.clamp(limit*R[i]/r.clamp(min=1e-9),max=1)[:,None,None]
        D[i]=D0[i]+G
    low=np.maximum(0,s0-(0 if not limit else limit)*R.numpy()[ui]) if limit is not None else np.zeros_like(s); return s,low,mv
