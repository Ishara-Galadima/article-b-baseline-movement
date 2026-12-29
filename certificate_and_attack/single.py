"""python single.py COHORT L|N : one insider prepares at a time, everybody else as without attack"""
import sys; R='/mnt/project-files/thesis/article_B/revision/'; sys.path[:0]=[R,'/mnt/project-files/thesis/article_C/revision']
from ref import *; from scipy.stats import rankdata
c,a=int(sys.argv[1]),sys.argv[2]; K='/root/pb/st/sealed/'; T,A=[pd.read_csv(K+f,dtype={'user':str}) for f in('SEALED_malicious_days.csv','SEALED_changed_accounts.csv')]; T=T[T.cohort==c-1]; A=A[(A.cohort==c-1)&A.type.str.match('K1_|K2_|U')]; M=set(A.user)
RU={k:CELLS[k] for k in('Frozen','CGR','CGR, no limit','MA 0.1, fixed SD','MA 0.02, fixed SD')}; C0=.5/600
def load(P):
    d,u,ui,l=counts(P+f'out/cohort{c}_edges.csv.gz'); z=np.load(P+f'r{c}.npz'); ev=d>=200; assert (z['day']==d[ev]).all() and (z['user'].astype(str)==u[ev]).all(); D={}; sh={}
    for k,q in RU.items(): x,tr=run(l,d,ui,trace=True,**q); D[k]=x[ev]; sh[k]=tr.mean(1)[ev]
    return d[ev],u[ev],l[ev],ui[ev],D,sh,z['Full|P'],z['Full|A'],start(l,d,ui)
d,u,l,ui,D,_,P,AA,(m0,v,sa)=load('/root/pb/st/'); d2,u2,l2,ui2,D2,sh,P2,A2,_=load(f'/root/at/{a}/'); assert (d==d2).all() and (u==u2).all()
y=pd.MultiIndex.from_arrays([d,u]).isin(pd.MultiIndex.from_arrays([T.day,T.user])); fm=pd.Series(d[y]).groupby(u[y]).min(); st=pd.Series(u).map(fm).fillna(-1).to_numpy(); J=np.flatnonzero(np.isin(u,list(M))&((d<st)|y)); o=np.argsort(d,kind='stable'); lo=np.searchsorted(d[o],np.unique(d)); days={q:ix for q,ix in pd.Series(np.arange(len(d))).groupby(d).indices.items()}
low=(np.maximum(0,(l-m0[ui])/sa[ui]-1)**2).sum(1); low0=low; out=[]; SP=lambda x:-np.log(1-rankdata(x)/len(x)+C0)
def place(s,i): return (s>s[i]).sum()+1    # ties favour the insider's place; checked below as well
for j in J:
    ix=days[d[j]]; i=int(np.searchsorted(ix,j)); p=P[ix].copy(); q=AA[ix].copy(); clean=SP(p)+SP(q); p[i]=P2[j]; q[i]=A2[j]; pr=SP(p)+SP(q); r=dict(user=u[j],day=d[j],mal=y[j],nl=place(clean,i),none_att=place(pr,i))
    for k in RU:
        x=D[k][ix]; r[k+'|0']=place(clean+SP(x),i); r[k+'|0a']=place(x,i); x=x.copy(); x[i]=D2[k][j]; r[k+'|A']=place(pr+SP(x),i); r[k+'|Aa']=place(x,i); r[k+'|h']=place(clean+SP(x),i)   # h: other two scores unattacked
        r[k+'|sh']=sh[k][j]
        if k=='CGR' and y[j]: assert D2[k][j]>=low[j]-1e-9; x[i]=low[j]; r['Cert|A']=place(pr+SP(x),i); r['Cert|0']=place(clean+SP(x),i); r['Cert|Aa']=place(x,i); assert r['CGR|Aa']<=r['Cert|Aa'] and r['CGR|h']<=r['Cert|0']
    out.append(r)
pd.DataFrame(out).assign(cohort=c,attack=a,start=lambda q:q.user.map(fm)).to_csv(f'/root/at/single_{a}{c}.csv',index=False)
