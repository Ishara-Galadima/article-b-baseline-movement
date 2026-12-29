"""Supplementary file: features, simulator and complete results, from the result files."""
import glob,pandas as pd,docx; from docx.shared import Pt,Cm; from docx.enum.section import WD_ORIENT; from docx.oxml import OxmlElement; from docx.oxml.ns import qn
V='../revision/results/'; Bu='../test2/budgets/'; OUT=''
d=docx.Document(); s=d.sections[0]; s.orientation=WD_ORIENT.LANDSCAPE; s.page_width,s.page_height=Cm(29.7),Cm(21); s.left_margin=s.right_margin=s.top_margin=s.bottom_margin=Cm(1.8); f=d.styles['Normal'].font; f.name='Times New Roman'; f.size=Pt(10)
for i in(1,2): h=d.styles[f'Heading {i}']; h.font.name='Times New Roman'; h.font.color.rgb=docx.shared.RGBColor(0,0,0)
n=[0]
import re
def fx(x): x=re.sub(r'(^|[ (])-(?=\d)',r'\1−',str(x)); return re.sub(r'−(0\.0)(?!\d)',r'\1',x)
def tab(cap,cols,rows,note=None):
    n[0]+=1; p=d.add_paragraph(); p.paragraph_format.space_before=Pt(10); p.paragraph_format.keep_with_next=True; p.add_run(f'Table S{n[0]}. ').bold=True; p.add_run(cap); t=d.add_table(len(rows)+1,len(cols),style='Table Grid')
    for i,row in enumerate([cols]+rows):
        tr=t.rows[i]._tr.get_or_add_trPr(); tr.append(OxmlElement('w:cantSplit'))
        if i==0: tr.append(OxmlElement('w:tblHeader'))
        for c,x in zip(t.rows[i].cells,row): q=c.paragraphs[0]; q.paragraph_format.space_after=Pt(0); r=q.add_run(fx(x) if i else str(x)); r.font.size=Pt(6.8 if len(cols)>12 else 8 if len(cols)>9 else 8.5); r.bold=i==0
    t.autofit=False; w1=3.2 if len(cols)>12 else 3.9 if len(cols)>3 else 6; w=[w1]+[(26-w1)/(len(cols)-1)]*(len(cols)-1)
    if cols[-1]=='Content': w=[4,2,20]
    for g_,z in zip(t._tbl.tblGrid.findall(qn('w:gridCol')),w): g_.set(qn('w:w'),str(int(z*567)))
    for r_ in t.rows:
        for c_,z in zip(r_.cells,w): c_.width=Cm(z)
    if note: d.add_paragraph().add_run(note).font.size=Pt(8.5)
NM={'CGR':'CGR','CGR, no limit':'CGR without limit','CGR, adaptive SD':'CGR, adaptive spread','Size gate':'Size gate','MA 0.02, fixed SD':'Moving average 0.02, fixed spread','MA 0.02':'Moving average 0.02','MA 0.1, fixed SD':'Moving average 0.1, fixed spread','MA 0.1':'Moving average 0.1','MA 0.02, fixed SD, limit':'Moving average 0.02, fixed spread and limit','MA 0.1, fixed SD, limit':'Moving average 0.1, fixed spread and limit','ADWIN':'ADWIN','Earlier gate':'Earlier gate','Frozen':'Frozen','No reference':'No reference','No labels':'No labels','Reference score alone':'Score of CGR alone','Labels 1':'One confirmed incident *','Labels 2':'Two confirmed incidents *','Labels 3':'Three confirmed incidents *'}
rd=lambda D,k:pd.concat([pd.read_csv(x) for x in sorted(glob.glob(V+D+f'/{k}[1-8].csv'))])
iv=lambda q:f'{q["diff"]:.1f} ({q.lo99:.1f} to {q.hi99:.1f})'
d.add_heading('Supplementary file',1); d.add_paragraph('Consistency-gated behavioural references for insider threat detection: following role changes while resisting misuse')
d.add_paragraph('CGR: consistency-gated reference; SD: standard deviation of an employee in the training period. All results use 20 reviews a day unless a table says otherwise. Except for the fixed criteria named in the article, all values are exploratory.')
d.add_heading('S1  Inputs and simulator',2)
tab('The 131 features of the classifier and the autoencoder',['Group','Number','Content'],[
['Daily activity','10','Logarithm of five daily counts (logons, files, web, email, removable storage), each on a common scale, and the distance of each from the mean of the employee in training, cut at 5'],
['Graph network','64','32 values for the working hours and 32 for the rest of the day, from a network with two message-passing layers and a gated recurrent unit that is trained to rebuild the number of events on each link between an employee and a computer'],
['Description of the day','24','The five counts inside and outside working hours (10); the part of each count outside working hours (5); the number of computers inside, outside and in total (3); new computers (1); the part of each count on new computers (5)'],
['Own past','26','For each count: a robust deviation from the last 30 days, an exponentially weighted deviation with a half-life of seven days, the means of 3 and of 21 days and their difference (25); a marker for enough past days (1)'],
['Colleagues','7','For each count: the difference from the median of the same day in the same role and department (5); a marker for groups of at least five (1); the logarithm of the group size (1)']])
tab('Settings of the simulator',['Part','Setting'],[
['Daily variation','One factor per employee, activity and day: lognormal, coefficient of variation 25%, correlation of 0.5 between neighbouring days, with Poisson noise on the counts'],
['Time of the changes','First change from day 205, last event on day 480 at the latest'],
['Main insiders','Preparation 20–45 days with activity on 40–90% of the active days; then 14–42 days with activity on 35–85% of them'],
['Copying before leaving; use of colleagues’ computers','Device and file events; 3–15 other computers for the second type'],
['Cloud upload; email forwarding','Extra web activity, rising from about 4 to at most 40 events a day; extra emails, from about 2 to at most 15'],
['Slow poisoning (sets 1 and 2)','Straight rise over up to 40 active days to the upper quartile of the later daily amounts'],
['Strong poisoning (stress set)','Rise to the largest later daily amount over 20 or 60 active days; or 60 days and then 40 active days at the full amount'],
['Role change','Factor between 0.6 and 1.8 for each activity and another main computer'],
['Large, mixed, more variable role change (stress set)','Factors 2–4; two or three activities at 0.25–0.5 and the others at 2–4; factors 0.6–1.8 with extra noise that adds 50–100% of the employee’s own variance of the logarithms'],
['Misuse with less normal work (stress set)','Own activity multiplied by 0.4–0.7 from the first malicious day'],
['Cohorts','Eight in each set, with new employees for every cohort: 40 main insiders and 10 ordinary role changes each. Sets 1 and 2 add 10 slow poisoners and 30 other harmless changes, the stress set eight employees of each of its seven kinds'],
['Labels','Three confirmed incidents in each cohort on days 150–174: two of copying and one of colleagues’ computers']])
d.add_heading('S2  Complete results',2)
for S,D,E,t in((2,'set2','after_set2','set 2 (320 main insiders, 80 slow poisoners, 80 role changes)'),(4,'stress','after_stress','the stress set (320 main insiders, 64 in every other group)')):
    a,b,c=[pd.concat([rd(D,k),rd(E,k).query("rule!='CGR'")]) for k in('share','role','cohort')]; P=a.assign(g=a.type.str.replace('K1_.*|K2_.*|U._.*','',regex=True)); ty=a.groupby(['rule','type']).hit.mean().unstack(); mn=a[a.type.str.match('K|U')].groupby('rule').hit.mean(); ro=b.groupby(['rule','type']).reviews.sum().unstack(); W=c.groupby('rule')[['tp','fp']].sum(); ap=c.groupby('rule')[['AP','AUC']].mean()
    lab={'K1_leaver_removable':'Copying','K2_colleague_machines':'Other PCs','U1_cloud_upload':'Upload','U2_mail_forwarding':'Email','S1_slow_poisoning':'Slow poisoning','S2_strong_20':'Strong, 20 days','S3_strong_60':'Strong, 60 days','S4_strong_60_hold':'Strong, 60 + 40 days','D1_less_normal_work':'Less normal work'}; rl={'B1_role_change':'Reviews, usual role change','B1L_large':'large','B1M_mixed':'mixed','B1V_variable':'more variable'}
    ks=[k for k in NM if k in mn.index]; tc=[k for k in lab if k in ty]; rc=[k for k in rl if k in ro]
    tab(f'Every rule on {t}: malicious days found (%) and reviews of role changes',['Rule','Main types']+[lab[k] for k in tc]+[rl[k] for k in rc]+['Precision (%)','AP','ROC-AUC'],[[NM[k],f'{mn[k]:.1f}']+[f'{ty.loc[k,q]:.1f}' for q in tc]+[f'{ro.loc[k,q]:,.0f}' for q in rc]+[f'{100*W.tp[k]/(W.tp[k]+W.fp[k]):.1f}',f'{ap.AP[k]:.3f}',f'{ap.AUC[k]:.3f}'] for k in ks],'AP (average precision) and ROC-AUC are means over the eight cohorts and differ slightly from the pooled values in the article.'+(' * Second training of the classifier and the autoencoder.' if S==2 else ''))
C=pd.read_csv(V+'comparisons.csv'); A=pd.read_csv(V+'after.csv')
for S,g,t in((1,[('main','Main types'),('slow','Slow poisoning'),('role','Reviews per role change')],'set 1'),(2,[('main','Main types'),('S1_slow_poisoning','Slow poisoning'),('role','Reviews per role change')],'set 2'),(4,[('main','Main types'),('strong','Strong poisoning'),('D1_less_normal_work','Less normal work'),('role','Reviews per role change')],'the stress set')):
    Q=pd.concat([C[C.set==S],A[A.set==S].assign(p_cohort=float('nan'))]); rs=[k for k in NM if k in set(Q[Q.group==g[0][0]].rule) and k!='CGR']; ce=lambda k,q:next((iv(x)+(f'; p = {x.p_cohort:.3f}'.replace('p = 0.000','p < 0.001') if x.p_cohort==x.p_cohort else '') for _,x in Q[(Q.rule==k)&(Q.group==q)].iterrows()),'–')
    tab(f'CGR minus every other rule on {t}: 99% two-level interval and p value of the paired t-test on eight cohort means',['Other rule']+[y for _,y in g],[[NM[k]]+[ce(k,q) for q,_ in g] for k in rs])
a,b=rd('set2','share'),rd('set2','role'); mn=a[a.type.str.match('K|U')].groupby('rule').hit.mean(); sl=a[a.type.str.match('S')].groupby('rule').hit.mean(); ro=b.groupby('rule').reviews.sum()
SN={'CGR':'Chosen settings','gate 0.4-0.7':'Gate 0.4 to 0.7','gate 0.6-0.9':'Gate 0.6 to 0.9','limit 0.5':'Total limit 0.5 SD','limit 2':'Total limit 2 SD','rate 0.05':'Rate of the averages 0.05','rate 0.2':'Rate of the averages 0.2','cold 10':'Cold start 10 days','cold 40':'Cold start 40 days','min SD 0.15':'Smallest SD 0.15','min SD 0.5':'Smallest SD 0.5','step 0.05':'Step 0.05','step 0.2':'Step 0.2'}
tab('One setting of CGR changed at a time, set 2',['Setting','Main types (%)','Slow poisoning (%)','Reviews of role changes'],[[v,f'{mn[k]:.1f}',f'{sl[k]:.1f}',f'{ro[k]:,.0f}'] for k,v in SN.items()])
c=rd('set2','cap'); e=rd('stress','cap'); GN={'unchanged':'Unchanged','main':'Main insiders','S1_slow_poisoning':'Slow poisoning','S2_strong_20':'Strong, 20 days','S3_strong_60':'Strong, 60 days','S4_strong_60_hold':'Strong, 60 + 40 days','D1_less_normal_work':'Less normal work','B1_role_change':'Ordinary role change','B1L_large':'Large role change','B1M_mixed':'Mixed role change','B1V_variable':'More variable role change'}
g2,g4=[x[x.rule=='CGR'].groupby('group')[['people','anytype']].mean() for x in(c,e)]; ce=lambda g,k:f'{g.people[k]:.2f} / {g.anytype[k]:.2f}' if k in g.index else '–'
tab('How often CGR reaches its total limit: employees who reach it at least once (%) / active days on which at least one activity is at the limit (%)',['Group','Set 2','Stress set'],[[v,ce(g2,k),ce(g4,k)] for k,v in GN.items() if k in g2.index or k in g4.index])
def mv(D):
    m=rd(D,'move'); m=pd.concat([m,rd('after_'+D,'move').query("rule!='CGR'")]); i=m[m.type.str.match('K|U')].groupby('rule')[['peak','mean','d80']].mean(); p=m[m.type.str.match('S')].groupby('rule')[['top']].mean(); r=m[m.type.str.match('B1')].groupby(['rule'])[['g0','g40','g80','g160']].mean(); return i.join(p).join(r)
for D,t in(('set2','set 2'),('stress','the stress set')): m=mv(D); tab(f'Movement of the reference on {t} (SD)',['Rule','Main insiders: peak shift','mean shift','shift after 80 days','Poisoners: largest shift of one activity','Role changes: distance at day 0','day 40','day 80','day 160'],[[NM[k]]+[f'{x:.2f}' for x in m.loc[k]] for k in NM if k in m.index],'Shift: mean over the five activities of the upward movement since the day before the first malicious day, within 80 days. Role changes in the stress set include all four kinds.')
W=pd.read_csv(V+'workload_4.csv').set_index('rule'); tab('Workload on the stress set',['Rule','Days found (%)','Insiders reached','Precision (%)','Recall (%)','False reviews per day','Harmless people per insider','Days to first correct review: median (quartiles)','Reviews of role changes (% of active days)','On the list, days 0–20 / 40–80 / 120+ (%)'],[[NM[k],f'{q.share:.1f}',int(q.reached),f'{q.precision:.1f}',f'{q.recall:.1f}',f'{q.false_day:.1f}',f'{q.others:.0f}',f'{q.first_med:.0f} ({q.first_q1:.0f}–{q.first_q3:.0f})',f'{q.role:,.0f} ({q.role_pct:.0f})',f'{q.r0:.0f} / {q.r40:.0f} / {q.r120:.0f}'] for k,q in W.iterrows()])
g=pd.read_csv(Bu+'shares.csv'); r=pd.read_csv(Bu+'role.csv'); g=g[g.type!='S1_slow_poisoning']; x=g.groupby(['m','k']).hit.mean(); y=r.groupby(['m','k']).reviews.sum(); BN={'Ref|New':'CGR','Ref|Frozen':'Frozen','Ref|EMA.02':'Moving average 0.02','Ref|EMA.1':'Moving average 0.1','Ref|SABM':'Earlier gate'}
tab('Other daily budgets on set 2: malicious days of the main types found (%) / reviews of role changes',['Rule']+[f'{k} reviews a day' for k in(5,10,20,50,100)],[[v]+[f'{x[m,k]:.1f} / {y[m,k]:,.0f}' for k in(5,10,20,50,100)] for m,v in BN.items()])
d.core_properties.author=''; d.save(OUT+'Supplementary_file_B.docx'); print('tables',n[0])
