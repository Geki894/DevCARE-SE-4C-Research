from pathlib import Path
import sys,subprocess,json,collections
from concurrent.futures import ThreadPoolExecutor
ref=Path('../c4-reference-20261215');prev=Path('../devcare-c4-context-20261215');four=Path('../devcare-four-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,load,root,Blobs,index_one,sha,rules,save,write
for d,manifest in [(prev,'manifest.json'),(four,'manifest.json'),(ref,'frozen.json')]:
    for k,h in load(d/manifest).items():assert sha((d/k).read_bytes())==h,k
sample={r['head']:r for r in read(root/'sample.csv')}
extra=[dict(case=x['case'],head=x['head'],base=sample[x['head']]['base'],folder=sample[x['head']]['repo']) for x in read(prev/'extra-meta.csv')]
with ThreadPoolExecutor(max_workers=4) as ex:
    all_pr=load(ref/'index.json')+list(ex.map(index_one,extra))
assert len(all_pr)==813
locs={(x['case'],x['path']):x['locations'][:3] for x in load(four/'locations.json')}
truth=collections.defaultdict(list)
for r in read(ref/'anchors.csv'):
    if int(r['qualifying_file_rule']):truth[r['case'],r['path']].append([rules.index(r['rule']),int(r['line']),int(r['column'])])
expected={(r['case'],r['path']):r for r in read(prev/'extra-files.csv')}
assert len(expected)==541
def node(f):return subprocess.Popen(['node',f],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def ask(p,**obj):
    p.stdin.write(json.dumps(obj).encode()+b'\n');p.stdin.flush()
    return json.loads(p.stdout.readline())
lint=node('lint.cjs');sites=node(str(four/'sites.cjs'));v1=node(str(ref/'reference.cjs'))
cache={};blobs=Blobs();out=[];meta=[]
try:
    for n,x in enumerate(all_pr):
        i=x['case'];r=sample[x['head']]
        assert r['repo']==x['folder'] and r['base']==x['base']
        meta.append(dict(case=i,head=x['head'],repo=x['folder'],pr=r['number'],opened=r['opened'],merged=r['merged']))
        for f in x['files']:
            p=f['path'];g=x['folder'];key=i,p
            code=blobs.get(g,f['right']).decode('utf8')
            added={l for _,_,s,count in f['spans'] for l in range(s,s+count)}
            if key in expected:
                locs[key]=ask(sites,path=p,text=code,spans=f['spans'])[:3]
                before,after=[ask(v1,name=p,code=z)['hits'] for z in (blobs.get(g,f['left']).decode('utf8'),code)]
                for j in range(3):
                    if sum(h[0]==j for h in after)>sum(h[0]==j for h in before):
                        truth[key].extend([j,l,c] for a,l,c,*_ in after if a==j and l in added)
                    assert int(expected[key]['m'+str(j)])==len(locs[key][j])
                    assert int(expected[key]['k'+str(j)])==sum(h[0]==j for h in truth[key])
            ck=(p,f['right'])
            if ck not in cache:cache[ck]=ask(lint,file=p,code=code)
            warnings=[z for z in cache[ck] if z[1] in added]
            candidates=[[j,l,c] for j,b in enumerate(locs[key]) for l,c in b]
            assert all(h in candidates for h in truth[key])
            assert len(set(map(tuple,candidates)))==len(candidates)
            out.append(dict(case=i,path=p,churn=sum(a+b for _,a,_,b in f['spans']),sites=candidates,hits=truth[key],warnings=warnings))
        if n%150==0:print(n,flush=True)
finally:
    blobs.close()
    for p in (lint,sites,v1):
        p.stdin.close();assert p.wait()==0
save('metadata.csv',meta)
Path('files.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print(len(out),len(cache),sum(len(x['warnings']) for x in out))
