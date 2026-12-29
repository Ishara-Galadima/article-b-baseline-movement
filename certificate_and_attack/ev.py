"""python ev.py COHORT : all rules, no attack / attack L / attack N"""
import sys; R='/mnt/project-files/thesis/article_B/revision/'; sys.path[:0]=[R,'/mnt/project-files/thesis/article_C/revision']
from ref import *; from evalc import rk,sup,top; import os
c=int(sys.argv[1]); K='/root/pb/st/sealed/'; T,A=[pd.read_csv(K+f,dtype={'user':str}) for f in('SEALED_malicious_days.csv','SEALED_changed_accounts.csv')]; T=T[T.cohort==c-1]; A=A[(A.cohort==c-1)&A.type.str.match('K1_|K2_|U')]; M=set(A.user); ty=A.set_index('user').type
RU={k:CELLS[k] for k in('Frozen','CGR','CGR, no limit','MA 0.1, fixed SD','MA 0.02, fixed SD')}; out=[]
for a in('none','L','N'):
    P=f'/root/pb/st/' if a=='none' else f'/root/at/{a}/'
    if not os.path.exists(P+f'r{c}.npz'): continue
    d,u,ui,l=counts(P+f'out/cohort{c}_edges.csv.gz'); z=np.load(P+f'r{c}.npz'); ev=d>=200; de,ue=d[ev],u[ev]; assert (z['day']==de).all() and (z['user'].astype(str)==ue).all()
    y=pd.MultiIndex.from_arrays([d,u]).isin(pd.MultiIndex.from_arrays([T.day,T.user])); isM=np.isin(u,list(M)); fm=pd.Series(d[y]).groupby(u[y]).min(); st=pd.Series(u).map(fm).to_numpy(); sg=lambda s:sup(rk(de,s)); pr=sg(z['Full|P'])+sg(z['Full|A']); m0,v,sa=start(l,d,ui); first=isM&(d==st)
    D={k:run(l,d,ui,trace=True,**q) for k,q in RU.items()}; F=D['Frozen'][0]; j=isM&y; low=F.copy(); q=np.flatnonzero(isM&(d>=st)); low[q]=(np.maximum(0,(l[q]-m0[ui[q]])/sa[ui[q]]-1)**2).sum(1)
    S={'Certified, limit 1':(low,None),'No reference':(None,None)}|D
    for k,(x,tr) in S.items():
        for nm,s in ((k,pr if x is None else pr+sg(x[ev])),(k+' | alone',None if x is None else x[ev])):
            if s is None: continue
            f=top(de,ue,s); h=lambda w:pd.Series(100.*f[w]).groupby(ue[w]).mean(); w=(y&isM)[ev]; prep=(isM&(d<st)&(d>=200))[ev]; o=h(w).rename('hit').to_frame(); o['prepdays']=pd.Series(f[prep]).groupby(ue[prep]).sum(); o['nprep']=pd.Series(f[prep]).groupby(ue[prep]).size()
            if tr is not None: o['shift']=pd.Series(tr[first].mean(1),index=u[first])
            if x is not None and nm==k: assert ((x>=low-1e-9)[j]).all() or k not in('CGR','Frozen'),k
            out.append(o.rename_axis('user').reset_index().assign(rule=nm,attack=a,cohort=c))
pd.concat(out).assign(type=lambda q:q.user.map(ty)).to_csv(f'/root/at/ev{c}.csv',index=False)
