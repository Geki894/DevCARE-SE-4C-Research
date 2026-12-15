"""Rebuild de-identified research inputs from sibling archives. Run from this folder."""
from pathlib import Path
from collections import defaultdict, Counter
import sys
ctx=Path('../devcare-c4-context-20261215')
rev=Path('../devcare-reviewer-20261215')
four=Path('../devcare-four-20261215')
ref=Path('../c4-reference-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,save,load,write,sha,root,rules
checks={}
for folder,n in [(ctx,'manifest.json'),(rev,'manifest.json'),(ref,'frozen.json')]:
    for k,h in load(folder/n).items():
        assert sha((folder/k).read_bytes())==h,k
    checks[str(folder/n)]=sha((folder/n).read_bytes())
people={r['head']:r for r in read(root/'sample.csv')}
meta={r['case']:r for r in read(rev/'metadata.csv')}
known={r['case']:r for r in read(ctx/'inputs.csv')}
hist={(r['case'],r['rule']):r for r in read(ctx/'history.csv')}
files=defaultdict(list)
for f in load(rev/'files.json'): files[f['case']].append(f)
branches=Counter()
for f in load(four/'locations.json'): branches[f['case']]+=len(f['locations'][3])
for f in read(ctx/'extra-files.csv'): branches[f['case']]+=int(f['branches'])
rows=[]
for c,r in meta.items():
    p=people[r['head']]
    assert p['repo']==r['repo'] and p['number']==r['pr'] and int(p['single'])==int(c in known)
    assert c in branches and files[c]
    d=dict(case=c,repo=r['repo'],pr=int(r['pr']),opened=r['opened'],merged=r['merged'],user=sha(p['uid'].encode())[:12],
           churn=sum(f['churn'] for f in files[c]),branches=branches[c],prior=int(p['prior_single']),selected=int(c in known))
    for name,key in [('m','sites'),('z','hits')]:
        counts=Counter(a[0] for f in files[c] for a in f[key])
        for j in range(3): d[name+str(j)]=counts[j]
    assert all(d['z'+str(j)]<=d['m'+str(j)] for j in range(3))
    d['sites']=sum(d['m'+str(j)] for j in range(3))
    d['y']=int(any(d['z'+str(j)] for j in range(3)))
    assert d['y']==int(p['signal'])
    if c in known:
        for k in ['repo','pr','opened','merged','churn','branches','sites','prior','y']:
            assert str(d[k])==known[c][k],(c,k,d[k],known[c][k])
    rows.append(d)
for d in rows:
    past=[v for v in rows if v['repo']==d['repo'] and v['merged']<d['opened']]
    own=[v for v in past if v['user']==d['user']]
    assert len(own)==d['prior']
    if d['selected']:
        for j,rule in enumerate(rules):
            h=hist[d['case'],rule]
            for name,group in [('past',own),('repo',past)]:
                for k,field in [('positive','z'),('sites','m')]:
                    assert int(h[name+'_'+k])==sum(v[field+str(j)] for v in group)
            assert int(h['current_positive'])==d['z'+str(j)]
assert len(rows)==813 and len(known)==734
save('cases.csv',rows)
save('baseline.csv',[{k:r[k] for k in ('case','split','score')} for r in read(ctx/'decision.csv')])
chosen=['5ae60ce20dd3c67']+[d['case'] for d in rows if d['prior']==0 and d['repo'] not in ('F10','F31') and d['sites']>0]
subset=[c for c in chosen[1:] if sum(f['churn'] for f in files[c])<200 and any(f['hits'] for f in files[c])]
chosen=chosen[:1]+(subset or chosen[1:])[:1]
evidence={}
idx={x['case']:x for x in load(ref/'index.json')}
loc={(f['case'],f['path']):f['locations'] for f in load(four/'locations.json') if f['case'] in chosen}
anchors=read(ref/'anchors.csv')
for c in chosen:
    i=idx[c]
    evidence[c]=dict(baseSha=i['base'],headSha=i['head'],files=[dict(path=f['path'],previous=f['previous'],spans=f['spans'],locations=loc[c,f['path']]) for f in i['files']],
           findings=[dict(path=a['path'],line=int(a['line']),rule=a['rule'],base=int(a['base_count']),head=int(a['head_count'])) for a in anchors if a['case']==c and a['qualifying_file_rule']=='1'])
write('evidence.json',evidence)
for f in [root/'sample.csv',four/'locations.json',ctx/'history.csv',ctx/'decision.csv',ref/'index.json',rev/'files.json']:
    checks[str(f)]=sha(f.read_bytes())
write('sources.json',checks)
print(chosen,Counter((d['repo'] in ('F10','F31'),d['selected'],d['prior']==0) for d in rows))

