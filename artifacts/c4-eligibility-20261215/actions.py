from fetch import *
def runs(id):
 dest=data/(id+'-runs.json')
 if dest.exists():return
 a=[]; cap=0
 try:
  for page in range(1,26):
   j=gh('repos/'+targets[id]+'/actions/runs?event=pull_request&per_page=100&page='+str(page))
   cap=j['total_count']
   for v in j['workflow_runs']:
    if (id=='S01' and v['created_at']<'2026-09-15'):continue
    a.append({k:v[k] for k in ['id','name','head_sha','workflow_id','conclusion','created_at','run_attempt','path','check_suite_id']}|dict(pr=[(p['number'],p['base']['sha'],p['head']['sha']) for p in v['pull_requests']]))
   if page*100>=cap or len(j['workflow_runs'])<100 or (id=='S01' and j['workflow_runs'][-1]['created_at']<'2026-09-15'):break
  dump(dest,dict(cap=cap,rows=a));print(id,cap,len(a),flush=True)
 except Exception as e:print(id,'ERROR',str(e)[:150],flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(runs,sys.argv[1:] or list(targets)))

