from fetch import *
from collections import Counter
terms=r'\b(?:eslint|lint|linting|codacy|sonarcloud|sonarqube|reviewdog|prettier|checkstyle|qodana|biome|tslint|no-unused-vars)\b'
def scan(i):
 ns=[int(pr) for f in data.glob(i+'-comments-*') for pr,r in load(f).items() if r['hits'] or r['more']]
 for start in range(0,len(ns),4):
  q=' '.join('p%d:pullRequest(number:%d){comments(first:100){totalCount nodes{body}} reviews(first:100){totalCount nodes{body commit{oid}}} reviewThreads(first:100){totalCount nodes{comments(first:10){nodes{body originalCommit{oid}}}}}}'%(n,n) for n in ns[start:start+4])
  rec=gql(i,q);out={}
  for k,v in rec.items():
   nodes=v['comments']['nodes']+v['reviews']['nodes']+[x for z in v['reviewThreads']['nodes'] for x in z['comments']['nodes']]
   n=[x for x in nodes if re.search(terms,x['body'] or '',re.I)]
   tied=sum(bool(x.get('commit') or x.get('originalCommit')) for x in n)
   explicit=sum(bool(re.search(r'(?:[0-9]+ (errors?|warnings?|problems?)|ESLint (?:fail|pass)|lint (?:fail|pass)|lint:[ ]*(?:fail|pass)|no lint (?:issues|errors))',x['body'] or '',re.I)) for x in n)
   result=dict(checked=len(nodes),hits=len(n),linked=tied,explicit=explicit,more=any(o['totalCount']>len(o['nodes']) for o in v.values()))
   out[k[1:]]=result;print(i,k,result,flush=True)
  dump(data/(i+'-follow-'+str(start)+'.json'),out)
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:list(pool.map(scan,repos))

