"""RO2 and published baselines on r4.2 / r5.2 as released (development data). Usage: python cert_eval.py SCORES OUT
Published scores: the five saved seeds of the thesis; the measures are averaged over the seeds. No setting is changed."""
import sys; from pathlib import Path; import numpy as np,pandas as pd; from evaluate import *
B=Path('/mnt/user-data/uploads/PhD-Thesis/ATBIF_ADAPTIVE_V1'); SEED=(7,19,42,73,101); I,F1_,P1='ISFL-AE','BRITD (fixed periods)','BRITD (own periods)'
if __name__=='__main__':
    S,O=map(Path,sys.argv[1:]); O.mkdir(exist_ok=True); tab,cmp=[],[]
    for t in('r42','r52'):
        z=dict(np.load(S/f'{t}.npz')); d,u=z['day'],z['user'].astype(str); b0=pd.read_csv(B/f'phase15c6_results_20261219_170052/{t}_7_fixed.csv.gz',dtype={'user':str}); off=b0.day.min()-d.min(); key=pd.MultiIndex.from_arrays([d+off,u]); assert len(b0)==len(d) and key.isin(pd.MultiIndex.from_frame(b0[['day','user']])).all()
        row=b0.set_index(['day','user']).row_id.reindex(key).to_numpy(); y=b0.set_index('row_id').label.reindex(row).to_numpy()==1; A,W={},[]
        for s in SEED:
            q=np.load(B/f'phase15c3_results_20261219_141328/{t}/counts5/{s}/scores.npz'); pub={I:pd.Series(q['personal_score'],q['row_id']).reindex(row).to_numpy()}
            for n,k in((F1_,'fixed'),(P1,'personalised')): pub[n]=pd.read_csv(B/f'phase15c6_results_20261219_170052/{t}_{s}_{k}.csv.gz').set_index('row_id').score.reindex(row).to_numpy()
            assert not any(np.isnan(v).any() for v in pub.values())
            for n,v in methods(z,pub).items():
                f=top(d,u,v); sh=pd.Series(f[y].astype(float)).groupby(u[y]).mean(); W.append(line(n,y,f,rel(d,v),sh)|dict(days=int((f&y).sum()))); A.setdefault(n,[]).append(sh)
        M=pd.DataFrame(W).groupby('method',sort=False).mean().reset_index(); M.insert(0,'release',t); tab.append(M); X=pd.DataFrame({n:sum(v)/5 for n,v in A.items()}); print(t,len(X),'insiders',int(y.sum()),'malicious days')
        N='RO2 (consistency-gated)'; w='RO2 without labels'
        for a,b in[(N,I),(N,F1_),(N,P1),(N,'Same help: '+I),(N,'Same help: '+F1_),(N,'Same help: '+P1),(N,'Probe and reconstruction only'),(w,I),(w,F1_),(w,P1),('Reference deviation alone',I),('Reference deviation alone',F1_)]: v=paired(X[a],X[b],(2.5,97.5)); cmp.append(dict(release=t,a=a,b=b,diff=v[0],lo95=v[1],hi95=v[2],p=v[3]))
    T=pd.concat(tab); C=pd.DataFrame(cmp); T.to_csv(O/'cert_summary.csv',index=False); C.to_csv(O/'cert_comparisons.csv',index=False); pd.set_option('display.width',250,'display.max_columns',30); print(T.round(4).to_string(index=False)); print(C.round(4).to_string(index=False))
