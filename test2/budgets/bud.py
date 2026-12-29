# Post hoc: daily budgets for articles B and C, saved scores of set 2
import sys,numpy as np,pandas as pd
from scipy import stats
S='/tmp/v_ro2/';K='/mnt/project-files/thesis/ro2_published/run1/'
T,A=[pd.read_csv(K+f,dtype={'user':str}) for f in('SEALED_malicious_days.csv','SEALED_changed_accounts.csv')]
M=['Ref|New','Ref|Frozen','Ref|EMA.02','Ref|EMA.1','Ref|SABM','Graph|P','Graph|P+R','Graph|P+R+C','History|P+R+C','Full|P','Full|P+R','Full|P+R+C','Counts|P','Counts|P+R+C','p:ISFL','p:BRITD']
acc,ro=[],[]
for c in range(8):
    z=np.load(S+f'c{c+1}.npz');p=np.load(S+f'p{c+1}.npz');d,u=z['day'],z['user'].astype(str)
    q=pd.Series(np.arange(len(p['day'])),index=pd.MultiIndex.from_arrays([p['day'],p['user'].astype(str)])).reindex(pd.MultiIndex.from_arrays([d,u])).to_numpy();assert not np.isnan(q).any();q=q.astype(int)
    t=T[T.cohort==c];a=A[A.cohort==c];y=pd.MultiIndex.from_arrays([d,u]).isin(pd.MultiIndex.from_arrays([t.day,t.user]));kind=pd.Series(u).map(a.set_index('user').type).fillna('none').to_numpy()
    r1=d>=pd.Series(u).map(a[a.type=='B1_role_change'].set_index('user').start_day).fillna(10**6).to_numpy()
    for n in M:
        s=p[n[2:]][q] if n[:2]=='p:' else z[n];o=pd.DataFrame(dict(d=d,s=-s)).groupby('d').s.rank(method='first').to_numpy()
        for k in(5,10,20,50,100):
            f=o<=k;acc.append(pd.DataFrame(dict(user=u[y],type=kind[y],hit=100*f[y])).groupby(['user','type']).hit.mean().reset_index().assign(cohort=c,m=n,k=k));w=pd.Series(f[r1]).groupby(u[r1]).sum();ro.append(pd.DataFrame(dict(user=w.index,reviews=w.values,cohort=c,m=n,k=k)))
acc=pd.concat(acc);ro=pd.concat(ro);acc.to_csv('/root/w/bc/shares.csv',index=False);ro.to_csv('/root/w/bc/role.csv',index=False)
g=acc[acc.type!='S1_slow_poisoning'];pd.set_option('display.width',200)
print(g.groupby(['m','k']).hit.mean().unstack().round(1));print('reached');print(g.assign(r=g.hit>0).groupby(['m','k']).r.sum().unstack());print('role');print(ro.groupby(['m','k']).reviews.sum().unstack())
def cmp(a,b,X):
    for k in(5,10,20,50,100):
        x=X[a][k]-X[b][k];v=stats.ttest_1samp(x,0);h=stats.ttest_1samp(x.groupby('cohort').mean(),0).pvalue;c=v.confidence_interval(.99);print(' ',a,'v',b,k,'%.2f [%.2f, %.2f] p=%.5f cohort p=%.4f'%(x.mean(),*c,v.pvalue,h))
P=g.pivot(index=['cohort','user'],columns=['m','k'],values='hit');R=ro.pivot(index=['cohort','user'],columns=['m','k'],values='reviews')
for b in('Ref|EMA.1','Ref|EMA.02','Ref|Frozen'): cmp('Ref|New',b,P)
print('role');cmp('Ref|New','Ref|Frozen',R)
print('C');cmp('Graph|P','Counts|P',P);cmp('Graph|P+R','Graph|P',P);cmp('Graph|P+R+C','Graph|P+R',P);cmp('Graph|P+R+C','Full|P+R+C',P);print('role');cmp('Graph|P+R+C','Graph|P+R',R)
