from pathlib import Path
import sys,math,statistics as st,collections,itertools
import numpy as np
p=Path('../devcare-c4-context-20261215');ref=Path('../c4-reference-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,load,sha,save,write,rules
for file,digest in load(p/'manifest.json').items():assert sha((p/file).read_bytes())==digest,file
policy=load('../../DevCare-BE/config/risk-policy.json')
expert=load('D:/Year2026/Summer2026/Paper/crawlDataset/camera-ready-artifact/results/expert_mean_weights.json')
w=list(policy['weights'].values())
assert w==expert['mean_weights']==[.32,.24,.18,.26]
H=collections.defaultdict(dict)
for r in read(p/'history.csv'):H[r['case']][r['rule']]=r
data=collections.defaultdict(list)
for r in read(p/'scores.csv'):
    i=r['case'];h=[H[i][q] for q in rules]
    m=tuple(int(z['sites']) for z in h)
    assert sum(m)==int(float(r['sites']))
    own=math.fsum(n*(int(z['past_positive'])+1)/(int(z['past_sites'])+2) for n,z in zip(m,h))
    pool=math.fsum(n*(int(z['repo_positive'])+1)/(int(z['repo_sites'])+2) for n,z in zip(m,h))
    y=int(float(r['y']))
    assert y==int(any(int(z['current_positive']) for z in h))
    rec=dict(split=r['split'],case=i,repo=r['repo'],pr=int(float(r['pr'])),opened=r['opened'],y=y,m=m,
        C1=float(r['C1']),C2=float(r['C2']),C3=float(r['C3']),C4=own/(1+own),pooled=pool/(1+pool))
    base=sum(w[j]*rec['C'+str(j+1)] for j in range(3))
    rec.update(part3=round(base,6),contribution=w[-1]*rec['C4'],full=round(base+w[-1]*rec['C4'],6),repo4=round(base+w[-1]*rec['pooled'],6))
    for field,infile in [('part3','S_no4'),('full','S_ratio'),('repo4','S_ratio_pool')]:assert rec[field]==float(r[infile]),(i,field)
    data[r['split']].append(rec)
def ap(rows,field):
    ps=[x[field] for x in rows if x['y']]
    if not 0<len(ps)<len(rows):return None
    return st.mean(sum(u>=s for u in ps)/sum(r[field]>=s for r in rows) for s in ps)
by=[];detail=[];pairs=[];summary=[];change=[];evidence=[]
for split,rows in data.items():
    groups=sorted(set(x['repo'] for x in rows))
    for repo in groups:
        g=[x for x in rows if x['repo']==repo]
        r=dict(split=split,repo=repo,n=len(g),pos=sum(x['y'] for x in g),k10=math.ceil(len(g)/10),k20=math.ceil(len(g)/5))
        for f in ['part3','repo4','full']:
            order=sorted(g,key=lambda x:(-x[f],x['opened'],x['pr']))
            r['AP_'+f]=ap(g,f)
            for j,x in enumerate(order,1):x['rank_'+f]=j
            for t in ['10','20']:r['hit'+t+'_'+f]=sum(x['y'] for x in order[:r['k'+t]])
        if r['AP_full']!=None:
            r['dAP']=r['AP_full']-r['AP_part3']
        else:r['dAP']=''
        by.append(r)
        for x in g:
            x['k10']=r['k10']
            detail.append(x)
            if (x['rank_part3']<=r['k10'])!=(x['rank_full']<=r['k10']):change.append(x)
        for a,b in itertools.product([x for x in g if x['y']],[x for x in g if not x['y']]):
            values={}
            for f in ['part3','repo4','full']:
                values[f]=(a[f]>b[f])+.5*(a[f]==b[f])
            pairs.append(dict(split=split,repo=repo,p=a['pr'],n=b['pr'],pcase=a['case'],ncase=b['case'],
                same3=int(a['C3']==b['C3']),sameCount=int(sum(a['m'])==sum(b['m'])),sameTypes=int(a['m']==b['m']),
                exactABC=int(all(a[k]==b[k] for k in ('C1','C2','C3'))),**values))
    ss=[r for r in by if r['split']==split]
    valid=[r for r in ss if r['dAP']!='']
    for f in ['part3','repo4','full']:
        q=dict(split=split,method=f,n=len(rows),pos=sum(x['y'] for x in rows),groups=len(valid),AP=st.mean(x['AP_'+f] for x in valid))
        for t in ['10','20']:
            q['hit'+t]=sum(x['hit'+t+'_'+f] for x in ss);q['k'+t]=sum(x['k'+t] for x in ss)
        q.update(better=sum(x['AP_full']>x['AP_'+f] for x in valid),equal=sum(x['AP_full']==x['AP_'+f] for x in valid),worse=sum(x['AP_full']<x['AP_'+f] for x in valid))
        summary.append(q)
        print(split,f,round(q['AP'],6),q['hit10'],q['k10'],q['better'],q['equal'],q['worse'])
    allp=[r for r in pairs if r['split']==split]
    for key in ('all','sameCount','sameTypes','exactABC'):
        sub=[r for r in allp if key=='all' or r[key]]
        for f in ('part3','repo4'):
            a=sum(r[f] for r in sub);b=sum(r['full'] for r in sub)
            wins=sum(r['full']==1 and r[f]==0 for r in sub)
            losses=sum(r['full']==0 and r[f]==1 for r in sub)
            ties=sum(r['full']!=r[f] and .5 in [r['full'],r[f]] for r in sub)
            evidence.append(dict(split=split,condition=key,control=f,pairs=len(sub),repos=len(set(r['repo'] for r in sub)),distinct_pr=len(set(r['pcase'] for r in sub)|set(r['ncase'] for r in sub)),control_correct=a,full_correct=b,corrected=wins,spoiled=losses,changed_tie=ties))
            print(key,f,len(sub),a,b,wins,losses,ties)
    assert len(valid)==next(int(z['ap_groups']) for z in read(p/'summary.csv') if z['split']==split)
for t in summary:
    k=dict(full='ratio',repo4='ratio_pool',part3='no4')[t['method']]
    old=next(r for r in read(p/'summary.csv') if r['split']==t['split'] and r['method']==k)
    assert math.isclose(t['AP'],float(old['AP'])) and all(int(old[x])==t[x] for x in ['hit10','k10','hit20','k20'])
save('summary.csv',summary);save('by-repo.csv',by);save('pr.csv',detail);save('top10-changes.csv',change);save('pairs.csv',pairs);save('pair-summary.csv',evidence)
a=[x for x in by if x['split']=='repo']
write('checks.json',dict(weights=w,n_main=len(data['repo']),unique_main=len(set(x['case'] for x in data['repo'])),omit_one_min=min(st.mean(z['dAP'] for z in a if z!=x) for x in a),omit_one_max=max(st.mean(z['dAP'] for z in a if z!=x) for x in a)))

