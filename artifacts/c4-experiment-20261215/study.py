from pathlib import Path
from collections import defaultdict,Counter
from itertools import groupby
from math import isclose,ceil
import sys,platform,subprocess
import numpy as np
ref=Path('../c4-reference-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,load,save,sha,root,write
be=Path('../../DevCare-BE')
policy=load(be/'config/risk-policy.json')
assert list(policy['weights'].values())==[.32,.24,.18,.26]
assert list(policy['normalization']['manualThresholds'].values())==[300,30,10]
for name,h in load(ref/'frozen.json').items():
    assert sha((ref/name).read_bytes())==h
def unique(path,key='head'):
    a=read(path)
    d={x[key]:x for x in a}
    assert len(d)==len(a)
    return d
truth=unique(ref/'reference.csv')
replay=unique(ref/'D-replay.csv')
ast=unique('ast.csv')
targets=unique(root/'strict.csv')
assert set(replay)==set(ast)==set(targets)<=set(truth)
assert len(targets)==629 and len(truth)==701
hist={truth[x['head']]['case']:x for x in read(root/'sample.csv') if x['head'] in truth}
links=defaultdict(set)
for l in read(ref/'links.csv'):
    key,prev=l['case'],l['past_case']
    p,q=hist[key],hist[prev]
    assert p['repo']==q['repo'] and p['uid']==q['uid']
    assert q['merged']==l['past_merged']<l['opened']==p['opened']
    assert truth[q['head']]['label']==l['past_label'] and key!=prev and prev not in links[key]
    links[key].add(prev)
assert len(links)==629 and sum(map(len,links.values()))==12386
assert set(hist)==set(links)|set.union(*links.values())
groups=sorted(set(x['repo'] for x in targets.values()))
assert len(groups)==11 and len({x['uid'] for x in targets.values()})==35
assert all(len(set(x['repo'] for x in hist.values() if x['uid']==u))==1 for u in set(x['uid'] for x in hist.values()))
data=[]
for repo in groups:
    tr=load(root/'data'/(repo+'-traces.json'))
    pr=load(root/'data'/(repo+'-history.json'))
    for h,x in targets.items():
        if x['repo']!=repo:continue
        t,r,z=truth[h],replay[h],ast[h]
        i=t['case']
        assert i==r['case']==z['case'] and x['base']==t['base'] and t['label']==r['label']==x['signal']
        assert x['number']==r['pr'] and t['files']==z['files']
        trace=tr[x['number']]
        assert trace and all(n>=m>=0 and n and w>0 and not bad for _,w,n,m,bad in trace)
        a=sum(w/(1+m) for _,w,n,m,_ in trace)/sum(e[1] for e in trace)
        b=1-sum(m/n for _,w,n,m,_ in trace)/len(trace)
        s=sum(q['uid']==x['uid'] and q['createdAt']<x['opened'] for q in pr)
        prior=links[i]
        count=sum(int(truth[hist[j]['head']]['label']) for j in prior)
        d=count/len(prior)
        assert len(prior)==int(r['prior_prs'])==int(x['prior_single']) and count==int(r['prior_positive'])
        assert isclose(d,float(r['D_reference_replay'])) and all(isclose(v,float(x[k])) for v,k in zip((a,b,s,d),('A','B','C','D_single')))
        churn=int(z['churn'])
        row=dict(repo=repo,pr=int(x['number']),case=i,head=h,opened=x['opened'],label=int(t['label']),churn=churn,delta=z['delta'],ambiguous=z['ambiguous'],prior_open=s,prior_merged=len(prior),prior_pos=count,A=a,B=b,C=1/(1+s),D=d)
        c1=min(churn/300,1)
        row['C1']=.32*c1
        row['C12']='' if z['delta']=='' else .32*c1+.24*min(int(z['delta'])/30,1)
        for base in ['C1','C12']:
            for k in 'ABCD':
                row[base+'+'+k]='' if row[base]=='' else row[base]+.26*row[k]
        data.append(row)
assert len(data)==629 and sum(x['label'] for x in data)==269
save('pr.csv',data)
def score(x,m):
    return round(x[m],6)
def evaluate(rows,m):
    # FIFO order is already unique by (opened, pr).
    line=sorted(rows,key=lambda x:x['fifo'] if m=='FIFO' else (-score(x,m),x['fifo']))
    n=len(rows)
    p=sum(r['label'] for r in line)
    hits=seen=ap=0
    by=lambda x:x['fifo'] if m=='FIFO' else score(x,m)
    for _,g in groupby(line,by):
        block=list(g)
        gain=sum(r['label'] for r in block)
        hits+=gain
        seen+=len(block)
        if p:ap+=(gain/p)*(hits/seen)
    out=dict(n=n,pos=p,AP=ap if 0<p<n else None)
    for pct in [10,20]:
        k=(pct*n+99)//100
        cut=by(line[k-1])
        tie=[x for x in line if by(x)==cut]
        before=[x for x in line[:k] if by(x)!=cut]
        exp=sum(x['label'] for x in before)+(k-len(before))*sum(x['label'] for x in tie)/len(tie)
        out.update({f'k{pct}':k,f'hit{pct}':sum(x['label'] for x in line[:k]),f'expected{pct}':exp,f'cutTie{pct}':int(k<n and by(line[k])==cut)})
    return out,line
rng=np.random.default_rng(20261215)
summaries=[];breakdown=[];picks=[];ranks=[]
def experiment(name,subset,base,extra):
    choices=[base+'+'+k for k in 'ABCD']
    methods=[base]+choices+extra
    records={m:{} for m in methods+['LOO']}
    for g in groups:
        rows=sorted([x for x in subset if x['repo']==g],key=lambda x:(x['opened'],x['pr']))
        if not rows:continue
        for j,x in enumerate(rows):x['fifo']=j
        for m in methods:
            stats,line=evaluate(rows,m)
            records[m][g]=stats
            for j,x in enumerate(line,1):
                ranks.append(dict(study=name,repo=g,method=m,rank=j,case=x['case'],label=x['label'],score=-x['fifo'] if m=='FIFO' else score(x,m),top10=int(j<=stats['k10']),top20=int(j<=stats['k20'])))
    gs=sorted(records[base])
    for g in gs:
        train=[v for v in gs if v!=g and records[base][v]['AP'] is not None]
        avg={m:sum(records[m][v]['AP'] for v in train)/len(train) for m in choices}
        pick=max(avg,key=avg.get)
        records['LOO'][g]=records[pick][g]
        picks.append(dict(study=name,held_out=g,pick=pick,**{'train_AP_'+m[-1]:val for m,val in avg.items()}))
    idx=rng.integers(0,len(gs),size=(20000,len(gs)))
    def ci(delta):
        lo,hi=np.nanquantile(delta,[.025,.975])
        return float(lo),float(hi)
    for m,vals in records.items():
        breakdown.extend(dict(study=name,repo=g,method=m,**vals[g]) for g in gs)
        def col(k):
            return np.array([vals[g][k] for g in gs],dtype=float)
        def ratio(a,b):
            return a.sum()/b.sum(),a[idx].sum(1)/b[idx].sum(1)
        stats=dict(study=name,method=m,N=int(col('n').sum()),pos=int(col('pos').sum()),repos=len(gs),ap_repos=int(np.isfinite(col('AP')).sum()))
        metrics={'AP':(np.nanmean(col('AP')),np.nanmean(col('AP')[idx],axis=1))}
        for pct in ['10','20']:
            k,h,e=col('k'+pct),col('hit'+pct),col('expected'+pct)
            stats.update({'K'+pct:int(k.sum()),'hit'+pct:int(h.sum()),'ties'+pct:int(col('cutTie'+pct).sum())})
            metrics['P'+pct]=ratio(h,k)
            metrics['R'+pct]=ratio(h,col('pos'))
            metrics['tieP'+pct]=ratio(e,k)
        if m==base:control=metrics
        for key,(val,rep) in metrics.items():
            lo,hi=ci(rep-control[key][1])
            stats.update({key:val,'diff'+key:val-control[key][0],'lo'+key:lo,'hi'+key:hi})
        summaries.append(stats)
        print(name,m,*(round(stats[k],4) for k in ['AP','diffAP','loAP','hiAP','hit10','K10','P10','diffP10','loP10','hiP10','tieP10','hit20','K20']))
complete=[x for x in data if x['C12']!='']
experiment('full',data,'C1',['FIFO','churn']+list('ABCD'))
experiment('ast',complete,'C12',['churn','C1'])
experiment('matched',complete,'C1',[])
save('summary.csv',summaries)
save('by-repo.csv',breakdown)
save('selection.csv',picks)
save('ranks.csv',ranks)
print(Counter((x['study'],x['pick']) for x in picks))
print(Counter((x['C12']!='',x['label']) for x in data))
print(Counter((x['C12']!='',x['churn']>=300) for x in data))
paths=[Path(f) for f in ['PROTOCOL.md','extract.py','ast.cjs','study.py','ast.csv','pr.csv','summary.csv','by-repo.csv','selection.csv','ranks.csv']]
paths+=[ref/f for f in ['frozen.json','D-replay.csv','links.csv']]+[root/f for f in ['strict.csv','sample.csv']]
paths+=[root/'data'/(g+'-'+s+'.json') for g in groups for s in ('history','traces')]
paths+=[be/f for f in ['config/risk-policy.json','config/review-budget.json','src/worker-runtime/socket-worker-client.ts','src/common/function-baseline.ts','src/common/ast-complexity.ts','src/modules/analysis/contracts/analysis-contracts.ts']]
write('manifest.json',dict(python=platform.python_version(),numpy=np.__version__,node=subprocess.check_output(['node','--version'],text=True).strip(),sha256={str(f.as_posix()):sha(f.read_bytes()) for f in paths}))
