from readpairs import *
from fetch import *
from collections import Counter
targets['S02']='VinhTimoon/DevCare_FE'
repos_to_sample='ant-design/ant-design grafana/grafana eslint/eslint microsoft/vscode typescript-eslint/typescript-eslint freeCodeCamp/freeCodeCamp nestjs/nest vitejs/vite excalidraw/excalidraw tldraw/tldraw TanStack/query firebase/firebase-js-sdk strapi/strapi directus/directus vercel/next.js mui/material-ui'.split()
def owners():
 revs=git('S02','rev-list','038154bd').splitlines()
 ids={}
 for n in range(0,len(revs),60):
  z=revs[n:n+60]
  res=gql('S02',' '.join('c%d:object(oid:"%s"){...on Commit{author{user{id}}}}'%(j,v) for j,v in enumerate(z)))
  ids.update({v:anon(((((res.get('c'+str(j)) or {}).get('author') or {}).get('user')) or {}).get('id','')) for j,v in enumerate(z)})
 dump(data/'fe-ids.json',ids);print('FE',len(ids),sum(bool(x) for x in ids.values()),flush=True)
def sample(repo,n=25,skip=0):
 targets[repo]=repo
 dest=data/(repo.replace('/','-')+'-'+str(skip)+'.json')
 if dest.exists():return load(dest)
 q='''pullRequests(first:%d,orderBy:{field:CREATED_AT,direction:DESC}%s){pageInfo{endCursor hasNextPage} nodes{number createdAt mergedAt isDraft author{__typename ...on Node{id}} baseRefOid headRefOid commits(last:1){nodes{commit{oid checkSuites(first:8){nodes{app{slug} checkRuns(first:35){totalCount nodes{name conclusion databaseId annotations{totalCount}}}}}}}}}}'''%(n,('' if not skip else ',after:"'+load(data/(repo.replace('/','-')+'-'+str(skip-1)+'.json'))['cursor']+'"'))
 res=gql(repo,q)['pullRequests']
 records=[]
 for p in res['nodes']:
  a=p.pop('author',None) or {};p['uid']=anon(a.get('id',''));p['type']=a.get('__typename','')
  cs=p.pop('commits')['nodes']
  suites=cs[0]['commit']['checkSuites']['nodes'] if cs else []
  p['truncated']=any(s['checkRuns']['totalCount']>len(s['checkRuns']['nodes']) for s in suites)
  jobs=[j for s in suites for j in s['checkRuns']['nodes'] if re.search(r'lint|code quality|style|biome|prettier|static check',j['name'],re.I)]
  p['jobs']=[dict(name=j['name'],status=j['conclusion'],id=j['databaseId'],ann=j['annotations']['totalCount']) for j in jobs]
  records.append(p)
 dump(dest,dict(cursor=res['pageInfo']['endCursor'],rows=records))
 print(repo,skip,Counter((j['name'],j['status']) for p in records if p['type']=='User' for j in p['jobs']).most_common(6),flush=True)
def safe(r):
 try:sample(r)
 except Exception as e:print(r,str(e)[:100],flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:
  task=pool.submit(owners);list(pool.map(safe,repos_to_sample));task.result()
