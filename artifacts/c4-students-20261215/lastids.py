from getdata import *
def fill(r):
 d=data/(r+'-extra.json')
 if d.exists():return
 k=load(data/(r+'-ids.json'))
 shas=sorted(set(git(r,'rev-list','--all','--no-merges').splitlines())-set(k))
 found={}
 for off in range(0,len(shas),65):
  part=shas[off:off+65]
  resp=gql(r,' '.join('c%d:object(oid:"%s"){...on Commit{author{user{id}}}}'%(j,v) for j,v in enumerate(part)))
  found.update({s:anon(((((resp.get('c'+str(j)) or {}).get('author') or {}).get('user')) or {}).get('id','')) for j,s in enumerate(part)})
 dump(d,found);print(r,len(shas),flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:list(pool.map(fill,projects))
