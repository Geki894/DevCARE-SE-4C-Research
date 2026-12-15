from pathlib import Path
from collections import defaultdict
import json,csv,math
def read(p):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
old=Path('../devcare-evidence-20261215')
ref=Path('../c4-reference-20261215')
rows=[x for x in read('scores.csv') if x['split']=='repo']
keys=['churn','branches','sites']
rules=['curly','no-nested-ternary','object-shorthand']
history=defaultdict(dict);paths=defaultdict(list);labels=defaultdict(list)
for a in read('site-rates.csv'):
    if a['method']=='personal':history[a['case']][a['rule']]=[int(a['k']),int(a['n'])]
parts={(x['case'],f['path']):[sum(z[3] for z in f['spans']),sum(z[1] for z in f['spans'])] for x in load(ref/'index.json') for f in x['files']}
for q in load('locations.json'):
    i=q['case'];path=q['path']
    paths[i].append([path,*parts[i,path],[[p[0] for p in s] for s in q['locations']]])
for x in read(ref/'anchors.csv'):
    if int(x['qualifying_file_rule']):labels[x['case']].append([x['path'],x['rule'],int(x['line'])])
base={x['case']:x for x in read('file-first.csv')}
data=[]
for x in rows:
    i=x['case']
    train=[y for y in rows if y['repo']!=x['repo']]
    raw=[int(x[k]) for k in keys]
    counts=[[sum(int(y[k])<v for y in train),sum(int(y[k])==v for y in train)] for v,k in zip(raw,keys)]
    for j,((l,e),v) in enumerate(zip(counts,raw)):
        assert (0 if v==0 else (l+e/2)/len(train))==float(x['C'+str(j+1)])
    pri=[history[i][r] for r in rules]
    rates=[(k+1)/(n+2) for k,n in pri]
    weights=[sum(len(loc[j])*p for j,p in enumerate(rates)) for path,plus,minus,loc in paths[i]]
    ordered=sorted(zip(weights,paths[i]),key=lambda z:(-z[0],-sum(z[1][1:3]),z[1][0]))
    if any(weights):assert x['file']==ordered[0][1][0]
    assert raw==[sum(t[1]+t[2] for t in paths[i]),sum(len(t[3][3]) for t in paths[i]),sum(len(z) for t in paths[i] for z in t[3][:3])]
    assert bool(labels[i])==bool(int(x['label']))
    data.append(dict(id=i,repo=x['repo'],pr=int(x['pr']),rank=int(x['rank']),size=len(rows)-len(train),train=len(train),
        raw=raw,counts=counts,history=pri,files=[f for w,f in ordered],labels=labels[i],score=float(x['score']),baseline=float(base[i]['repo_3C']),pool=float(base[i]['repo_pooled'])))
def pack(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
src=(old/'template.html').read_text(encoding='utf8')
src=src[:src.index('<div class="dim">')]+Path('ui.txt').read_text(encoding='utf8').replace('/*DATA*/',pack(data))
Path('review-4C.html').write_text(src,encoding='utf8')
print(len(data))
