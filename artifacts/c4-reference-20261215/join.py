from common import *
from datetime import datetime
from urllib.parse import quote
def run():
 for f,d in load('frozen.json').items():assert sha(Path(f).read_bytes())==d
 labels={x['case']:x for x in read('reference.csv')}
 byhead={x['head']:x for x in read(root/'sample.csv') if x['head'] in {v['head'] for v in labels.values()}}
 hist=load(root/'history-keys.json');assert len(hist)==629
 meta={k:byhead[v['head']] for k,v in labels.items()}
 rows=[];prior=[];matches=0;id_rows=[]
 for k,x in labels.items():
  row=meta[k]
  assert row['base']==x['base'] and row['signal'] in ('0','1')
  matches+=int(row['signal']==x['label'])
  role='EVAL' if k in hist else 'HISTORY_ONLY'
  item=dict(case=k,repo=x['repo'],pr=row['number'],role=role,head=x['head'],label=int(x['label']),evidence_files=int(x['files']),rule_ids='|'.join(r for r in rules if x[r]=='1'),review='PENDING')
  id_rows.append(item)
  if k not in hist:continue
  prev=hist[k]
  assert prev and len(prev)==len(set(prev)) and k not in prev and len(prev)==int(row['prior_single']) and row['single']=='1'
  for p in prev:
   s=meta[p];assert s['repo']==row['repo'] and s['uid']==row['uid'] and datetime.fromisoformat(s['merged'])<datetime.fromisoformat(row['opened'])
   prior.append(dict(case=k,opened=row['opened'],past_case=p,past_merged=s['merged'],past_label=labels[p]['label']))
  n=sum(int(labels[p]['label']) for p in prev)
  rows.append(dict(**item,prior_prs=len(prev),prior_positive=n,D_reference_replay=n/len(prev)))
 assert len(rows)==629 and set(labels)==set(hist)|{p['past_case'] for p in prior}
 save('inventory.csv',id_rows);save('D-replay.csv',rows);save('links.csv',prior)
 # Small, finite population diagnostic: check every flagged record and an SRS among the rest.
 flagged={k for k,x in labels.items() if x['manual_flags']}
 pool=sorted(set(labels)-flagged);N=len(pool);bad=math.ceil(0.05*N)
 miss=lambda n:math.comb(N-bad,n)/math.comb(N,n)
 n=next(i for i in range(N+1) if miss(i)<=0.05)
 seed=load('lock.json')['inputs.csv']
 order=lambda k:sha((seed+'|audit-v1|'+k).encode())
 random=set(sorted(pool,key=order)[:n])
 save('audit-selection.csv',[dict(case=k,stratum='flag' if k in flagged else 'random') for k in sorted(flagged|random)])
 for tag in 'AB':
  queue=[]
  for k in sorted(labels,key=lambda v:(v not in flagged|random,sha((tag+'|order-v1|'+v).encode()))):
   x=labels[k]
   queue.append(dict(case=k,repo=x['repo'],base=x['base'],head=x['head'],diff='https://github.com/'+x['repo']+'/compare/'+x['base']+'...'+x['head'],curly='',no_nested_ternary='',object_shorthand='',evidence='',coverage='',decision='',reviewed_utc=''))
  save('review-'+tag+'.csv',queue[:len(flagged|random)])
  save('full-'+tag+'.csv',queue)
 detail=dict(eval_labels=Counter(x['label'] for x in rows),history_labels=Counter(x['label'] for x in id_rows if x['role']=='HISTORY_ONLY'),hist_links=len(prior),same_as_screen=matches,flags=len(flagged),other=N,other_bad_threshold=bad,random_audit=n,review_each=n+len(flagged),p_miss=miss(n),p_previous=miss(n-1),seed=seed,teams=len({x['repo'] for x in rows}),D_changed=sum(abs(float(meta[x['case']]['D_single'])-x['D_reference_replay'])>1e-10 for x in rows))
 write('summary.json',detail);print(detail)
if __name__=='__main__':run()
