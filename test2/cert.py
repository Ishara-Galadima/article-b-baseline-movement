"""RO2 scores on r4.2 / r5.2 as released, with the unchanged code of ../ro12_test. Usage (from ro12_test): python cert.py r42 OUT.npz"""
import sys; sys.path[:0]=['/mnt/project-files/thesis/ro12_test','../ro3_variation','../ro3_stage1']
import pipeline as L; from pipeline import *; import method as M
if __name__=='__main__':
    torch.set_num_threads(2); t=sys.argv[1]; L.LEVEL=0; w,g,P,y=L.cert(t,1); mo=pd.to_datetime(w.day,unit='D').dt.to_period('M').astype(str).to_numpy(); role=np.full(len(w),'UNKNOWN',object); dept=role.copy()
    for m in np.unique(mo):
        old=[k for k in P.month.unique() if k<m]
        if old: q=P[P.month==max(old)].set_index('user_id'); k=mo==m; role[k]=w.user[k].map(q.role).fillna('UNKNOWN'); dept[k]=w.user[k].map(q.department).fillna('UNKNOWN')
    d=(w.day-w.day.min()).to_numpy(copy=True); u=pd.factorize(w.user,sort=True)[0]; x=w[N].to_numpy(float); lx=np.log1p(x); train=(d<150)&(y==0)
    E,_=wrg(w,g,None,REL[t][1]); print('graph',flush=True); z=lambda a:(a-a[train].mean(0))/np.maximum(a[train].std(0),1e-6)
    base=np.column_stack([behavioral_features(z(lx),u,train)[0],np.clip(z(E),-5,5),graph_context(w,g,train)]).astype('float32'); full=np.column_stack([base,temporal_features(x,u,w.day.to_numpy()),peer_residuals(x,w.day.to_numpy(),role,dept)]).astype('float32')
    o=np.lexsort((d,w.user.to_numpy(str))); c=y.copy(); c[(d<150)|(d>=175)]=0; s=M.scores(d[o],w.user.to_numpy(str)[o],x[o],full[o],role[o].astype(str),train[o],c[o]); np.savez_compressed(sys.argv[2],**s); print('rows',len(s['day']))
