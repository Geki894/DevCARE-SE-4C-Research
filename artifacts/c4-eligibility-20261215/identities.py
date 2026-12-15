from fetch import *
from collections import Counter
from datetime import datetime
folders['S01']=Path('../../DevCare-BE')
def scan(id):
 # Query server-resolved author IDs. Suppress names/emails, hash provider IDs as for PR openers.
 tip='f1b1845a' if id=='S01' else load('tips.json')[id]['tip']
 revs=git(id,'rev-list',tip).splitlines()
 def chunk(n):
  f=data/(id+'-ids-'+str(n)+'.json')
  if f.exists():return
  z=revs[n:n+60];res=gql(id,' '.join('c%d:object(oid:"%s"){...on Commit{author{user{id}}}}'%(j,v) for j,v in enumerate(z)))
  ids={v:anon(((((res.get('c'+str(j)) or {}).get('author') or {}).get('user')) or {}).get('id','')) for j,v in enumerate(z)}
  dump(f,ids)
 with ThreadPoolExecutor(2) as pool:list(pool.map(chunk,range(0,len(revs),60)))
 print(id,len(revs),'complete',flush=True)
if __name__=='__main__':
 for id in sys.argv[1:]:scan(id)

