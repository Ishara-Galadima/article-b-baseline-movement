import sys,glob,pandas as pd,numpy as np; sys.path.insert(0,'/mnt/project-files/thesis/article_C/revision'); from evalc import boot_mean
D=sys.argv[1]; r=lambda n:pd.concat([pd.read_csv(f) for f in sorted(glob.glob(D+f'/{n}[1-8].csv'))]); s=r('share'); o=r('role')
P=s.pivot(index=['cohort','user','type'],columns='rule',values='hit'); t=P.index.get_level_values('type'); main=P[t.str.match('K|U')].droplevel('type'); strong=P[t.str.match('S')].droplevel('type'); R=o.pivot(index=['cohort','user'],columns='rule',values='reviews')
out=[]
def test(n,X,a,b,ok,what,scale=1.): m,l,h=[v*scale for v in boot_mean(X[a]-X[b])]; out.append(dict(criterion=n,what=what,a=a,b=b,diff=m,lo99=l,hi99=h,met=bool(ok(l,h)))); print(out[-1],flush=True)
pos=lambda l,h:l>0; N='CGR, no limit'; test(1,strong,'CGR',N,pos,'strong poisoning'); test(2,R,'CGR',N,lambda l,h:h<10,'role reviews, % of the version without limit',100/R[N].mean())
for n,sfx in((3,''),(4,', fixed SD')): [test(n,strong,'CGR',m+sfx,pos,'strong poisoning') for m in('MA 0.1','MA 0.02')]
test(5,R,'CGR','Frozen',lambda l,h:h<0,'role reviews, % of frozen',100/R['Frozen'].mean()); test(6,main,'CGR','Frozen',lambda l,h:l>-2,'main'); [test(7,main,'CGR',m+', fixed SD',pos,'main') for m in('MA 0.1','MA 0.02')]; test(8,strong,'CGR','Frozen',lambda l,h:l>-2,'strong poisoning')
q=pd.DataFrame(out); q.to_csv(D+'/criteria.csv',index=False); print('MET PER CRITERION',q.groupby('criterion').met.all().to_dict())
