from pathlib import Path
import sys,subprocess,json
ref=Path('../c4-reference-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import Blobs,load,sha
for name,h in load(ref/'frozen.json').items():assert sha((ref/name).read_bytes())==h
b=Blobs()
p=subprocess.Popen(['node','sites.cjs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
out=[]
try:
    for x in load(ref/'index.json'):
        for f in x['files']:
            data=b.get(x['folder'],f['right']).decode('utf8')
            p.stdin.write(json.dumps(dict(path=f['path'],text=data,spans=f['spans'])).encode()+b'\n')
            p.stdin.flush()
            loc=json.loads(p.stdout.readline())
            out.append(dict(case=x['case'],path=f['path'],locations=loc))
finally:
    b.close()
    p.stdin.close()
    assert p.wait()==0
assert len(out)==4023
Path('locations.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print(len(out),len(set(x['case'] for x in out)))
