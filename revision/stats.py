"""Two-level bootstrap intervals and workload for the paper, from the saved per-insider files. python stats.py"""
import sys,glob,numpy as np,pandas as pd; from scipy import stats; sys.path.insert(0,'/mnt/project-files/thesis/article_C/revision'); from evalc import boot_mean
P1='/mnt/project-files/thesis/ro12_test/run1/results/'; O='results/'
def rows(set_,grp,X,a,b,name):
    q=X[a]-X[b]; m,l,h=boot_mean(q); g=q.groupby(level=0).mean(); return dict(set=set_,group=grp,rule=name,diff=q.mean(),lo99=l,hi99=h,p_cohort=stats.ttest_1samp(g,0).pvalue,base=X[b].mean())
out=[]; s=pd.read_csv(P1+'shares_by_insider.csv'); s['share']*=100; X=s.pivot(index=['cohort','user','type'],columns='method',values='share'); t=X.index.get_level_values('type'); R=pd.read_csv(P1+'reviews_role_change.csv').pivot(index=['cohort','user'],columns='method',values='reviews')
for g,Y in(('main',X[t!='S1_slow_poisoning']),('slow',X[t=='S1_slow_poisoning']),('role',R)):
    for k,n in(('Ref|EMA.1','MA 0.1'),('Ref|EMA.02','MA 0.02'),('Ref|SABM','Earlier gate'),('Ref|Frozen','Frozen')): out.append(rows(1,g,Y,'Ref|New',k,n))
def load(D): r=lambda n:pd.concat([pd.read_csv(f) for f in sorted(glob.glob(D+f'/{n}[1-8].csv'))]); return r('share'),r('role'),r('cohort')
def allof(set_,D):
    s,o,c=load(D); X=s.pivot(index=['cohort','user','type'],columns='rule',values='hit'); t=X.index.get_level_values('type'); R=o.pivot(index=['cohort','user','type'],columns='rule',values='reviews'); kr=R.index.get_level_values('type')
    G={'main':X[t.str.match('K|U')]}|{k:X[t==k] for k in sorted(set(t)) if not k[0] in 'KU'}|({'strong':X[t.str.match('S')]} if set_!=2 else {})|{'role':R}|({k:R[kr==k] for k in sorted(set(kr))} if set_!=2 else {})
    for g,Y in G.items():
        for n in Y.columns.drop('CGR'): out.append(rows(set_,g,Y,'CGR',n,n))
        if g in('main','S1_slow_poisoning','strong'): out.append(rows(set_,g,Y,'MA 0.1, fixed SD','MA 0.1','MA 0.1 fixed - adaptive')); out.append(rows(set_,g,Y,'MA 0.02, fixed SD','MA 0.02','MA 0.02 fixed - adaptive'))
    w=[]
    for n,a in s[s.type.str.match('K|U')].groupby('rule',sort=False):
        k=c[c.rule==n]; q=o[o.rule==n]; reached=(a.hit>0).sum(); f=a['first'].dropna(); early=q[q.r40.notna()]; late=q[q.r80.notna()]
        w.append(dict(rule=n,share=a.hit.mean(),reached=reached,precision=100*k.tp.sum()/(k.tp+k.fp).sum(),recall=100*k.tp.sum()/k.pos.sum(),FPR=100*k.fp.sum()/k.neg.sum(),false_day=(k.fp/k.days).mean(),per_insider=(k.tp+k.fp).sum()/reached,others=k.people.sum()/reached,first_med=f.median(),first_q1=f.quantile(.25),first_q3=f.quantile(.75),day1=100*(f==0).sum()/len(a),role=q.reviews.sum(),role_pct=100*q.reviews.sum()/q.active.sum(),r0=100*q.r0.mean(),r20=100*q.r20.mean(),r40=100*q.r40.mean(),r80=100*q.r80.mean(),r120=100*q.r120.mean()))
    pd.DataFrame(w).round(4).to_csv(O+f'workload_{set_}.csv',index=False)
allof(2,O+'set2'); 
import os
if os.path.exists(O+'stress/share8.csv'): allof(4,O+'stress')
pd.DataFrame(out).round(5).to_csv(O+'comparisons.csv',index=False); pd.set_option('display.width',250,'display.max_columns',30,'display.max_rows',300); q=pd.DataFrame(out); print(q[q.set==1].round(3).to_string()); print(q[(q.set==2)&q.group.isin(['main','S1_slow_poisoning','role'])].round(3).to_string())
