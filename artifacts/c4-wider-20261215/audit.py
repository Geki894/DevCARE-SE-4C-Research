from readpairs import *
import datetime as dt
from collections import defaultdict, Counter
from functools import lru_cache
ids=['R02','R04','R05','R06','R07','S01','S02']
usr={r['pr']:r for r in readcsv(prior/'be-pairs.csv')}
sel=['curly','eqeqeq','@typescript-eslint/no-explicit-any','@typescript-eslint/no-non-null-assertion']
def records(i,ext=''):
 a=[json.loads(l) for l in Path(i+ext+'.jsonl').read_text(encoding='utf8').splitlines()]
 d={x['pr']:x for x in a}
 assert len(d)==len(a)
 return d
def history(i):
 if i=='S02':return load(prior/'data/S02-history.json')
 return load(old/'data'/(i+'-history.json'))
class RepoHistory:
 def __init__(self,i):
  self.i=i
  self.hist=history(i)
  self.info={str(x['number']):x for x in self.hist}
  self.users=load('data/fe-ids.json') if i=='S02' else {sha:uid for f in (old/'data').glob(i+'-ids-*.json') for sha,uid in load(f).items()}
  tip={'S01':'f1b1845a','S02':'038154bd'}.get(i,load(old/'tips.json').get(i,{}).get('tip'))
  self.parents={};self.timestamps={}
  for l in git(i,'rev-list','--timestamp','--parents',tip).splitlines():
   time,h,*ps=l.split();self.parents[h]=ps;self.timestamps[h]=int(time)
  assert self.users.keys()>=self.parents.keys()
  self.files=defaultdict(set)
  for l in git(i,'-c','core.quotePath=false','log','--no-merges','--no-renames','--name-only','--format=@@%H',tip).splitlines():
   if l.startswith('@@') and len(l)==42:sha=l[2:]
   elif l:self.files[l].add(sha)
 @lru_cache(600)
 def reachable(self,base):
  seen=set();todo=[base]
  while todo:
   c=todo.pop()
   if c not in seen:
    seen.add(c);todo.extend(self.parents[c])
  return seen
 def sample(self,t,paths):
  i=self.i;pr=t['pr'];p=self.info[pr];u=p['uid']
  start=p['createdAt'] if i!='S01' else usr[pr]['when']
  finish=p['mergedAt'] if i!='S01' else usr[pr]['completed']
  a=t['base'];meta=dict(repo=i,pr=pr,uid=u,opened=start,finished=finish,base=a,head=t['head'])
  assert (i=='S01' and t['head']==usr[pr]['head'] and u==usr[pr]['uid']) or (i!='S01' and t['head']==p['headRefOid'])
  earlier=sum(r['uid']==u and r['createdAt']<start and r['number']!=int(pr) for r in self.hist)
  log=[]
  cutoff=dt.datetime.fromisoformat(start.replace('Z','+00:00')).timestamp()
  for _,status,path,w,_ in paths:
   if status=='ADDED':continue
   seen=self.files[path]&self.reachable(a)
   n=len(seen);own=sum(self.users[x]==u for x in seen)
   missing=sum(not self.users[x] for x in seen)
   post=sum(self.timestamps[x]>=cutoff for x in seen)
   log.append([path,w,n,own,missing,post])
  ok=bool(log and u and all(n>0 and m==0 and post==0 for _,w,n,own,m,post in log))
  A=sum(w/(1+own) for _,w,n,own,m,t in log)/sum(w for _,w,n,own,m,t in log) if ok else ''
  B=1-sum(own/n for _,w,n,own,m,t in log)/len(log) if ok else ''
  return dict(**meta,history_ok=int(ok),A=A,B=B,C=earlier),log
def run():
 allrows=[];logs={};counts=Counter();allrules=set()
 for i in ids:
  h=RepoHistory(i);e=records(i);b=records(i,'.ast')
  assert e.keys()==b.keys()
  for pr,x in e.items():
   y=b[pr];assert y['base']==x['base'] and y['head']==x['head']
   assert len(y['trace'])==x['files'] or y['skipped']>0
   for r in {z['rule'] for z in x['hits']}:counts[r]+=1
   row,log=h.sample(y,y['trace'])
   logs[i+'-'+pr]=log
   status=bool(x['files'] and not x['failed'] and not y['failed'] and not x['skipped'] and not y['skipped'])
   def locations(z,scope):
    return {(a['rule'],a['p']) for a in z['hits'] if a['rule'] in scope}
   def ruleids(z):
    return {a['rule'] for a in z['hits'] if a['rule'] in sel}
   m,n=ruleids(x),ruleids(y)
   assert all(f in ('curly','eqeqeq','no-var','no-debugger',*sel[2:]) for f in ruleids(y))
   agree=locations(x,sel)==locations(y,sel)
   app={p for p,_,_,_,test in y['trace'] if not test}
   eq=set(p for r,p in locations(y,sel))&app
   row.update(files=x['files'],skipped=x['skipped']+y['skipped'],parsefail=int(bool(x['failed'] or y['failed'])),directive=x['directive'],es='|'.join(sorted(m)),other='|'.join(sorted(n)),scope_ok=int(status),pair_agreement=int(agree),label=int(bool(m)) if status and agree else '',app=int(bool(eq)) if status and agree and app else '')
   allrows.append(row)
  h.reachable.cache_clear()
 assert len(allrows)==545
 dump('ownership.json',logs)
 rows=sorted(allrows,key=lambda r:r['opened'])
 past=defaultdict(list);heads=set()
 for r in rows:
  k=(r['repo'],r['uid']); eligible=r['label']!='' and r['head'] not in heads
  r['unique']=int(r['head'] not in heads)
  if r['label']!='':heads.add(r['head'])
  vals=[s['label'] for s in past[k] if s['finished'] and s['finished']<r['opened'] and s['head']!=r['head']]
  r['prior']=len(vals);r['D_replay']=sum(vals)/len(vals) if vals else ''
  r['candidate']=int(bool(eligible and vals and r['history_ok']))
  if eligible:past[k].append(r)
 csvout('audit.csv',rows);csvout('es-rules.csv',[dict(rule=r,prs=n) for r,n in counts.most_common()])
 def report(t):
  cand=[r for r in t if r['candidate']]
  def n(s):return sum(bool(r['label']==1) for r in s)
  reviewed=[r for r in t if r['label']!='']
  return dict(total=len(t),full=sum(x['scope_ok'] for x in t),consensus=len(reviewed),positive=n(reviewed),negative=len(reviewed)-n(reviewed),replay=len(cand),replay_pos=n(cand),replay_neg=len(cand)-n(cand),users=len(set(x['uid'] for x in cand)),by_user=sorted(Counter(x['uid'] for x in cand).values(),reverse=True))
 res={i:report([r for r in rows if r['repo']==i]) for i in ids}
 res['all']=report(rows)
 print(json.dumps(res,indent=1));dump('profile.json',res)
if __name__=='__main__':run()
