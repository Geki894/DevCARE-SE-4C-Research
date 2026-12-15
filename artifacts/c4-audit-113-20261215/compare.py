from probe import *
def run_checks():
 for f,h in load('sealed.json').items():assert digest(f)==h,f
 for f,h in load(v1/'frozen.json').items():assert digest(v1/f)==h,f
 sample={x['case']:x['stratum'] for x in read(v1/'audit-selection.csv')}
 assert len(sample)==113 and all(set(sample)=={x['case'] for x in read(v1/('review-'+t+'.csv'))} for t in 'AB')
 truth={x['case']:x for x in read(v1/'reference.csv')};base={x['case']:x for x in read(v1/'inventory.csv')}
 earlier=defaultdict(dict)
 for x in read(v1/'files.csv'):earlier[x['case']][x['path']]=x
 tech=load('locations.json');details=load('diffs.json')
 rows=[];fileissues=[];differences=[]
 for z,x in zip(details,read('predictions.csv'),strict=True):
  k=x['case'];assert z['case']==k
  ref=truth[k];orig=''.join(ref[r] for r in rules)
  assert ref['head']==z['head'] and ref['base']==z['base']
  assert set(earlier[k])==set(z['files'])
  a=x['myers'];b=x['histogram'];histchanged=0;conflicts=0
  for path,f in z['files'].items():
   v=earlier[k][path]
   if path not in tech[k]:continue
   old,new=tech[k][path]
   for j,r in enumerate(rules):
    n0,n1=len(old[j]),len(new[j])
    hits=[sorted([n for n,_,_ in new[j] if any(lo<=n<hi for lo,hi in ranges)]) for ranges in f['lines']]
    histchanged+=hits[0]!=hits[1]
    if (n0,n1,len(hits[0]))!=(int(v[r+'_base']),int(v[r+'_head']),int(v[r+'_on_added'])):
     conflicts+=1;fileissues.append([k,path,r,(n0,n1,hits[0]),[v[r+'_base'],v[r+'_head'],v[r+'_on_added']]])
    if hits[0]!=hits[1] and n1>n0 and bool(hits[0])!=bool(hits[1]):differences.append([k,path,r,hits])
  rows.append(dict(case=k,repo=z['repo'],pr=base[k]['pr'],scope=sample.get(k,'remaining'),role=base[k]['role'],files=x['files'],parse_errors=x['failed'],reference=orig,swc=a,histogram=b,reference_PR=ref['label'],swc_PR='?' if a=='?' else int('1' in a),histogram_PR='?' if b=='?' else int('1' in b),anchor_change=histchanged,count_diff=conflicts))
 assert len(rows)==len(truth)==701
 def report(t):
  return dict(n=len(t),files=sum(int(z['files']) for z in t),errors=sum(int(z['parse_errors']) for z in t),positive=sum(z['swc_PR']==1 for z in t),negative=sum(z['swc_PR']==0 for z in t),agree=sum(str(z['swc_PR'])==z['reference_PR'] for z in t),exact_triplet=sum(z['swc']==z['reference'] for z in t),changed_histogram=sum(z['swc_PR']!=z['histogram_PR'] for z in t),different_bits=sum(z['swc']!=z['histogram'] for z in t),changed_anchors=sum(z['anchor_change']>0 for z in t),file_rule_differences=sum(z['count_diff'] for z in t))
 d={s:report([z for z in rows if z['scope']==s]) for s in ('flag','random','remaining')}
 sub=[z for z in rows if z['case'] in sample];d['audit']=report(sub);d['all']=report(rows)
 save('audit113.csv',sub);save('all701.csv',rows);dump('results.json',d);dump('diff-check.json',dict(fileissues=fileissues,histogram=differences))
 print(d);print('file conflicts',fileissues[:2], 'diff sensitive',differences[:2])
if __name__=='__main__':run_checks()
