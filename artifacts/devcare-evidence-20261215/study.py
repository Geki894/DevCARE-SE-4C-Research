from pathlib import Path
from collections import defaultdict,Counter
import json,csv,hashlib,math,itertools,sys
import numpy as np
def read(p):
    with open(p,'r',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(p,data):
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def write(p,obj):Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
arch=Path(sys.argv[1] if len(sys.argv)>1 else 'D:/Year2026/Summer2026/Paper/crawlDataset')
paper=arch/'camera-ready-artifact/data/devcare_deidentified_730.csv'
ds=read(paper)
assert len(ds)==730
for g in set(r['repository_id'] for r in ds):
    items=sorted([r for r in ds if r['repository_id']==g],key=lambda r:(r['merged_at'],r['pr_id']))
    t=max(2,min(len(items)-1,math.floor(len(items)*.70)))
    v=max(1,min(t-1,math.floor(t*.75)))
    assert [r['split'] for r in items]==['train']*v+['validation']*(t-v)+['test']*(len(items)-t)
cols=['c1_code_churn','c2_method_complexity','c3_static_findings']
audit={}
for tag,part in [('train',[r for r in ds if r['split']=='train']),('development',[r for r in ds if r['split']!='test'])]:
    audit[tag]=dict(n=len(part),p90=[float(np.percentile([float(r[k]) for r in part],90)) for k in cols])
print(audit)
audit['fallback']=json.loads((arch/'risk-config.json').read_text(encoding='utf-8-sig'))['normalization']['manualThresholds']
write('paper.json',audit)
prev=Path('../c4-experiment-20261215')
ref=Path('../c4-reference-20261215')
for name,h in json.loads((ref/'frozen.json').read_text()).items():assert sha(ref/name)==h
for name in ['pr.csv','ast.csv','../c4-students-20261215/strict.csv']:
    assert sha(prev/name)==json.loads((prev/'manifest.json').read_text())['sha256'][name]
strict={x['head']:x for x in read('../c4-students-20261215/strict.csv')}
heads={x['case']:x for x in read('head.csv')}
labels={x['case']:x for x in read(ref/'reference.csv')}
func=defaultdict(list)
for f in read('functions.csv'):func[f['case']].append(int(f['cc']))
ds=[]
for row in read(prev/'pr.csv'):
    i=row['case'];f=heads[i];x=strict[row['head']];truth=labels[i]
    assert f['head']==row['head']==truth['head'] and f['churn']==row['churn'] and row['delta']==f['delta'] and row['label']==truth['label']
    assert sum(func[i])==int(f['cc']) and len(func[i])==int(f['symbols'])
    ds.append(dict(case=i,repo=row['repo'],pr=int(row['pr']),opened=row['opened'],merged=x['merged'],y=int(truth['label']),
        churn=int(row['churn']),delta=int(f['delta']) if f['delta'] else None,cc=int(f['cc']),functions=len(func[i]),prior=int(row['prior_merged']),prior_pos=int(row['prior_pos'])))
assert len(ds)==len(heads)==629 and sum(r['y'] for r in ds)==269
cut=sorted(x['opened'] for x in ds)[math.floor(len(ds)*.70)]
groups=sorted(set(x['repo'] for x in ds))
def norm(v,arr):
    l=int(np.searchsorted(arr,v,'left'));e=int(np.searchsorted(arr,v,'right'))-l
    return l,e,(l+e/2)/len(arr)
def capped(v,cap):return min(1.,v/cap) if cap>0 else float(v>0)
def metric(rows,method):
    top=sorted(rows,key=lambda r:(-r[method],r['opened'],r['pr']))
    raw=sorted(rows,key=lambda r:(-r[method],-r['churn'],r['opened'],r['pr']))
    p=sum(x['y'] for x in rows);n=len(rows)
    a=b=0;ap=0.
    for _,items in itertools.groupby(top,key=lambda r:r[method]):
        vals=list(items);inc=sum(x['y'] for x in vals)
        a+=inc;b+=len(vals)
        if p:ap+=inc/p*a/b
    res=dict(n=n,pos=p,AP=ap if 0<p<n else None)
    for pct in [10,20]:
        k=int(math.ceil(pct*n/100))
        res.update({f'k{pct}':k,f'h{pct}':sum(x['y'] for x in top[:k]),f'rawtie{pct}':sum(x['y'] for x in raw[:k]),f'tie{pct}':int(k<n and top[k-1][method]==top[k][method])})
    return res
def run(part,mode):
    subset=ds if part=='head' else [x for x in ds if x['delta']!=None]
    key='cc' if part=='head' else 'delta'
    name=part+'-'+mode;out=[];by=defaultdict(list)
    for g in groups:
        if mode=='repo':
            train=[x for x in subset if x['repo']!=g]
            test=[x for x in subset if x['repo']==g]
        else:
            train=[x for x in subset if x['merged']<cut and x['opened']<cut]
            test=[x for x in subset if x['repo']==g and x['opened']>=cut]
        if not test:continue
        assert set(x['case'] for x in train).isdisjoint(x['case'] for x in test)
        train1=sorted(x['churn'] for x in train);train2=sorted(x[key] for x in train)
        t1,t2=[float(np.percentile(t,90)) for t in (train1,train2)]
        block=[]
        for x in test:
            a=x['churn'];b=x[key]
            l1,e1,r1=norm(a,train1);l2,e2,r2=norm(b,train2)
            methods=dict(old1=round(.32*capped(a,300),6),raw1=a,raw2=b,p90_1=capped(a,t1),mid1=r1,mid2=r2,
              p90_weighted=(4*capped(a,t1)+3*capped(b,t2))/7,mid_weighted=(4*r1+3*r2)/7,mid_equal=(r1+r2)/2)
            if part=='delta':methods['old12']=round(.32*capped(a,300)+.24*capped(b,30),6)
            item=dict(**x,train=len(train),p90_churn=t1,p90_complexity=t2,lt1=l1,eq1=e1,lt2=l2,eq2=e2,**methods)
            block.append(item);out.append(item)
        for m in methods:
            record=dict(scope=name,method=m,repo=g,**metric(block,m))
            by[m].append(record);details.append(record)
    save(name+'.csv',out)
    reps=len(by['raw1'])
    ids=rng.integers(0,reps,(20000,reps))
    def values(m,field):return np.array([r[field] for r in by[m]],float)
    def evaluate(m):
        ap=values(m,'AP');eligible=np.isfinite(ap)
        assert eligible.any()
        n=np.sum(eligible[ids],axis=1)
        means=np.nansum(ap[ids],axis=1)/np.where(n,n,np.nan)
        h=values(m,'h10');k=values(m,'k10')
        return (float(np.nanmean(ap)),means),(float(h.sum()/k.sum()),h[ids].sum(1)/k[ids].sum(1))
    for m in by:
        total=lambda field:int(values(m,field).sum())
        row=dict(scope=name,method=m,n=len(out),pos=total('pos'),repos=reps,ap_repos=int(np.isfinite(values(m,'AP')).sum()))
        for pct in ['10','20']:
            k=total('k'+pct);hit=total('h'+pct)
            row.update({'k'+pct:k,'hit'+pct:hit,'P'+pct:hit/k,'R'+pct:hit/total('pos'),'rawtie'+pct:total('rawtie'+pct),'tie'+pct:total('tie'+pct)})
        res=evaluate(m);row['AP']=res[0][0];summary.append(row)
        for control in ['raw1','old1']+(['old12'] if part=='delta' else []):
            rec=dict(scope=name,method=m,control=control)
            for field,(a,z),(b,w) in zip(['AP','P10'],res,evaluate(control)):
                lo,hi=np.nanquantile(z-w,[.025,.975])
                rec.update({'d'+field:a-b,'low'+field:lo,'high'+field:hi})
            diff.append(rec)
        print(name,m,len(out),row['pos'],row['ap_repos'],round(row['AP'],4),row['hit10'],row['k10'],row['hit20'],row['k20'])
summary=[];diff=[];details=[];rng=np.random.default_rng(20261215)
for a,b in [('head','repo'),('delta','repo'),('head','time'),('delta','time')]:run(a,b)
save('summary.csv',summary);save('paired.csv',diff);save('groups.csv',details)
write('audit.json',dict(cutoff=cut,train=sum(x['merged']<cut and x['opened']<cut for x in ds),test=sum(x['opened']>=cut for x in ds),no_functions=sum(x['functions']==0 for x in ds),
    cap300=sum(x['churn']>=300 for x in ds),cap30=sum(x['delta']!=None and x['delta']>=30 for x in ds),eligible_delta=sum(x['delta']!=None for x in ds),
    paper_sha=sha(paper),paper_code_sha=sha(arch/'camera-ready-artifact/code/run_hybrid_experiment.py'),paper_config_sha=sha(arch/'risk-config.json')))

