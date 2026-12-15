from workflows import *
def diagnose(item):
 repo,run=item
 response=rest(repo,'runs/'+str(run['id'])+'/jobs?per_page=100')
 rows=[]
 for job in response['jobs']:
  if job['conclusion']!='failure':continue
  steps=[s['name'] for s in job['steps'] if s['conclusion']=='failure']
  p=subprocess.run(['gh','api','repos/'+repo+'/actions/jobs/'+str(job['id'])+'/logs'],capture_output=True,timeout=70)
  log=p.stdout.decode('utf8','replace') if not p.returncode else ''
  hits=Counter()
  for l in log.splitlines():
   l=re.sub(r'\x1b\[[0-9;]*m','',l)
   m=re.search(r'(?:error|warning)\s+.*?\s+([@/a-zA-Z0-9-]+)\s*$',l)
   if m and '-' in m[1]:hits[m[1]]+=1
  rows.append(dict(repo=repo,pr=run['pr'],kind=run['kind'],run=run['id'],job=job['id'],steps=steps,available=bool(log),rules=hits,terms=[r for r in ['no-explicit-any','no-non-null-assertion','curly','eqeqeq','no-unused-vars','prettier','eslint'] if re.search(r'\b'+r+r'\b',log,re.I)]))
 return rows
if __name__=='__main__':
 todo=[]
 for repo in ['grafana/grafana','firebase/firebase-js-sdk']:
  w=load(data/(repo.replace('/','-')+'-workflows.json'))
  todo.extend((repo,r) for x in w if x['name'] in ('Lint Frontend','Lint All Packages') for r in x['runs'] if r['state']=='failure' and r['kind']=='User')
 with ThreadPoolExecutor(3) as pool:
  records=[a for batch in pool.map(diagnose,todo) for a in batch]
 dump('publiclint.json',records)
 print(len(todo),len(records))
 for r in records:print(r['pr'],r['steps'],r['available'],r['terms'],list(r['rules'])[:6])
