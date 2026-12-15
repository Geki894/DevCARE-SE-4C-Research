import sys
from pathlib import Path
sys.path.insert(0,str(Path('../c4-eligibility-20261215').resolve()))
from fetch import *
targets['S02']='VinhTimoon/DevCare_FE'
def fe():
 hist=history('S02')
 ids=[p['number'] for p in hist if p['type']=='User']
 for i in range(0,len(ids),20):
  dest=data/('fe-'+str(i)+'.json')
  if dest.exists():continue
  result=gql('S02',' '.join('p%d:pullRequest(number:%d){%s}'%(n,n,detail) for n in ids[i:i+20]))
  dump(dest,result)
def public():
 rules=load('../../DevCare-BE/config/review-priority-policy.json')['rules']
 for r in rules:
  if not r['id'].startswith(('CONV','ASYNC')):continue
  dest=data/(r['id']+'.json')
  if dest.exists():continue
  q='is:pr is:public in:comments "'+r['ruleId']+'" created:<2026-12-15'
  result=gh('-X','GET','search/issues','-f','q='+q,'-f','per_page=6')
  items=[x['html_url'] for x in result['items']]
  dump(dest,dict(query=q,urls=items))
  print(r['id'],len(items),flush=True)
  time.sleep(2.1)
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:
  for res in [pool.submit(f) for f in [fe,public]]:res.result()
