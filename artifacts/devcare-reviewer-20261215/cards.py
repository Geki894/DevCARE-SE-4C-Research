from pathlib import Path
import json,collections,sys
from urllib.parse import quote
ref=Path('../c4-reference-20261215');prev=Path('../devcare-c4-context-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,load,rules
meta={x['case']:x for x in read('metadata.csv')}
repo={x['repo']:x['name'] for x in read('../c4-students-20261215/cohorts.csv')}
decisions={x['case']:x for x in read(prev/'decision.csv') if x['split']=='repo'}
walk={(x['case'],x['method']):x for x in read('walk.csv')}
lookup={x['case']:x for x in read('lookup-pr.csv')}
check={(x['case'],x['rule']):x for x in read('trace-check.csv')}
earlier=collections.defaultdict(list)
records={};out=[]
for x in read('previous.csv'):earlier[x['case']].append(x)
for f in load('files.json'):
    for j,line,col in f['hits']:
        records[f['case'],rules[j],f['path'],line]=col
measures={(x['case'],x['path'],x['rule']):[int(x['base_count']),int(x['head_count'])] for x in read(ref/'anchors.csv') if x['qualifying_file_rule']=='1'}
def occurrence(i,rule,path,line):
    assert (i,rule,path,line) in records
    m=meta[i]
    url='https://github.com/'+repo[m['repo']]+'/blob/'+m['head']+'/'+quote(path,safe='/')+'#L'+str(line)
    return dict(pr=int(m['pr']),path=path,line=line,counts=measures[i,path,rule],url=url,date=m['merged'])
for i,x in decisions.items():
    m=meta[i];r=lookup.get(i,{})
    hist=[]
    for z in earlier[i]:
        k=z['rule'];prior=z['prior_case']
        before=occurrence(prior,k,z['prior_path'],int(z['prior_line'])) if prior else None
        hist.append(dict(rule=k,current=occurrence(i,k,z['path'],int(z['line'])),previous=before,seq=int(z['sequential']),lastOK=int(check[i,k]['repo_matches'])))
    assert bool(hist)==bool(int(x['label']))
    steps=[]
    for method in ['author','pool','churn','author_rule','pool_rule','lint_path','lint_author']:
        q=walk[i,method]
        steps.append([int(q['opened']),int(q['inspected']),q['hit_file'],q['hit_line']])
    out.append(dict(id=i,repo=x['repo'],pr=int(x['pr']),opened=m['opened'],score=x['score'],rank=int(x['rank']),budget=int(x['K10']),hist=hist,seq=int(r.get('sequential_all',0)),idx=int(r.get('indexed',0)),steps=steps))
payload=json.dumps(out,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
Path('reviewer.html').write_text(Path('template.html').read_text(encoding='utf8').replace('/*DATA*/',payload),encoding='utf8')
print(len(out))
