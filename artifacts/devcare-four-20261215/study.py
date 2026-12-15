from pathlib import Path
import sys,math,json,collections,itertools,bisect
import numpy as np
ref=Path('../c4-reference-20261215')
prev=Path('../devcare-evidence-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import save,read,load,write,sha,root,rules
for name,h in load(ref/'frozen.json').items(): assert sha((ref/name).read_bytes())==h
assert sha((prev/'head-repo.csv').read_bytes())==load(prev/'manifest.json')['head-repo.csv']
w=list(load('../../DevCare-BE/config/risk-policy.json')['weights'].values())
assert w==[.32,.24,.18,.26]
items=read(prev/'head-repo.csv')
meta={r['head']:r for r in read(root/'sample.csv')}
truth={r['case']:r for r in read(ref/'reference.csv')}
hist={i:meta[v['head']] for i,v in truth.items()}
locations={(x['case'],x['path']):x['locations'] for x in load('locations.json')}
assert len(locations)==4023
by=collections.defaultdict(list)
for (i,f),loc in locations.items():by[i].append(loc)
counts={i:[sum(len(f[j]) for f in fs) for j in range(4)] for i,fs in by.items()}
assert len(counts)==701
for l in read(ref/'anchors.csv'):
    j=rules.index(l['rule'])
    assert [int(l['line']),int(l['column'])] in locations[l['case'],l['path']][j]
links=collections.defaultdict(set)
for l in read(ref/'links.csv'):links[l['case']].add(l['past_case'])
assert sum(map(len,links.values()))==12386
def history(prior,j):
    sub=[p for p in prior if counts[p][j]>0]
    k=sum(int(truth[p][rules[j]]) for p in sub)
    return k,len(sub),(k+1)/(len(sub)+2)
profiles=[];rows=[]
for item in items:
    i=item['case'];r=hist[i];c=counts[i]
    assert item['y']==truth[i]['label'] and item['repo']==r['repo'] and item['opened']==r['opened']
    past=[p for p,x in hist.items() if x['repo']==r['repo'] and x['merged']<r['opened'] and x['opened']<r['opened']]
    own=[p for p in past if hist[p]['uid']==r['uid']]
    assert set(own)==links[i] and i not in past
    active=[j for j in range(3) if c[j]>0]
    author=[history(own,j) for j in range(3)]
    pool=[history(past,j) for j in range(3)]
    chosen={}
    for tag,values in [('author',author),('pool',pool),('count',[(0,0,0)]*3),('fixed',[(0,0,0)]*3)]:
        chosen[tag]=max(active,key=lambda j:(values[j][2],c[j] if tag!='fixed' else 0,-j),default=None)
    for j,rule in enumerate(rules):
        k,n,v=author[j];a,b,t=pool[j]
        profiles.append(dict(case=i,repo=r['repo'],pr=int(r['number']),rule=rule,sites=c[j],k=k,n=n,author=v,repo_k=a,repo_n=b,pool=t,chosen=int(chosen['author']==j),label=int(truth[i][rule])))
        assert not int(truth[i][rule]) or c[j]
    def peak(terms):return max((terms[j][2] for j in active),default=0.)
    fields={}
    for tag,j in chosen.items():
        fields[tag+'_rule']=rules[j] if active else ''
        fields[tag+'_hit']=int(truth[i][rules[j]]) if active else 0
    rows.append(dict(case=i,repo=r['repo'],pr=int(r['number']),opened=r['opened'],merged=r['merged'],y=int(item['y']),churn=int(item['churn']),cc=int(item['cc']),branches=c[3],sites=sum(c[:3]),pairs=sum(int(bool(z)) for f in by[i] for z in f[:3]),active=len(active),author=peak(author),pool=peak(pool),D=int(item['prior_pos'])/len(own),chosen_n=author[chosen['author']][1] if active else None,**fields))
assert len(rows)==629 and sum(x['y'] for x in rows)==269
save('profiles.csv',profiles)
print('coverage',collections.Counter((x['active'],x['y']) for x in rows),sum(x['chosen_n']==0 for x in rows))
cut=load(prev/'audit.json')['cutoff']
def mid(a,x):
    return 0 if x==0 else (bisect.bisect_left(a,x)+bisect.bisect_right(a,x))/(2*len(a))
def weighted(*v):return round(sum(a*b for a,b in zip(w,v)),6)
def score(x,train):
    assert x not in train
    f={}
    for k in ['churn','cc','branches','sites','pairs']:
        a=sorted(y[k] for y in train)
        f[k]=mid(a,x[k])
    a,b,c,d=f['churn'],f['branches'],f['sites'],x['author']
    methods=dict(churn=x['churn'],c12_old=weighted(a,f['cc']),c12=weighted(a,b),c13=weighted(a,0,c),c123_old=weighted(a,f['cc'],c),c123=weighted(a,b,c),constant=weighted(a,b,c,.5 if x['active'] else 0),pooled=weighted(a,b,c,x['pool']),old_D=weighted(a,b,c,x['D']),four=weighted(a,b,c,d),four_cc=weighted(a,f['cc'],c,d),four_pairs=weighted(a,b,f['pairs'],d),four_no3=weighted(a,b,0,d))
    return dict(**x,train=len(train),C1=a,C2=b,C3=c,C4=d,**{'term'+str(j+1):v*w[j] for j,v in enumerate([a,b,c,d])},**{'score_'+k:v for k,v in methods.items()})
rng=np.random.default_rng(20261215)
summ=[];unc=[];breakdown=[];top_rules=[];rule_ci=[]
def ap(group,k):
    s=sorted(group,key=lambda x:(-x[k],x['opened'],x['pr']))
    n=len(s);p=sum(x['y'] for x in s)
    h=t=0;v=0
    for _,block in itertools.groupby(s,key=lambda x:x[k]):
        b=list(block);z=sum(x['y'] for x in b)
        t+=len(b);h+=z;v+=z*h/t
    r=dict(n=n,pos=p,AP=v/p if p and p<n else None)
    for pct in [10,20]:
        limit=math.ceil(n*pct/100)
        r.update({'k'+str(pct):limit,'hit'+str(pct):sum(x['y'] for x in s[:limit])})
    return r
def ratio(a,b,ids):
    den=b[ids].sum(1)
    return a.sum()/b.sum(),a[ids].sum(1)/np.where(den,den,np.nan)
def ci(m,c):
    avg=m[0]-c[0];lo,hi=np.nanquantile(m[1]-c[1],[.025,.975])
    return dict(diff=avg,low=lo,high=hi)
def evaluate(name,scored):
    gs=sorted(set(x['repo'] for x in scored))
    seq=[[x for x in scored if x['repo']==g] for g in gs]
    ids=rng.integers(0,len(gs),(20000,len(gs)))
    metrics={}
    for k in [k for k in scored[0] if k.startswith('score_')]:
        tag=k[6:];stats=[ap(g,k) for g in seq]
        breakdown.extend(dict(split=name,repo=g,method=tag,**s) for g,s in zip(gs,stats))
        col=lambda f:np.asarray([s[f] for s in stats],float)
        apv=col('AP')
        res=dict(split=name,method=tag,n=len(scored),pos=int(col('pos').sum()),repos=len(gs),ap_repos=int(np.isfinite(apv).sum()))
        m={'AP':ratio(np.nan_to_num(apv),np.isfinite(apv).astype(float),ids)}
        for pct in ['10','20']:
            h=col('hit'+pct);lim=col('k'+pct)
            res.update({'k'+pct:int(lim.sum()),'hit'+pct:int(h.sum())})
            m['P'+pct]=ratio(h,lim,ids);m['R'+pct]=ratio(h,col('pos'),ids)
        metrics[tag]=m
        summ.append(dict(**res,**{f:y[0] for f,y in m.items()}))
        print(name,tag,round(m['AP'][0],4),res['hit10'],res['k10'],res['hit20'],res['k20'])
    for t,c in [('four','pooled'),('four','c123'),('four','constant'),('four','old_D'),('four','churn'),('four','four_cc'),('four','four_pairs'),('four','four_no3'),('c123','c123_old'),('c123','c12'),('c123','c13'),('c12','c12_old'),('pooled','c123')]:
        for key in metrics[t]:
            rec=ci(metrics[t][key],metrics[c][key])
            unc.append(dict(split=name,model=t,control=c,metric=key,**rec))
            if t=='four' and key=='AP' and c in ['pooled','c123']:print(t,c,rec)
    parts=[[x for x in g if x['active']>=2] for g in seq]
    pos=np.asarray([sum(x['y'] for x in g) for g in parts])
    n=sum(len(g) for g in parts)
    scores={}
    for tag in ['author','pool','count','fixed']:
        h=np.asarray([sum(x[tag+'_hit'] for x in g) for g in parts])
        scores[tag]=ratio(h,pos,ids)
        top_rules.append(dict(split=name,method=tag,n=n,pos=int(pos.sum()),hit=int(h.sum()),fraction=scores[tag][0]))
    for t in ['pool','count','fixed']:
        cases=[x for g in parts for x in g if x[t+'_rule']!=x['author_rule']]
        rule_ci.append(dict(split=name,control=t,changed=len(cases),win=sum(x['author_hit']>x[t+'_hit'] for x in cases),loss=sum(x['author_hit']<x[t+'_hit'] for x in cases),**ci(scores['author'],scores[t])))
    print(top_rules[-4:])
for name in ['repo','time']:
    if name=='repo':
        scored=[score(x,[y for y in rows if x['repo']!=y['repo']]) for x in rows]
    else:
        train=[x for x in rows if x['merged']<cut and x['opened']<cut]
        scored=[score(x,train) for x in rows if x['opened']>=cut]
    save(name+'.csv',scored)
    evaluate(name,scored)
save('summary.csv',summ);save('paired.csv',unc);save('by-repo.csv',breakdown);save('rule-choice.csv',top_rules);save('rule-paired.csv',rule_ci)
