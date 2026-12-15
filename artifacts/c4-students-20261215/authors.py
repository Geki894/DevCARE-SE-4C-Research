from getdata import *
def users(r):
 try:
  tip=data/(r+'-ids.json')
  if tip.exists():return
  h=load(data/(r+'-history.json'))
  visited=set(git(r,'rev-list','--all').splitlines())
  bases={x['baseRefOid'] for x in h if x['mergedAt'] and x['baseRefOid'] in visited}
  for l in git(r,'rev-list','--parents','--all').splitlines():
   sha,*ps=l.split()
   if len(ps)==2:bases.add(ps[0])
  proc=subprocess.run(['git','-c','safe.directory='+folders[r].resolve().as_posix(),'-C',str(folders[r]),'rev-list','--no-merges','--stdin'],input='\n'.join(sorted(bases)).encode(),capture_output=True,check=True)
  shas=sorted(set(proc.stdout.decode().splitlines()))
  found={}
  for k in range(0,len(shas),75):
   part=shas[k:k+75]
   resp=gql(r,' '.join('c%d:object(oid:"%s"){...on Commit{author{user{id}}}}'%(j,v) for j,v in enumerate(part)))
   found.update({s:anon(((((resp.get('c'+str(j)) or {}).get('author') or {}).get('user')) or {}).get('id','')) for j,s in enumerate(part)})
  dump(tip,found);print(r,len(shas),sum(bool(x) for x in found.values()),flush=True)
 except Exception as e:print(r,str(e)[:120],flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(users,list(projects)))
