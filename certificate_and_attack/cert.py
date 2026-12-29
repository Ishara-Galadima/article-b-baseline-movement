"""python cert.py COHORT : certified share by limit and budget (stress set, no attack file needed), one insider at the lower bound at a time, everybody else unchanged; and the 20th highest reference score of each day"""
import sys; sys.path[:0]=['/mnt/project-files/thesis/article_B/revision/','/mnt/project-files/thesis/article_C/revision']; from ref import *; from evalc import rk,sup,top
c=int(sys.argv[1]); K='/root/pb/st/sealed/'; T,A=[pd.read_csv(K+f,dtype={'user':str}) for f in('SEALED_malicious_days.csv','SEALED_changed_accounts.csv')]; T=T[T.cohort==c-1]; M=set(A[(A.cohort==c-1)&A.type.str.match('K1_|K2_|U')].user)
d,u,ui,l=counts(f'/root/pb/st/out/cohort{c}_edges.csv.gz'); z=np.load(f'/root/pb/st/r{c}.npz'); ev=d>=200; de,ue=d[ev],u[ev]; sg=lambda s:sup(rk(de,s)); pr=sg(z['Full|P'])+sg(z['Full|A']); m0,v,sa=start(l,d,ui); isM=np.isin(u,list(M)); y=isM&pd.MultiIndex.from_arrays([d,u]).isin(pd.MultiIndex.from_arrays([T.day,T.user])); fm=pd.Series(d[y]).groupby(u[y]).min(); st=pd.Series(u).map(fm).to_numpy(); q=np.flatnonzero(isM&(d>=st)); o=[]
from scipy.stats import rankdata
e0=np.flatnonzero(ev); ye=y[ev]; le,ie=l[ev],ui[ev]; days=pd.Series(np.arange(len(de))).groupby(de).indices; SP=lambda x:-np.log(1-rankdata(x)/len(x)+.5/600); pc,ac=z['Full|P'],z['Full|A']; J=np.flatnonzero(ye); clean={g:SP(pc[ix])+SP(ac[ix]) for g,ix in days.items()}
for L in(0,.25,.5,1,1.5,2,3,4,1e3):
    D=(run(l,d,ui,cap=L) if 0<L<9 else run(l,d,ui,gate='frozen') if L==0 else run(l,d,ui,cap=0))[ev]; low=(np.maximum(0,(le-m0[ie])/sa[ie]-L)**2).sum(1); pl=[]
    for j in J:
        g=de[j]; ix=days[g]; i=int(np.searchsorted(ix,j)); x=D[ix].copy(); assert L==0 or x[i]>=low[j]-1e-9; x[i]=low[j]; s=clean[g]+SP(x); pl.append(((s>s[i]).sum()+1,(x>x[i]).sum()+1))
    pl=np.array(pl)
    for k in(5,10,20,50,100):
        for n,w in(('complete',0),('alone',1)): o.append((c,L,k,n,100*pd.Series(pl[:,w]<=k).groupby(ue[J]).mean().mean()))
pd.DataFrame(o,columns='cohort L k what share'.split()).to_csv(f'/root/at/cert{c}.csv',index=False)
D=run(l,d,ui)[ev]; n=pd.Series(D).groupby(de).size(); t=pd.Series(D).groupby(de).apply(lambda a:np.sort(a)[-20] if len(a)>=600 else np.nan).dropna(); pd.DataFrame(dict(tau=t)).assign(cohort=c).to_csv(f'/root/at/tau{c}.csv'); np.save(f'/root/at/m{c}.npy',np.stack([m0,sa]))
