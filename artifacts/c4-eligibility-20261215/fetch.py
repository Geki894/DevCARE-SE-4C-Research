from inventory import *
import time,sys
from concurrent.futures import ThreadPoolExecutor
data=Path('data');data.mkdir(exist_ok=True)
targets={**repos,'S01':'VinhTimoon/DevCare-BE'}
def gh(*args):
 for i in range(3):
  try:
   pr=subprocess.run(['gh','api',*args],capture_output=True,timeout=85)
   if pr.stdout:
    x=json.loads(pr.stdout)
    if not isinstance(x,dict) or not x.get('errors') and not x.get('message'):return x
    if x.get('data') and 'repository' in x['data'] and x['data']['repository']:
     print('graphql-partial',str(x['errors'])[:220]);return x
    if 'Could not resolve' in str(x) or 'Not Found' in str(x): raise LookupError(str(x)[:250])
   print('git reply',pr.returncode,pr.stderr.decode('utf8','replace')[:230])
  except (subprocess.TimeoutExpired,ValueError):pass
  time.sleep(3+i*4)
 raise RuntimeError('failed request')
def gql(id,q):
 o,r=targets[id].split('/')
 return gh('graphql','-f','query=query {repository(owner:"'+o+'",name:"'+r+'"){'+q+'}}')['data']['repository']
def reducePR(p):
 a=p.pop('author',None) or {}
 p['uid']=anon(a.get('id',''));p['type']=a.get('__typename','')
 m=p.pop('mergeCommit',None)
 p['merge']=m['oid'] if m else None
 return p
basic='number createdAt mergedAt author{__typename ...on Node{id}} mergeCommit{oid} baseRefOid headRefOid'
def history(id):
 dest=data/(id+'-history.json')
 if dest.exists():return load(dest)
 cursor='';a=[]
 while True:
  r=gql(id,'pullRequests(first:100,orderBy:{field:CREATED_AT,direction:ASC}'+cursor+'){pageInfo{hasNextPage endCursor} nodes{'+basic+'}}')['pullRequests']
  a.extend(reducePR(p) for p in r['nodes'])
  if not r['pageInfo']['hasNextPage'] or a[-1]['createdAt']>'2026-12-15':break
  cursor=',after:"'+r['pageInfo']['endCursor']+'"'
 print('history',id,len(a),flush=True);dump(dest,a);return a
detail='''isDraft commits{totalCount} timelineItems(first:30,itemTypes:[READY_FOR_REVIEW_EVENT,CONVERT_TO_DRAFT_EVENT,HEAD_REF_FORCE_PUSHED_EVENT]){totalCount nodes{__typename ...on ReadyForReviewEvent{createdAt} ...on ConvertToDraftEvent{createdAt} ...on HeadRefForcePushedEvent{createdAt}}}
 commitsHead:commits(last:1){nodes{commit{oid status{contexts{context state}} checkSuites(first:12){totalCount nodes{app{slug} createdAt checkRuns(first:20){totalCount nodes{name conclusion startedAt annotations{totalCount}}}}}}}}'''
def fetch(id):
 try:
  ha=history(id); eligible={int(row['pr']) for row in readcsv('markers.csv') if row['repo']==id}
  ids=sorted(eligible if eligible else [r['number'] for r in ha if r['createdAt']<'2026-12-15'])
  for i in range(0,len(ids),20):
   batch=ids[i:i+20]
   dest=data/(id+'-pr-'+str(i)+'.json')
   if dest.exists():continue
   records=gql(id,' '.join('p%d:pullRequest(number:%d){%s}'%(n,n,detail) for n in batch))
   dump(dest,records)
  print('complete',id,len(ids),flush=True)
 except Exception as e:print('ERROR',id,str(e)[:350],flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(fetch,sys.argv[1:] or list(repos)))

