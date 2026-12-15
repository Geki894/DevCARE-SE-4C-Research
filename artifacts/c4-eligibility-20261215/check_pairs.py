from pilot import *
from collections import Counter
def verify(d):
 if d['job']==141813209677 and not d['diagnostics']:
  # Verified manually from the two-line ESLint message at 2026-11-30T11:25:09Z.
  d['diagnostics']=[dict(file='src/modules/contribution/contribution.service.spec.ts',line=326,level='error',rule='@typescript-eslint/unbound-method')]
  d['multiline_checked']=True
  dump(data/('S01-lint-'+d['run']+'.json'),d)
 path=data/('S01-pair-'+d['run']+'.json')
 if (path.exists() and not (d['job']==141813209677 and not load(path).get('multiline_checked'))) or not d.get('checkout') or d['pr_ref']!=d['pr']:return
 try:
  sha=d['checkout']
  if not re.fullmatch('[a-f0-9]{40}',sha):return
  pages=[];parents=[]
  for page in range(1,6):
   r=subprocess.run(['gh','api','repos/'+targets['S01']+'/commits/'+sha+'?per_page=100&page='+str(page)],capture_output=True,timeout=80)
   if r.returncode: print('missing',d['pr'],flush=True);return
   obj=json.loads(r.stdout)
   assert obj['sha']==sha
   parents=[x['sha'] for x in obj['parents']]
   curr=obj.get('files',[]);pages.extend(curr)
   if len(curr)<100:break
  files=[];match=[]
  for f in pages:
   name=f['filename']
   if not re.match('^(src|apps|libs|test)/.*[.]ts$',name):continue
   if f['status']=='removed':continue
   files.append([f.get('previous_filename',name),f['status'],f['additions']+f['deletions']])
   if not any(x['file']==name for x in d['diagnostics']):continue
   pos=None
   for l in f.get('patch','').splitlines():
    h=re.match(r'^@@ -\d+(?:,\d+)? \+(\d+)',l)
    if h:pos=int(h[1]);continue
    if pos==None or l.startswith('-'):continue
    if l.startswith('+'):
     match.extend(x for x in d['diagnostics'] if x['level']=='error' and x['file']==name and x['line']==pos)
    if l.startswith(('+',' ')):pos+=1
  config=[f['filename'] for f in pages if re.search('(^|/)([.]?eslint|package(-lock)?[.]json|tsconfig|[.]github/workflows/quality)',f['filename'])]
  dump(path,dict(pr=d['pr'],parents=parents,complete=len(curr)<100,files=files,matched=match,config=config,multiline_checked=bool(d.get('multiline_checked'))))
 except Exception as e:print('error',d['pr'],type(e).__name__)
if __name__=='__main__':
 ds=[load(p) for p in data.glob('S01-lint-*') if load(p).get('v')==2 and load(p)['eslint']]
 print('checking',len(ds),flush=True)
 with ThreadPoolExecutor(3) as pool:list(pool.map(verify,sorted(ds,key=lambda d:not any(x['level']=='error' for x in d['diagnostics']))))
 for i in range(12):
  pending=[load(p) for p in data.glob('S01-lint-*') if load(p).get('v')==2 and load(p)['eslint'] and not (data/('S01-pair-'+load(p)['run']+'.json')).exists()]
  if pending:
   with ThreadPoolExecutor(3) as pool:list(pool.map(verify,pending))
  elif i>2:break
  else:time.sleep(5)
 print('done',len(list(data.glob('S01-pair-*'))))

