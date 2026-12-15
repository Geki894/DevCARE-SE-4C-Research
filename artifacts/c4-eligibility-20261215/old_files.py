from inventory import *
from concurrent.futures import ThreadPoolExecutor
rows=[r for r in readcsv('pr-audit.csv') if int(r['human_existing'])]
ancestry={(r['repo'],r['pr']):r['mb'] for r in readcsv('diffs.csv')}
def process(row):
 i=row['repo']; a,b=row['base_parent'],row['head_parent']
 raw=git(i,'-c','core.quotePath=false','diff','--numstat','-M','--diff-filter=MRT',ancestry[(i,row['pr'])],b,'--')
 fs=[]
 for l in raw.splitlines():
  x,y,f=l.split('\t',2)
  if not x.isdigit() or not y.isdigit():continue
  base=f
  if ' => ' in f:
   if '{' in f:
    base=re.sub(r'\{(.*?) => (.*?)\}',r'\1',f)
    f=re.sub(r'\{(.*?) => (.*?)\}',r'\2',f)
   else:base,f=f.split(' => ',1)
  if re.search(r'\.[jt]sx?$',f,re.I):fs.append([base,max(1,int(x)+int(y))])
 return i+'-'+row['pr'],fs
with ThreadPoolExecutor(4) as pool:dump('old-paths.json',dict(pool.map(process,rows)))

