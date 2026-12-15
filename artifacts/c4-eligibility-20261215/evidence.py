from pilot import *
import datetime as dt
repo=targets['S01']
def details(row):
 f=data/('S01-job-'+row['run']+'.json')
 if not f.exists():return
 if not f.exists():return
 for j in load(f):
  if not any(s['step']=='Run npm run lint' for s in j['steps']):continue
  if not any(s['step']=='Run npm run lint' and s['state']=='failure' for s in j['steps']) and (int(row['pr'])<50 or int(row['delay_s'])>60):continue
  path=data/('S01-lint-'+row['run']+'.json')
  if path.exists() and load(path).get('v')==2:continue
  # Restrict persisted output to checkout identifiers and lint metadata, not runner logs
  r=subprocess.run(['gh','api','repos/'+repo+'/actions/jobs/'+str(j['id'])+'/logs'],capture_output=True,timeout=70)
  if r.returncode:
   print('unavailable',row['pr'],r.returncode);continue
  lines=r.stdout.decode('utf-8','replace').splitlines();merge='';num='';diag=[];rulepath='';inside=False;ar=False;eslint=False;saw=False
  for line in lines:
   v=re.sub(r'\x1b\[[0-9;]*m','',line)
   v=re.sub('^[0-9T:.Z-]+ ','',v).strip()
   m=re.search(r'refs/(?:remotes/)?pull/(\d+)/merge',v)
   if m and not num:num=m[1]
   if not merge and re.fullmatch('[a-f0-9]{40}',v):merge=v
   if '##[group]Run npm run lint' in v:inside=True;saw=True
   if not inside:continue
   if '##[group]Run npm run ' in v and 'npm run lint' not in v:inside=False;continue
   if re.match('^> eslint ',v):eslint=True
   if 'architecture:check' in v and 'eslint' not in v:ar=True
   v=re.sub(r'^##\[(?:error|warning)\]\s*','',v)
   file=re.search(r'/(?:DevCare-BE|devcare-be)/((?:src|apps|libs|test)/[^\s:]+\.tsx?)$',v,re.I)
   if file:rulepath=file[1]
   err=re.match(r'^(\d+):(\d+)\s+(error|warning)\s+.*\s+([@\w/.-]+)$',v)
   if err and rulepath and not err[4].endswith('.'):diag.append(dict(file=rulepath,line=int(err[1]),level=err[3],rule=err[4]))
   ann=re.search(r'##\[(error|warning)\].*?(?:src|test)/([^\s:]+\.ts):(\d+):\d+:.*?\(([@\w/.-]+)\)$',v)
   if ann and not err:diag.append(dict(file=ann[2],line=int(ann[3]),level=ann[1],rule=ann[4]))
  result=dict(v=2,pr=row['pr'],run=row['run'],job=j['id'],checkout=merge,pr_ref=num,lint_seen=saw,eslint=eslint,architecture=ar,diagnostics=diag)
  dump(path,result)
  if any(s['step']=='Run npm run lint' and s['state']=='failure' for s in j['steps']):print(row['pr'],num,merge[:7],len(diag),Counter(s['rule'] for s in diag).most_common(3),ar,flush=True)
if __name__=='__main__':
 a=readcsv('S01-first-observed.csv')
 with ThreadPoolExecutor(3) as pool:list(pool.map(details,sorted(a,key=lambda r:r['state']!='failure')))
 print('finished')



