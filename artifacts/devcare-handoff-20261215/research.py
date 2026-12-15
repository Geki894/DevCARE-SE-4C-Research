"""Offline research only. Python 3.10+, standard library. Run from this directory."""
import csv,json,hashlib,math
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
from decimal import Decimal,ROUND_HALF_UP

def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def dump(name,x):
    Path(name).write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
def save(name,rows):
    with open(name,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def digest(name):return hashlib.sha256(Path(name).read_bytes()).hexdigest()
def rounded(x):return float(Decimal.from_float(x).quantize(Decimal('.000001'),rounding=ROUND_HALF_UP))
fields=['churn','branches','sites']
rules=['curly','no-nested-ternary','object-shorthand']
weights=[.32,.24,.18,.26]
levels=['LOW','MEDIUM','HIGH','CRITICAL']
rows=read('cases.csv')
by={d['case']:d for d in rows}
for d in rows:
    for k in d.keys()-{'case','repo','opened','merged','user'}:d[k]=int(d[k])
    assert d['opened']<=d['merged']
for d in rows:
    d['past']=[v['case'] for v in rows if v['repo']==d['repo'] and v['merged']<d['opened']]
    d['own']=[i for i in d['past'] if by[i]['user']==d['user']]
    assert d['prior']==len(d['own'])
def counts(group,j):
    return [sum(d[k+str(j)] for d in group) for k in ['z','m']]
for d in rows:
    d['author']=[counts([by[i] for i in d['own']],j) for j in range(3)]
    d['peers']=[counts([by[i] for i in d['past'] if i not in d['own']],j) for j in range(3)]
def pool(extra=False,first=False):
    return [d for d in rows if (d['repo'] in ('F10','F31'))==extra and (not d['prior'] if first else d['selected'])]
main,extra,cold,aux=pool(),pool(True),pool(False,True),pool(True,True)
repos=sorted(set(d['repo'] for d in main))
cut='2026-07-01T06:30:02Z'
early=[d for d in main if d['merged']<cut]
late=[d for d in main if d['opened']>=cut]
assert [len(g) for g in [main,extra,cold,aux,early,late]]==[629,105,35,7,439,189]
def snapshot(train):
    return dict(n=len(train),repositories=len(set(d['repo'] for d in train)),throughMerge=max(d['merged'] for d in train),
       histograms={k:sorted(Counter(d[k] for d in train).items()) for k in fields},
       ruleCounts={r:counts(train,j) for j,r in enumerate(rules)})
def rate(d,j,ref,mode,mask=False):
    k,n=d['author'][j]
    if n and not mask:source='AUTHOR'
    elif mode=='half':k,n,source=0,0,'LAPLACE'
    elif mode=='peer' and d['peers'][j][1]:
        k,n=d['peers'][j];source='PEERS'
    else:
        k,n=ref['ruleCounts'][rules[j]]
        source='REFERENCE'
    m=d['m'+str(j)]
    assert 0<=k<=n
    q=(k+1)/(n+2)
    return dict(rule=rules[j],m=m,k=k,n=n,source=source,q=q,mq=m*q)
def loss(d,ref,mode,mask):
    error=0
    for j in range(3):
        t=rate(d,j,ref,mode,mask)
        z=d['z'+str(j)]
        q=t['q']
        error+=z*(1-q)**2+(t['m']-z)*q**2
    return error/d['sites']
full=snapshot(main)
folds={r:snapshot([d for d in main if d['repo']!=r]) for r in repos}
temporal=snapshot(early)
result=[]
for group,data,refs,mask in [('first',cold,folds,False),('first-extra',aux,{},False),('masked',main,folds,True),('masked-time',late,{r:temporal for r in repos},True),('observed',main,folds,False),('observed-time',late,{r:temporal for r in repos},False)]:
    valid=[d for d in data if d['sites']]
    for mode in ['half','reference','peer']:
        losses=[loss(d,refs.get(d['repo'],full),mode,mask) for d in valid]
        result.append(dict(group=group,mode=mode,all=len(data),withSites=len(valid),positive=sum(d['y'] for d in data),sites=sum(d['sites'] for d in data),
                           meanError=round(mean(losses),8),bySite=round(sum(e*d['sites'] for e,d in zip(losses,valid))/sum(d['sites'] for d in valid),8)))
save('cold.csv',result)
print('reference:',full['ruleCounts'])
mode='reference'
def score(d,ref,method=mode,mask=False):
    parts=[]
    for f,w in zip(fields,weights):
        x=d[f]
        below=sum(n for v,n in ref['histograms'][f] if v<x)
        equal=sum(n for v,n in ref['histograms'][f] if v==x)
        value=(below+.5*equal)/ref['n'] if x else 0
        parts.append(dict(metric=f,raw=x,less=below,equal=equal,N=ref['n'],value=value,weight=w,term=value*w))
    ruleset=[rate(d,j,ref,method,mask) for j in range(3)]
    L=0.0
    for t in ruleset:L+=t['mq']
    value=L/(1+L)
    c4=dict(rules=ruleset,L=L,value=value,weight=weights[3],term=value*weights[3])
    partial=0.0
    for t in parts:partial+=t['term']
    return dict(parts=parts,c4=c4,score=rounded(partial+c4['term'])),rounded(partial)
def thresholds(train,ref):
    # n=0 fallback never uses the current PR's own label, even during calibration.
    scores=[]
    for d in train:
        tmp={**ref,'ruleCounts':{r:[a-d['z'+str(j)],b-d['m'+str(j)]] for j,(r,(a,b)) in enumerate(ref['ruleCounts'].items())}}
        scores.append(score(d,tmp)[0]['score'])
    if train is main:
        save('ordered.csv',[dict(rank=j+1,case=i,score=x) for j,(x,i) in enumerate(sorted(zip(scores,[d['case'] for d in train])))])
    scores.sort()
    return [scores[(p*len(train)+99)//100-1] for p in [50,80,90]]
def level(x,b):return levels[sum(x>=t for t in b)]
def stats(data,col):
    aps=[];hits=slots=0
    for g in sorted(set(d['repo'] for d in data)):
        gg=sorted([d for d in data if d['repo']==g],key=lambda d:(-d[col],d['opened'],d['pr']))
        pos=sum(d['y'] for d in gg)
        if 0<pos<len(gg):
            ap=0;h=0
            for i,d in enumerate(gg):
                h+=d['y']
                if i+1==len(gg) or gg[i+1][col]!=d[col]:
                    ap+=h/(i+1)*(h-sum(x['y'] for x in gg[:i+1] if x[col]!=d[col]))
            aps.append(ap/pos)
        k=(len(gg)+9)//10
        slots+=k;hits+=sum(x['y'] for x in gg[:k])
    return dict(method=col,apRepos=len(aps),macroAP=round(mean(aps),8) if aps else None,hits=hits,slots=slots)
old={(r['split'],r['case']):float(r['score']) for r in read('baseline.csv')}
output=[];bands=[];metrics=[];cal=[]
def check(split,test,train,ref):
    b=thresholds(train,ref)
    cal.append(dict(split=split,held=test[0]['repo'] if split in ('repo','first') else '*',train=len(train),maxMerged=ref['throughMerge'],p50=b[0],p80=b[1],p90=b[2]))
    for d in test:
        assert d['case'] not in {x['case'] for x in train}
        a,no4=score(d,ref)
        prior=score(d,ref,'half')[0]['score']
        if (split,d['case']) in old:
            assert old[split,d['case']]==prior,(split,d['case'],prior,old[split,d['case']])
        neutral=score(d,ref,mask=True)[0]['score']
        output.append(dict(split=split,case=d['case'],repo=d['repo'],pr=d['pr'],opened=d['opened'],y=d['y'],no4=no4,
             original=prior,referenceOnly=neutral,score=a['score'],level=level(a['score'],b),fallback=int(any(t['source']=='REFERENCE' and t['m'] for t in a['c4']['rules']))))
for g in repos:
    train=[d for d in main if d['repo']!=g]
    for split,tests in [('repo',main),('first',cold)]:check(split,[d for d in tests if d['repo']==g],train,folds[g])
check('time',late,early,temporal)
check('extra',extra,main,full)
check('first-extra',aux,main,full)
assert len(old)==923
for split in ['repo','time','extra','first','first-extra']:
    data=[d for d in output if d['split']==split]
    for l in levels:
        part=[d for d in data if d['level']==l]
        bands.append(dict(split=split,level=l,n=len(part),positive=sum(d['y'] for d in part),rate=round(mean(d['y'] for d in part),6) if part else None))
    for col in ['no4','original','referenceOnly','score']:
        metrics.append(dict(split=split,n=len(data),pos=sum(d['y'] for d in data),withFallback=sum(d['fallback'] for d in data),**stats(data,col)))
save('evaluations.csv',output)
save('levels.csv',bands)
save('ranking.csv',metrics)
save('calibration.csv',cal)
bounds=thresholds(main,full)
version='4c-v1-20261215'
dump('reference.json',dict(version=version,**full))
policy=dict(version=version,referenceSHA256=digest('reference.json'),weights=weights,ruleOrder=rules,
       fallback='REFERENCE',precision=6,bands=levels,percentiles=[50,80,90],ranks=[(p*len(main)+99)//100 for p in [50,80,90]],
       inclusiveMinimums=bounds,studyTimeSplit=cut,calibration='MID_ZERO_RAW_ZERO; TYPE_1; EXCLUDE_SELF_FROM_FALLBACK')
dump('policy.json',policy)
print(full['throughMerge'],bounds)
# Repository block resampling. Each repository contributes one AP value.
import random
intervals=[];repo_metrics=[]
for split in ['repo','time','extra']:
    a=[v for v in output if v['split']==split]
    effects=defaultdict(list)
    for g in sorted(set(v['repo'] for v in a)):
        z=[v for v in a if v['repo']==g]
        ap={col:stats(z,col)['macroAP'] for col in ['score','no4','referenceOnly']}
        repo_metrics.append(dict(split=split,repo=g,n=len(z),pos=sum(x['y'] for x in z),**ap))
        if ap['score'] is not None:
            effects['score'].append(ap['score'])
            for col in ['no4','referenceOnly']:effects['score-minus-'+col].append(ap['score']-ap[col])
    if split=='extra':continue
    for name,e in effects.items():
        rng=random.Random(20261215)
        boot=sorted(sum(rng.choices(e,k=len(e)))/len(e) for _ in range(20000))
        intervals.append(dict(split=split,metric=name,repos=len(e),mean=round(mean(e),7),lo=round(boot[499],7),hi=round(boot[19499],7)))
save('intervals.csv',intervals)
save('by-repo.csv',repo_metrics)
# Build staff fixtures from held-out historical examples, never as live assessments.
ev=json.loads(Path('evidence.json').read_text(encoding='utf8'))
examples=Path('examples');examples.mkdir(exist_ok=True)
def explain(d,ref,ident,b,sha):
    a=score(d,ref)[0]
    lvl=level(a['score'],b)
    active={t['source'] for t in a['c4']['rules'] if t['m']}
    history='NO_SITES' if not active else 'MIXED' if len(active)>1 else next(iter(active))
    return dict(version=version,referenceId=ident,referenceSHA256=sha,inclusiveMinimums=b,
        asOf=d['opened'],priorPRs=d['prior'],history=history,**a,conventionLevel=lvl)
for i,e in ev.items():
    d=by[i]
    g=d['repo']
    ref=folds[g]
    ident='research-exclude-'+g
    name=examples/(ident+'.json')
    dump(name,dict(version=ident,**ref))
    b=next([r['p50'],r['p80'],r['p90']] for r in cal if r['split']=='repo' and r['held']==g)
    x=explain(d,ref,ident,b,digest(name))
    assert x['score']==next(v['score'] for v in output if v['case']==i)
    assert sum(s[1]+s[3] for f in e['files'] for s in f['spans'])==d['churn']
    for j in range(4):
        assert sum(len(f['locations'][j]) for f in e['files'])==d['branches' if j==3 else 'm'+str(j)]
        if j<3:assert sum(v['rule']==rules[j] for v in e['findings'])==d['z'+str(j)]
    x['priorEvidence']=[dict(case=p,pr=by[p]['pr'],merged=by[p]['merged'],counts=[counts([by[p]],j) for j in range(3)]) for p in d['own']]
    x['evidence']=e
    name=g+'-'+str(d['pr'])
    dump(examples/(name+'.json'),dict(status='COMPLETE',score=x['score'],level=x['conventionLevel'],confidence=None,
          reasonCodes=[],convention=x))
    print(name,x['score'],x['conventionLevel'],[(p['less'],p['equal'],p['value']) for p in x['parts']],x['c4'])
vectors=[]
for d in main+extra+cold+aux:
    snap=folds.get(d['repo'],full)
    train='repo' if d in main else 'extra' if d in extra else 'first' if d in cold else 'first-extra'
    v=next(x for x in output if x['split']==train and x['case']==d['case'])
    if train in ('extra','first-extra'):
        vectors.append(dict(case=d['case'],raw=[d[k] for k in fields],m=[d['m'+str(j)] for j in range(3)],author=d['author'],score=v['score'],level=v['level']))
dump('vectors.json',vectors)



