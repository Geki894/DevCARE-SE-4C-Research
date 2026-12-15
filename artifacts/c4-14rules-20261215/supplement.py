from verify import *
def quality(run):
 dest=data/('quality-'+str(run['id'])+'.json')
 if dest.exists():return
 jobs=gh('repos/VinhTimoon/DevCare_FE/actions/runs/'+str(run['id'])+'/jobs')['jobs']
 output=[]
 for j in jobs:
  steps=[s for s in j['steps'] if s['name']=='Run npm run lint']
  result={'job':j['id'],'run':run['id'],'lint':steps[0]['conclusion'] if steps else 'NA','read':False,'mentions':[]}
  if result['lint'] in ['success','failure']:
   log=subprocess.run(['gh','api','repos/VinhTimoon/DevCare_FE/actions/jobs/'+str(j['id'])+'/logs'],capture_output=True,timeout=60)
   if not log.returncode:
    s=log.stdout.decode('utf8','replace')
    m=re.search('refs/(?:remotes/)?pull/([0-9]+)/merge',s)
    result['pr']=m[1] if m else None
    part=s.partition('##[group]Run npm run lint')[2].partition('##[group]Run ')[0]
    result['read']=bool(part)
    result['mentions']=[rule for rule,name in rules.items() if name in part]
  output.append(result)
 dump(dest,output)
def classes():
 for id,name in [('T01','Course-WDP301/wdp301_se2101_th_bekhoruou'),('T02','Course-WDP301/wdp301_se2101_qlhd_be')]:
  targets[id]=name
  try:
   h=history(id);ids=[p['number'] for p in h if p['type']=='User']
   checks=[]
   for i in range(0,len(ids),20):
    d=gql(id,' '.join('p%d:pullRequest(number:%d){%s}'%(n,n,detail) for n in ids[i:i+20]))
    for k,p in d.items():
     if not p or not p['commitsHead']['nodes']:continue
     co=p['commitsHead']['nodes'][0]['commit']
     runs=[j for ss in co['checkSuites']['nodes'] for j in ss['checkRuns']['nodes']]
     checks.append(dict(n=k[1:],head=co['oid'],runs=[j['name'] for j in runs],contexts=[s['context'] for s in (co.get('status') or {}).get('contexts',[])]))
   dump('data/'+id+'-checks.json',checks)
   print(id,len(h),len(checks),sum(len(r['runs']) for r in checks),flush=True)
  except Exception as e:print(id,str(e)[:120])
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:
  job=pool.submit(classes)
  list(pool.map(quality,load('fe-runs.json')['runs']))
  job.result()
