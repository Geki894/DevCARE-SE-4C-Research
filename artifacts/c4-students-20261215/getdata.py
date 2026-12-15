from search import *
from collections import Counter,defaultdict
projects={}
for j in (0,1):
 for n,p in enumerate(load(data/('query-%02d.json'%j))['rows']):
  if p['diskUsage']<=10500 and p['pullRequests']['totalCount']>=45:
   r=('F' if not j else 'W')+str(n).zfill(2)
   projects[r]=p['nameWithOwner']
targets.update(projects)
folders.update({r:Path('gitdata')/r for r in projects})
def gitlocal(r,*args):
 return subprocess.run(['git','-c','safe.directory='+folders[r].resolve().as_posix(),'-C',str(folders[r]),*args],capture_output=True,timeout=120)
def clone(r):
 name=projects[r];d=folders[r]
 assert re.fullmatch(r'[\w.-]+/[\w.-]+',name)
 if not d.exists():
  p=subprocess.run(['git','-c','credential.interactive=false','clone','--quiet','--bare','--no-tags','https://github.com/'+name+'.git',str(d)],timeout=130,capture_output=True)
  if p.returncode:raise RuntimeError(p.stderr.decode('utf8','replace')[:180])
 tip=git(r,'rev-parse','HEAD').strip()
 m=gitlocal(r,'show','HEAD:README.md')
 if m.returncode:m=gitlocal(r,'show','HEAD:readme.md')
 doc=m.stdout.decode('utf8','replace')
 keys=['SWP391','WDP301','FPT University','FPTU','Đại học FPT','group','team','sinh viên','students','course','môn học','university project']
 marks={k:[n for n,l in enumerate(doc.splitlines(),1) if k.casefold() in l.casefold()][:4] for k in keys}
 dump(data/(r+'-proof.json'),dict(name=name,tip=tip,readme={k:v for k,v in marks.items() if v},workflows=[x for x in git(r,'ls-tree','--name-only','-r',tip,'--','.github/workflows').splitlines()]))
 print(r,'cloned',len(doc),[k for k,v in marks.items() if v],flush=True)
def prs(r):
 dest=data/(r+'-history.json')
 if dest.exists():return load(dest)
 allpr=[];cursor=''
 while True:
  q='pullRequests(first:75,orderBy:{field:CREATED_AT,direction:ASC}'+cursor+'){pageInfo{endCursor hasNextPage} nodes{'+basic+' isDraft closedAt baseRefName commits{totalCount} headRepository{nameWithOwner} }}'
  info=gql(r,q)['pullRequests']
  for p in info['nodes']:
   p['sameRepo']=((p.pop('headRepository') or {}).get('nameWithOwner','').lower()==projects[r].lower())
   allpr.append(reducePR(p))
  if not info['pageInfo']['hasNextPage']:break
  cursor=',after:"'+info['pageInfo']['endCursor']+'"'
 dump(dest,allpr)
 return allpr
def acquire(r):
 try:
  clone(r);h=prs(r);mer=[x for x in h if x['mergedAt'] and x['type']=='User']
  known=set(git(r,'rev-list','--all').splitlines())
  missing=[x for x in mer if x['headRefOid'] not in known]
  if missing:
   a=gitlocal(r,'-c','credential.interactive=false','fetch','--quiet','--no-tags','origin','+refs/pull/*/head:refs/research/*')
   if a.returncode:print('missing',r,len(missing),a.stderr[:90],flush=True)
  print('done',r,len(h),len(mer),len(set(x['uid'] for x in mer)),len(missing),flush=True)
 except Exception as e:print('ERR',r,str(e)[:200],flush=True)
if __name__=='__main__':
 Path('gitdata').mkdir(exist_ok=True)
 with ThreadPoolExecutor(3) as pool:list(pool.map(acquire,sys.argv[1:] or projects))
