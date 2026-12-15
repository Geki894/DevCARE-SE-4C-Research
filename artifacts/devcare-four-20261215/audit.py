from pathlib import Path
import hashlib,csv,json,statistics,math,collections
import numpy as np
def read(p):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,rows):
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def rnd(x):return round(x,6)
files={x['case']:x for x in read('file-first.csv')}
profiles=collections.defaultdict(dict)
for x in read('profiles.csv'):profiles[x['case']][x['rule']]=int(x['sites'])
rates=collections.defaultdict(dict)
for x in read('site-rates.csv'):
    if x['method']=='personal':rates[x['case']][x['rule']]=x
def recalc(x):
    i=x['case']
    return 1-math.prod((1-(int(r['k'])+1)/(int(r['n'])+2))**profiles[i][k] for k,r in rates[i].items())
def score(x,m):
    i=x['case'];f=files[i]
    parts=[.32*float(x['C1']),.24*float(x['C2']),.18*float(x['C3']),.26*float(f['idx_personal'])]
    if m=='cc':
        parts[1]=.24*float(x['altcc'])
    elif m=='pool':parts[3]=.26*float(f['idx_pooled'])
    elif m.startswith('drop'):parts[int(m[-1])-1]=0
    elif m=='size':return int(x['churn'])
    elif m=='max':parts[3]=.26*float(x['C4'])
    return rnd(sum(parts))
rng=np.random.default_rng(20261215)
summary=[];diff=[];evidence=[]
for name in ['repo','time','active']:
    ref=read('repo.csv')
    rows=read('time.csv') if name=='time' else ref
    if name=='active':rows=[r for r in rows if int(r['sites'])]
    groups=sorted(set(r['repo'] for r in rows))
    by=[[r for r in rows if r['repo']==g] for g in groups]
    for r in rows:
        f=files[r['case']];k=int(r['cc'])
        vals=[int(q['cc']) for q in ref if ((q['repo']!=r['repo']) if name!='time' else q['merged']<'2026-07-01T06:30:02Z')]
        assert len(vals)==int(r['train'])
        r['altcc']=(sum(a<k for a in vals)+.5*vals.count(k))/len(vals) if k else 0
        assert math.isclose(recalc(r),float(f['idx_personal']),abs_tol=1e-11)
        assert score(r,'main')==float(f[('repo' if name=='active' else name)+'_personal'])
        assert score(r,'max')==float(r['score_four'])
        if name!='active':
            evidence.append(dict(split=name,repo=r['repo'],pr=r['pr'],case=r['case'],label=r['y'],churn=r['churn'],branches=r['branches'],sites=r['sites'],C1=r['C1'],C2=r['C2'],C3=r['C3'],C4=f['idx_personal'],term1=r['term1'],term2=r['term2'],term3=r['term3'],term4=.26*float(f['idx_personal']),score=score(r,'main'),rank=1+sum((-score(q,'main'),q['opened'],int(q['pr']))<(-score(r,'main'),r['opened'],int(r['pr'])) for q in rows if q['repo']==r['repo']),file=f['personal_path']))
    ids=rng.integers(0,len(groups),(20000,len(groups)))
    for method in ['main','drop4','pool','drop3','drop2','cc','size','max']:
        aps=[];hits=[];ks=[];hits2=[];ks2=[]
        for g in by:
            order=sorted(g,key=lambda x:(-score(x,method),x['opened'],int(x['pr'])))
            v=[score(x,method) for x in order];p=[value for value,x in zip(v,order) if int(x['y'])]
            aps.append(statistics.mean(sum(t>=s for t in p)/sum(t>=s for t in v) for s in p) if 0<len(p)<len(v) else np.nan)
            ks.append(math.ceil(len(g)/10));ks2.append(math.ceil(len(g)/5))
            hits.append(sum(int(x['y']) for x in order[:ks[-1]]));hits2.append(sum(int(x['y']) for x in order[:ks2[-1]]))
        n=sum(int(x['y']) for x in rows)
        summary.append(dict(split=name,method=method,N=len(rows),pos=n,AP=np.nanmean(aps),ap_groups=int(np.isfinite(aps).sum()),hits10=sum(hits),K10=sum(ks),P10=sum(hits)/sum(ks),R10=sum(hits)/n,hits20=sum(hits2),K20=sum(ks2)))
        vals=np.array(aps)[ids];valid=np.isfinite(vals).sum(1)
        boots=dict(AP=np.nansum(vals,axis=1)/np.where(valid,valid,np.nan),P10=np.array(hits)[ids].sum(1)/np.array(ks)[ids].sum(1))
        if method=='main':base=boots;control=summary[-1]
        else:
            for key in boots:
                lo,hi=np.nanquantile(base[key]-boots[key],[.025,.975])
                diff.append(dict(split=name,main_minus=method,metric=key,difference=control[key]-summary[-1][key],low=lo,high=hi))
write('comparison.csv',summary);write('uncertainty.csv',diff);write('scores.csv',evidence)
print('saturation',sum(float(f['idx_personal'])>.99 for f in files.values()),sum(round(float(f['idx_personal']),6)==1 for f in files.values()))
print('unseen',sum(any(profiles[i][j]>0 and int(r['n'])==0 for j,r in rates[i].items()) for i in files))
for x in diff:
    if x['metric']=='AP' and x['main_minus'] in ('drop4','pool','drop3','cc'):print(x['split'],x['main_minus'],*[round(float(x[k]),5) for k in ['difference','low','high']])
