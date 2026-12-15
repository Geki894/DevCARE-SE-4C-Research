from pathlib import Path
import sys,collections,math,statistics as stats
ref=Path('../c4-reference-20261215')
prev=Path('../devcare-four-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,load,save,write,sha,root,rules
for folder,manifest in [(prev,'manifest.json'),(ref,'frozen.json')]:
    for name,sig in load(folder/manifest).items():
        assert sha((folder/name).read_bytes())==sig,name
meta={r['head']:r for r in read(root/'sample.csv')}
truth={r['case']:r for r in read(ref/'reference.csv')}
evals={x['case']:x for x in read(prev/'repo.csv')}
extra={x['case']:x for x in read('extra-meta.csv')}
people={i:meta[x['head']] for i,x in (truth|extra).items()}
assert len(people)==813
paths=collections.defaultdict(list)
churn={(x['case'],f['path']):sum(a+b for _,a,_,b in f['spans']) for x in load(ref/'index.json') for f in x['files']}
hits=collections.Counter((x['case'],x['path'],rules.index(x['rule'])) for x in read(ref/'anchors.csv') if int(x['qualifying_file_rule']))
for x in load(prev/'locations.json'):
    i=x['case'];p=x['path'];s=x['locations']
    paths[i].append((p,churn[i,p],len(s[3]),tuple(map(len,s[:3])),tuple(hits[i,p,j] for j in range(3))))
for x in read('extra-files.csv'):
    paths[x['case']].append((x['path'],int(x['churn']),int(x['branches']),tuple(int(x['m'+str(j)]) for j in range(3)),tuple(int(x['k'+str(j)]) for j in range(3))))
def total(fs,k):
    return tuple(sum(f[k][j] for f in fs) for j in range(3))
m={i:total(fs,3) for i,fs in paths.items()}
k={i:total(fs,4) for i,fs in paths.items()}
assert set(m)==set(people)
for i in people:
    assert all(0<=a<=b for a,b in zip(k[i],m[i]))
    assert bool(sum(k[i]))==bool(int(people[i]['signal']))
    if i in truth:assert int(truth[i]['label'])==int(people[i]['signal'])
rates={(x['case'],x['method'],x['rule']):(int(x['k']),int(x['n'])) for x in read(prev/'site-rates.csv')}
links=collections.defaultdict(set)
for l in read(ref/'links.csv'):links[l['case']].add(l['past_case'])
def agg(prs):
    return [(sum(k[x][j] for x in prs),sum(m[x][j] for x in prs),sum(m[x][j]>0 for x in prs)) for j in range(3)]
def rate(a):return [(y+1)/(n+2) for y,n,_ in a]
def dot(a,b):return math.fsum(x*y for x,y in zip(a,b))
def product(a,b):return 1-math.prod((1-v)**n for n,v in zip(a,b))
def first(fs,q):
    cand=[f for f in fs if sum(f[3])]
    if not cand:return None
    z=min(cand,key=lambda f:(-dot(f[3],q),-f[1],f[0]))
    return int(sum(z[4])>0)
def brier(i,q):
    if sum(m[i])==0:return None
    return math.fsum(a*(1-u)**2+(n-a)*u**2 for n,a,u in zip(m[i],k[i],q))/sum(m[i])
out=[];evidence=[];choices=[]
for i in list(evals)+[i for i in extra if extra[i]['target']=='1']:
    r=people[i];g=r['repo'];u=r['uid']
    past=[p for p,t in people.items() if t['repo']==g and t['merged']<r['opened'] and t['opened']<r['opened']]
    own=[p for p in past if people[p]['uid']==u]
    peers=[p for p in past if people[p]['uid']!=u]
    assert i not in past and len(own)==int(r['prior_single'])>0
    if i in evals:assert set(own)==links[i]
    a,b,c=agg(own),agg(past),agg(peers)
    qa,qb,qc=map(rate,(a,b,c))
    blended=[]
    for j,rule in enumerate(rules):
        h,n,_=a[j];y,t,pr=b[j]
        if i in evals:assert rates[i,'personal',rule]==(h,n) and rates[i,'pooled',rule]==(y,t)
        size=t/pr if pr else 0
        shrink=(h+size*qb[j])/(n+size) if n+size else qb[j]
        blended.append(shrink)
        evidence.append(dict(case=i,repo=g,pr=int(r['number']),rule=rule,sites=m[i][j],past_positive=h,past_sites=n,author=qa[j],repo_positive=y,repo_sites=t,pooled=qb[j],repo_prs_with_rule=pr,smoothed=shrink,current_positive=k[i][j]))
    alternatives=[]
    for v in sorted(set(people[p]['uid'] for p in peers)):
        sub=[p for p in peers if people[p]['uid']==v]
        alt=rate(agg(sub))
        alternatives.append(alt)
        choices.append(dict(case=i,other=len(alternatives),prior=len(sub),L=dot(m[i],alt),brier=brier(i,alt),first=first(paths[i],alt)))
    fs=paths[i];sites=sum(m[i]);y=int(bool(sum(k[i])))
    x=dict(case=i,repo=g,pr=int(r['number']),opened=r['opened'],merged=r['merged'],y=y,
        churn=sum(f[1] for f in fs),branches=sum(f[2] for f in fs),sites=sites,eligible_files=sum(sum(f[3])>0 for f in fs),
        prior=len(own),others=len(alternatives),old=product(m[i],qa),old_pool=product(m[i],qb))
    for tag,q in [('author',qa),('pool',qb),('peers',qc),('smooth',blended)]:
        x['L_'+tag]=dot(m[i],q)
        x['loss_'+tag]=brier(i,q)
        x['first_'+tag]=first(fs,q)
    x['loss_swap']=stats.mean(brier(i,q) for q in alternatives) if alternatives and sites else None
    x['first_swap']=stats.mean(first(fs,q) for q in alternatives) if alternatives and sites else None
    if i in evals:
        for key in ('churn','branches','sites','y'):assert int(evals[i][key])==x[key]
    out.append(x)
assert len(out)==734
save('inputs.csv',out);save('history.csv',evidence);save('substitute.csv',choices)
print(len(out),len(choices),len(evidence))
