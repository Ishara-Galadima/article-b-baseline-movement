"""Movement around the first malicious day for the S4 group of the stress set (figure 7a). Run after the list was opened."""
import pandas as pd,numpy as np; from multiprocessing import Pool; from ref import *
K='/root/pb/st/sealed/'; T,A=[pd.read_csv(K+f,dtype={'user':str}) for f in('SEALED_malicious_days.csv','SEALED_changed_accounts.csv')]
def one(c):
    d,u,ui,l=counts(f'/root/pb/st/out/cohort{c}_edges.csv.gz'); t=T[(T.cohort==c-1)&(T.type=='S4_strong_60_hold')].groupby('user').day.min(); out=[]; ix=pd.Series(np.arange(len(u))).groupby(u).indices
    for n in('CGR','CGR, no limit','MA 0.1, fixed SD','MA 0.02, fixed SD','Frozen'):
        M=run(l,d,ui,trace=True,**CELLS[n])[1]
        for w,t0 in t.items():
            j=ix[w]; D=d[j]
            for off in range(-150,61,5):
                q=t0+off
                if q<150 or q>D[-1]: continue
                out.append((c,w,n,off,M[j[np.searchsorted(D,q,'right')-1]].max()))
    return pd.DataFrame(out,columns='cohort user rule off up'.split())
if __name__=='__main__':
    with Pool(4) as p: o=pd.concat(p.map(one,range(1,9)))
    q=o.groupby(['rule','off']).up.agg(['mean','size']).reset_index().rename(columns={'mean':'up'}); q.to_csv('results/stress_trace.csv',index=False); print(q[q.off%30==0].pivot(index='off',columns='rule',values='up').round(2)); print(q[q.rule=='CGR'].set_index('off')['size'].to_dict())
