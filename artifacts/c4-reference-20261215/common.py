from pathlib import Path
import csv,json,subprocess,hashlib,re,sys,os,collections,math,functools
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
root=Path('../c4-students-20261215')
def read(p):
 with open(p,'r',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(p,rows,fields=None):
 with open(p,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or rows[0].keys());w.writeheader();w.writerows(rows)
def write(p,x):Path(p).write_text(json.dumps(x,indent=1,ensure_ascii=False),encoding='utf8')
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def sha(b):return hashlib.sha256(b).hexdigest()
rules=['curly','no-nested-ternary','object-shorthand']
def manifest():
 if not Path('inputs.csv').is_file():
  a,b=[read(root/('blind-'+tag+'.csv')) for tag in 'AB']
  names={x['name']:x['repo'] for x in read(root/'cohorts.csv')}
  def selected(rows):return sorted([(x['case'],x['repo'],x['base'],x['head']) for x in rows])
  assert selected(a)==selected(b) and len({x['case'] for x in a})==len({x['head'] for x in a})==len(a)==701
  save('inputs.csv',[dict(case=c,folder=names[n],repo=n,base=b,head=h) for c,n,b,h in selected(a)])
 return read('inputs.csv')
def command(r):
 base=(root/'gitdata'/r).resolve().as_posix()
 return ['git','-c','safe.directory='+base,'-c','core.quotePath=false','-C',base]
def git(r,*args):return subprocess.check_output(command(r)+list(args))
def scope(p):
 return re.search(r'\.(js|jsx|cjs|mjs|ts|tsx)$',p,re.I) and not re.search(r'(^|/)(node_modules|\.git|\.next|\.vite|\.cache|\.output|\.nuxt|\.turbo|dist|vendor|coverage|generated|build|out|storybook-static|__fixtures__|fixtures)(/|$)|(\.min\.js|\.d\.ts|\.generated\.[^.]+)$',p,re.I)
def index_one(row):
 r,a,h=row['folder'],row['base'],row['head']
 assert re.fullmatch('[0-9a-f]{80}',a+h)
 b=git(r,'diff','--no-textconv','--no-ext-diff','--no-color','--diff-algorithm=myers','--raw','-z','--no-abbrev','--find-renames=50%','--patch','--unified=0',a,h,'--')
 # Parse NUL-delimited raw paths independently of patch headers.
 if b'\0\0' not in b:raise ValueError(row)
 meta,patch=b.split(b'\0\0',1)
 raw=iter(meta.decode('utf8').split('\0'));files=[]
 for rec in raw:
  old,new,left,right,status=rec.split()
  p=q=next(raw)
  if status[0] in ('R','C'):q=next(raw)
  if status=='D' or not scope(q):continue
  assert new.startswith('100') and status[0] in 'AMR'
  files.append(dict(path=q,previous=p,kind=status,left=left,right=right,spans=[]))
 lookup={f['path']:f for f in files};active=None
 for l in patch.split(b'\n'):
  if l.startswith(b'diff --git '):active=None
  elif l.startswith(b'+++ b/'):active=lookup.get(l[6:].rstrip(b'\t\r').decode('utf8'))
  elif active is not None and l.startswith(b'@@ '):
   z=re.match(rb'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',l)
   assert z
   active['spans'].append([int(x or 1) for x in z.groups()])
 assert files and all(f['spans'] or f['left']==f['right'] or f['kind']=='A' for f in files)
 return dict(**row,files=files)
class Blobs:
 def __init__(self):self.procs={}
 def get(self,r,s):
  if set(s)=={'0'}:return b''
  if r not in self.procs:self.procs[r]=subprocess.Popen(command(r)+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
  p=self.procs[r];p.stdin.write(s.encode()+b'\n');p.stdin.flush()
  oid,kind,n=p.stdout.readline().split();assert oid.decode()==s and kind==b'blob'
  content=p.stdout.read(int(n));assert p.stdout.read(1)==b'\n'
  assert hashlib.sha1(b'blob '+n+b'\x00'+content).hexdigest()==s
  return content
 def close(self):
  for p in self.procs.values():p.stdin.close();assert p.wait()==0
class TS:
 def __init__(self):self.p=subprocess.Popen(['node','reference.cjs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 def __call__(self,p,src):
  self.p.stdin.write(json.dumps(dict(name=p,code=src.decode('utf8')),ensure_ascii=False).encode()+b'\n');self.p.stdin.flush()
  return json.loads(self.p.stdout.readline())
 def close(self):self.p.stdin.close();assert self.p.wait()==0
def parse(fn,out):
 memo={};blobs=Blobs()
 try:
  for row in load('index.json'):
   for f in row['files']:
    for k in ('left','right'):
     oid=f[k];key=Path(f['path']).suffix.lower()+':'+oid
     if key in memo:continue
     content=blobs.get(row['folder'],oid)
     memo[key]=fn(f['path'],content) if content else {'hits':[]}
 finally:blobs.close()
 write(out,memo)
 print(out,len(memo),sum('errors' in x for x in memo.values()),sum(len(x.get('hits',[])) for x in memo.values()))
if __name__=='__main__':
 m=manifest()
 write('lock.json',{f:sha(Path(f).read_bytes()) for f in ['PROTOCOL.md','inputs.csv','common.py','reference.cjs']})
 with ThreadPoolExecutor(5) as pool:idx=list(pool.map(index_one,m))
 write('index.json',idx);print(len(idx),sum(len(r['files']) for r in idx),flush=True)
 ts=TS()
 try:parse(ts,'compiler.json')
 finally:ts.close()
