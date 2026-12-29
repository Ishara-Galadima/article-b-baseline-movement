"""Classifier and autoencoder scores on the 131 features. Reads the activity file and the confirmed incidents only. python score_stress.py COHORT"""
import sys; sys.path.insert(0,'/mnt/project-files/thesis/article_C/revision'); from common import *
torch.set_num_threads(1); T=time.time(); c=sys.argv[1]; B_='/root/pb/st/'; w,g,P,y=source(f'sim:{B_}out:{c}'); E,_=wrg(w,g,None,90)
mo=pd.to_datetime(w.day,unit='D').dt.to_period('M').astype(str).to_numpy(); role=np.full(len(w),'UNKNOWN',object); dept=role.copy()
for m in np.unique(mo):
    old=[k for k in P.month.unique() if k<m]
    if old: q=P[P.month==max(old)].set_index('user_id'); k=mo==m; role[k]=w.user[k].map(q.role).fillna('UNKNOWN'); dept[k]=w.user[k].map(q.department).fillna('UNKNOWN')
d=(w.day-w.day.min()).to_numpy(copy=True); us=w.user.to_numpy(str); u=pd.factorize(w.user,sort=True)[0]; x=w[N].to_numpy(float); train=d<150; z=lambda a:(a-a[train].mean(0))/np.maximum(a[train].std(0),1e-6)
X=np.column_stack([behavioral_features(z(np.log1p(x)),u,train)[0],np.clip(z(E),-5,5),graph_context(w,g,train),temporal_features(x,u,w.day.to_numpy()),peer_residuals(x,w.day.to_numpy(),role,dept)]).astype('float32')
o=np.lexsort((d,us)); d,us,y,X,train=d[o],us[o],y[o],X[o],train[o]; cal=(d>=150)&(d<175); ev=d>=200
np.savez(B_+f'r{c}.npz',**{'day':d[ev],'user':us[ev],'Full|P':M.probe(X[cal].astype(float),y[cal],X[ev].astype(float)),'Full|A':M.reconstruction(X,train,ev)}); print(c,X.shape,round(time.time()-T),flush=True)
