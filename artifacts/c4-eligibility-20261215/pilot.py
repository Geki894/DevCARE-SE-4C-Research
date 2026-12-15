from fetch import *
from collections import Counter
from datetime import datetime
def hr(x):return datetime.fromisoformat(x.replace('Z','+00:00')).timestamp()
def index(i):
 p=data/(i+'-branch-index.json')
 if p.exists():return load(p)
 pairs=[];cursor=''
 while True:
  res=gql(i,'pullRequests(first:100,orderBy:{field:CREATED_AT,direction:ASC}'+cursor+'){pageInfo{hasNextPage endCursor} nodes{number headRefName headRepository{nameWithOwner} closedAt createdAt}}')['pullRequests']
  for v in res['nodes']:
   repo=(v['headRepository'] or {}).get('nameWithOwner','')
   pairs.append([v['number'],anon(repo+'/'+v['headRefName']) if repo else '',v['createdAt'],v['closedAt']])
  if not res['pageInfo']['hasNextPage']:break
  cursor=',after:"'+res['pageInfo']['endCursor']+'"'
 orig=load(data/(i+'-runs.json'));ids={x['id'] for x in orig['rows']}
 runs={}
 for page in range(1,1+((orig['cap']+99)//100)):
  a=gh('repos/'+targets[i]+'/actions/runs?event=pull_request&per_page=100&page='+str(page))
  for r in a['workflow_runs']:
   if r['id'] not in ids:continue
   name=(r['head_repository'] or {}).get('full_name','')
   key=anon(name+'/'+r['head_branch']) if name and r['head_branch'] else ''
   runs[str(r['id'])]=[n for n,b,s,t in pairs if key and b==key and s<=r['created_at'] and (not t or r['created_at']<=t)]
 dump(p,runs);return runs
def jobs(k):
 i,r=k
 p=data/(i+'-job-'+str(r['id'])+'.json')
 if p.exists():return
 try:
  j=gh('repos/'+targets[i]+'/actions/runs/'+str(r['id'])+'/attempts/1/jobs?per_page=100')
  report=[]
  for job in j['jobs']:
   steps=[dict(n=s['number'],state=s['conclusion'],step=s['name'][:120]) for s in job.get('steps',[]) if re.search('lint|format|prettier',s['name'],re.I)]
   meta=dict(id=job['id'],job=job['name'][:80],state=job['conclusion'],steps=steps)
   if any(s['state']=='failure' for s in steps):
    results=gh('repos/'+targets[i]+'/check-runs/'+str(job['id'])+'/annotations?per_page=100')
    meta['annotations']=[dict(path=s['path'],line=s['start_line'],level=s['annotation_level'],rule=re.findall(r'(?:@[\w-]+/)?[a-z][a-z0-9-]+(?:-[a-z0-9-]+)+',s.get('message') or '')[-3:]) for s in results]
   report.append(meta)
  dump(p,report)
 except Exception as e:print('job',r['id'],str(e)[:100],flush=True)
def process(i):
 a=load(data/(i+'-runs.json'))['rows']
 ix=index(i)
 details={int(k[1:]):v for p in data.glob(i+'-pr-*') for k,v in load(p).items() if v}
 hist={x['number']:x for x in load(data/(i+'-history.json'))}
 selected={}
 for r in sorted(a,key=lambda x:x['created_at']):
  if i=='S01' and not r['path'].endswith('quality.yml'):continue
  ns=ix.get(str(r['id']),[])
  if len(ns)!=1:continue
  n=ns[0]
  if n not in details or not details[n] or n not in hist:continue
  events=details[n]['timelineItems']['nodes']
  ready0=events and events[0]['__typename']=='ReadyForReviewEvent'
  when=events[0]['createdAt'] if ready0 else hist[n]['createdAt']
  dt=hr(r['created_at'])-hr(when)
  if dt<0:continue
  selected.setdefault(n,dict(pr=n,when=when,delay_s=int(dt),run=r['id'],sha=r['head_sha'],state=r['conclusion'],uid=hist[n]['uid'],kind=hist[n]['type']))
 print(i,len(selected),Counter(s['state'] for s in selected.values()),flush=True)
 csvout(i+'-first-observed.csv',list(selected.values()))
 want={s['run'] for s in selected.values() if (i!='S01' or s['state']=='failure' or s['pr']>235)}
 with ThreadPoolExecutor(3) as pool:list(pool.map(jobs,[(i,r) for r in a if r['id'] in want]))
 print(i,'jobs checked',len(want),flush=True)
if __name__=='__main__':
 for i in sys.argv[1:]:
  try:process(i)
  except Exception as e:print('pilot',i,repr(e)[:240])

