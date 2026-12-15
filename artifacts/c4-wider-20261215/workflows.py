from collect import *
def rest(repo,sub):
 return gh('repos/'+repo+'/actions/'+sub)
def probe(r):
 slug=r.replace('/','-')
 dest=data/(slug+'-workflows.json')
 if dest.exists():return
 w=rest(r,'workflows?per_page=100')['workflows']
 wf=[{'id':x['id'],'path':x['path'],'name':x['name']} for x in w if x['state']=='active' and re.search(r'eslint|^lint|/lint[.-]|code quality|static analysis',x['name']+' '+x['path'],re.I)]
 for x in wf[:3]:
  runs=rest(r,'workflows/'+str(x['id'])+'/runs?event=pull_request&per_page=100')['workflow_runs']
  x['runs']=[dict(id=j['id'],pr=[p['number'] for p in j['pull_requests']],head=j['head_sha'],uid=anon(j['actor']['node_id']) if j['actor'] else '',kind=j['actor']['type'] if j['actor'] else '',state=j['conclusion'],created=j['created_at'],attempt=j['run_attempt']) for j in runs]
  print(r,x['name'],Counter(j['state'] for j in x['runs'] if j['kind']=='User'),flush=True)
 dump(dest,wf)
def run(r):
 try:probe(r)
 except Exception as e:print(r,str(e)[:100])
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(run,repos_to_sample))
