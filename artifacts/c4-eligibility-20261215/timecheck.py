from fetch import *
updates={}
for page in range(1,7):
 res=gh('repos/'+targets['S01']+'/actions/runs?event=pull_request&per_page=100&page='+str(page))
 for r in res['workflow_runs']:
  if r['status']=='completed':updates[str(r['id'])]=r['updated_at']
 if len(res['workflow_runs'])<100:break
dump('data/S01-completed.json',updates);print(len(updates))

