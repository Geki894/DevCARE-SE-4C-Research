from getdata import *
from functools import lru_cache
from datetime import datetime
refs={'F04':3,'F06':508,'F08':316,'F09':3,'F10':2,'F12':6,'F13':103,'F14':392,'F21':228,'F28':607,'F31':84,'F32':3,'W01':5,'W05':5}
strong=set(projects)-{'F10','F31'}
def tm(s):return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def eligible_path(p):
 return not re.search(r'(^|/)(\.next|\.vite|node_modules|dist|vendor|coverage|generated|build|out|\.nuxt|storybook-static|\.cache|\.output|__fixtures__|fixtures|\.turbo)(/|$)|(?:\.min\.js|\.d\.ts|\.generated\.[^.]+)$',p,re.I)
def study(r):
 hist=load(data/(r+'-history.json'));pr={str(x['number']):x for x in hist}
 uid=load(data/(r+'-ids.json'))|load(data/(r+'-extra.json'))
 signals={str(x['pr']):x for f in data.glob(r+'-signals-*.json') for x in load(f)}
 par={};t={}
 for line in git(r,'rev-list','--timestamp','--parents','--all').splitlines():
  time,oid,*ps=line.split();par[oid]=ps;t[oid]=int(time)
 files=defaultdict(set)
 for l in git(r,'-c','core.quotePath=false','log','--no-merges','--all','--no-renames','--name-only','--format=@@%H').splitlines():
  if l.startswith('@@') and len(l)==42:c=l[2:]
  elif l:files[l].add(c)
 @lru_cache(550)
 def prior(c):
  todo=[c];seen=set()
  while todo:
   s=todo.pop()
   if s not in seen:seen.add(s);todo.extend(par[s])
  return seen
 rows=[];traces={}
 scanned=[json.loads(l) for l in Path(r+'.scan.jsonl').read_text(encoding='utf8').splitlines()]
 assert len(scanned)==len(set(x['pr'] for x in scanned))
 for x in scanned:
  k=x['pr'];p=pr[k];user=x['uid'];base=x['base'];head=x['head'];before=prior(base);cutoff=tm(p['createdAt'])
  assert p['headRefOid']==head and p['uid']==user
  changes=prior(head)-before;authors={uid.get(c) for c in changes if len(par[c])<2}
  own=user in authors
  signal=signals.get(k)
  if signal and signal['head']!=head:signal=None
  scope={q[3] for q in x['trace'] if eligible_path(q[3])}
  loc=lambda key:{(v['rule'],v['p'],n) for v in x[key] if v['p'] in scope for n,_ in v['loc']}
  e,b=loc('hits'),loc('ind')
  ok=bool(scope and not x['skipped'] and not set(x['failed'])&scope and e==b)
  label=int(bool(e)) if ok else ''
  trace=[]
  for file,status,w,path in x['trace']:
   if path not in scope or status=='ADDED':continue
   seen=before&files[file]
   trace.append([file,w,len(seen),sum(uid.get(c)==user for c in seen),sum(not uid.get(c) or t[c]>=cutoff for c in seen)])
  traces[k]=trace
  ab=bool(trace and all(n and not z for f,w,n,m,z in trace))
  a=sum(w/(1+m) for f,w,n,m,z in trace)/sum(w for f,w,n,m,z in trace) if ab else ''
  bval=1-sum(m/n for f,w,n,m,z in trace)/len(trace) if ab else ''
  c=sum(q['uid']==user and q['createdAt']<p['createdAt'] for q in hist)
  stable=bool(signal and not signal['events'] and not p['isDraft'] and p['commits']['totalCount']==1 and len(changes)==1 and len(par[head])==1 and t[head]<=cutoff and t[base]<=cutoff)
  rows.append(dict(repo=r,number=k,uid=user,opened=p['createdAt'],merged=p['mergedAt'],base=base,head=head,basebranch=p['baseRefName'],scope=len(scope),skipped=x['skipped'],errors=len(set(x['failed'])&scope),agree=int(e==b),rules='|'.join(sorted(set(v[0] for v in e))),signal=label,AB=int(ab),A=a,B=bval,C=c,opener_contributed=int(own),single=int(stable),head_before_open=int(t[head]<=cutoff),no_later_changes=int(all(t[s]<=cutoff for s in changes)),events_checked=int(bool(signal)),no_events=int(bool(signal and not signal['events'])),directives=x['directive']))
 rows.sort(key=lambda x:x['opened']);dump(data/(r+'-traces.json'),traces)
 for mode in ['general','author','early','single']:
  seen=set();past=defaultdict(list)
  for row in rows:
   valid=row['signal']!='' and row['head'] not in seen
   if mode!='general':valid=valid and row['opener_contributed']
   if mode=='early':valid=valid and row['no_later_changes'] and row['no_events']
   if mode=='single':valid=valid and row['single']
   histlabels=[x['signal'] for x in past[row['uid']] if x['merged']<row['opened']]
   row['prior_'+mode]=len(histlabels)
   row['D_'+mode]=sum(histlabels)/len(histlabels) if histlabels else ''
   row[mode]=int(bool(valid and row['AB'] and histlabels))
   if valid:seen.add(row['head']);past[row['uid']].append(row)
 prior.cache_clear();return rows
def stat(rows,mode):
 obs=[x for x in rows if x[mode]]
 repos=set(x['repo'] for x in obs)
 users=set(x['uid'] for x in obs)
 return dict(n=len(obs),pos=sum(x['signal'] for x in obs),neg=sum(1-x['signal'] for x in obs),repos=len(repos),both=sum(len({x['signal'] for x in obs if x['repo']==i})==2 for i in repos),users=len(users),usersboth=sum(len({x['signal'] for x in obs if x['uid']==i})==2 for i in users),heads=len({x['head'] for x in obs}),rule_prs=Counter(z for x in obs for z in x['rules'].split('|') if z))
def main():
 rows=[];cohorts=[];opened={};signalrows=[]
 ours=set(x['uid'] for x in readcsv('../c4-wider-20261215/pilot.csv') if x['repo'].startswith('S'))
 for r,repo in projects.items():
  h=load(data/(r+'-history.json'));p=load(data/(r+'-proof.json'))
  m=[x for x in h if x['mergedAt'] and x['type']=='User'];u=set(x['uid'] for x in m)
  opened[r]=u
  rec=study(r);rows.extend(rec)
  sig=[x for f in data.glob(r+'-signals-*.json') for x in load(f)]
  signalrows.extend(sig)
  cohorts.append(dict(repo=r,name=repo,readme='https://github.com/'+repo+'/blob/'+p['tip']+'/README.md#L'+str(refs[r]),primary=int(r in strong),PR=len(h),mergedUser=len(m),authors=len(u),same_as_DevCARE=len(u&ours),checked=len(sig),review_items=sum(x['checked'] for x in sig),mentions=sum(bool(x['codes']) for x in sig),scanned=len(rec),JS_TS=sum(bool(x['scope']) for x in rec),matched=sum(x['signal']!='' for x in rec),**{k:v for k,v in stat(rec,'author').items() if k in ('n','pos','neg','users','usersboth')},early=stat(rec,'early')['n'],single=stat(rec,'single')['n']))
 csvout('cohorts.csv',cohorts);csvout('sample.csv',rows)
 primary=[x for x in rows if x['repo'] in strong]
 res=dict(shared_between_groups=sum(len(opened[i]&opened[j]) for i in projects for j in projects if i<j),shared_with_devcare=sum(len(u&ours) for u in opened.values()),evidence_checked=len(signalrows),code_mentions=Counter(c for x in signalrows for c in x['codes']),reviews_truncated=sum(x['truncated'] for x in signalrows))
 for mode in ['general','author','early','single']:
  res[mode]=stat(primary,mode);res[mode+'_extended']=stat(rows,mode)
 res['primary_counts']={k:sum(x[k] for x in cohorts if x['primary']) for k in ['PR','mergedUser','authors','checked','review_items','mentions','scanned','JS_TS','matched']}
 dump('summary.json',res);print(json.dumps(res,ensure_ascii=True))
if __name__=='__main__':main()
