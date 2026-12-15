from pathlib import Path
import sys,collections,json,datetime,statistics as st
ref=Path('../c4-reference-20261215');prev=Path('../devcare-c4-context-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,save,write,load,sha,root,rules
meta={x['case']:x for x in read('metadata.csv')}
old={(x['repo'],x['number']):x for x in read(root/'sample.csv')}
links=collections.defaultdict(set)
for x in read(ref/'links.csv'):links[x['case']].add(x['past_case'])
identity={i:old[x['repo'],x['pr']] for i,x in meta.items()}
for i,x in meta.items():
    assert identity[i]['head']==x['head'] and identity[i]['merged']==x['merged'] and identity[i]['opened']==x['opened']
refs=collections.defaultdict(dict)
for repo in sorted(set(x['repo'] for x in meta.values())):
    scan={str(r['pr']):r for r in map(json.loads,(root/(repo+'.scan.jsonl')).read_text(encoding='utf8').splitlines())}
    for i,x in meta.items():
        if x['repo']!=repo:continue
        a=scan[x['pr']]
        assert x['head']==a['head'] and a['uid']==identity[i]['uid']
        for field in ['hits','ind']:
            refs[i][field]=set((q['rule'],q['p'],l) for q in a[field] for l,c in q['loc'])
def has(i,rule):
    return rule in identity[i]['rules'].split('|')
def time(s):return datetime.datetime.fromisoformat(s)
samples=collections.defaultdict(list)
for x in read('samples.csv'):samples[x['split']].append(x['case'])
walk={(x['case'],x['method']):x for x in read('walk.csv')}
pairs=collections.defaultdict(list)
for x in read('previous.csv'):pairs[x['case']].append(x)
out=[];audit=[];table=[];check=[]
for i in samples['repo']+samples['extra']:
    m=meta[i];p=identity[i]
    assert {z['rule'] for z in pairs[i]}==set(p['rules'].split('|'))-{''}
    if not pairs[i]:continue
    allpast=sorted([j for j,x in meta.items() if x['repo']==m['repo'] and time(x['merged'])<time(m['opened'])],key=lambda j:(time(meta[j]['merged']),j),reverse=True)
    own=[j for j in allpast if identity[j]['uid']==p['uid']]
    if i in links:assert set(own)==links[i]
    required={t['rule'] for t in pairs[i]}
    find=set(required);opened=0;unique=set();seq_known=0
    for j in own:
        if not find:break
        opened+=1
        matches=[r for r in find if has(j,r)]
        if matches:
            unique.add(j);seq_known=opened
            find.difference_update(matches)
    assert len(required)-len(find)==sum(int(z['direct']) for z in pairs[i])
    for z in pairs[i]:
        r=z['rule'];past=z['prior_case']
        nearest=next((j for j in own if has(j,r)),'')
        repo_last=next((j for j in allpast if has(j,r)),'')
        assert past==nearest
        assert int(z['sequential'])==(own.index(nearest)+1 if nearest else len(own))
        for key,pre in [(i,''),(past,'prior_')]:
            if not key:continue
            for field in ['hits','ind']:
                assert (r,z[pre+'path'],int(z[pre+'line'])) in refs[key][field],(key,r,z[pre+'path'])
        if past:
            assert past!=i and meta[past]['pr']==z['prior_pr'] and z['prior_merged']==meta[past]['merged'] and identity[past]['uid']==p['uid']
        audit.append(dict(case=i,repo=m['repo'],pr=m['pr'],rule=r,prior_case=past,latest_repo_case=repo_last,linked=int(bool(past)),repo_matches=int(bool(past) and repo_last==past),checked_by='ESLint+Babel'))
    out.append(dict(case=i,repo=m['repo'],pr=m['pr'],rules=len(required),linked=len(required)-len(find),sequential_all=opened,sequential_linked_only=seq_known,indexed=len(unique)))
for tag,ids in samples.items():
    group=[x for x in out if x['case'] in ids]
    prs=[x for x in group if x['linked']]
    a=[x for x in audit if x['case'] in ids and x['linked']]
    table.append(dict(split=tag,pos=len(group),pr_linked=len(prs),pr_all_rules=sum(x['linked']==x['rules'] for x in group),links=len(a),last_in_repo_would_match=sum(x['repo_matches'] for x in a),sequential_all=sum(x['sequential_all'] for x in group),sequential_known_only=sum(x['sequential_linked_only'] for x in group),indexed=sum(x['indexed'] for x in group),improved_known=sum(x['sequential_linked_only']>x['indexed'] for x in prs)))
    print(table[-1])
    for method in ['author','pool','churn','count','path','lint_path','lint_author']:
        summary=next(x for x in read('summary.csv') if x['split']==tag and x['method']==method and x['sample']=='multi')
        rows=[walk[i,method] for i in ids if walk[i,method]['y']=='1' and int(walk[i,method]['files'])>=2]
        assert int(summary['files'])==sum(int(x['opened']) for x in rows)
        assert int(summary['positions'])==sum(int(x['inspected']) for x in rows)
save('trace-check.csv',audit);save('lookup-pr.csv',out);save('lookup.csv',table)
