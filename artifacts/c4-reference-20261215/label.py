from common import *
def added(h,spans):
 return any(y<=h[1]<y+k for _,_,y,k in spans)
def measure(b,h,spans):
 anchors=[v for v in h if added(v,spans)]
 return int(len(h)>len(b) and bool(anchors)),anchors
def check_measure():
 a=[0,1,3,1,'a'];b=[0,2,4,2,'b'];s=[[1,1,2,1]]
 vals=[([],[],0),([],[b],1),([a],[a],0),([a],[b],0),([a],[],0),([],[a],0),([a],[a,b],1)]
 for before,after,n in vals:assert measure(before,after,s)[0]==n
def lines(b):
 return b.split(b'\n')[:-1]+([] if b.endswith(b'\n') else [b.rsplit(b'\n',1)[-1]]) if b else []
def validate_hunks(old,new,spans):
 i=j=0;pre=lines(old);post=lines(new)
 for a,n,b,m in spans:
  start=a-1 if n else a;end=b-1 if m else b
  assert start>=i and end>=j and pre[i:start]==post[j:end]
  i=start+n;j=end+m
 assert pre[i:]==post[j:] and i<=len(pre) and j<=len(post)
def key(f,side):return Path(f['path']).suffix.lower()+':'+f[side]
def build():
 for f,sig in load('lock.json').items():assert sha(Path(f).read_bytes())==sig
 check_measure()
 comp,ox,trees=[load(f+'.json') for f in ['compiler','oxc','tree']]
 assert set(comp)==set(ox)==set(trees)
 assert all('hits' in comp[k] and 'hits' in ox[k] and sorted(comp[k]['hits'])==sorted(ox[k]['hits']) for k in comp)
 assert all('errors' in trees[k] or sorted(trees[k]['hits'])==sorted(comp[k]['hits']) for k in comp)
 idx=load('index.json')
 assert [{k:x[k] for k in manifest()[0]} for x in idx]==manifest()
 cases=[];files=[];evidence=[];flags=[];g=Blobs();used=set()
 for x in idx:
  r=x['folder'];case=x['case'];label=[0]*3;treeOK=True;notes=set()
  assert x['files']
  for f in x['files']:
   a=key(f,'left');z=key(f,'right');used.update((a,z))
   pre=g.get(r,f['left']);post=g.get(r,f['right'])
   validate_hunks(pre,post,f['spans'])
   third=int('hits' in trees[a] and 'hits' in trees[z]);treeOK=treeOK and third
   record=dict(case=case,path=f['path'],kind=f['kind'],base_path=f['previous'],base_blob=f['left'],head_blob=f['right'],added_ranges='|'.join(str(l)+'+'+str(n) for _,_,l,n in f['spans'] if n),tree_ok=third)
   for i,rule in enumerate(rules):
    before=[t for t in comp[a]['hits'] if t[0]==i]
    after=[t for t in comp[z]['hits'] if t[0]==i]
    matched,hits=measure(before,after,f['spans'])
    # Compute the second implementation via set of added line numbers and independent counts.
    added_lines={j for _,_,first,n in f['spans'] for j in range(first,first+n)}
    check=lambda v:Counter(t[0] for t in ox[v]['hits'])[i]
    verdict=check(z)>check(a) and any(t[0]==i and t[1] in added_lines for t in ox[z]['hits'])
    assert matched==verdict
    if matched:label[i]=1
    record[rule+'_base']=len(before);record[rule+'_head']=len(after)
    record[rule+'_on_added']=len(hits);record[rule]=matched
    # Advisory evidence only. No inferred causal matching from text hashes.
    prev=Counter(t[4] for t in before);now=Counter(t[4] for t in after)
    reasons=[]
    if hits and not matched and any(now[t[4]]>prev[t[4]] for t in hits):reasons.append('possible_replacement')
    if len(after)>len(before) and not hits:reasons.append('possible_indirect')
    if matched and all(prev[t[4]]>=now[t[4]] for t in hits):reasons.append('possible_move')
    if reasons:
     flags.append(dict(case=case,path=f['path'],rule=rule,reason='|'.join(reasons),before=len(before),after=len(after),lines='|'.join(str(t[1]) for t in hits)))
     notes.update(reasons)
    for h in hits:
     evidence.append(dict(case=case,path=f['path'],line=h[1],column=h[2],end_line=h[3],rule=rule,base_count=len(before),head_count=len(after),qualifying_file_rule=matched,source='https://github.com/'+x['repo']+'/blob/'+x['head']+'/'+f['path']+'#L'+str(h[1])))
   files.append(record)
  cases.append(dict(case=case,repo=x['repo'],base=x['base'],head=x['head'],files=len(x['files']),**dict(zip(rules,label)),label=int(any(label)),tree_all=int(treeOK),manual_flags='|'.join(sorted(notes)),source='MACHINE_REFERENCE_V1',human_review='PENDING'))
 g.close()
 assert len(cases)==701 and len(used)==len(comp)
 save('reference.csv',cases);save('files.csv',files);save('anchors.csv',evidence);save('flags.csv',flags,['case','path','rule','reason','before','after','lines'])
 res=dict(prs=len(cases),labels=Counter(x['label'] for x in cases),rule_prs={r:sum(x[r] for x in cases) for r in rules},files=len(files),parser_inputs=len(used),tree_errors=sum('errors' in v for v in trees.values()),tree_complete_prs=sum(x['tree_all'] for x in cases),flagged_prs=sum(bool(x['manual_flags']) for x in cases),flagged_by_label=Counter(x['label'] for x in cases if x['manual_flags']),flagged_files_rules=Counter(x['reason'] for x in flags),anchors=len(evidence),controls=len(load('controls.json')),diff_cases=7)
 write('technical.json',res)
 write('frozen.json',{f:sha(Path(f).read_bytes()) for f in ['PROTOCOL.md','inputs.csv','index.json','compiler.json','tree.json','oxc.json','reference.csv','files.csv','anchors.csv','flags.csv','technical.json','independent.py','oxc.py','oxc.cjs','common.py','reference.cjs','controls.py','label.py']});print(res)
if __name__=='__main__':build()
