from pathlib import Path
import collections,sys,math,statistics as st
import numpy as np
sys.path.insert(0,str(Path('../c4-reference-20261215').resolve()))
from common import read,save
rows=[x for x in read('inputs.csv') if x['repo'] not in ['F10','F31']]
output=[];summ=[]
for g in sorted(set(x['repo'] for x in rows)):
    series=sorted([x for x in rows if x['repo']==g],key=lambda x:(x['opened'],int(x['pr'])))
    t=series[math.floor(.7*len(series))]['opened']
    train=[x for x in rows if x['merged']<t and x['opened']<t]
    test=[x for x in series if x['opened']>=t]
    assert train and all(r['merged']<min(x['opened'] for x in test) for r in train)
    for x in test:
        base=0
        for f,w in zip(['churn','branches','sites'],[.32,.24,.18]):
            v=int(x[f]);a=[int(r[f]) for r in train]
            if v:base+=w*((sum(z<v for z in a)+a.count(v)*.5)/len(a))
        for key in ['author','pool']:
            l=float(x['L_'+key])
            x['s'+key]=round(base+.26*l/(1+l),6)
        x['sold']=round(base+.26*float(x['old']),6);x['sno4']=round(base,6)
    for tag in ['author','pool','old','no4']:
        k='s'+tag
        line=sorted(test,key=lambda x:(-x[k],x['opened'],int(x['pr'])))
        v=[x[k] for x in line];p=[x[k] for x in line if int(x['y'])]
        ap=st.mean(sum(q>=s for q in p)/sum(q>=s for q in v) for s in p) if 0<len(p)<len(line) else None
        z=math.ceil(len(line)/10)
        output.append(dict(repo=g,start=t,training=len(train),method=tag,N=len(test),pos=len(p),AP=ap,k10=z,hits=sum(int(x['y']) for x in line[:z])))
save('forward-groups.csv',output)
for tag in ['author','pool','old','no4']:
    a=[x for x in output if x['method']==tag]
    b=[x['AP'] for x in a if x['AP']!=None]
    summ.append(dict(method=tag,N=sum(x['N'] for x in a),pos=sum(x['pos'] for x in a),AP=st.mean(b),ap_repos=len(b),hits=sum(x['hits'] for x in a),k=sum(x['k10'] for x in a)))
print(summ);save('forward-summary.csv',summ)
a=[x for x in read('by-repo.csv') if x['split']=='repo']
details=[]
for g in sorted(set(x['repo'] for x in a)):
    r={}
    for tag in ['ratio','ratio_pool']:
        b=[x for x in a if x['repo']!=g and x['method']==tag]
        r[tag]=st.mean(float(x['AP']) for x in b),sum(int(x['hit10']) for x in b),sum(int(x['k10']) for x in b)
    details.append(dict(omit=g,diff_AP=r['ratio'][0]-r['ratio_pool'][0],hits=r['ratio'][1],hits_pool=r['ratio_pool'][1],k=r['ratio'][2]))
print([x for x in details if x['omit']=='F09']);save('omit.csv',details)
