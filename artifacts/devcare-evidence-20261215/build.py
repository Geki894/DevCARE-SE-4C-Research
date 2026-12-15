from pathlib import Path
import json,csv,collections,subprocess,hashlib
from collections import defaultdict
ref=Path('../c4-reference-20261215')
def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
cases=read('head-repo.csv')
meta={x['head']:x for x in read('../c4-students-20261215/sample.csv')}
truth={x['case']:x for x in read(ref/'reference.csv')}
def old(i):
    r=meta[truth[i]['head']]
    return dict(id=i,repo=r['repo'],uid=r['uid'],merged=r['merged'],y=int(truth[i]['label']))
files={}
for t in json.loads((ref/'index.json').read_text(encoding='utf8')):
    for f in t['files']:
        files[t['case'],f['path']]=dict(path=f['path'],plus=sum(z[3] for z in f['spans']),minus=sum(z[1] for z in f['spans']),rules={})
lines=defaultdict(list)
for a in read(ref/'anchors.csv'):
    lines[a['case'],a['path'],a['rule']].append(int(a['line']))
for f in read(ref/'files.csv'):
    for k in ['curly','no-nested-ternary','object-shorthand']:
        l=lines[f['case'],f['path'],k]
        assert bool(l)==bool(int(f[k+'_on_added']))
        files[f['case'],f['path']]['rules'][k]=dict(base=int(f[k+'_base']),head=int(f[k+'_head']),addedLines=l)
per=defaultdict(list);hist=defaultdict(list);func=defaultdict(list)
for (i,_),f in files.items():per[i].append(f)
for l in read(ref/'links.csv'):hist[l['case']].append(old(l['past_case']))
for f in read('functions.csv'):
    func[f['case']].append(dict(path=f['path'],start=int(f['start']),end=int(f['end']),cc=int(f['cc'])))
raw=[]
for r in cases:
    i=r['case']
    raw.append(dict(id=i,repo=r['repo'],pr=int(r['pr']),opened=r['opened'],uid=old(i)['uid'],files=per[i],history=hist[i],functions=func[i],completeScope=len(per[i])==int(truth[i]['files'])))
rows=json.loads(subprocess.check_output(['node','evaluate.cjs'],input=json.dumps(raw).encode()))
assert len(rows)==629
for o,r in zip(rows,cases,strict=True):
    assert o['id']==r['case'] and o['priorityLines']==int(r['churn']) and o['c2']['cc']==int(r['cc'])
    assert o['c3']['flag']==int(r['y']) and o['c4']==dict(prior=int(r['prior']),positive=int(r['prior_pos']))
    for k in ['1','2']:
        d=o['c'+k]['position']
        assert (d['less'],d['equal'],d['n'])==tuple(int(r[j]) for j in ['lt'+k,'eq'+k,'train'])
    o['parts']=[[z['path'],z['plus'],z['minus']] for z in per[r['case']]]
    o['nodes']=[[z['path'],z['start'],z['end'],z['cc']] for z in func[r['case']]]
    o['priorDates']=[[z['merged'],z['y']] for z in sorted(hist[r['case']],key=lambda z:z['merged'])]
def payload(o):return json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
Path('review.html').write_text(Path('template.html').read_text(encoding='utf8').replace('/*DATA*/',payload(rows)),encoding='utf8')
Path('example.json').write_text(json.dumps(next(x for x in rows if x['id']=='5ae60ce20dd3c67'),indent=2,ensure_ascii=False),encoding='utf8')
print(len(rows),sum(x['c3']['flag'] for x in rows),sum(len(x['c3']['findings']) for x in rows))
