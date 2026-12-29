"""Shares, intervals and figure data for Article B from single.py, cert.py. Writes res.json"""
import pandas as pd,numpy as np,glob,json,sys; sys.path.insert(0,'/mnt/project-files/thesis/article_C/revision')
from evalc import boot_mean
out={}
for a in 'NL':
    F=sorted(glob.glob(f'/root/at/single_{a}?.csv'))
    if not F: continue
    d=pd.concat([pd.read_csv(f) for f in F]); m=d[d.mal]; q=[c for c in d if '|' in c or c in('nl','none_att')]; sh=[c for c in q if c.endswith('|sh')]; q=[c for c in q if c not in sh]
    S=m[q].le(20).groupby([m.cohort,m.user]).mean()*100; r={c:[round(v,1) for v in boot_mean(S[c],5000)] for c in q}
    X={}
    for x,y in(('CGR|A','CGR, no limit|A'),('CGR|Aa','CGR, no limit|Aa'),('Frozen|A','CGR|A'),('CGR|A','MA 0.1, fixed SD|A'),('CGR|A','MA 0.02, fixed SD|A'),('CGR|A','Cert|A'),('CGR|0','CGR|A'),('CGR, no limit|0','CGR, no limit|A'),('Frozen|A','Frozen|0')): X[x+' - '+y]=[round(v,1) for v in boot_mean(S[x]-S[y],5000)]
    p=d[~d.mal]; pr=p.groupby(['cohort','user']); f=m.sort_values('day').groupby(['cohort','user'])[sh].first()
    out[a]=dict(cohorts=len(F),insiders=len(S),share=r,diff=X,shift_first={c:round(f[c].mean(),2) for c in sh},shift_mean={c:round(m[c].groupby([m.cohort,m.user]).mean().mean(),2) for c in sh},prep_days_median=float(pr.size().median()),flagged_prep={c:round(100*pr[c].min().le(20).mean(),1) for c in q if c.endswith('|A')},flagged_prep_clean={c:round(100*pr[c].min().le(20).mean(),1) for c in q if c.endswith('|0')},reached={c:int((S[c]>0).sum()) for c in q if c.endswith('|A')})
    if a=='N': m[['cohort','user','day','CGR|A','CGR, no limit|A','Frozen|A']].to_csv('/root/at/scatter.csv',index=False)
json.dump(out,open('/root/at/res.json','w'),indent=1); print(json.dumps(out))
