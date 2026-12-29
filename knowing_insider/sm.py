import glob,sys,pandas as pd; sys.path.insert(0,'/mnt/project-files/thesis/article_C/revision'); from evalc import boot_mean
o=[]
for S in('s2','st'):
    X=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f'res/{S}[1-8].csv'))]).pivot(index=['cohort','user','type'],columns='rule',values='hit'); print(S,len(X)); print(X.mean().round(1).to_string()); print(X.groupby(level=2).mean().T.round(1).to_string())
    for s in('',' | reference alone'):
        for a,b in(('Limit 1, worst case','Frozen'),('Limit 1, worst case','CGR'),('Limit 1, worst case','No limit, worst case'),('No limit, worst case','Frozen'),('Limit 1, worst case','No limit, own level'),('Limit 0.5, worst case','Frozen'),('Limit 2, worst case','Frozen')): o.append((S,a+s,b+s,X[a+s].mean(),X[b+s].mean(),*boot_mean(X[a+s]-X[b+s])))
q=pd.DataFrame(o,columns=['set','a','b','share_a','share_b','diff','lo99','hi99']).round(2); q.to_csv('worst.csv',index=False); print(q.to_string())
