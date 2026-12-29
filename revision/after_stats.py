import sys,glob,pandas as pd; sys.path.insert(0,'/mnt/project-files/thesis/article_C/revision'); from evalc import boot_mean
o,f=[],[]
def G(X,R,s_):
    t=X.index.get_level_values(2); return {'main':X[t.str.match('K|U')],('S1_slow_poisoning' if s_==2 else 'strong'):X[t.str.match('S')],'role':R}
def L(D): r=lambda n:pd.concat([pd.read_csv(p) for p in sorted(glob.glob(f'results/{D}/{n}[1-8].csv'))]); return r('share').pivot(index=['cohort','user','type'],columns='rule',values='hit'),r('role').pivot(index=['cohort','user'],columns='rule',values='reviews')
for s_,D,E in((2,'after_set2','set2'),(4,'after_stress','stress')):
    for g,Y in G(*L(D),s_).items():
        for m in('MA 0.02, fixed SD, limit','MA 0.1, fixed SD, limit'): q=boot_mean(Y['CGR']-Y[m]); o.append((s_,g,m,*q))
    for g,Y in G(*L(E),s_).items():
        for m in('MA 0.1','MA 0.02'): q=boot_mean(Y[m+', fixed SD']-Y[m]); f.append((s_,g,m,*q))
for n,v in(('after',o),('fixed',f)): pd.DataFrame(v,columns=['set','group','rule','diff','lo99','hi99']).to_csv(f'results/{n}.csv',index=False)
