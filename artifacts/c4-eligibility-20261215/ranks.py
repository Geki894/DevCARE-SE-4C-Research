from inventory import *
from collections import Counter
from math import ceil
A=readcsv('ci-trial.csv')
s=[r for r in A if r['pilot']=='1']
for r in s:
 q=load('data/S01-pair-'+r['run']+'.json')
 r['TS_churn']=sum(x[2] for x in q['files'])
 assert r['sha']==q['parents'][1] and r['uid'] and r['completed'] and r['prior_ci']!='0'
 assert r['when']<r['completed']
 assert r['diagnostic'] in ['ESLINT_CHANGED_LINE','PASS']
 assert not q['config']
assert len({r['sha'] for r in s})==len(s)
def stats(group,scope):
 result=[]
 pos=sum(int(x['proxy']) for x in group)
 for method in ['FIFO','TS_churn','A','B','C','D_proxy']:
  def score(x):
   return 0 if method=='FIFO' else float(x[method])*(-1 if method=='C' else 1)
  ordered=sorted(group,key=lambda r:(-score(r),r['when'],int(r['pr'])))
  for pct in [5,10,20]:
   k=ceil(len(ordered)*pct/100)
   top=ordered[:k];hits=[x['pr'] for x in top if x['proxy']=='1']
   tie=score(ordered[k-1])==score(ordered[k]) and method!='FIFO'
   result.append(dict(scope=scope,N=len(group),cases=pos,method=method,pct=pct,K=k,hits=len(hits),precision=round(len(hits)/k,5),recall=round(len(hits)/pos,5) if pos else '',boundary_tie=int(tie),pr_hits=' '.join(hits)))
   if pct==10:print(scope,len(group),pos,method,k,len(hits),hits)
 return result
ranks=stats(s,'pooled')
for uid,n in Counter(r['uid'] for r in s).most_common():
 ranks+=stats([r for r in s if r['uid']!=uid],'without_'+uid)
ranks+=stats([r for r in s if r['when']>='2026-12-01'],'december')
csvout('pilot-ranks.csv',ranks);csvout('pilot-128.csv',s)
assert len(readcsv('pr-audit.csv'))==543
assert all(x['eligible']=='0' and x['ground_truth']=='UNKNOWN' for x in readcsv('pr-audit.csv'))
assert all(x['ground_truth']=='UNKNOWN' for x in s)
print('pass')

