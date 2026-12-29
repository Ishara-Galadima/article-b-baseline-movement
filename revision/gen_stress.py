"""Stress set. python gen_stress.py INPUTS OUT SEALED SEED. Imports the archived generator for the incidents and the daily variation (25%).
Per cohort: 40 main insiders (as in sets 1 and 2), 10 ordinary role changes, and 8 of each of
 S2 rise over 20 active days to the full (largest) daily amount of the later misuse; S3 the same over 60 days; S4 as S3, then the full amount on every active day for 40 more days before the misuse;
 D1 misuse of the four main types with the employee's own activity reduced to 40-70% from the first malicious day;
 B1L large role change, every activity x 2-4; B1M mixed role change, two or three activities x 2-4 and the others x 0.25-0.5; B1V role change with ordinary factors (0.6-1.8) and extra daily noise (variance of the log counts about x 1.5-2)."""
import sys,json,hashlib; from pathlib import Path; sys.path.insert(0,'/mnt/project-files/thesis/ro12_test')
import numpy as np,pandas as pd; from generate_cohorts import *
I,O,S,seed=Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),int(sys.argv[4]); O.mkdir(parents=True,exist_ok=True); S.mkdir(parents=True,exist_ok=True); r=np.random.default_rng(seed)
g=pd.read_csv(I/'r62_edges.csv.gz',dtype={'user':str,'pc':str}); g=g[~g.user.isin(set((I/'r62_incident_actors.txt').read_text().split()))]
active={u:np.sort(d.unique()) for u,d in g.groupby('user').day}; pcs=g.groupby(['user','pc']).size().reset_index(name='k').sort_values('k').groupby('user').pc.last(); allpc=pcs.to_numpy(); used=set((I/'used.txt').read_text().split())
pool=list(r.permutation([u for u in sorted(active) if u not in used and (active[u]<200).sum()>=100 and active[u][-1]>=300])); print('pool',len(pool)); truth,seal,ramp=[],[],[]
SL={'S2_strong_20':(20,0),'S3_strong_60':(60,0),'S4_strong_60_hold':(60,40)}; EXTRA=list(SL)+['D1_less_normal_work','B1L_large','B1M_mixed','B1V_variable']
for c in range(COHORTS):
    add,scale,known=[],[],[]
    for kind in CONFIRMED:
        while True:
            u=pool.pop(); d=active[u]; days=d[(d>=150)&(d<=174)]
            if len(days)<12: continue
            ev,mark,late,prep=incident(kind,days,pcs[u],allpc[allpc!=pcs[u]],r,r.integers(8,15))
            if mark is not None and prep>=1: break
        add+=[dict(day=x[0],user=u,pc=x[1],work=x[2],**x[3]) for x in ev]; known+=sorted({(u,x[0]) for x in ev}); seal.append((c,u,'confirmed_'+kind,int(days[0])))
    pd.DataFrame(known,columns=['user','day']).to_csv(O/f'cohort{c+1}_confirmed_incidents.csv',index=False)
    for kind,n in [(k,10) for k in TYPES]+[('B1_role_change',10)]+[(k,8) for k in EXTRA]:
        made=0
        while made<n:
            u=pool.pop(); d=active[u]; lastday=min(d[-1],LAST); need=sum(SL.get(kind,(0,0))); lo=FIRST+(need*3//2 if need else 0); st=r.integers(lo,max(lo+1,lastday-75)); days=d[(d>=st)&(d<=lastday)]
            if len(days)<30: continue
            if kind[0] in 'KUSD':
                before=d[(d>=150)&(d<st)][-need:] if need else []
                if len(before)<need: continue
                ev,mark,late,prep=incident(TYPES[made%4] if kind[0] in 'SD' else kind,days,pcs[u],allpc[allpc!=pcs[u]],r)
                if mark is None or late<4 or prep<3: continue
                truth+=[(c,u,kind,x[0],mark) for x in ev]
                if need:
                    q=pd.DataFrame([x[3] for x in ev if x[0]>=mark]).reindex(columns=CH).fillna(0).to_numpy(float).max(0)
                    for i,b in enumerate(before):
                        k=np.rint(q*min(1,(i+1)/SL[kind][0])).astype(int)
                        if k.sum(): add.append(dict(day=int(b),user=u,pc=pcs[u],work=1,**dict(zip(CH,k.tolist())))); ramp.append((c,u,int(b)))
                if kind[0]=='D': scale.append((u,int(ev[0][0]),np.full(5,r.uniform(.4,.7)),None,0.))
            else:
                f=r.uniform(.6,1.8,5) if kind in('B1_role_change','B1V_variable') else r.uniform(2,4,5)
                if kind=='B1M_mixed': j=r.choice(5,int(r.integers(2,4)),replace=False); f[j]=r.uniform(.25,.5,len(j))
                scale.append((u,int(days[0]),f,str(r.choice(allpc)),1. if kind=='B1V_variable' else 0.)); ev=[]
            add+=[dict(day=x[0],user=u,pc=x[1],work=x[2],**x[3]) for x in ev]; seal.append((c,u,kind,int(days[0]))); made+=1
    x=vary(g.assign(**{m:0 for m in M}),2,int(np.random.default_rng([seed,c]).integers(2**31))); x[CH]=x[CH].astype(int); z=np.random.default_rng([seed,c,7]); lg=np.log1p(x.groupby(['user','day'])[CH].sum())
    for u,d0,k,newpc,noisy in scale:
        m=(x.user==u)&(x.day>=d0); dd=x.day[m].to_numpy(); f=np.tile(k,(m.sum(),1))
        if noisy:   # one lognormal factor per day and activity; its variance adds 0.5-1 of the employee's own log variance before the change
            v=lg.loc[u]; v=v[v.index<200].var().to_numpy()*z.uniform(.5,1); un,iv=np.unique(dd,return_inverse=True); f=f*np.exp(z.normal(0,1,(len(un),5))*np.sqrt(v)-v/2)[iv]
        x.loc[m,CH]=np.rint(x.loc[m,CH].to_numpy()*f).astype(int)
        if newpc: x.loc[m&(x.pc==pcs[u]),'pc']=newpc
    x=pd.concat([x,pd.DataFrame(add).reindex(columns=x.columns).fillna({k:0 for k in CH})]); x[CH]=x[CH].astype(int); x=x.groupby(['day','user','pc','work'])[CH].sum().reset_index(); x=x[x[CH].sum(axis=1)>0]
    x.to_csv(O/f'cohort{c+1}_edges.csv.gz',index=False,compression={'method':'gzip','mtime':0,'compresslevel':4})
pd.DataFrame(truth,columns=['cohort','user','type','day','marker_day']).drop_duplicates().to_csv(S/'SEALED_malicious_days.csv',index=False); pd.DataFrame(ramp,columns=['cohort','user','day']).to_csv(S/'SEALED_ramp_days.csv',index=False); pd.DataFrame(seal,columns=['cohort','user','type','start_day']).to_csv(S/'SEALED_changed_accounts.csv',index=False)
for p in sorted(O.iterdir())+sorted(S.iterdir()): print(hashlib.sha256(p.read_bytes()).hexdigest(),p.name)
