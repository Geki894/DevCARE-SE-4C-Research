from inventory import *
from collections import Counter,defaultdict
from functools import lru_cache
import math
folders['S01']=Path('../../DevCare-BE')
data=Path('data')
class History:
 def __init__(self,i):
  self.i=i;self.u={k:v for f in data.glob(i+'-ids-*') for k,v in load(f).items()}
  tip='f1b1845a' if i=='S01' else load('tips.json')[i]['tip']
  self.parents={l.split()[0]:l.split()[1:] for l in git(i,'rev-list','--parents',tip).splitlines()}
  assert set(self.parents)==set(self.u)
  self.files=defaultdict(set)
  for l in git(i,'-c','core.quotePath=false','log','--no-merges','--no-renames','--name-only','--format=@@%H',tip).splitlines():
   if l.startswith('@@') and len(l)==42:sha=l[2:]
   elif l:self.files[l].add(sha)
 @lru_cache(maxsize=500)
 def reachable(self,base):
  seen=set();todo=[base]
  while todo:
   c=todo.pop()
   if c not in seen:
    seen.add(c);todo.extend(self.parents[c])
  return seen
 def calc(self,base,files,uid):
  out=dict(existing=len(files),resolved=0,unmatched_author_commits=0,A='',B='',trace=[])
  if base not in self.parents or not uid or not files:return out
  for path,weight in files:
   touched=self.files[path]&self.reachable(base)
   n=len(touched);t=sum(self.u[c]==uid for c in touched);unknown=sum(not self.u[c] for c in touched)
   out['trace'].append([path,t,n,weight,unknown])
   out['unmatched_author_commits']+=unknown
   out['resolved']+=int(n>0 and unknown==0)
  if out['resolved']==len(files):
   out['A']=round(sum(w/(1+t) for p,t,n,w,z in out['trace'])/sum(w for p,t,n,w,z in out['trace']),6)
   out['B']=round(1-sum(t/n for p,t,n,w,z in out['trace'])/len(files),6)
  return out
def old():
 maps=load('old-paths.json');rows=[];m=readcsv('pr-audit.csv')
 for i in ['R02','R04','R05','R06','R07']:
  h=History(i)
  for r in m:
   if r['repo']!=i or not int(r['human_existing']):continue
   files=maps[i+'-'+r['pr']]
   sig=h.calc(r['base_parent'],files,r['uid']);sig.pop('trace')
   rows.append(dict(repo=i,pr=r['pr'],uid=r['uid'],**sig,C=r['prior_opened'],prior_within_pool=r['prior_in_pool'],D='',GT='UNKNOWN'))
 csvout('offline-abc.csv',rows)
 print('merge-time reconstruction',len(rows),Counter(r['repo'] for r in rows if r['A']!=''),sum(r['A']!='' and int(r['prior_within_pool'])>0 for r in rows))
def pilot():
 history=History('S01')
 times=load(data/'S01-completed.json')
 hist=load(data/'S01-history.json')
 rows=[];explain={}
 for r in sorted(readcsv('S01-first-observed.csv'),key=lambda r:r['when']):
  run=r['run'];job=load(data/('S01-job-'+run+'.json'))
  lint=next((s['state'] for j in job for s in j['steps'] if s['step']=='Run npm run lint'),'not_found')
  path=data/('S01-lint-'+run+'.json')
  d=load(path) if path.exists() else {}
  c=data/('S01-pair-'+run+'.json')
  c=load(c) if c.exists() else {}
  parents=c.get('parents',[])
  valid=bool(d.get('v')==2 and d['pr_ref']==r['pr'] and len(parents)==2 and parents[1]==r['sha'] and c['complete'] and r['kind']=='User' and int(r['delay_s'])<=60 and d['eslint'])
  err=[x for x in d.get('diagnostics',[]) if x['level']=='error']
  status=('PASS' if lint=='success' else 'NOT_RUN' if lint!='failure' else 'ESLINT_CHANGED_LINE' if c.get('matched') else 'ESLINT_UNMAPPED' if err else 'AFTER_ESLINT' if d.get('architecture') else 'EXIT_134' if r['pr'] in ['217','223'] else 'UNRESOLVED')
  files=[(name,max(1,w)) for name,s,w in c.get('files',[]) if s in ('modified','renamed')]
  base=parents[0] if valid else ''
  sig=history.calc(base,files,r['uid']); trace=sig.pop('trace')
  count=sum(p['uid']==r['uid'] and p['createdAt']<r['when'] and p['number']!=int(r['pr']) for p in hist)
  target='' if not (valid and sig['A']!='' and not c['config']) else (1 if status=='ESLINT_CHANGED_LINE' else 0 if status=='PASS' and not err else '')
  prior=[x for x in rows if x['uid']==r['uid'] and x['proxy']!='' and x['completed'] and x['completed']<r['when']]
  D=round(sum(x['proxy'] for x in prior)/len(prior),6) if prior else ''
  sample=int(target!='' and D!='')
  rows.append(dict(**r,completed=times.get(run,''),lint=lint,diagnostic=status,checkout=d.get('checkout',''),verified_pair=int(valid),base=base,config_changed=int(bool(c.get('config'))),errors=len(err),on_added_line=len(c.get('matched',[])),**sig,C=count,prior_ci=len(prior),D_proxy=D,proxy=target,pilot=sample,ground_truth='UNKNOWN'))
  if valid:explain[r['pr']]=dict(job=d['job'],rule_hits=c['matched'],file_counts=trace,history_prs=[x['pr'] for x in prior])
 csvout('ci-trial.csv',rows);dump('trial-traces.json',explain)
 for key in ['lint','diagnostic','verified_pair','proxy','pilot']: print(key,Counter(r[key] for r in rows))
 sample=[r for r in rows if r['pilot']]
 print('sample users',Counter(x['uid'] for x in sample),'positive',[(x['pr'],x['uid']) for x in sample if x['proxy']==1])
 print('profiles',Counter(x['uid'] for x in rows if x['proxy']!=''))
 print('direct',[(x['pr'],x['existing'],x['proxy'],x['prior_ci'],x['on_added_line']) for x in rows if x['errors']])
 print('known base',sum(r['verified_pair'] and r['A']!='' for r in rows))
if __name__=='__main__':old();pilot()

