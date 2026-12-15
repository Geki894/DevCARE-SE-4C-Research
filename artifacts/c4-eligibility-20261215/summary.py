from inventory import *
from collections import Counter
data=Path('data')
rows=[];stats=[]
reviews={(p.name[:3],n):r for p in data.glob('*-comments-*') for n,r in load(p).items()}
follow={(p.name[:3],n):r for p in data.glob('*-follow-*') for n,r in load(p).items()}
assert len(reviews)==410
assert all((not (r['hits'] or r['more'])) or key in follow for key,r in reviews.items())
gold=readcsv('accepted-labels.csv')
def accepted(s):
 return s['label'] in ('CLEAN','VIOLATION') and all(s[k] for k in ('source','profile','base','head','ready','known_at','uid')) and s['full_scope']=='1'
for i in repos:
 hist={str(x['number']):x for x in load(data/(i+'-history.json'))}
 dif={x['pr']:x for x in readcsv('diffs.csv') if x['repo']==i}
 marks=[r for r in readcsv('markers.csv') if r['repo']==i]
 ds={k[1:]:v for p in data.glob(i+'-pr-*') for k,v in load(p).items() if v}
 act=load(data/(i+'-runs.json'))
 branches=load(data/(i+'-branch-index.json')) if act['rows'] else {}
 group=[]
 for m in marks:
  n=m['pr'];h=hist.get(n,{})
  ok=h.get('merge')==m['merge']; final=ok and h['headRefOid']==m['head_parent']
  d=ds.get(n,{});who=h.get('type') if ok else 'NA'
  human=final and who=='User' and bool(h.get('uid'))
  js=human and int(dif[n]['js_head'])>0;ex=human and int(dif[n]['js_existing'])>0
  prior=sum(p['createdAt']<h['createdAt'] and p['uid']==h['uid'] for p in hist.values()) if human else ''
  old=sum(p['mergedAt']!=None and p['mergedAt']<h['createdAt'] and p['uid']==h['uid'] for p in hist.values()) if human else ''
  commits=[x['commit'] for x in d.get('commitsHead',{}).get('nodes',[]) if x['commit']['oid']==m['head_parent']]
  checks=[c['name'] for v in commits for su in v['checkSuites']['nodes'] for c in su['checkRuns']['nodes']]
  context=[c['context'] for v in commits for c in (v['status'] or {}).get('contexts',[])]
  linked=[r for r in act['rows'] if r['head_sha']==m['head_parent'] or int(n) in [z[0] for z in r['pr']] or branches.get(str(r['id']))==[int(n)]]
  lint=[v for v in checks+context+[r['name'] for r in linked] if re.search('lint|sonar|reviewdog|checkstyle|qodana|biome|codacy',v,re.I)]
  review=follow.get((i,n),reviews.get((i,n),{}))
  if human:assert (i,n) in reviews
  labels=[s for s in gold if s['repo']==i and s['pr']==n and accepted(s)]
  tag=labels[0] if len(labels)==1 else {}
  older=[s for s in gold if tag and s['repo']==i and s['uid']==h.get('uid') and s['profile']==tag['profile'] and s['known_at']<tag['ready'] and accepted(s)]
  row=m|dict(match=int(ok),head_match=int(final),base_matches_parent=int(ok and h['baseRefOid']==m['base_parent']),actor=who or 'Unknown',uid=h.get('uid','') if ok else '',opened=h.get('createdAt','') if ok else '',js_head=dif[n]['js_head'],js_existing=dif[n]['js_existing'],human_js=int(js),human_existing=int(ex),prior_opened=prior,prior_merged=old,check_count=len(checks),run_count=len(linked),checks='|'.join(sorted(set(checks+context))),lint_check='|'.join(sorted(set(lint))),review_items=review.get('checked',''),lint_mention=int(bool(review.get('hits'))),commit_linked=review.get('linked',0),possible_result=review.get('explicit',0),review_head_proven='YES' if tag else 'NO',ground_truth=tag.get('label','UNKNOWN'),prior_gold=len(older),eligible=int(bool(ex and tag and older and tag.get('history_verified')=='1')),blocker=('PR_NOT_FOUND' if not h else 'MERGE_MISMATCH' if not ok else 'BOT' if who=='Bot' else 'AUTHOR_UNKNOWN' if not human else 'NO_JS_TS_HEAD' if not js else 'NEW_FILES_ONLY' if not ex else 'NO_INDEPENDENT_LABEL'))
  group.append(row)
 for r in group:
  r['prior_in_pool']=sum(s['human_existing'] and s['uid']==r['uid'] and hist[s['pr']]['mergedAt']<r['opened'] for s in group) if r['human_existing'] else 0
 rows+=group
def metrics(i,g):
 return dict(repo=i,markers=len(g),verified=sum(r['match'] for r in g),user=sum(r['actor']=='User' for r in g),bots=sum(r['actor']=='Bot' for r in g),unknown=sum(r['actor']=='Unknown' for r in g),human_js=sum(r['human_js'] for r in g),human_existing=sum(r['human_existing'] for r in g),prior_pr=sum(r['human_existing'] and r['prior_opened']>0 for r in g),prior_merged_in_pool=sum(r['prior_in_pool']>0 for r in g),lint_checks=sum(bool(r['lint_check']) for r in g),user_lint=sum(bool(r['lint_check']) and r['actor']=='User' for r in g),confirmed_ground_truth=sum(r['ground_truth']!='UNKNOWN' for r in g),eligible=sum(r['eligible'] for r in g))
stats=[metrics(i,[r for r in rows if r['repo']==i]) for i in repos]+[metrics('TOTAL',rows)]
print(*stats,sep='\n')
print(Counter(r['blocker'] for r in rows),sum(r['base_matches_parent'] for r in rows))
csvout('pr-audit.csv',rows);csvout('repository-summary.csv',stats)
print('different repos with repeat authors',Counter(r['repo'] for r in rows if r['prior_in_pool']))
print('active groups',len(set((r['repo'],r['uid']) for r in rows if r['prior_in_pool'])))

