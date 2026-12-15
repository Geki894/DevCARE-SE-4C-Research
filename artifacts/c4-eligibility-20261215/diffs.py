from inventory import *
from concurrent.futures import ThreadPoolExecutor
import sys
def diff(row):
 i=row['repo'];a,b=row['base_parent'],row['head_parent']
 # Use common ancestor for PR-only diff; do not infer the opening SHA from these parents.
 mb=git(i,'merge-base',a,b).strip()
 lines=git(i,'diff','--name-status','-M',mb,b,'--').splitlines()
 js=[]; added=0;gone=0
 for l in lines:
  v=l.split('\t')
  if not re.search(r'\.[jt]sx?$',v[-1],re.I):continue
  if v[0]=='D':gone+=1;continue
  if v[0]=='A':added+=1
  js.append(v[1] if v[0]!='A' else None)
 return {k:row[k] for k in ('repo','pr')}|dict(mb=mb,files=len(lines),js_head=len(js),js_added=added,js_existing=len(js)-added,js_deleted=gone)
if __name__=='__main__':
 with ThreadPoolExecutor(5) as pool:rows=list(pool.map(diff,readcsv('markers.csv')))
 csvout('diffs.csv',rows)
 print('PRs with JS/TS',sum(r['js_head']>0 for r in rows),'with existing JS/TS',sum(r['js_existing']>0 for r in rows))

