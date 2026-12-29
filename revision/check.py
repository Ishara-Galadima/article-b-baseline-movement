"""The switchable rules must give the locked scores of set 2."""
import sys,time,numpy as np; from ref import *; sys.path.insert(0,'/mnt/project-files/thesis/ro12_test'); import method as Q
T=time.time(); d,u,ui,l=counts('/mnt/project-files/thesis/ro2_published/run1/cohort1_edges.csv.gz'); print('read',time.time()-T); z=np.load('/tmp/v_ro2/c1.npz'); ev=d>=200; assert (z['day']==d[ev]).all() and (z['user'].astype(str)==u[ev]).all()
for a,b in (('CGR','New'),('Frozen','Frozen'),('MA 0.1','EMA.1'),('MA 0.02','EMA.02'),('Earlier gate','SABM')):
    T=time.time(); s=z['Full|P+R']+Q.surprise(d[ev],run(l,d,ui,**CELLS[a])[ev]); print(a,'max difference',np.abs(s-z['Ref|'+b]).max(),round(time.time()-T,1),'s',flush=True)
