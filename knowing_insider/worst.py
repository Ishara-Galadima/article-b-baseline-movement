"""python worst.py SET COHORT OUT  (s2 | st). See PLAN.md."""
import sys,numpy as np,pandas as pd; R='/mnt/project-files/thesis/article_B/revision/'; sys.path[:0]=[R,'/mnt/project-files/thesis/article_C/revision']
from ref import *; from evalc import rk,sup,top
S,c,O=sys.argv[1],int(sys.argv[2]),sys.argv[3]
if S=='s2': K='/mnt/project-files/thesis/ro2_published/run1/'; e=K+f'cohort{c}_edges.csv.gz'; z=np.load(f'/root/rc/s2/r{c}.npz'); k=np.load(f'/tmp/v_ro2/c{c}.npz')
else: K='/root/pb/st/sealed/'; e=f'/root/pb/st/out/cohort{c}_edges.csv.gz'; z=np.load(f'/root/pb/st/r{c}.npz'); k=None
T,A=[pd.read_csv(K+f,dtype={'user':str}) for f in('SEALED_malicious_days.csv','SEALED_changed_accounts.csv')]; T=T[T.cohort==c-1]; A=A[(A.cohort==c-1)&~A.type.str.startswith('confirmed')]
d,u,ui,l=counts(e); ev=d>=200; de,ue=d[ev],u[ev]; assert (z['day']==de).all() and (z['user'].astype(str)==ue).all()
sg=lambda s:sup(rk(de,s)); PR=k['Full|P+R'] if k is not None else sg(z['Full|P'])+sg(z['Full|A'])
mal=pd.MultiIndex.from_arrays([d,u]).isin(pd.MultiIndex.from_arrays([T.day,T.user])); y=mal[ev]; ty=A.set_index('user').type; M=ty[ty.str.match('K1_|K2_|U')].index
m0,v,sa=start(l,d,ui); rows=pd.Series(np.arange(len(u))).groupby(u).indices; out=[]
def rec(n,D):
    for nm,s in((n,PR+sg(D[ev])),(n+' | reference alone',D[ev])):
        f=top(de,ue,s); h=pd.DataFrame(dict(user=ue[y],hit=100.*f[y])); h=h[h.user.isin(M)].groupby('user').hit.mean().reset_index(); out.append(h.assign(type=h.user.map(ty),rule=nm,cohort=c))
def attack(D,where):
    D=D.copy(); sh=[]
    for w in M:
        j=rows[w]; b=j[mal[j]]
        if not len(b): continue
        i=ui[j[0]]; q=j[d[j]>=d[b].min()]; g=where(i,b); D[q]=(np.maximum(0,(l[q]-g)/sa[i])**2).sum(1); sh.append(((g-m0[i])/sa[i]).max())
    return D,np.mean(sh)
C,F,N=run(l,d,ui),run(l,d,ui,gate='frozen'),run(l,d,ui,cap=0)
rec('CGR',C); rec('Frozen',F); rec('CGR, no limit',N); info={}
for L in(.5,1.,2.):
    base=C if L==1 else run(l,d,ui,cap=L); D,s=attack(base,lambda i,b:m0[i]+L*sa[i]); rec(f'Limit {L:g}, worst case',D)
D,s=attack(N,lambda i,b:np.maximum(m0[i],l[b].mean(0))); rec('No limit, own level',D); D,_=attack(N,lambda i,b:m0[i]+1e3*sa[i]); rec('No limit, worst case',D); print(S,c,'largest shift without limit',round(s,2))
pd.concat(out).to_csv(f'{O}/{S}{c}.csv',index=False)
