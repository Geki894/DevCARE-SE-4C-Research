from fetch import *
from collections import Counter
import re
def inspect(i):
 ns=[int(r['pr']) for r in readcsv('pr-audit.csv') if r['repo']==i and r['actor']=='User']
 for start in range(0,len(ns),15):
  dest=data/(i+'-comments-'+str(start)+'.json')
  if dest.exists():continue
  q=' '.join('p%d:pullRequest(number:%d){ comments(first:25){totalCount nodes{body}} reviewThreads(first:25){totalCount nodes{comments(first:1){nodes{body}}}} reviews(first:25){totalCount nodes{body}}}'%(n,n) for n in ns[start:start+15])
  records=gql(i,q); out={}
  for key,pr in records.items():
   if not pr:continue
   t=pr['reviewThreads']
   nodes=pr['comments']['nodes']+pr['reviews']['nodes']+[x for v in t['nodes'] for x in v['comments']['nodes']]
   hits=Counter(w.lower() for n in nodes for w in re.findall(r'\b(?:eslint|lint|linting|codacy|sonarcloud|sonarqube|reviewdog|prettier|checkstyle|qodana|biome|tslint|no-unused-vars)\b',n.get('body') or '',re.I))
   out[key[1:]]=dict(checked=len(nodes),hits=dict(hits),more=any(v['totalCount']>len(v['nodes']) for v in (pr['comments'],pr['reviews'],t)))
  dump(dest,out)
 print('checked',i,len(ns),flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:list(pool.map(inspect,repos))

