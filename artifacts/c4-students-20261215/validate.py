from assess import *
import math
def validate():
 sample=readcsv('sample.csv')
 strict=[x for x in sample if x['repo'] in strong and x['single']=='1']
 assert len(strict)==len({x['head'] for x in strict})
 dev={r['uid'] for r in readcsv('../c4-wider-20261215/pilot.csv') if r['repo'].startswith('S')}
 assert not dev.intersection({x['uid'] for x in strict})
 allchecked={};sources={};prior_id={};lookup={}
 for r in strong:
  trace=load(data/(r+'-traces.json'))
  timeline=sorted([x for x in sample if x['repo']==r],key=lambda x:x['opened'])
  observed={};authors=defaultdict(list)
  hist={str(p['number']):p for p in load(data/(r+'-history.json'))}
  par={};times={}
  for l in git(r,'rev-list','--timestamp','--parents','--all').splitlines():
   t,c,*ps=l.split();times[c]=int(t);par[c]=ps
  events={str(x['pr']):x for f in data.glob(r+'-signals-*.json') for x in load(f)}
  for x in timeline:
   p=hist[x['number']];ref=events.get(x['number']);head=x['head'];base=x['base'];start=tm(x['opened'])
   if x['signal']=='' or x['opener_contributed']!='1' or head in observed or not ref or ref['head']!=head or ref['events'] or p['isDraft'] or p['commits']['totalCount']!=1 or par[head]!=[base] or max(times[head],times[base])>start:continue
   prev=[s for s in authors[x['uid']] if s['merged']<x['opened']]
   observed[head]=x;authors[x['uid']].append(x)
   if not prev or x['AB']!='1':continue
   assert x['single']=='1'
   assert int(x['prior_single'])==len(prev) and math.isclose(float(x['D_single']),sum(int(s['signal']) for s in prev)/len(prev))
   assert int(x['C'])==sum(k['createdAt']<x['opened'] and k['uid']==x['uid'] for k in hist.values())
   log=trace[x['number']]
   assert math.isclose(float(x['A']),sum(w/(1+m) for f,w,n,m,bad in log)/sum(w for f,w,n,m,bad in log))
   assert math.isclose(float(x['B']),1-sum(m/n for f,w,n,m,bad in log)/len(log))
   for v in [x]+prev:sources[v['head']]=v
   allchecked[head]=x;prior_id[head]=[s['head'] for s in prev]
 assert set(allchecked)=={x['head'] for x in strict}
 def patch(x):
  # No source or executable from a student repository is run.
  r=x['repo'];p=gitlocal(r,'diff','--no-ext-diff','--no-textconv','--no-color','-M','--raw','--no-abbrev',x['base'],x['head'],'--')
  assert not p.returncode
  lines=[a for a in p.stdout.splitlines() if re.search(rb'\.(?:[cm]?js|jsx|tsx?)$',a,re.I)]
  assert lines
  return hashlib.sha256(b'\n'.join(lines)).hexdigest()
 with ThreadPoolExecutor(4) as pool:hashes=list(pool.map(patch,strict))
 def key(sha):return hashlib.sha256(('review-20261215-'+sha).encode()).hexdigest()[:15]
 def row(x):
  return dict(case=key(x['head']),repo=projects[x['repo']],base=x['base'],head=x['head'],curly='',no_nested_ternary='',object_shorthand='',file_lines='',coverage='',decision='',time_utc='')
 for tag in ['A','B']:
  csvout('blind-'+tag+'.csv',[row(x) for x in sorted(sources.values(),key=lambda x:hashlib.sha256((tag+x['head']).encode()).hexdigest())])
 dump('history-keys.json',{key(k):[key(v) for v in a] for k,a in prior_id.items()})
 csvout('strict.csv',strict)
 result=dict(n=len(strict),distinct_changes=len(set(hashes)),for_review=len(sources),history_only=len(sources)-len(strict),distinct_by_variant={i:len({x[i] for x in strict}) for i in ['A','B','C','D_single']},groups_with_both=sum(len({s['signal'] for s in strict if s['repo']==r})==2 for r in strong))
 dump('verification.json',result);print(result)
if __name__=='__main__':validate()
