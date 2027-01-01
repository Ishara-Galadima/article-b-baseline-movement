"""Development on two open stress cohorts. python dev.py COHORT"""
import sys,time; R_='/mnt/project-files/thesis/article_B/'; sys.path[:0]=[R_+'online_head',R_+'revision']
from head import *; from ref import start,run,CELLS
torch.set_num_threads(2); T0=time.time(); c=int(sys.argv[1]); K='/root/pb/st/sealed/'
T,A=[pd.read_csv(K+f,dtype={'user':str}) for f in('SEALED_malicious_days.csv','SEALED_changed_accounts.csv')]; T=T[T.cohort==c-1]; A=A[A.cohort==c-1]; M=set(A[A.type.str.match('K1_|K2_|U')].user); B=set(A[A.type.str.match('B1')].user); S4=set(A[A.type.str.match('S')].user)
def load(p): z=np.load(p); return z['day'].astype(int),z['user'].astype(str),z['X'].astype('float32'),z['l'].astype(float)
d,u,X,l=load(f'/root/oh/dev/c{c}.npz'); dn,un,Xn,ln=load(f'/root/oh/dev/N{c}.npz'); assert (d==dn).all() and (u==un).all()
us,ui=np.unique(u,return_inverse=True); n=len(us); tr=d<150; to,f,W=network(X,tr)
with torch.no_grad(): a=to(X); F=torch.cat([f(q) for q in a.split(8192)]); an=to(Xn); Fn=torch.cat([f(q) for q in an.split(8192)])
print('net',round(time.time()-T0)); y=pd.MultiIndex.from_arrays([d,u]).isin(pd.MultiIndex.from_arrays([T.day,T.user])); fm=pd.Series(d[y]).groupby(u[y]).min()
ins=np.isin(u,list(M|S4)); J=np.flatnonzero(ins); st=pd.Series(u[J]).map(fm).to_numpy()
# rehearsal: the features of the first malicious day are shown on every earlier active day from 150
first={w:np.flatnonzero((u==w)&(d==fm[w]))[0] for w in M|S4}; ar=a.clone(); k=J[(d[J]>=150)&(d[J]<st)]; ar[k]=a[[first[w] for w in u[k]]]; Fr=F.clone(); Fr[k]=F[[first[w] for w in u[k]]]
ev=d>=200; de=d[ev]; z=np.load(f'/root/pb/st/r{c}.npz'); zn=np.load(f'/root/at/N/r{c}.npz'); sp=lambda s:-np.log(np.clip(1-pd.Series(s).groupby(de).rank(pct=True).to_numpy()+.5/600,1e-9,1)); place=lambda s:pd.Series(-s).groupby(de).rank(method='min').to_numpy(); P=sp(z['Full|P']); ref=sp(run(l,d,ui)[ev])
ye,ue=y[ev],u[ev]; role=np.isin(ue,list(B)); CH=pd.Series(A.start_day.to_numpy(),index=A.user); rs=role&(de>=pd.Series(ue).map(CH).fillna(999).to_numpy())
main=np.isin(ue,list(M))&ye; slow=np.isin(ue,list(S4))&ye
def att(clean,atk):   # one insider at a time: place of the attacked value among everybody's clean values
    o=np.full(len(de),9e9); q=np.flatnonzero(main|slow)
    days=pd.Series(np.arange(len(de))).groupby(de).indices
    for i in q: o[i]=1+(clean[days[de[i]]]>atk[i]).sum()
    return o
m=lambda pl,w:100*pd.Series(pl[w]<=20).groupby(ue[w]).mean().mean()
out=[]; olda=z['Full|A']; print('old autoencoder alone',round(m(place(olda),main),1),'complete without ref',round(m(place(P+sp(olda)),main),1),'complete+CGR',round(m(place(P+sp(olda)+ref),main),1),flush=True)
for r0 in (.05,):
    D0,R=personal(a,F,W,d,ui,n,r0); print('R',np.percentile(R,[5,50,95]).round(2),round(time.time()-T0),flush=True)
    for rate,lim in [(0,0),(.05,None),(.05,.5),(.05,1.)]:
        s,low,mv=online(a,F,W,D0,R,d,ui,rate,lim); i=np.flatnonzero(ins); v=np.isin(ui,np.unique(ui[i])); q=np.flatnonzero(v)
        sn,ln_,mn=[np.full(len(d),np.nan,'float32') for _ in range(3)]; sr=sn.copy(); mr=sn.copy(); sn[q],ln_[q],mn[q]=online(an[q],Fn[q],W,D0,R,d[q],ui[q],rate,lim); sr[q],_,mr[q]=online(ar[q],Fr[q],W,D0,R,d[q],ui[q],rate,lim); f1=np.isin(np.arange(len(d)),list(first.values())); se=s[ev]
        assert (s[ev]>=low[ev]-1e-3).all() and (sr[ev][main]>=low[ev][main]-1e-3).all()
        Pa=P; o=dict(r0=r0,rate=rate,lim=lim,alone=m(place(se),main),slow=m(place(se),slow),N=m(att(se,sn[ev]),main),Re=m(att(se,sr[ev]),main),cert=m(att(se,low[ev]),main),role=(place(se)[rs]<=20).sum(),comp=m(place(P+sp(se)),main),comp3=m(place(P+sp(se)+ref),main),role3=(place(P+sp(se)+ref)[rs]<=20).sum(),move=np.nanmean((mv/R[ui])[f1]),moveN=np.nanmean((mn/R[ui])[f1]),moveR=np.nanmean((mr/R[ui])[f1]))
        out.append(o); print({k:(round(float(x),2) if x is not None else None) for k,x in o.items()},round(time.time()-T0),flush=True)
