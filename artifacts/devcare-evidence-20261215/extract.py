from pathlib import Path
import sys,json,hashlib,subprocess
ref=Path('../c4-reference-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,load,save,sha,root,Blobs
for name,h in load(ref/'frozen.json').items():
    assert sha((ref/name).read_bytes())==h,name
index={x['head']:x for x in load(ref/'index.json')}
strict=read(root/'strict.csv')
assert len(index)==701 and len(strict)==len({x['head'] for x in strict})==629
g=Blobs()
node=subprocess.Popen(['node','head.cjs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
out=[]
try:
    for x in strict:
        item=index[x['head']]
        assert (item['base'],item['folder'])==(x['base'],x['repo'])
        files=[]
        for f in item['files']:
            a,b=[g.get(item['folder'],f[k]).decode('utf8') for k in ['left','right']]
            files.append(dict(p=f['path'],a=a,b=b,spans=f['spans']))
        churn=sum(d+n for f in files for _,d,_,n in f['spans'])
        node.stdin.write(json.dumps(files).encode()+b'\n')
        node.stdin.flush()
        out.append(dict(head=x['head'],case=item['case'],files=len(files),churn=churn,**json.loads(node.stdout.readline())))
        if len(out)%100==0:print(len(out))
finally:
    g.close()
    node.stdin.close()
    assert node.wait()==0
old={x['head']:x for x in read('../c4-experiment-20261215/ast.csv')}
details=[]
for row in out:
    assert all(str(row[k])==v for k,v in old[row['head']].items()) and row['cc']!=None
    for path,start,end,cc in row.pop('detail'):
        details.append(dict(case=row['case'],path=path,start=start,end=end,cc=cc))
save('functions.csv',details)
save('head.csv',out)
print(len(out),sum(x['delta']!='' for x in out))


