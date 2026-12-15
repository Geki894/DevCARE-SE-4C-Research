from crosscheck import *
def index(path):
 rows=[json.loads(l) for l in path.read_text(encoding='utf8').splitlines()]
 d={r['pr']:r for r in rows}
 assert len(d)==len(rows)
 return d
def main():
 cases=[];by=Counter();count=Counter()
 signed=readcsv(old/'accepted-labels.csv')+readcsv('supplement-labels.csv')
 assert not signed,'If accepted labels are added, check identity, SHA, time and coverage before computing eligibility'
 links={r['pr']:r for r in readcsv('be-pairs.csv')}
 for f in sorted(Path('.').glob('???'+'.jsonl')):
  id=f.stem
  e=index(f); t=index(Path(id+'-typed.jsonl'))
  assert set(e)==set(t),id
  for pr,row in e.items():
   y=t[pr]
   assert all(row.get(k)==y.get(k) for k in ['base','head','files','uid','missing','skipped'])
   group='paper' if id.startswith('R') else 'FE' if id=='S02' else 'BE-aligned' if links[pr]['aligned']=='1' else 'BE-other'
   if id=='S01':assert row['head']==links[pr]['head'] and row['base']==links[pr]['base']
   hits=row['hits']+y['hits']
   for hit in hits:count[hit[0]]+=1
   by.update(set(x[0] for x in hits))
   cases.append(dict(repo=id,pr=pr,group=group,base=row['base'],head=row['head'],abc=row['abc'],missing=int(row.get('missing',False)),files=row['files'],skipped=row['skipped'],eslint=row.get('status','NA'),typed=y.get('status','NA'),unresolved_imports=y.get('imports',''),candidates=len(hits),ids='|'.join(sorted(set(h[0] for h in hits)))))
 assert len(cases)==410+175+165 and len({(c['repo'],c['pr']) for c in cases})==len(cases)
 csvout('screen.csv',cases)
 csvout('rules.csv',[dict(id=i,rule=r,findings=count[i],prs=by[i]) for r,i in rules.items()])
 def calc(rows):
  s=[x for x in rows if x['files']]
  both=[x for x in s if x['eslint']==x['typed']=='COMPLETE']
  return dict(rows=len(rows),unavailable=sum(x['missing'] for x in rows),scanned=len(s),distinct_heads=len(set(x['head'] for x in s)),both_complete=len(both),both_complete_zero_missing_imports=sum(x['unresolved_imports']==0 for x in both),abc_prior_study=sum(x['abc']==1 for x in s) if any(x['abc']!='NA' for x in rows) else None,prs_with_candidate=sum(bool(x['candidates']) for x in s),findings=sum(x['candidates'] for x in s))
 res={group:calc([r for r in cases if r['group']==group]) for group in sorted(set(r['group'] for r in cases))}
 res['main']=calc([r for r in cases if r['group']!='BE-other'])
 res['all']=calc(cases)
 public=readcsv('public.csv');anchored=readcsv('anchored.csv')
 assert set(x['url'] for x in public if int(x['head']))==set(x['url'] for x in anchored)
 res['public']=dict(distinct=len(set(x['url'] for x in public)),literal=len(set(x['url'] for x in public if int(x['literal']))),anchored=len(anchored),with_prior_in_sample=sum(int(x['prior_in_sample'])>0 for x in anchored))
 res['accepted_label_records']=len(signed)
 res['original_merges']=len(readcsv(old/'pr-audit.csv'))
 res['old_ABC']=sum(bool(x['A'] and x['B'] and x['C']) for x in readcsv(old/'offline-abc.csv'))
 res['be_aligned_abc_prior']=sum(x['aligned']=='1' and x['abc']=='1' and int(x['older_in_pool'])>0 for x in links.values())
 dump('summary.json',res);print(json.dumps(res,indent=1))
if __name__=='__main__':main()
