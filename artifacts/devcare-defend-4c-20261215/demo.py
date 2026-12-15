from pathlib import Path
import csv,json,collections
def read(p):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def pack(obj):return json.dumps(obj,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
data=collections.defaultdict(list)
for x in read('../devcare-c4-context-20261215/history.csv'):
    data[x['case']].append([x['rule']]+[int(x[k]) for k in ['sites','past_positive','past_sites','repo_positive','repo_sites','current_positive']])
rows=[]
for r in read('pr.csv'):
    q={k:(v if k in ['repo','split','case','opened'] else float(v)) for k,v in r.items() if k!='m'}
    q['rates']=data[r['case']]
    assert len(q['rates'])==3
    rows.append(q)
Path('4C.html').write_text(Path('template.html').read_text(encoding='utf8').replace('/*DATA*/',pack(rows)),encoding='utf8')
