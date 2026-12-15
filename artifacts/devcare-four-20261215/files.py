from pathlib import Path
import collections,sys,math,itertools
import numpy as np
ref=Path('../c4-reference-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,save,load,root,rules
def index(p,k):return {r[k]:r for r in read(p)}
cases=index('repo.csv','case')
meta=index(root/'sample.csv','head')
past={r['case']:meta[r['head']] for r in read(ref/'reference.csv')}
lines=collections.Counter()
for l in read(ref/'anchors.csv'):
    if int(l['qualifying_file_rule']):lines[l['case'],l['path'],rules.index(l['rule'])]+=1
churn={(x['case'],f['path']):sum(s[1]+s[3] for s in f['spans']) for x in load(ref/'index.json') for f in x['files']}
files=collections.defaultdict(list)
targets={(r['case'],r['path']):any(int(r[k]) for k in rules) for r in read(ref/'files.csv')}
hist=collections.defaultdict(lambda:[[0,0] for j in rules])
for z in load('locations.json'):
    i=z['case'];f=z['path']
    amounts=[len(q) for q in z['locations'][:3]]
    for j,n in enumerate(amounts):
        k=lines[i,f,j]
        assert 0<=k<=n
        hist[i][j][0]+=k;hist[i][j][1]+=n
    assert targets[i,f]==bool(sum(lines[i,f,j] for j in range(3)))
    if sum(amounts):files[i].append((f,churn[i,f],amounts))
rng=np.random.default_rng(20261215)
choices=[];site=[];results=[];deltas=[]
for i,x in cases.items():
    pr=past[i]
    pool=[p for p,q in past.items() if q['repo']==pr['repo'] and q['merged']<pr['opened']]
    own=[p for p in pool if past[p]['uid']==pr['uid']]
    data=dict(case=i,repo=pr['repo'],pr=pr['number'],y=int(x['y']),candidates=len(files[i]))
    scores={'churn':[c for f,c,t in files[i]],'sites':[sum(t) for f,c,t in files[i]]}
    for tag,prior in [('personal',own),('pooled',pool)]:
        rates=[]
        for j,r in enumerate(rules):
            k=sum(hist[p][j][0] for p in prior);n=sum(hist[p][j][1] for p in prior)
            rates.append((k+1)/(n+2))
            site.append(dict(case=i,method=tag,rule=r,k=k,n=n,rate=rates[-1]))
        scores[tag]=[sum(a*b for a,b in zip(t,rates)) for f,c,t in files[i]]
        data['idx_'+tag]=1-math.prod((1-b)**a for f,c,t in files[i] for a,b in zip(t,rates))
    for tag,vec in scores.items():
        p=min(range(len(vec)),key=lambda j:(-vec[j],-files[i][j][1],files[i][j][0]),default=None)
        path=files[i][p][0] if p!=None else ''
        data[tag+'_path']=path
        data[tag+'_hit']=int(targets.get((i,path),False))
    choices.append(data)
save('file-first.csv',choices);save('site-rates.csv',site)
for split in ['repo','time']:
    rows=index(split+'.csv','case')
    sub=[x for x in choices if x['case'] in rows]
    grouped=sorted(set(x['repo'] for x in sub))
    ids=rng.integers(0,len(grouped),(20000,len(grouped)))
    groups=[[x for x in sub if x['repo']==g] for g in grouped]
    eligible=[x for x in sub if x['candidates']>=2]
    pos=[x for x in eligible if x['y']]
    denom=np.asarray([sum(x['y'] for x in g if x['candidates']>=2) for g in groups])
    def ratio(a,b):
        d=b[ids].sum(1)
        return a.sum()/b.sum(),a[ids].sum(1)/np.where(d>0,d,np.nan)
    def difference(task,ctrl,one,two):
        lo,hi=np.nanquantile(one[1]-two[1],[.025,.975])
        deltas.append(dict(split=split,task=task,control=ctrl,diff=one[0]-two[0],low=lo,high=hi))
    for tag in ['personal','pooled','sites','churn']:
        hit=np.asarray([sum(x[tag+'_hit'] for x in g if x['candidates']>=2 and x['y']) for g in groups])
        values=ratio(hit,denom)
        if tag=='personal':base=values
        else:difference('file-first',tag,base,values)
        results.append(dict(split=split,method=tag,n=len(eligible),pos=len(pos),hits=int(hit.sum()),fraction=values[0],
            win_author=sum(x['personal_hit']>x[tag+'_hit'] for x in pos),loss_author=sum(x['personal_hit']<x[tag+'_hit'] for x in pos)))
    for tag in ['personal','pooled','3C']:
        aps=[];hits=[];limits=[]
        def score(x):
            r=rows[x['case']]
            return round(sum(float(r['term'+str(j)]) for j in (1,2,3))+.26*(0 if tag=='3C' else x['idx_'+tag]),6)
        for g in groups:
            line=sorted(g,key=lambda x:(-score(x),rows[x['case']]['opened'],int(x['pr'])))
            k=math.ceil(len(line)/10)
            hits.append(sum(x['y'] for x in line[:k]));limits.append(k)
            ps=[score(x) for x in line if x['y']];s=[score(x) for x in line]
            aps.append(np.mean([sum(y>=v for y in ps)/sum(y>=v for y in s) for v in ps]) if 0<len(ps)<len(s) else np.nan)
        aps=np.asarray(aps)
        result=ratio(np.nan_to_num(aps),np.isfinite(aps).astype(int))
        print(split,tag,'AP',result[0],'hits',sum(hits),sum(limits))
        if tag=='personal':personal=result
        else:difference('site4_AP',tag,personal,result)
        for x in sub:x[split+'_'+tag]=score(x)
print(results);print(deltas)
save('file-summary.csv',results);save('file-deltas.csv',deltas)
for x in choices:
    for t in ['personal','pooled','3C']:x.setdefault('time_'+t,'')
save('file-first.csv',choices)
