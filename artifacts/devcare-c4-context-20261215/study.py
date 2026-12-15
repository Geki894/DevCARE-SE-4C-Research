from pathlib import Path
import sys,math,statistics as st,collections,bisect,itertools
import numpy as np
ref=Path('../c4-reference-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,save,load,write,sha
prev=Path('../devcare-four-20261215')
w=list(load('../../DevCare-BE/config/risk-policy.json')['weights'].values())
assert w==[.32,.24,.18,.26]
def parse(x):
    return {k:v if k in ('case','repo','opened','merged') else (None if v=='' else float(v)) for k,v in x.items()}
rows=list(map(parse,read('inputs.csv')))
extra=[x for x in rows if x['repo'] in ['F10','F31']]
main=[x for x in rows if x not in extra]
cut=load('../devcare-evidence-20261215/audit.json')['cutoff']
old={(x['split'],x['case']):x for x in read(prev/'scores.csv')}
controls={x['case']:x for x in read(prev/'file-first.csv')}
assert len(main)==629 and len(extra)==105
rng=np.random.default_rng(20261215)
summ=[];per=[];paired=[];other=[];records=[];refs=[]
swaps=collections.defaultdict(list)
for x in read('substitute.csv'):swaps[x['case']].append(float(x['L']))
def mid(v,arr):
    if v==0:return 0.
    return (bisect.bisect_left(arr,v)+bisect.bisect_right(arr,v))/(2*len(arr))
def metric(group,method):
    key='S_'+method
    order=sorted(group,key=lambda x:(-x[key],x['opened'],x['pr']))
    n=len(order);p=sum(x['y'] for x in order)
    h=a=v=0
    for _,block in itertools.groupby(order,key=lambda x:x[key]):
        b=list(block);gain=sum(x['y'] for x in b);a+=len(b);h+=gain;v+=h*gain/a
    result=dict(n=n,pos=int(p),AP=v/p if 0<p<n else None)
    for pct in [10,20]:
        k=math.ceil(n*pct/100)
        result['k'+str(pct)]=k
        result['hit'+str(pct)]=int(sum(x['y'] for x in order[:k]))
    return result
def ratio(a,b,idx):
    den=b[idx].sum(axis=1)
    return a.sum()/b.sum(),a[idx].sum(axis=1)/np.where(den,den,np.nan)
def ci(tag,idx):
    if tag=='extra':return ('','')
    return np.nanquantile(idx,[.025,.975])
def go(tag,data):
    gs=sorted(set(x['repo'] for x in data))
    groups=[];byMethod=collections.defaultdict(list)
    for g in gs:
        train=[x for x in main if x['repo']!=g] if tag!='time' else [x for x in main if x['merged']<cut and x['opened']<cut]
        block=[]
        a={k:sorted(x[k] for x in train) for k in ['churn','branches','sites','L_author','L_pool','L_smooth','L_peers']}
        for source in [x for x in data if x['repo']==g]:
            x=source.copy();i=x['case'];assert not any(y['case']==i for y in train)
            terms=[mid(x[k],a[k]) for k in ['churn','branches','sites']]
            x.update(C1=terms[0],C2=terms[1],C3=terms[2],ref_n=len(train))
            base=sum(t*f for t,f in zip(terms,w))
            L=x['L_author'];z=a['L_author']
            x.update(less=bisect.bisect_left(z,L),equal=bisect.bisect_right(z,L)-bisect.bisect_left(z,L))
            c4=dict(old=x['old'],old_pool=x['old_pool'],no4=0.,author=mid(L,z),pool=mid(x['L_pool'],a['L_pool']),pool_fixed=mid(x['L_pool'],z),smooth=mid(x['L_smooth'],a['L_smooth']),peers=mid(x['L_peers'],a['L_peers']),ratio=L/(1+L),ratio_pool=x['L_pool']/(1+x['L_pool']),density=L/x['sites'] if x['sites'] else 0.,density_pool=x['L_pool']/x['sites'] if x['sites'] else 0.)
            for method,t in c4.items():
                assert 0<=t<=1
                x['C4_'+method]=t
                x['S_'+method]=round(base+w[3]*t,6)
            if tag!='extra':
                row=old[tag,i]
                assert all(float(row['C'+str(j+1)])==q for j,q in enumerate(terms))
                assert float(row['score'])==x['S_old'] and float(controls[i][tag+'_pooled'])==x['S_old_pool']
            x.update(term1=w[0]*terms[0],term2=w[1]*terms[1],term3=w[2]*terms[2],term4=w[3]*x['C4_author'])
            x['swap_scores']=[round(base+w[3]*mid(l,z),6) for l in swaps[i]]
            block.append(x)
        for j,x in enumerate(sorted(block,key=lambda x:(-x['S_author'],x['opened'],x['pr'])),1):x['rank']=j
        for method in c4:
            r=metric(block,method)
            byMethod[method].append(r);per.append(dict(split=tag,repo=g,method=method,**r))
        groups.append(block)
    idx=rng.integers(len(gs),size=(20000,len(gs)))
    obs=[x for b in groups for x in b]
    scores={}
    for method,b in byMethod.items():
        col=lambda k:np.array([x[k] for x in b],float)
        ap=col('AP');v=np.array([x['C4_'+method] for x in obs])
        res=dict(split=tag,method=method,n=len(obs),pos=int(col('pos').sum()),repos=len(gs),ap_groups=int(np.isfinite(ap).sum()),
            over99=int((v>.99).sum()),over95=int((v>.95).sum()),rounded1=sum(round(float(t),6)==1 for t in v),zero=int((v==0).sum()),distinct=len({round(float(t),6) for t in v}),Q25=np.quantile(v,.25),median=np.median(v),Q75=np.quantile(v,.75))
        m={'AP':ratio(np.nan_to_num(ap),np.isfinite(ap).astype(float),idx)}
        for pct in ['10','20']:
            k=col('k'+pct);h=col('hit'+pct)
            m['P'+pct]=ratio(h,k,idx);m['R'+pct]=ratio(h,col('pos'),idx)
            res['k'+pct]=int(k.sum());res['hit'+pct]=int(h.sum())
        scores[method]=m
        summ.append(dict(**res,**{k:v[0] for k,v in m.items()}))
        if method not in ['pool_fixed','old_pool','peers','density_pool','ratio_pool']:print(tag,method,res['over99'],res['rounded1'],round(m['AP'][0],5),res['hit10'],res['k10'],res['hit20'],res['k20'])
    for t,c in [('author','pool'),('author','pool_fixed'),('author','old'),('author','no4'),('author','peers'),('smooth','pool'),('ratio','ratio_pool'),('density','density_pool')]:
        for metricname,(v,u) in scores[t].items():
            z,y=scores[c][metricname];lo,hi=ci(tag,u-y)
            paired.append(dict(split=tag,method=t,control=c,metric=metricname,diff=v-z,low=lo,high=hi))
            if metricname=='AP' and t=='author':print('AP vs',c,round(v-z,5),lo,hi)
    for endpoint in ['loss','first']:
        for scope in ['shared','all']:
            cond=lambda x: (scope=='all' or x['others']>0) and (x['sites']>0 if endpoint=='loss' else x['eligible_files']>=2 and x['y']==1)
            blocks=[[x for x in b if cond(x)] for b in groups]
            counts=np.array([len(g) for g in blocks])
            valid=sum(counts)
            for actor in ['author','smooth']:
                for refname in ['pool','peers','swap']:
                    if scope=='all' and refname!='pool':continue
                    def stat(t):
                        a=np.array([sum(x[endpoint+'_'+t] for x in b) for b in blocks])
                        return ratio(a,counts,idx)
                    u,v=stat(actor);s,t=stat(refname)
                    dr=1 if endpoint=='first' else -1
                    lo,hi=ci(tag,dr*(v-t))
                    other.append(dict(split=tag,endpoint=endpoint,scope=scope,profile=actor,control=refname,n=valid,value=u,baseline=s,advantage=dr*(u-s),low=lo,high=hi))
                    if actor=='author' and (scope=='shared' and refname=='swap' or scope=='all'):print(endpoint,scope,actor,refname,valid,round(u,6),round(s,6),lo,hi)
    for x in obs:
        records.append(dict(split=tag,**{k:v for k,v in x.items() if k!='swap_scores'}))
        refs.append(dict(split=tag,case=x['case'],repo=x['repo'],pr=x['pr'],opened=x['opened'],y=x['y'],score=x['S_author'],variants='|'.join(map(str,x['swap_scores']))))
go('repo',main)
go('time',[x for x in main if x['opened']>=cut])
go('extra',extra)
save('scores.csv',records);save('summary.csv',summ);save('by-repo.csv',per);save('paired.csv',paired);save('context.csv',other);save('swaps.csv',refs)
