from pathlib import Path
import sys, difflib, functools, os
old=Path('../c4-eligibility-20261215')
sys.path.insert(0,str(old.resolve()))
from inventory import *
folders.update(S01=Path('../../DevCare-BE'),S02=Path('../../DevCare_FE'))
def pairs():
 mb={(x['repo'],x['pr']):x['mb'] for x in readcsv(old/'diffs.csv')}
 abc={(x['repo'],x['pr']) for x in readcsv(old/'offline-abc.csv') if x['A'] and x['B'] and x['C']}
 for r in readcsv(old/'pr-audit.csv'):
  if r['match']=='1' and r['actor']=='User' and r['head_match']=='1':
   k=r['repo'],r['pr']
   yield (*k,r['uid'],mb[k],r['head_parent'],int(k in abc),'merge',r['opened'])
 for r in readcsv(old/'ci-trial.csv'):
  if r['kind']=='User' and r['verified_pair']=='1':
   yield ('S01',r['pr'],r['uid'],r['base'],r['sha'],int(bool(r['A'] and r['B'] and r['C'])),'ciHead',r['when'])
 h={x['merge']:x for x in load('data/S02-history.json') if x['type']=='User'}
 for l in git('S02','log','origin/Staging','--first-parent','--merges','--format=%H%x09%P%x09%s').splitlines():
  sha,parents,sub=l.split('\t',2)
  if sha not in h or len(parents.split())!=2:continue
  a,b=parents.split();p=h[sha]
  if b!=p['headRefOid']:continue
  yield ('S02',str(p['number']),p['uid'],git('S02','merge-base',a,b).strip(),b,'NA','merge',p['createdAt'])
def stream(id):
 typed=bool(os.environ.get('STUDY_TYPED'))
 out=Path(id+('-typed' if typed else '')+'.jsonl')
 done={str(json.loads(l)['pr']) for l in out.read_text(encoding='utf8').splitlines()} if out.exists() else set()
 work=folders[id].resolve().as_posix()
 cmd=['git','-c','safe.directory='+work,'-C',work]
 batch=subprocess.Popen(cmd+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 engine=subprocess.Popen(['node','--max-old-space-size=2350',str(Path('scan.cjs').resolve()),id],cwd=folders['S01'],stdin=subprocess.PIPE)
 @functools.lru_cache(maxsize=512)
 def get(sha):
  batch.stdin.write((sha+'\n').encode());batch.stdin.flush()
  hdr=batch.stdout.readline().split()
  if len(hdr)<3:return None
  n=int(hdr[2]); b=batch.stdout.read(n);assert batch.stdout.read(1)==b'\n'
  if len(b)>262144 or b'\x00' in b:return None
  try:return b.decode('utf8')
  except UnicodeError:return None
 rows=[x for x in pairs() if x[0]==id] if id=='S02' else []
 if id!='S02':
  for x in pairs():
   if x[0]==id:rows.append(x)
   if x[0]>id:break
 print(id,'input',len(rows),'resume',len(done),flush=True)
 sent=set()
 for _,pr,uid,a,b,abc,mode,opened in rows:
  if pr in done:continue
  record=dict(repo=id,pr=pr,uid=uid,base=a,head=b,abc=abc,mode=mode,opened=opened,skipped=0,files=[])
  p=subprocess.run(cmd+['-c','core.quotePath=false','diff','--no-ext-diff','--no-textconv','--raw','--no-abbrev','-M',a,b,'--'],capture_output=True)
  if p.returncode:record['missing']=True
  for line in p.stdout.decode('utf8','replace').splitlines():
   parts=line.split('\t');path=parts[-1]
   if not re.search(r'\.(?:[cm]?js|jsx|tsx?)$',path,re.I) or len(parts)<2:continue
   om,nm,bs,hs,status=parts[0].split()
   if status=='D':continue
   if not nm.startswith('100') or (status!='A' and not om.startswith(':100')) or re.search(r'(^|/)(\.git|node_modules|dist|vendor|coverage|build|\.next|\.{1,2})(/|$)|[\\:"<>?*|]|(^|/)(con|prn|aux|nul|com\d|lpt\d)(\.|/|$)',path,re.I):
    record['skipped']+=1;continue
   before='' if status=='A' else get(bs); after=get(hs)
   if before is None or after is None: record['skipped']+=1;continue
   changed=[j+1 for tag,x,y,i,k in difflib.SequenceMatcher(None,before.splitlines(),after.splitlines()).get_opcodes() if tag in ['replace','insert'] for j in range(i,k)]
   record['files'].append(dict(path=path,status={'M':'MODIFIED','A':'ADDED','R':'RENAMED'}.get(status[0],'UNSUPPORTED'),before=before,after=after,changedLines=changed))
  if typed and record['files']:
   record['ctx']=[]; record['extra']={}
   for ref in (a,b):
    tree={}
    for line in git(id,'-c','core.quotePath=false','ls-tree','-r',ref).splitlines():
     meta,sep,fpath=line.partition('\t')
     if not sep or not meta.startswith('100') or not re.search(r'(?:\.[mc]?[jt]sx?|(?:^|/)package\.json|(?:^|/)[^/]*config[^/]*\.json)$',fpath,re.I):continue
     if re.search(r'(^|/)(\.git|node_modules|dist|vendor|coverage|build|\.next|\.{1,2})(/|$)|[\\:"<>?*|]|(^|/)(con|prn|aux|nul|com\d|lpt\d)(\.|/|$)',fpath,re.I):continue
     blob=meta.split()[2];tree[fpath]=blob
     if blob not in sent:
      record['extra'][blob]=get(blob);sent.add(blob)
    record['ctx'].append(tree)
  engine.stdin.write(json.dumps(record,ensure_ascii=False).encode()+b'\n');engine.stdin.flush()
 engine.stdin.close();batch.stdin.close();batch.wait()
 assert engine.wait()==0
if __name__=='__main__':
 for r in sys.argv[1:]:stream(r)
