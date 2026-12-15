"""Substitute only historical profiles while leaving the current diff unchanged.
Uniform independent draws among alternative profiles available before opening.
No draws if no alternative exists. Not a permutation significance test.
"""
from pathlib import Path
import sys,math,statistics as st,collections
import numpy as np
ref=Path('../c4-reference-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,save,write
scores=read('scores.csv')
swap=collections.defaultdict(list)
for s in read('substitute.csv'):swap[s['case']].append(float(s['L']))
seed=20261215
rng=np.random.default_rng(seed)
def ap(order,y):
    # rows are replicates, initially sorted by timestamp and PR.
    perm=np.argsort(-order,axis=1,kind='stable')
    ranks=np.arange(1,len(y)+1)[None,:]
    a=np.take_along_axis(order,perm,1)
    labels=y[perm]
    same=np.diff(a,axis=1)==0
    end=np.c_[~same,np.ones(len(a),bool)]
    last=np.minimum.accumulate(np.where(end,ranks-1,len(y))[:,::-1],axis=1)[:,::-1]
    prec=np.cumsum(labels,axis=1)/ranks
    return (labels*np.take_along_axis(prec,last,axis=1)).sum(1)/y.sum()
def avg(data):
    return [float(a) for a in np.mean(data,axis=1)]
details=[];report=[];comparison=[];demo=[]
N=5000
for split in ['repo','time','extra']:
    rows=[x for x in scores if x['split']==split]
    gs=sorted(set(x['repo'] for x in rows))
    idx=rng.integers(0,len(gs),(20000,len(gs)))
    apvals={};p10={}
    for g in gs:
        group=sorted([x for x in rows if x['repo']==g],key=lambda x:(x['opened'],float(x['pr'])))
        y=np.array([float(x['y']) for x in group]);n=len(y);k=math.ceil(n/10)
        fixed=['ratio','ratio_pool','old','no4']
        arr=np.empty((len(fixed)+N,n))
        for col,x in enumerate(group):
            arr[:len(fixed),col]=[float(x['S_'+v]) for v in fixed]
            base=sum(float(x['term'+str(j)]) for j in [1,2,3])
            choices=[round(base+.26*l/(1+l),6) for l in swap[x['case']]]
            assert len(choices)==int(float(x['others']))
            arr[len(fixed):,col]=rng.choice(choices,size=N) if choices else float(x['S_ratio'])
        order=np.argsort(-arr,axis=1,kind='stable')
        hits=y[order[:,:k]].sum(1)
        metric=ap(arr,y) if 0<y.sum()<n else np.full(len(arr),np.nan)
        apvals[g]=np.r_[metric[:4],metric[4:].mean()]
        p10[g]=np.r_[hits[:4],hits[4:].mean(),k]
        details.append(dict(split=split,repo=g,n=n,with_alternative=sum(bool(swap[x['case']]) and float(x['sites'])>0 for x in group),AP=metric[0],AP_swapped=metric[4:].mean(),hit10=hits[0],hit10_swapped=hits[4:].mean(),k=k))
        ranking=sorted(group,key=lambda x:(-float(x['S_ratio']),x['opened'],float(x['pr'])))
        def rank(z,field):
            v=sorted(group,key=lambda x:(-float(x['S_'+field]),x['opened'],float(x['pr'])))
            return v.index(z)+1
        for j,x in enumerate(ranking,1):
            demo.append(dict(split=split,repo=g,pr=int(float(x['pr'])),case=x['case'],label=int(float(x['y'])),rank=j,pool_rank=rank(x,'ratio_pool'),old_rank=rank(x,'old'),K10=k,C1=x['C1'],C2=x['C2'],C3=x['C3'],L=x['L_author'],C4=x['C4_ratio'],C4_old=x['C4_old'],term1=x['term1'],term2=x['term2'],term3=x['term3'],term4=.26*float(x['C4_ratio']),score=x['S_ratio'],score_pool=x['S_ratio_pool'],score_old=x['S_old']))
    aa=np.array(list(apvals.values()));p=np.array(list(p10.values()))
    values=np.nanmean(aa,axis=0);precision=p[:,:5].sum(0)/p[:,5].sum()
    for j,c in enumerate(['ratio_pool','old','no4','swapped'],1):
        for field in ['AP','P10']:
            if field=='AP':
                diff=values[0]-values[j]
                d=(aa[:,0]-aa[:,j])[idx]
                den=np.isfinite(d).sum(1)
                sim=np.nansum(d,axis=1)/np.where(den,den,np.nan)
            else:
                diff=precision[0]-precision[j]
                sim=(p[:,0]-p[:,j])[idx].sum(1)/p[:,5][idx].sum(1)
            lo,hi=np.nanquantile(sim,[.025,.975]) if split!='extra' else ('','')
            comparison.append(dict(split=split,control=c,metric=field,diff=diff,lo=lo,hi=hi))
    report.append(dict(split=split,N=N,n=len(rows),changed_possible=sum(bool(swap[x['case']]) and float(x['sites'])>0 for x in rows),AP=values[0],AP_swapped=values[4],k10=int(p[:,5].sum()),hits=int(p[:,0].sum()),mean_hits_swapped=p[:,4].sum()))
    print(report[-1])
save('swapped-groups.csv',details);save('swap-summary.csv',report);save('ratio-deltas.csv',comparison);save('decision.csv',demo)
