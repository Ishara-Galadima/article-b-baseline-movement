"""Reference rules with every part switchable. Default = CGR as locked (method.py, rule 'New')."""
import numpy as np,pandas as pd
def counts(path):
    N=['n_logon','n_device','n_file','n_http','n_email']; g=pd.read_csv(path,dtype={'user':str,'pc':str}); w=g.groupby(['user','day'])[N].sum().reset_index().sort_values(['user','day']).reset_index(drop=True)
    d=(w.day-w.day.min()).to_numpy(); return d,w.user.to_numpy(str),pd.factorize(w.user,sort=True)[0],np.log1p(w[N].to_numpy(float))
def start(l,d,ui,cold=20,minsd=.25):
    n=ui.max()+1; r=d<150; c=np.bincount(ui[r],minlength=n)[:,None]; m=np.zeros((n,5)); np.add.at(m,ui[r],l[r]); m/=np.maximum(c,1); q=np.zeros((n,5)); np.add.at(q,ui[r],l[r]**2); v=np.maximum(q/np.maximum(c,1)-m**2,0); new=c[:,0]<cold; m[new]=l[r].mean(0); v[new]=l[r].var(0); return m,v,np.maximum(np.sqrt(v),minsd)
def run(l,d,ui,gate='cgr',lo=.5,hi=.8,step=.1,cap=1.,alpha=.1,cold=20,minsd=.25,adapt=False,clipstep=True,trace=False):
    """gate: cgr, size (weight falls from 1 at deviation lo to 0 at hi), none, frozen. Returns D and, with trace, the reference held before each day in starting SDs from its start."""
    m0,v,sa=start(l,d,ui,cold,minsd); m=m0.copy(); v=v.copy(); n=len(m); Z=np.zeros_like(l); e1=np.zeros((n,5)); e2=np.ones((n,5)); M=np.zeros_like(l,'float32') if trace else None
    for q in range(150,d.max()+1):
        j=np.flatnonzero(d==q)
        if not len(j): continue
        i=ui[j]; s=np.maximum(np.sqrt(v[i]),minsd) if adapt else sa[i]; dl=l[j]-m[i]; z=dl/s; Z[j]=z
        if trace: M[j]=(m[i]-m0[i])/sa[i]
        if gate=='frozen': continue
        if gate=='cgr': e1[i]+=alpha*(z-e1[i]); e2[i]+=alpha*(z*z-e2[i]); w=np.clip((e1[i]**2/np.maximum(e2[i],1e-9)-lo)/(hi-lo),0,1)
        elif gate=='size': w=np.clip((hi-np.sqrt((np.maximum(0,z)**2).mean(1)))/(hi-lo),0,1)[:,None]
        else: w=np.ones((len(j),1))
        c=np.clip(dl,-s,s) if clipstep else dl; m[i]+=step*w*c
        if cap: m[i]=np.clip(m[i],m0[i]-cap*sa[i],m0[i]+cap*sa[i])
        if adapt: v[i]=(1-step*w)*(v[i]+step*w*c**2)
    D=(np.maximum(0,Z)**2).sum(1); return (D,M) if trace else D
def adwin(l,d,ui,trace=False,delta=.002):
    from river.drift import ADWIN
    m0,v,sa=start(l,d,ui); Z=np.zeros_like(l); M=np.zeros_like(l,'float32'); st=np.flatnonzero(np.r_[True,ui[1:]!=ui[:-1]]); en=np.r_[st[1:],len(ui)]
    for a,b in zip(st,en):
        i=ui[a]
        for k in range(5):
            A=ADWIN(delta=delta); s,m=sa[i,k],m0[i,k]; few=(d[a:b]<150).sum()<20
            for t in range(a,b):
                x=(l[t,k]-m)/s
                if d[t]>=150:
                    r=0. if (few and A.width<20) else A.estimation if A.width else 0.; Z[t,k]=x-r; M[t,k]=r
                A.update(x)
    D=(np.maximum(0,Z)**2).sum(1); return (D,M) if trace else D
CGR={}
CELLS={'CGR':{},'CGR, no limit':dict(cap=0),'Size gate':dict(gate='size',lo=1,hi=2.5),'CGR, adaptive SD':dict(adapt=True),'MA 0.1, fixed SD':dict(gate='none',cap=0,clipstep=False),'MA 0.1':dict(gate='none',cap=0,clipstep=False,adapt=True),
 'MA 0.02, fixed SD':dict(gate='none',cap=0,clipstep=False,step=.02),'MA 0.02':dict(gate='none',cap=0,clipstep=False,adapt=True,step=.02),'Earlier gate':dict(gate='size',lo=1,hi=2.5,cap=0,adapt=True),'Frozen':dict(gate='frozen')}
SENS={'gate 0.4-0.7':dict(lo=.4,hi=.7),'gate 0.6-0.9':dict(lo=.6,hi=.9),'limit 0.5':dict(cap=.5),'limit 2':dict(cap=2.),'rate 0.05':dict(alpha=.05),'rate 0.2':dict(alpha=.2),'cold 10':dict(cold=10),'cold 40':dict(cold=40),'min SD 0.15':dict(minsd=.15),'min SD 0.5':dict(minsd=.5),'step 0.05':dict(step=.05),'step 0.2':dict(step=.2)}
