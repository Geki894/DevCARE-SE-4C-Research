"""Independent arithmetic checks and post-hoc analysis of ties and concurrent PRs."""
import csv,json,hashlib,math,statistics
from pathlib import Path
from collections import defaultdict
def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
for path,h in json.loads(Path('manifest.json').read_text())['sha256'].items():assert digest(path)==h
rows=read('pr.csv')
strict={x['head']:x for x in read('../c4-students-20261215/strict.csv')}
groups=sorted(set(x['repo'] for x in rows))
def get(g,study):
    return [x for x in rows if x['repo']==g and (study=='full' or x['delta']!='')]
def val(x,m):
    if m=='FIFO':return (-int(x['opened'].replace('-','').replace('T','').replace(':','')[:-1]),-int(x['pr']))
    return round(float(x[m]),6)
def ap(items,m):
    ps=[x for x in items if int(x['label'])]
    return statistics.mean(sum(val(y,m)>=val(x,m) for y in ps)/sum(val(y,m)>=val(x,m) for y in items) for x in ps)
def order(items,m,raw=False):
    first=sorted(items,key=lambda x:(-int(x['churn']) if raw else 0,x['opened'],int(x['pr'])))
    return sorted(first,key=lambda x:val(x,m),reverse=True)
sel={(r['study'],r['held_out']):r['pick'] for r in read('selection.csv')}
for (study,g),pick in sel.items():
    pre='C12+' if study=='ast' else 'C1+'
    assert pick==max([pre+k for k in 'ABCD'],key=lambda m:statistics.mean(ap(get(h,study),m) for h in groups if h!=g))
sensitivity=[]
for r in read('summary.csv'):
    study,m=r['study'],r['method']
    aps=[];counts=defaultdict(int)
    for g in groups:
        f=sel[study,g] if m=='LOO' else m
        items=get(g,study)
        aps.append(ap(items,f))
        for pct in ('10','20'):
            k=math.ceil(len(items)*int(pct)/100)
            counts['K'+pct]+=k
            for raw in (False,True):
                counts[('raw' if raw else 'hit')+pct]+=sum(int(x['label']) for x in order(items,f,raw)[:k])
    assert math.isclose(statistics.mean(aps),float(r['AP']))
    for k in ['K10','K20','hit10','hit20']:assert counts[k]==int(r[k])
    sensitivity.append(dict(study=study,method=m,**counts))
with open('tie-break.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=sensitivity[0]);w.writeheader();w.writerows(sensitivity)
# Compare competing PRs that would have been open together (within the selected sample).
overlap=set();pairs=[]
for g in groups:
    for x in get(g,'full'):
        for y in get(g,'full'):
            if x['case']<y['case'] and max(x['opened'],y['opened'])<min(strict[z['head']]['merged'] for z in [x,y]):
                pairs.append((x,y))
                overlap.update([x['case'],y['case']])
result=dict(verified_summary_rows=len(sensitivity),selection_folds=len(sel),n=len(rows),pos=sum(int(x['label']) for x in rows),
    capped=sum(int(x['churn'])>=300 for x in rows),overlap_pr=len(overlap),overlap_pairs=len(pairs),
    overlap_unlike_labels=sum(x['label']!=y['label'] for x,y in pairs),complete=sum(bool(x['delta']) for x in rows),
    complete_pos=sum(int(x['label']) for x in rows if x['delta']),ambiguous=sum(int(x['ambiguous'])>0 for x in rows),
    ambiguous_pos=sum(int(x['label']) for x in rows if int(x['ambiguous'])>0))
print(result)
Path('checks.json').write_text(json.dumps(result,indent=2),encoding='utf8')
