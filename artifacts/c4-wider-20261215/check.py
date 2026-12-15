from verify import *
chosen={'curly','no-nested-ternary','object-shorthand'}
def locations(xs):
 return {(q['rule'],q['p'],pt[0]) for q in xs if q['rule'] in chosen for pt in q['loc']}
rows=readcsv('pilot.csv')
use=[r for r in rows if r['trial']=='1']
assert len(use)==len({r['head'] for r in use})
index=defaultdict(list)
for r in rows:
 if r['proxy']!='':index[r['repo'],r['uid']].append(r)
evidence=[];num_diff=0
for r in use:
 i=r['repo'];p=r['pr'];x=second[i][p]
 assert all(r[f]!='' for f in ['A','B','C','D_replay'])
 es=locations(x['hits']);other=locations(x['ind'])
 assert bool(es)==bool(int(r['proxy']))
 num_diff+=int(es!=other)
 for rule,file,line in sorted(es|other):
  evidence.append(dict(repo=i,pr=p,head=r['head'],rule=rule,path=file,line=line,both=int((rule,file,line) in es&other)))
 before={}
 for t in index[i,r['uid']]:
  if t['finished'] and t['finished']<r['opened'] and t['head']!=r['head']:
   before.setdefault(t['head'],int(t['proxy']))
 assert int(r['prior'])==len(before)
 assert abs(float(r['D_replay'])-sum(before.values())/len(before))<1e-7
csvout('locations.csv',evidence)
dump('review-queue.json',dict(distinct_heads=len(use),pr_line_mismatch=num_diff,by_rule=Counter(rule for r in use for rule in r['es'].split('|') if rule),distinct_values={f:len(set(r[f] for r in use)) for f in ['A','B','C','D_replay']}))
print(load('review-queue.json'))
