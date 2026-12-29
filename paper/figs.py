import numpy as np,json,pandas as pd,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.lines import Line2D
plt.rcParams.update({'font.family':'Liberation Sans','font.size':8.5,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9a9a96','axes.linewidth':.7,'text.color':'#1a1a19','axes.labelcolor':'#1a1a19','xtick.color':'#3d3d3a','ytick.color':'#1a1a19','xtick.major.size':0,'ytick.major.size':0,'legend.frameon':False})
B,O,G,K='#2a78d6','#eb6834','#1baf7a','#6b6b66';W=6.7
def save(f,n):
    for e in('png','pdf'): f.savefig(f'fig/{n}.{e}',dpi=400,facecolor='w',bbox_inches='tight',pad_inches=.04)
    plt.close(f)
grid=lambda a,x='y':(a.grid(axis=x,color='#e6e6e2',lw=.6),a.set_axisbelow(True))
# 1 artificial illustration, using the rule itself
def run(x,kind):
    m,e1,e2,o=0.,0.,1.,[]
    for v in x:
        z=v-m;o.append(m)
        if kind=='g': e1+=.1*(z-e1);e2+=.1*(z*z-e2);w=np.clip((e1*e1/e2-.5)/.3,0,1);m=np.clip(m+.1*w*np.clip(z,-1,1),-1,1)
        elif kind=='e': m+=.1*z
    return np.array(o)
g=np.random.default_rng(4);n=90;noise=g.normal(0,.35,n);t=np.arange(n);a=noise+np.where(t>=30,2.,0);b=noise+np.where((t>=30)&(t<36),4.,0)
f,ax=plt.subplots(1,2,figsize=(W,2.5),sharey=True)
for q,x,tt in((ax[0],a,'a  Lasting change of duties'),(ax[1],b,'b  Six unusual days')):
    q.scatter(t,x,s=7,color='#c4c4be',lw=0);q.plot(t,run(x,'e'),color=O,lw=1.8,ls='--');q.plot(t,0*t,color=K,lw=1.3,ls=':');q.plot(t,run(x,'g'),color=B,lw=2.2);q.set_title(tt,loc='left',weight='bold',fontsize=9);q.set_xlabel('Active day');grid(q)
ax[0].set_ylabel('Activity (standard deviations)')
f.legend(handles=[Line2D([],[],marker='o',ls='',ms=3.5,color='#c4c4be',label='Daily activity'),Line2D([],[],color=K,ls=':',lw=1.3,label='Frozen'),Line2D([],[],color=O,ls='--',lw=1.8,label='Moving average (0.1)'),Line2D([],[],color=B,lw=2.2,label='Consistency-gated')],loc='lower center',ncol=4,bbox_to_anchor=(.5,-.09));f.tight_layout();save(f,'Fig1')
# 2 method
f,a=plt.subplots(figsize=(W,3.2));a.set_xlim(0,100);a.set_ylim(0,48);a.axis('off')
def box(x,y,w,h,t,s,hi=False):
    a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=1',fc='#e6f0fc' if hi else '#f4f4f1',ec=B if hi else '#9a9a96',lw=1.2 if hi else .8));a.text(x+w/2,y+h-1.8,t,ha='center',va='top',weight='bold',fontsize=8);a.text(x+w/2,y+h-5.3,s,ha='center',va='top',fontsize=7,linespacing=1.35)
def arr(*p,c='#4a4a46'):
    for i in range(len(p)-2): a.plot(*zip(p[i],p[i+1]),color=c,lw=1)
    a.annotate('',p[-1],p[-2],arrowprops=dict(arrowstyle='-|>',lw=1,color=c,shrinkA=0,shrinkB=0))
box(0,16,13,16,'Daily data','')
a.text(6.5,26.3,'five daily\ncounts;\ncontext\nfeatures',ha='center',va='top',fontsize=7,linespacing=1.35)
box(19,32,21,14,'1 Compare','deviation of the day\nfrom the reference,\nbefore any update',True);box(44.5,32,21,14,'2 Check direction','do deviations keep\none direction from\nday to day?',True)
box(44.5,11.5,21,14,'3 Move reference','at most 0.1 SD a day\nand 1 SD in total',True)
box(19,0,21,8.6,'Classifier','few past incidents');box(44.5,0,21,8.6,'Autoencoder','no labels')
box(74,17,11.5,14,'Surprise','each daily\nrank; sum\nof three');box(89.5,17,10.5,14,'Review','20 highest\nemployees\na day')
arr((13,26),(16,26),(16,39),(19,39));arr((13,22),(16,22),(16,4.3),(19,4.3));arr((16,10),(42.3,10),(42.3,4.3),(44.5,4.3))
arr((40,39),(44.5,39),c=B);arr((55,32),(55,25.5),c=B);arr((44.5,18.5),(29.5,18.5),(29.5,32),c=B);a.text(37,19.4,'for the next day',ha='center',fontsize=7,color='#1a1a19')
a.plot([29.5,29.5,70],[46,47.4,47.4],color='#4a4a46',lw=1);arr((70,47.4),(70,27),(74,27));arr((29.5,0),(29.5,-2),(71.8,-2),(71.8,20),(74,20));arr((65.5,4.3),(69.8,4.3),(69.8,23.5),(74,23.5));arr((85.5,24),(89.5,24));a.set_ylim(-3,48.5);save(f,'Fig2')
# 3 movement over time
t=pd.read_pickle('/mnt/project-files/thesis/insider_profile/trace.pkl');M=['K1_leaver_removable','K2_colleague_machines','U1_cloud_upload','U2_mail_forwarding']
R=[('New','Consistency-gated',B,'-',2.4),('Frozen','Frozen',K,':',1.5),('EMA.1','Moving average, 0.1',O,'--',1.6),('EMA.02','Moving average, 0.02',O,'-.',1.3),('SABM','Earlier gate',G,'-',1.4)]
f,ax=plt.subplots(1,2,figsize=(W,2.8))
for q,s,c,tt,yl in((ax[0],t.type=='B1_role_change','gap','a  Harmless role change','Distance to the new normal (SD)'),(ax[1],t.type.isin(M),'up','b  Misuse','Shift towards the misuse (SD)')):
    z=t[s&(t.off>=0)].groupby(['off','rule'])[c].mean().unstack()
    for k,l,co,ls,lw in R: q.plot(z.index,z[k],color=co,ls=ls,lw=lw,label=l)
    q.set_title(tt,loc='left',weight='bold',fontsize=9);q.set_ylabel(yl);q.set_xlim(0,81);q.set_ylim(-.01,.7);grid(q)
ax[0].set_xlabel('Days after the change');ax[1].set_xlabel('Days after the first malicious day');h,l=ax[0].get_legend_handles_labels();f.legend(h,l,loc='lower center',ncol=5,bbox_to_anchor=(.5,-.08),fontsize=7.8,columnspacing=1.2);f.tight_layout();save(f,'Fig3')
# 4 forest
J=json.load(open('stat.json'));L=[('EMA.1','Moving average, 0.1'),('EMA.02','Moving average, 0.02'),('SABM','Earlier gate'),('Frozen','Frozen')]
f,ax=plt.subplots(1,2,figsize=(W,2.5),sharey=True)
for q,k,tt in((ax[0],'main','a  Four main types (320 insiders)'),(ax[1],'slow','b  Slow poisoning (80 insiders)')):
    for i,(m,_) in enumerate(L):
        for s,dy in((1,.15),(2,-.15)):
            v=J[f'{s}|{k}|{m}'];y=3-i+dy;q.plot(v[1:3],[y,y],color=B,lw=1.6,alpha=1 if s==1 else .55);q.plot(v[0],y,'o' if s==1 else 's',ms=5.5,color=B if s==1 else 'w',mec=B,mew=1.3);q.text(12,y,f'{v[0]:+.1f}'.replace('-','−'),va='center',ha='left',fontsize=7.8)
    q.axvline(0,color='#4a4a46',lw=.8);q.set_xlim(-4,14);q.set_xticks([-4,0,4,8]);q.set_title(tt,loc='left',weight='bold',fontsize=9);q.set_xlabel('Lead in malicious days found (points)');grid(q,'x')
ax[0].set_yticks([3,2,1,0],[l for _,l in L]);f.legend(handles=[Line2D([],[],marker='o',color=B,label='Set 1'),Line2D([],[],marker='s',color=B,mfc='w',alpha=.8,label='Set 2')],loc='lower center',ncol=2,bbox_to_anchor=(.55,-.09));f.tight_layout();save(f,'Fig4')
# 5 role reviews
V={'Frozen':(4772,4363),'Consistency-gated':(4048,3786),'Moving average, 0.02':(3422,3299),'Moving average, 0.1':(3261,3143),'Earlier gate':(3231,3047)}
f,q=plt.subplots(figsize=(W*.86,2.4))
for i,(l,v) in enumerate(V.items()):
    c=B if l[0]=='C' else '#8b8b86'
    for s in(0,1): y=4-i+(.19 if s==0 else -.19);q.barh(y,v[s],.35,color=c,alpha=1 if s==0 else .5);q.text(v[s]+50,y,f'{v[s]:,}',va='center',fontsize=7.8)
q.set_yticks([4,3,2,1,0],list(V));q.set_xlim(0,5400);q.xaxis.set_major_formatter('{x:,.0f}');q.set_xlabel('Reviews given to 80 employees with a harmless role change');grid(q,'x')
from matplotlib.patches import Patch
f.legend(handles=[Patch(color='#5f5f5b',label='Set 1 (dark)'),Patch(color='#5f5f5b',alpha=.5,label='Set 2 (light)')],loc='lower center',ncol=2,bbox_to_anchor=(.55,-.1));f.tight_layout();save(f,'Fig5')
# 6 complete score
V=[('Probe and autoencoder,\nno reference',54.0,61.4),('Complete score',52.5,55.2),('Complete score with ISFL-AE\nin place of the reference',51.9,57.3),('Complete score, no labels',43.9,44.5),('ISFL-AE (local)',22.7,31.7),('BRITD network (local)',14.4,16.1)]
V[0]=('Classifier and autoencoder,\nno reference',54.0,61.4)
f,ax=plt.subplots(1,2,figsize=(W,2.9),sharey=True)
for q,j,tt in((ax[0],1,'a  Four main types'),(ax[1],2,'b  Slow poisoning')):
    for i,v in enumerate(V): q.barh(5-i,v[j],.62,color=B if 'Complete score'==v[0] else '#a9a9a4');q.text(v[j]+1,5-i,f'{v[j]:.1f}',va='center',fontsize=8)
    q.set_xlim(0,70);q.set_title(tt,loc='left',weight='bold',fontsize=9);q.set_xlabel('Malicious days found (%)');grid(q,'x')
ax[0].set_yticks([5,4,3,2,1,0],[v[0] for v in V]);f.tight_layout();save(f,'Fig6')
