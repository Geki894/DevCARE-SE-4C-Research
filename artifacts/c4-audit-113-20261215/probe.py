from pathlib import Path
import subprocess,hashlib,json,csv,re,sys,os,functools
from concurrent.futures import ThreadPoolExecutor
from collections import Counter,defaultdict
v1=Path('../c4-reference-20261215')
student=Path('../c4-students-20261215')
def read(f):
 with open(f,encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
def save(f,a):
 with open(f,'w',encoding='utf-8-sig',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
def dump(f,a):Path(f).write_text(json.dumps(a,ensure_ascii=False,indent=1),encoding='utf8')
def load(f):return json.loads(Path(f).read_text(encoding='utf8'))
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git(r):
 assert re.fullmatch('[FW][0-9]{2}',r)
 f=(student/'gitdata'/r).resolve().as_posix()
 return ['git','-c','safe.directory='+f,'-c','core.quotepath=false','-C',f]
def select(p):
 a=p.lower().split('/')
 if not a[-1].split('.')[-1] in 'jsx tsx ts js mjs cjs'.split():return False
 if re.search(r'\.(min\.js|d\.ts|generated\.[^.]+)$',a[-1]):return False
 return not set(a[:-1])&set('node_modules .git .next .vite .cache .output .nuxt .turbo dist vendor coverage generated build out storybook-static __fixtures__ fixtures'.split())
def prepare(x):
 r=x['folder'];h=x['head'];b=x['base'];cmd=git(r)
 assert re.fullmatch('[0-9a-f]{80}',b+h)
 raw=subprocess.check_output(cmd+['diff-tree','--no-commit-id','-r','--name-status','-z','--find-renames=50%',b,h])
 stream=iter(raw.decode().strip('\x00').split('\x00'));mp={}
 for k in stream:
  old=p=next(stream)
  if k.startswith('R'):p=next(stream)
  if k=='D' or not select(p):continue
  assert p not in mp and k[0] in 'RAM' and '\n' not in p+old and '\r' not in p+old
  mp[p]=dict(old=old if k!='A' else None,lines=[[],[]])
 assert mp
 for z,kind in enumerate(['myers','histogram']):
  diff=subprocess.check_output(cmd+['diff','--no-color','--no-ext-diff','--no-textconv','--diff-algorithm='+kind,'--unified=0','--find-renames=50%',b,h])
  active=None
  for l in diff.split(b'\n'):
   if l.startswith(b'diff --git '):active=None
   if l.startswith(b'+++ b/'):active=mp.get(l[6:].rstrip(b'\t\r').decode('utf8'))
   if active and l.startswith(b'@@ '):
    m=re.search(rb'\+([0-9]+)(?:,([0-9]+))? @@',l);assert m
    n=int(m[1]);active['lines'][z].append([n,n+int(m[2] or 1)])
 return dict(**x,files=mp)
class Reader:
 def __init__(self):
  self.children={};self.swc=subprocess.Popen(['node','swc.cjs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 def get(self,r,sha,p):
  if p==None:return b''
  if r not in self.children:self.children[r]=subprocess.Popen(git(r)+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
  g=self.children[r];g.stdin.write((sha+':'+p+'\n').encode());g.stdin.flush()
  obj,t,sz=g.stdout.readline().split();assert t==b'blob'
  buf=g.stdout.read(int(sz));assert g.stdout.read(1)==b'\n'
  assert hashlib.sha1(b'blob '+sz+b'\0'+buf).hexdigest()==obj.decode()
  return buf
 @functools.lru_cache(maxsize=2000)
 def inspect(self,ext,buf):
  if not buf:return [[],[],[]]
  self.swc.stdin.write(json.dumps(['review.'+ext,buf.decode('utf8')],ensure_ascii=False).encode()+b'\n')
  self.swc.stdin.flush();return json.loads(self.swc.stdout.readline())
 def close(self):
  for c in [self.swc,*self.children.values()]:c.stdin.close();assert c.wait()==0
rules=['curly','no-nested-ternary','object-shorthand']
def run():
 rows=read(v1/'inputs.csv')
 assert len(rows)==701 and len({q['case'] for q in rows})==701
 for r in {x['folder'] for x in rows}:
  revs={l.split()[0]:l.split()[1:] for l in subprocess.check_output(git(r)+['rev-list','--parents','--all']).decode().splitlines()}
  assert all(revs[x['head']]==[x['base']] for x in rows if x['folder']==r)
 if Path('diffs.json').exists():inputs=load('diffs.json')
 else:
  with ThreadPoolExecutor(5) as pool:inputs=list(pool.map(prepare,rows))
  dump('diffs.json',inputs)
 assert [{k:x[k] for k in rows[0]} for x in inputs]==rows
 io=Reader();checks=[];evidence=[];detail={};errors=[]
 try:
  for j,x in enumerate(inputs):
   obs=[[0,0,0],[0,0,0]];case=x['case'];bad=0;detail[case]={}
   for p,f in x['files'].items():
    r=x['folder'];ext=p.rsplit('.',1)[1]
    aa=io.get(r,x['base'],f['old']);bb=io.get(r,x['head'],p)
    before,after=io.inspect(ext,aa),io.inspect(ext,bb)
    if type(before)!=list or type(after)!=list:
     bad+=1;errors.append([case,p,str(before)[:90] if type(before)!=list else str(after)[:90]]);continue
    detail[case][p]=[before,after]
    for i,rule in enumerate(rules):
     inc=len(after[i])-len(before[i]);added=[]
     for d in range(2):
      touched=[line for line,col,end in after[i] if any(a<=line<b for a,b in f['lines'][d])]
      if inc>0 and touched:obs[d][i]=1
      added.append('|'.join(map(str,touched)))
     if before[i] or after[i]:evidence.append(dict(case=case,path=p,rule=rule,old=len(before[i]),new=len(after[i]),myers=added[0],histogram=added[1]))
   checks.append(dict(case=case,files=len(x['files']),failed=bad,myers='?' if bad else ''.join(map(str,obs[0])),histogram='?' if bad else ''.join(map(str,obs[1]))))
   if j%150==0:print(j,len(errors),flush=True)
 finally:io.close()
 save('predictions.csv',checks);save('evidence.csv',evidence);dump('locations.json',detail);dump('errors.json',errors)
 dump('sealed.json',{fn:digest(fn) for fn in ['probe.py','method.md','swc.cjs','package-lock.json','diffs.json','locations.json','predictions.csv','evidence.csv','errors.json',str(v1/'inputs.csv'),str(v1/'PROTOCOL.md')]})
 print('cases',len(checks),'errors',len(errors))
if __name__=='__main__':run()
