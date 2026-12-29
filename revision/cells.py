"""All reference rules inside the unchanged detector. python cells.py SET COHORT OUTDIR   SET = s2 (set 2) or st (stress set)
Writes per insider, per role change, per cohort and per changed employee (movement) tables."""
import sys,time,numpy as np,pandas as pd; from ref import *; sys.path.insert(0,'/mnt/project-files/thesis/article_C/revision'); from evalc import rk,sup,top,ap
from sklearn.metrics import roc_auc_score
S,c,O=sys.argv[1],int(sys.argv[2]),sys.argv[3]; T0=time.time()
if S=='s2': K='/mnt/project-files/thesis/ro2_published/run1/'; edges=K+f'cohort{c}_edges.csv.gz'; z=np.load(f'/root/rc/s2/r{c}.npz'); lock=np.load(f'/tmp/v_ro2/c{c}.npz')
else: K='/root/pb/st/sealed/'; edges=f'/root/pb/st/out/cohort{c}_edges.csv.gz'; z=np.load(f'/root/pb/st/r{c}.npz'); lock=None
T,A=[pd.read_csv(K+f,dtype={'user':str}) for f in('SEALED_malicious_days.csv','SEALED_changed_accounts.csv')]; T=T[T.cohort==c-1]; A=A[(A.cohort==c-1)&~A.type.str.startswith('confirmed')]
d,u,ui,l=counts(edges); ev=d>=200; de,ue,ie=d[ev],u[ev],ui[ev]; assert (z['day']==de).all() and (z['user'].astype(str)==ue).all()
y=pd.MultiIndex.from_arrays([de,ue]).isin(pd.MultiIndex.from_arrays([T.day,T.user])); kind=pd.Series(ue).map(A.set_index('user').type).fillna('none').to_numpy(); st=pd.Series(ue).map(A.set_index('user').start_day).fillna(10**6).to_numpy(); role=np.char.startswith(kind.astype(str),'B1')&(de>=st); main=np.isin(kind,['K1_leaver_removable','K2_colleague_machines','U1_cloud_upload','U2_mail_forwarding']); special=~main&np.isin(kind,T.merge(A,on='user').type_y.unique())
sg=lambda s:sup(rk(de,s)); # set 2: the locked scores themselves; the later second training is used for the label budget only
P,R=(lock['Full|P'],lock['Full|P+R']-lock['Full|P']) if lock is not None else (sg(z['Full|P']),sg(z['Full|A']))
start_m=T[T.day>=0].groupby('user').day.min(); sh,ro,co,mv,cp=[],[],[],[],[]
chg=A.set_index('user'); rowsof=pd.Series(np.arange(len(u))).groupby(u).indices; sa=start(l,d,ui)[2]; days=len(np.unique(de))
def record(name,s,extra=''):
    f=top(de,ue,s); h=pd.DataFrame(dict(user=ue[y],type=kind[y],hit=100.*f[y],day=de[y])); g=h.groupby(['user','type']); q=g.hit.mean().reset_index(); first=h[h.hit>0].groupby('user').day.min()-h.groupby('user').day.min(); q['first']=q.user.map(first); sh.append(q.assign(cohort=c,rule=name,days=q.user.map(h.groupby('user').size())))
    x=np.flatnonzero(role); a=pd.DataFrame(dict(user=ue[x],type=kind[x],f=f[x],off=de[x]-st[x])); g=a.groupby(['user','type']); q=g.f.sum().rename('reviews').reset_index(); q['active']=q.user.map(a.groupby('user').size())
    for lo,hi in((0,20),(20,40),(40,80),(80,120),(120,400)): b=a[(a.off>=lo)&(a.off<hi)]; q[f'r{lo}']=q.user.map(b.groupby('user').f.mean())
    q['last']=q.user.map(a[a.f].groupby('user').off.max()); ro.append(q.assign(cohort=c,rule=name))
    m=~special; tp=(f&y&m).sum(); fp=(f&~y&m).sum(); r=rk(de,s); co.append(dict(cohort=c,rule=name,tp=tp,fp=fp,pos=(y&m).sum(),neg=(~y&m).sum(),people=len(np.unique(ue[f&~y&m])),days=days,AP=ap(y[m],r[m]),AUC=roc_auc_score(y[m],r[m]),role=int((f&role).sum())))
def move(name,M):
    for w in chg.index:
        j=rowsof[w]; D,m=d[j],M[j]; k=chg.type[w]; t0=start_m.get(w,chg.start_day[w])
        if k.startswith('B1'):
            i=ui[j[0]]; new=l[j][D>=t0]; 
            if len(new)<10: continue
            goal=(new.mean(0)-start0[i])/sa[i]; o=[np.sqrt(((goal-m[np.searchsorted(D,t0+q,'right')-1])**2).mean()) if t0+q<=D[-1] else np.nan for q in(0,40,80,160)]; mv.append(dict(cohort=c,rule=name,user=w,type=k,g0=o[0],g40=o[1],g80=o[2],g160=o[3],size=np.sqrt((goal**2).mean())))
        elif w in start_m.index:
            b=np.searchsorted(D,t0)-1; ramp=chg.start_day[w] if False else t0; up=np.maximum(0,m-m[b]).mean(1); tot=np.maximum(0,m).mean(1); a=(D>=t0)&(D<=t0+80); e=np.searchsorted(D,t0+80,'right')-1; mv.append(dict(cohort=c,rule=name,user=w,type=k,peak=up[a].max(),mean=up[a].mean(),d80=up[e] if t0+80<=D[-1] else np.nan,before=tot[b],top=np.abs(m[a]).max()))
    Me=M[ev]; hitcap=(np.abs(Me)>=.999)
    for g,q in(('unchanged',kind=='none'),('main',main),*[(k,(kind==k)&((de>=st)|~role.any())) for k in np.unique(kind) if k!='none']): cp.append(dict(cohort=c,rule=name,group=g,share=100*hitcap[q].mean(),anytype=100*hitcap[q].any(1).mean(),people=100*pd.Series(hitcap[q].any(1)).groupby(ue[q]).max().mean(),absmove=np.abs(Me[q]).mean(),far=100*(np.abs(Me[q])>1).mean()))
start0=start(l,d,ui)[0]
for n,k in CELLS.items():
    D,M=run(l,d,ui,trace=True,**k); record(n,P+R+sg(D[ev])); move(n,M)
    if n=='CGR':
        V=sg(D[ev]); record('Reference score alone',D[ev]); record('No labels',R+V); 
        if S=='s2': [record(f'Labels {q}',sg(z['Full|P'+q.replace('3','')])+sg(z['Full|A'])+V) for q in '123']
D,M=adwin(l,d,ui,True); record('ADWIN',P+R+sg(D[ev])); move('ADWIN',M); record('No reference',P+R)
if S=='s2':
    for n,k in SENS.items(): D,M=run(l,d,ui,trace=True,**k); record(n,P+R+sg(D[ev])); move(n,M)
for n,v in(('share',sh),('role',ro),('cohort',co),('move',mv),('cap',cp)): (pd.concat(v) if isinstance(v[0],pd.DataFrame) else pd.DataFrame(v)).to_csv(f'{O}/{n}{c}.csv',index=False)
print(c,'done',round(time.time()-T0))
