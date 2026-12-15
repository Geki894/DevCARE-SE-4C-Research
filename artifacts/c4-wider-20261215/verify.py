from audit import *
profile=['curly','eqeqeq','no-nested-ternary','object-shorthand']
allrows=readcsv('audit.csv')
second={i:records(i,'.more') for i in ids}
first={i:records(i) for i in ids}
babel={i:records(i,'.ast') for i in ids}
allcounts=Counter()
for i in ids:
 for p,v in second[i].items():
  allcounts.update(set(x['rule'] for x in v['hits']))
csvout('extra-rules.csv',[dict(rule=k,prs=n) for k,n in allcounts.most_common()])
def count(scope,name,save=False,src=False):
 rows=[];past=defaultdict(list);heads=set()
 for r in allrows:
  i,p=r['repo'],r['pr']
  x=second[i][p]
  assert x['base']==r['base'] and x['head']==r['head']
  inc={t[0] for t in babel[i][p]['trace'] if not src or not t[4]}
  assert len(babel[i][p]['trace'])==x['files']
  def loc(l):
   return {(t['rule'],t['p']) for t in l if t['rule'] in scope and t['p'] in inc}
  el,bl=loc(x['hits']),loc(x['ind'])
  report=bool(inc and not x['failed'] and not x['skipped'])
  label=int(bool(el)) if report and el==bl else ''
  k=i,r['uid']
  prev=[q for q in past[k] if q['finished'] and q['finished']<r['opened'] and q['head']!=r['head']]
  ok=label!='' and r['head'] not in heads
  candidate=int(bool(ok and prev and r['history_ok']=='1'))
  case={a:r[a] for a in ['repo','pr','uid','opened','finished','base','head','A','B','C','history_ok']}
  case.update(scanned=int(report),es='|'.join(sorted({a for a,b in el})),ind='|'.join(sorted({a for a,b in bl})),agreement=int(el==bl),proxy=label,prior=len(prev),D_replay=sum(q['proxy'] for q in prev)/len(prev) if prev else '',trial=candidate)
  if ok:
   heads.add(r['head']);past[k].append(case)
  rows.append(case)
 if save:csvout(name+'.csv',rows)
 def sub(rows):
  valid=[r for r in rows if r['proxy']!='']
  cohort=[r for r in rows if r['trial']]
  people={r['uid'] for r in cohort}
  sr=[r for r in cohort if r['repo'].startswith('S')]
  users=set(r['uid'] for r in sr)
  both=len([u for u in people if len({r['proxy'] for r in cohort if r['uid']==u})==2])
  return dict(n=len(rows),complete=sum(x['scanned'] for x in rows),consensus=len(valid),pos=sum(r['proxy'] for r in valid),neg=sum(1-r['proxy'] for r in valid),trial=len(cohort),trialPos=sum(r['proxy'] for r in cohort),trialNeg=sum(1-r['proxy'] for r in cohort),users=len(people),usersBoth=both,own=len(sr),ownPos=sum(r['proxy'] for r in sr),ownUsers=len(users))
 totals=sub(rows)
 if save:
  d={i:sub([r for r in rows if r['repo']==i]) for i in ids}
  d['all']=totals;d['external']=sub([r for r in rows if r['repo'].startswith('R')])
  dump(name+'.json',d)
 return dict(scope=name,**totals)
if __name__=='__main__':
 r=[count([k],k) for k in profile+['no-plusplus','no-unneeded-ternary']]
 r.extend([count(profile[:3],'control'),count(profile,'common',True),count(profile,'non_test_only_labels',False,True)])
 pilot=['curly','no-nested-ternary','object-shorthand']
 r.extend([count(pilot,'pilot',True),count(pilot,'pilot_non_test_only_labels',False,True)])
 csvout('comparisons.csv',r)
 for x in r:print(x['scope'],x['n'],x['consensus'],x['pos'],x['trial'],x['trialPos'],x['trialNeg'],x['ownPos'],x['usersBoth'])
