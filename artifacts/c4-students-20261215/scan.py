from getdata import *
import functools
def pairs(id):
 par={l.split()[0]:l.split()[1:] for l in git(id,'rev-list','--parents','--all').splitlines()}
 @functools.lru_cache(3000)
 def ancestors(c):
  stack=[c];found=set()
  while stack:
   x=stack.pop()
   if x in found:continue
   found.add(x);stack.extend(par[x])
  return found
 output=[]
 for p in load(data/(id+'-history.json')):
  if not p['mergedAt'] or p['type']!='User' or not p['uid']:continue
  ps=par.get(p['merge'],[]);head=p['headRefOid'];base=p['baseRefOid']
  if not ps or head not in par:continue
  if len(ps)==2 and ps[1]==head:base=ps[0];mode='merge'
  elif len(ps)==1 and base==ps[0]:mode='singleParent'
  else:continue
  common=ancestors(base)&ancestors(head)
  if not common:continue
  candidates=common-{z for sha in common for z in par[sha]}
  if len(candidates)!=1:continue
  a=candidates.pop()
  if a==head:continue
  output.append((id,str(p['number']),p['uid'],a,head,base,mode,p['createdAt']))
 ancestors.cache_clear()
 return output
def stream(id):
 out=Path(id+'.scan.jsonl')
 done={str(json.loads(l)['pr']) for l in out.read_text(encoding='utf8').splitlines()} if out.exists() else set()
 work=folders[id].resolve().as_posix()
 cmd=['git','-c','safe.directory='+work,'-C',work]
 batch=subprocess.Popen(cmd+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 engine=subprocess.Popen(['node','--max-old-space-size=2350',str(Path('student.cjs').resolve()),id],cwd=Path('../../DevCare-BE'),stdin=subprocess.PIPE)
 @functools.lru_cache(maxsize=512)
 def get(sha):
  batch.stdin.write((sha+'\n').encode());batch.stdin.flush()
  hdr=batch.stdout.readline().split()
  if len(hdr)<3:return None
  n=int(hdr[2]); b=batch.stdout.read(n);assert batch.stdout.read(1)==b'\n'
  if len(b)>262144 or b'\x00' in b:return None
  try:return b.decode('utf8')
  except UnicodeError:return None
 rows=pairs(id)
 print(id,'input',len(rows),'resume',len(done),flush=True)
 sent=set()
 for _,pr,uid,a,b,abc,mode,opened in rows:
  if pr in done:continue
  record=dict(repo=id,pr=pr,uid=uid,base=a,head=b,abc=abc,mode=mode,opened=opened,skipped=0,files=[])
  p=subprocess.run(cmd+['-c','core.quotePath=false','diff','--no-ext-diff','--no-textconv','--raw','--patch','-U0','--no-color','--no-abbrev','-M',a,b,'--'],capture_output=True)
  if p.returncode:raise RuntimeError('missing')
  raw,_,diff=p.stdout.decode('utf8','replace').partition('\n\n')
  hunks={};key=None
  for l in diff.split('\n'):
   if l.startswith('diff --git '):key=None
   elif l.startswith('+++ b/'):key=l[6:].rstrip('\t\r');hunks[key]=[[],0]
   elif key and l.startswith('@@ '):
    m=re.match(r'@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',l)
    if not m:raise ValueError(l[:80])
    n=int(m[3] or 1);hunks[key][0].extend(range(int(m[2]),int(m[2])+n));hunks[key][1]+=n+int(m[1] or 1)
  for line in raw.splitlines():
   parts=line.split('\t');path=parts[-1]
   if not re.search(r'\.(?:[cm]?js|jsx|tsx?)$',path,re.I) or len(parts)<2:continue
   om,nm,bs,hs,status=parts[0].split()
   if status=='D':continue
   if not nm.startswith('100') or (status!='A' and not om.startswith(':100')) or re.search(r'(^|/)(\.git|node_modules|dist|vendor|coverage|build|\.next|\.{1,2})(/|$)|[\\:"<>?*|]|(^|/)(con|prn|aux|nul|com\d|lpt\d)(\.|/|$)',path,re.I):
    record['skipped']+=1;continue
   before='' if status=='A' else get(bs); after=get(hs)
   if before is None or after is None: record['skipped']+=1;continue
   if path not in hunks and bs!=hs:record['skipped']+=1;continue
   changed,weight=hunks.get(path,([],0))
   record['files'].append(dict(path=path,oldPath=parts[1],w=max(1,weight),status={'M':'MODIFIED','A':'ADDED','R':'RENAMED'}.get(status[0],'UNSUPPORTED'),before=before,after=after,changedLines=changed))
  if len(record['files'])>110 or sum(len(f['before'])+len(f['after']) for f in record['files'])>3600000:
   record['skipped']+=len(record['files']);record['files']=[]
  engine.stdin.write(json.dumps(record,ensure_ascii=False).encode()+b'\n');engine.stdin.flush()
 engine.stdin.close();batch.stdin.close();batch.wait()
 assert engine.wait()==0
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(stream,sys.argv[1:] or list(projects)))




