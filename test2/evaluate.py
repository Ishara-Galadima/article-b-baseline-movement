"""RO2 against published baselines. Usage: python evaluate.py SCORES SEALED OUT   (SCORES: c1..c8.npz, p1..p8.npz)"""
import sys; from pathlib import Path; import numpy as np,pandas as pd
from sklearn.metrics import average_precision_score as AP,roc_auc_score as AUC
from scipy.stats import binomtest
def holm(p): p=np.array(p); o=p.argsort(); r=np.empty(len(p)); r[o]=np.minimum(1,np.maximum.accumulate(p[o]*np.arange(len(p),0,-1))); return r
Q=20; g=np.random.default_rng(20261226)
def surprise(d,s): k=pd.Series(s).groupby(d); return -np.log(np.clip(1-(k.rank(method='average')/k.transform('size')).to_numpy()+.5/600,1e-9,1))
def methods(z,pub):
    """z: saved RO2 scores; pub: dict of published scores on the same rows."""
    d=z['day']; P,PR,N=z['Full|P'],z['Full|P+R'],z['Ref|New']; R,D=PR-P,N-PR; o={'RO2 (consistency-gated)':N}
    for n,v in pub.items(): o[n]=v
    for n,v in pub.items(): o[f'Same help: {n}']=PR+surprise(d,v)
    o['RO2 without labels']=R+D; o['Reference deviation alone']=D; o['Probe and reconstruction only']=PR
    for a,b in (('Frozen','Ref|Frozen'),('EMA 0.02','Ref|EMA.02'),('EMA 0.1','Ref|EMA.1'),('SABM','Ref|SABM')): o[a]=z[b]
    return o
def top(d,u,s):
    q=pd.DataFrame(dict(d=d,u=u,s=s)).sort_values(['d','s','u'],ascending=[True,False,True]); f=(q.groupby('d').cumcount()<Q); return f.reindex(range(len(d))).to_numpy()
def rel(d,s): k=pd.Series(s).groupby(d); return (k.rank(method='average')/k.transform('size')).to_numpy()
def line(n,y,f,r,share): tp=(f&y).sum(); fp=(f&~y).sum(); p,t=tp/f.sum(),tp/y.sum(); return dict(method=n,share=100*share.mean(),insiders=int((share>0).sum()),TPR=100*t,FPR=100*fp/(~y).sum(),precision=100*p,F1=2*p*t/(p+t),AP=AP(y,r),ROC_AUC=AUC(y,r))
def paired(a,b,q=(.5,99.5),B=100000):
    x=100*(a-b).to_numpy(float); m=x.mean(); hit=sum((np.abs((x*g.choice([-1,1],(B//10,len(x)))).mean(1))>=abs(m)-1e-12).sum() for _ in range(10)); bs=np.array([x[g.integers(0,len(x),len(x))].mean() for _ in range(10000)]); return m,*np.percentile(bs,q),(hit+1)/(B+1)
if __name__=='__main__':
    S,K,O=map(Path,sys.argv[1:]); O.mkdir(parents=True); T,A=[pd.read_csv(K/f,dtype={'user':str}) for f in('SEALED_malicious_days.csv','SEALED_changed_accounts.csv')]; SLOW='S1_slow_poisoning'; Y,F,R,acc,role=[],{},{},[],[]
    for c in range(A.cohort.max()+1):
        z=dict(np.load(S/f'c{c+1}.npz')); p=np.load(S/f'p{c+1}.npz'); d,u=z['day'],z['user'].astype(str); assert (p['day']==d).all() and (p['user'].astype(str)==u).all()
        t=T[T.cohort==c]; a=A[A.cohort==c]; y=pd.MultiIndex.from_arrays([d,u]).isin(pd.MultiIndex.from_arrays([t.day,t.user])); assert y.sum()==len(t[t.day>=200].drop_duplicates(['day','user']))
        kind=pd.Series(u).map(a.set_index('user').type).fillna('none').to_numpy(); r1=d>=pd.Series(u).map(a[a.type=='B1_role_change'].set_index('user').start_day).fillna(10**6).to_numpy(); keep=kind!=SLOW; Y.append(y[keep])
        for n,s in methods(z,{'ISFL-AE':p['ISFL'],'BRITD (two periods)':p['BRITD']}).items():
            f=top(d,u,s); F.setdefault(n,[]).append(f[keep]); R.setdefault(n,[]).append(rel(d,s)[keep]); acc.append(pd.DataFrame(dict(user=u[y],type=kind[y],hit=f[y])).groupby(['user','type']).hit.mean().reset_index(name='share').assign(cohort=c,method=n)); role.append(dict(cohort=c,method=n,reviews=int(f[r1].sum())))
    acc=pd.concat(acc); acc.to_csv(O/'shares_by_insider.csv',index=False); X=acc.pivot(index=['cohort','user','type'],columns='method',values='share'); ty=X.index.get_level_values('type'); M,L=X[ty!=SLOW],X[ty==SLOW]; Y=np.concatenate(Y); role=pd.DataFrame(role).groupby('method').reviews.sum(); print(len(M),'insiders,',len(L),'slow poisoning')
    D=pd.DataFrame([line(n,Y,np.concatenate(F[n]),np.concatenate(R[n]),M[n]) for n in F]); D['slow_share']=[100*L[n].mean() for n in D.method]; D['role_reviews']=D.method.map(role); D.to_csv(O/'summary.csv',index=False); pd.set_option('display.width',250,'display.max_columns',30); print(D.round(4).to_string(index=False)); W=[]; I,B2='ISFL-AE','BRITD (two periods)'; N='RO2 (consistency-gated)'
    for fam,pairs in (('A main',[(N,I),(N,B2)]),('secondary',[(N,'Same help: '+I),(N,'Same help: '+B2),(N,'Probe and reconstruction only'),('RO2 without labels',I),('RO2 without labels',B2),('Reference deviation alone',I),('Reference deviation alone',B2)])):
        rows=[]
        for a,b in pairs: v=paired(M[a],M[b]); s=paired(L[a],L[b]); x,w=((M[a]>0)&(M[b]==0)).sum(),((M[a]==0)&(M[b]>0)).sum(); rows.append(dict(family=fam,a=a,b=b,diff=v[0],lo99=v[1],hi99=v[2],p=v[3],gained=x,lost=w,p_reach=binomtest(int(x),int(x+w)).pvalue if x+w else 1.,slow_diff=s[0],slow_lo99=s[1],slow_hi99=s[2]))
        for r,h in zip(rows,holm([r['p'] for r in rows])): r['p_holm']=h
        W+=rows
    W=pd.DataFrame(W); W.to_csv(O/'comparisons.csv',index=False); print(W.round(5).to_string(index=False)); q=W[W.family=='A main']; print('MAIN TEST','PASSED' if ((q['diff']>0)&(q.p<.01)).all() else 'NOT PASSED'); print((100*M.groupby('type')[list(F)].mean()).round(1).T.to_string())
