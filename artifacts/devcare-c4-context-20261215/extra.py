from pathlib import Path
import sys,json,subprocess,collections,datetime
from concurrent.futures import ThreadPoolExecutor
ref=Path('../c4-reference-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,save,sha,load,Blobs,index_one,git,root,rules,scope
main={r['head'] for r in read(ref/'reference.csv')}
table=read(root/'sample.csv')
old={x['uid'] for x in table if x['head'] in main}
cohorts=['F10','F31']
selection={};cases={};back={}
for repo in cohorts:
    history={str(p['number']):p for p in load(root/'data'/(repo+'-history.json'))}
    events={str(p['pr']):p for a in (root/'data').glob(repo+'-signals-*.json') for p in load(a)}
    graphs={}
    for l in git(repo,'rev-list','--timestamp','--parents','--all').decode().splitlines():
        t,h,*pars=l.split();graphs[h]=(int(t),pars)
    found={};by=collections.defaultdict(list)
    for r in sorted([x for x in table if x['repo']==repo],key=lambda x:x['opened']):
        h=r['head'];a=r['base'];ev=events.get(r['number']);p=history[r['number']]
        if not r['signal'] or r['opener_contributed']!='1' or h in found or not ev or ev['head']!=h or ev['events'] or p['isDraft'] or p['commits']['totalCount']!=1 or graphs[h][1]!=[a] or max(graphs[h][0],graphs[a][0])>datetime.datetime.fromisoformat(r['opened']).timestamp():continue
        prev=[q for q in by[r['uid']] if q['merged']<r['opened']]
        found[h]=r;by[r['uid']].append(r)
        if not prev or r['AB']!='1':continue
        assert r['single']=='1' and len(prev)==int(r['prior_single'])
        selection[h]=r
        for q in prev+[r]:cases[q['head']]=q
    for l in (root/(repo+'.scan.jsonl')).read_text(encoding='utf8').splitlines():
        x=json.loads(l);back[repo,str(x['pr'])]=x
assert set(selection)=={x['head'] for x in table if x['repo'] in cohorts and x['single']=='1'}
assert not set(cases)&main and not old&{x['uid'] for x in cases.values()}
print(len(selection),len(cases))
batch=[dict(case=sha((q['repo']+'|'+h).encode())[:15],head=h,base=q['base'],folder=q['repo']) for h,q in cases.items()]
with ThreadPoolExecutor(max_workers=4) as ex:idx=list(ex.map(index_one,batch))
b=Blobs()
def worker(file):return subprocess.Popen(['node',file],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
sites=worker('../devcare-four-20261215/sites.cjs');v1=worker('../c4-reference-20261215/reference.cjs')
def ask(p,**kwargs):
    p.stdin.write(json.dumps(kwargs).encode()+b'\n');p.stdin.flush()
    return json.loads(p.stdout.readline())
rows=[];meta=[]
try:
    for x in idx:
        r=cases[x['head']];orig=back[r['repo'],r['number']]
        assert orig['head']==x['head'] and orig['base']==x['base']
        seen=set()
        for f in x['files']:
            path=f['path']
            pre,post=[b.get(x['folder'],f[k]).decode('utf8') for k in ('left','right')]
            pa,pb=[ask(v1,name=path,code=t)['hits'] for t in (pre,post)]
            loc=ask(sites,path=path,text=post,spans=f['spans'])
            lines={j for _,_,s,n in f['spans'] for j in range(s,s+n)}
            hits=[]
            for j,rule in enumerate(rules):
                group=[h for h in pb if h[0]==j]
                added=[(h[1],h[2]) for h in group if h[1] in lines] if len(group)>sum(h[0]==j for h in pa) else []
                assert all([l,c] in loc[j] for l,c in added)
                seen.update((rule,path,l) for l,c in added)
                hits.append(len(added))
            rows.append(dict(case=x['case'],path=path,churn=sum(d+n for _,d,_,n in f['spans']),branches=len(loc[3]),**{'m'+str(j):len(loc[j]) for j in range(3)},**{'k'+str(j):hits[j] for j in range(3)}))
        for key in ('hits','ind'):
            expected={(z['rule'],z['p'],l) for z in orig[key] if scope(z['p']) for l,c in z['loc']}
            assert expected==seen,(r['repo'],r['number'],expected^seen)
        assert int(bool(seen))==int(r['signal'])
        meta.append(dict(case=x['case'],head=x['head'],target=int(x['head'] in selection)))
finally:
    b.close()
    for p in (sites,v1):
        p.stdin.close();assert p.wait()==0
save('extra-files.csv',rows);save('extra-meta.csv',meta)
print(len(rows))
