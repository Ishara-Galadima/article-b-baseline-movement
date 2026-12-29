"""Local versions of the published baselines on simulated insiders. Usage: python published.py EDGES OUT.npz
ISFL-AE (Kim and Kim, 2026): shared encoder, one decoder per employee, the thesis's architecture file; inputs = the five daily counts (log).
BRITD network (Song et al., 2024): three-layer bidirectional LSTM and feed-forward network, inputs = the five counts outside and inside working hours.
The files hold no hours, so BRITD's own time interval per employee cannot be used here. No labels are read."""
import sys,time,tempfile,pathlib,numpy as np,pandas as pd,torch; from torch import nn
sys.path.insert(0,'/mnt/project-files/thesis/survey_empirical'); import isfl_ae as I
N=['n_logon','n_device','n_file','n_http','n_email']
class Britd(nn.Module):
    def __init__(s,t,f): super().__init__(); s.r=nn.LSTM(f,64,3,bidirectional=True,batch_first=True); s.enc=nn.Sequential(nn.Linear(t*128,64),nn.ReLU()); s.dec=nn.Linear(64,t*f); s.t,s.f=t,f
    def forward(s,x): return s.dec(s.enc(s.r(x)[0].flatten(1))).reshape(-1,s.t,s.f)
def britd(z,a,b,te,seed=42,epochs=20):
    torch.manual_seed(seed); rng=np.random.default_rng(seed); z=torch.from_numpy(z.astype('float32')); net=Britd(*z.shape[1:]); o=torch.optim.Adam(net.parameters(),lr=.001); best=np.inf
    err=lambda i:(net(z[i])-z[i]).square().mean((1,2))
    for _ in range(epochs):
        for i in np.array_split(rng.permutation(a),len(a)//256+1): o.zero_grad(); err(i).mean().backward(); o.step()
        with torch.no_grad(): v=sum(err(i).sum().item() for i in np.array_split(b,len(b)//4096+1))
        if v<best: best=v; ck={k:q.clone() for k,q in net.state_dict().items()}
    net.load_state_dict(ck)
    with torch.no_grad(): return np.concatenate([err(i).numpy() for i in np.array_split(te,len(te)//4096+1)])
def isfl(x,u,a,b,te,seed=42):
    lo,sp=I.fit_scaler(x,a); x=((x-lo)/sp).astype('float32'); m,_=I.global_fit(x,a,b,epochs=30,seed=seed); [p.requires_grad_(False) for p in m.encoder.parameters()]; z,_=I.infer_global(m,x,np.arange(len(x)),'cpu')
    with tempfile.TemporaryDirectory() as q: return I.personalized_fit(m,x,z,u,a,b,te,pathlib.Path(q)/'g',epochs=300)[0]
if __name__=='__main__':
    torch.set_num_threads(1); T=time.time(); g=pd.read_csv(sys.argv[1],dtype={'user':str,'pc':str}); g['d']=g.day-g.day.min(); w=g.groupby(['user','d'])[N].sum().reset_index().sort_values(['user','d']).reset_index(drop=True)
    k=pd.MultiIndex.from_frame(w[['user','d']]); per=np.stack([np.log1p(g[g.work==p].groupby(['user','d'])[N].sum().reindex(k,fill_value=0).to_numpy(float)) for p in(0,1)],1); x=np.log1p(w[N].to_numpy(float)); d=w.d.to_numpy(); u=pd.factorize(w.user,sort=True)[0]
    a,b,te=np.flatnonzero(d<120),np.flatnonzero((d>=120)&(d<150)),np.flatnonzero(d>=200); s1=britd(per,a,b,te); print('BRITD',int(time.time()-T),flush=True); s2=isfl(x,u,a,b,te); print('ISFL-AE',int(time.time()-T),flush=True)
    np.savez_compressed(sys.argv[2],day=d[te],user=w.user.to_numpy(str)[te],BRITD=s1,ISFL=s2)
