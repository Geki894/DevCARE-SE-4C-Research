import subprocess, json, pathlib, re, hashlib, csv
from pathlib import Path
root=Path('D:/Year2026/Summer2026/Paper/crawlDataset/cache/repos')
folders={f'R{i:02}':p for i,p in enumerate(sorted(p for p in root.iterdir() if p.is_dir()),1)}
repos=dict(zip(folders,['MarcusOtter/discord-needle','GitMetricsLab/github_tracker','Ecliptia/moonlink.js','nestjs/typescript-starter','hagopj13/node-express-boilerplate','mattdavis90/node-tado-client','kpi-ua/schedule.kpi.ua']))
def git(id,*args):
 p=folders[id].resolve().as_posix()
 return subprocess.check_output(['git','-c','safe.directory='+p,'-C',p,*args]).decode('utf8','replace')
def csvout(name,rows):
 if not rows: return
 with open(name,'w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def readcsv(name):
 with open(name,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def dump(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8')
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def anon(a):return hashlib.sha256(('c4-study.20261215:'+a.lower()).encode()).hexdigest()[:16] if a else ''
if __name__=='__main__':
 rows=[]; info={}
 for id,r in repos.items():
  origin=git(id,'remote','get-url','origin').strip().removesuffix('.git')
  assert origin.lower().endswith(r.lower())
  tip=git(id,'rev-parse','HEAD').strip()
  for l in git(id,'log','--first-parent','--merges','--format=%H%x09%P%x09%ct%x09%s',tip).splitlines():
   sha,parents,t,subject=l.split('\t',3)
   m=re.match(r'^Merge pull request #(\d+)',subject)
   if not m or len(parents.split())!=2:continue
   a,b=parents.split()
   rows.append(dict(repo=id,pr=int(m[1]),merge=sha,base_parent=a,head_parent=b,merged_unix=t))
  info[id]={'tip':tip,'count':sum(x['repo']==id for x in rows)}
  print(id,info[id])
 csvout('markers.csv',rows);dump('tips.json',info)
 print('rows',len(rows),'unique',len(set((r['repo'],r['pr']) for r in rows)))

