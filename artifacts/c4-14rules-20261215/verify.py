from sources import *
from collections import defaultdict
rules={r['id']:r['ruleId'] for r in load('../../DevCare-BE/config/review-priority-policy.json')['rules'] if r['id'].startswith(('CONV','ASYNC'))}
def checkfe():
 q='''commits(last:1){nodes{commit{oid checkSuites(first:10){nodes{checkRuns(first:10){nodes{name conclusion annotations(first:10){nodes{message path}}}}}}}}}'''
 resp=gql('S02',' '.join('p%d:pullRequest(number:%d){%s}'%(n,n,q) for n in range(195,207)))
 rows=[]
 for k,v in resp.items():
  c=v['commits']['nodes'][0]['commit']
  for suite in c['checkSuites']['nodes']:
   for run in suite['checkRuns']['nodes']:
    a=run['annotations']['nodes'];msgs=' '.join(x['message'] for x in a)
    rows.append(dict(pr=k[1:],head=c['oid'],state=run['conclusion'],annotations=len(a),rule_mentions=[i for i,r in rules.items() if r.lower() in msgs.lower()],lint_mentioned='lint' in msgs.lower()))
 dump('fe-checks.json',rows)
 actions=gh('repos/VinhTimoon/DevCare_FE/actions/runs?event=pull_request&per_page=100')
 dump('fe-runs.json',dict(total=actions['total_count'],runs=[{k:x[k] for k in ['id','head_sha','path','conclusion','created_at']} for x in actions['workflow_runs']]))
def checkpub():
 urls=defaultdict(list)
 for id,r in rules.items():
  for url in load('data/'+id+'.json')['urls']:urls[url].append(id)
 rows=[]
 for i in range(0,len(urls),6):
  group=list(urls)[i:i+6];dest=data/('verify-'+str(i)+'.json')
  if dest.exists():rows.extend(load(dest));continue
  q=[]
  for j,url in enumerate(group):
   _,_,_,own,name,_,n=url.split('/')
   assert re.fullmatch(r'[\w.-]+',own) and re.fullmatch(r'[\w.-]+',name) and n.isnumeric()
   q.append('p%d:repository(owner:"%s",name:"%s"){pullRequest(number:%s){'%(j,own,name,n)+'''headRefOid author{__typename} comments(first:25){totalCount nodes{body}} reviews(first:15){totalCount nodes{body}} reviewThreads(first:20){totalCount nodes{comments(first:3){nodes{body path line commit{oid}}}}}}}''')
  resp=gh('graphql','-f','query=query {'+' '.join(q)+'}')['data']
  batch=[]
  for j,url in enumerate(group):
   p=(resp.get('p'+str(j)) or {}).get('pullRequest') or {}
   comments=[x for k in ['comments','reviews'] for x in p.get(k,{}).get('nodes',[])]+[x for t in p.get('reviewThreads',{}).get('nodes',[]) for x in t['comments']['nodes']]
   for id in urls[url]:
    matched=[x for x in comments if rules[id].lower() in x['body'].lower()]
    anchors=[x for x in matched if x.get('line') and x.get('path') and x.get('commit')]
    batch.append(dict(id=id,url=url,actor=(p.get('author') or {}).get('__typename'),inspected=len(comments),literal=len(matched),anchored=len(anchors),head=sum(x['commit']['oid']==p['headRefOid'] for x in anchors)))
  dump(dest,batch);rows.extend(batch)
  print(i,len(rows),flush=True)
 csvout('public.csv',rows)
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:
  for res in [pool.submit(f) for f in [checkfe,checkpub]]:res.result()
