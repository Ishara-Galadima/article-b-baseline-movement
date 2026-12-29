"""python att.py COHORT L|N : writes the attacked activity file to /root/at/{L|N}/out and the preparation days"""
import sys,os,shutil; sys.path.insert(0,'/mnt/project-files/thesis/article_B/revision'); from ref import *
c,a=int(sys.argv[1]),sys.argv[2]; I='/root/pb/st/'; O=f'/root/at/{a}/out/'; os.makedirs(O,exist_ok=True); CH=['n_logon','n_device','n_file','n_http','n_email']; cap=1. if a=='L' else 0
f=f'{I}out/cohort{c}_edges.csv.gz'; g=pd.read_csv(f,dtype={'user':str,'pc':str}); d,u,ui,l=counts(f); g0=g.day.min(); m0,v,sa=start(l,d,ui)
T,A=[pd.read_csv(I+'sealed/'+q,dtype={'user':str}) for q in('SEALED_malicious_days.csv','SEALED_changed_accounts.csv')]; T=T[T.cohort==c-1]; A=A[(A.cohort==c-1)&A.type.str.match('K1_|K2_|U')]
fm=T.groupby('user').day.min(); add=[]; info=[]; J=pd.Series(np.arange(len(u))).groupby(u).indices; main=g[g.day<150+g0].groupby(['user','pc']).size().reset_index(name='k').sort_values('k').groupby('user').pc.last()
for w in A.user:
    j=J[w]; j=j[(d[j]>=150)&(d[j]<fm[w]-g0)]; j=j[np.argsort(d[j])]; i=ui[J[w][0]]; m=m0[i].copy(); s=sa[i]; e1=np.zeros(5); e2=np.ones(5)
    for q in j:
        n=np.rint(np.expm1(l[q])); need=np.maximum(np.ceil(np.expm1(m+s)-1e-9),n); x=np.log1p(need); z=(x-m)/s; e1+=.1*(z-e1); e2+=.1*(z*z-e2); W=np.clip((e1**2/np.maximum(e2,1e-9)-.5)/.3,0,1); m=m+.1*W*np.clip(x-m,-s,s)
        if cap: m=np.clip(m,m0[i]-cap*s,m0[i]+cap*s)
        k=(need-n).astype(int)
        if k.sum(): add.append(dict(day=int(d[q]+g0),user=w,pc=main[w],work=1,**dict(zip(CH,k))))
        info.append((c,w,int(d[q]),int(need.sum()),int(n.sum())))
x=pd.concat([g,pd.DataFrame(add)]); x=x.groupby(['day','user','pc','work'])[CH].sum().reset_index(); x.to_csv(O+f'cohort{c}_edges.csv.gz',index=False,compression={'method':'gzip','mtime':0,'compresslevel':4}); shutil.copy(I+f'out/cohort{c}_confirmed_incidents.csv',O)
pd.DataFrame(info,columns='cohort user day total before'.split()).to_csv(f'/root/at/{a}/prep{c}.csv',index=False); print(c,a,len(add),pd.DataFrame(info).groupby(1).size().describe()[['min','50%','max']].tolist())
