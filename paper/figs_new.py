"""Figures 5 to 7 from the revision results."""
import re,glob; src=open('figs.py').read(); exec(src[:src.index('# 1 artificial')])
V='../revision/results/'; NM=[('CGR','CGR'),('CGR, no limit','CGR without limit'),('CGR, adaptive SD','CGR, adaptive spread'),('Size gate','Size gate'),('MA 0.02, fixed SD','Moving average 0.02, fixed spread'),('MA 0.02','Moving average 0.02'),('MA 0.1, fixed SD','Moving average 0.1, fixed spread'),('MA 0.1','Moving average 0.1'),('ADWIN','ADWIN'),('Earlier gate','Earlier gate'),('Frozen','Frozen')]
rd=lambda d,n:pd.concat([pd.read_csv(f) for f in sorted(glob.glob(V+d+f'/{n}[1-8].csv'))])
def fig5():
    f,ax=plt.subplots(1,3,figsize=(W,3.3),sharey=True); D={k:(rd(k,'share'),rd(k,'role')) for k in('set2','stress')}
    for d,mk,fc in(('set2','o',B),('stress','s','w')):
        s,o=D[d]; mn=s[s.type.str.match('K|U')].groupby('rule').hit.mean(); sl=s[s.type.str.match('S')].groupby('rule').hit.mean(); ro=o.groupby('rule').reviews.mean()
        for a,v in zip(ax,(mn,sl,ro)):
            y=[10-i+(.14 if d=='set2' else -.14) for i in range(11)]; a.plot([v[k] for k,_ in NM],y,mk,ms=5,color=fc,mec=B,mew=1.2,ls='')
    for a,t,x in zip(ax,('a  Main types','b  Slow poisoning','c  Role changes'),('Malicious days found (%)','Malicious days found (%)','Reviews per employee')): a.set_title(t,loc='left',weight='bold',fontsize=9); a.set_xlabel(x); a.grid(color='#e6e6e2',lw=.6); a.set_axisbelow(True); a.margins(x=.09)
    ax[0].set_yticks([10-i for i in range(11)],[l for _,l in NM]); f.legend(handles=[Line2D([],[],marker='o',ls='',color=B,label='Set 2'),Line2D([],[],marker='s',ls='',color=B,mfc='w',label='Stress set')],loc='lower center',ncol=2,bbox_to_anchor=(.6,-.07)); f.tight_layout(); save(f,'Fig5')
def fig6():
    s,o=rd('set2','share'),rd('set2','role'); mn=s[s.type.str.match('K|U')].groupby('rule').hit.mean(); sl=s[s.type.str.match('S')].groupby('rule').hit.mean(); ro=o.groupby('rule').reviews.sum()
    P=[('Gate opens at',['gate 0.4-0.7','CGR','gate 0.6-0.9'],['0.4','0.5','0.6']),('Total limit (SD)',['limit 0.5','CGR','limit 2'],['0.5','1','2']),('Rate of averages',['rate 0.05','CGR','rate 0.2'],['0.05','0.1','0.2']),('Cold start (days)',['cold 10','CGR','cold 40'],['10','20','40']),('Smallest SD',['min SD 0.15','CGR','min SD 0.5'],['0.15','0.25','0.5']),('Step',['step 0.05','CGR','step 0.2'],['0.05','0.1','0.2'])]
    f,ax=plt.subplots(2,6,figsize=(W,3.3),sharey='row')
    for j,(t,k,l) in enumerate(P):
        a,b=ax[:,j]; a.plot(range(3),mn[k],'-o',color=B,ms=4.5,lw=1.6); a.plot(range(3),sl[k],'--s',color=O,ms=4,lw=1.4); b.plot(range(3),ro[k],'-o',color=K,ms=4.5,lw=1.6)
        for q in(a,b): q.set_xlim(-.4,2.4); grid(q); q.axvspan(.7,1.3,color='#f0f0ec',zorder=0)
        a.set_xticks(range(3),['']*3); b.set_xticks(range(3),l,fontsize=7); a.set_title(t,fontsize=8,weight='bold')
    ax[0,0].set_ylim(46,60); ax[1,0].set_ylim(3000,4500); ax[1,0].yaxis.set_major_formatter('{x:,.0f}'); ax[0,0].set_ylabel('Malicious days\nfound (%)'); ax[1,0].set_ylabel('Reviews of\nrole changes')
    f.legend(handles=[Line2D([],[],marker='o',color=B,label='Main types'),Line2D([],[],marker='s',ls='--',color=O,label='Slow poisoning')],loc='lower center',ncol=2,bbox_to_anchor=(.55,-.07)); f.tight_layout(w_pad=.5); save(f,'Fig6')
def fig7():
    t=pd.read_csv(V+'stress_trace.csv'); s=rd('stress','share'); L=[('CGR','CGR',B,'-',2.4),('CGR, no limit','CGR without limit','#6fa8ea','--',1.8),('MA 0.02, fixed SD','Moving average 0.02',O,'-',1.6),('MA 0.1, fixed SD','Moving average 0.1','#f09a75','--',1.6),('Frozen','Frozen','#8b8b86',':',1.8)]
    f,ax=plt.subplots(1,2,figsize=(W,3),gridspec_kw=dict(width_ratios=[1,1.15]))
    for k,l,c,ls,lw in L: q=t[t.rule==k]; ax[0].plot(q.off,q.up,color=c,ls=ls,lw=lw,label=l)
    ax[0].axvline(0,color='#9a9a96',lw=.8); ax[0].axhline(1,color='#9a9a96',lw=.8,ls=':'); ax[0].set_xlabel('Days from the first malicious day'); ax[0].set_ylabel('Largest shift among\nthe five activities (SD)'); ax[0].set_title('a  Movement, 60-day rise and hold',loc='left',weight='bold',fontsize=9); grid(ax[0])
    G=[('S2_strong_20','20-day rise'),('S3_strong_60','60-day rise'),('S4_strong_60_hold','60-day rise,\n40 days held')]; R=[('CGR',B,'CGR',None),('CGR, no limit','#6fa8ea','CGR without limit',None),('MA 0.02',O,'Moving average 0.02',None),('MA 0.1','#f09a75','Moving average 0.1',None),('Frozen','#8b8b86','Frozen',None)]
    m=s.groupby(['type','rule']).hit.mean()
    for i,(g,_) in enumerate(G):
        for j,(r,c,l,_) in enumerate(R): x=i+(j-2)*.165; ax[1].bar(x,m[g,r],.15,color=c,label=l if i==0 else None); ax[1].text(x,m[g,r]+.7,f'{m[g,r]:.0f}',ha='center',fontsize=6.8)
    ax[1].set_xticks(range(3),[l for _,l in G]); ax[1].set_ylabel('Malicious days found (%)'); ax[1].set_title('b  Detection',loc='left',weight='bold',fontsize=9); grid(ax[1]); f.legend(*ax[1].get_legend_handles_labels(),fontsize=7.6,ncol=5,loc='lower center',bbox_to_anchor=(.5,-.06),columnspacing=1.2,handlelength=1.1); f.tight_layout(); save(f,'Fig7')
