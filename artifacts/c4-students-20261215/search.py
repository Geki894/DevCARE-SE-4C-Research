import sys,os,re,subprocess,json,time,hashlib,csv,datetime
from pathlib import Path
sys.path.insert(0,str(Path('../c4-eligibility-20261215').resolve()))
from fetch import *
queries=['"SWP391" "FPT University" in:readme','"WDP301" "FPT" in:readme','"FPT University" "capstone" in:readme','"CS732" "auckland" in:readme','"ohtuprojekti" in:readme','"CSC301" "Toronto" in:readme','"SWP391" in:name','"DAT250" in:readme','"SOFTENG 750" in:readme','"CS3216" "NUS" in:readme','"SWP391" "FPT" in:readme','"WDP301" in:name','"COMP30022" in:readme']
def search(k):
 f=data/('query-%02d.json'%k)
 if f.exists():return
 q=queries[k]+' is:public fork:false language:TypeScript language:JavaScript size:300..60000 pushed:2023-01-01..2026-12-14'
 fields='nameWithOwner description isFork diskUsage defaultBranchRef{name} primaryLanguage{name} pullRequests(states:MERGED){totalCount} createdAt pushedAt'
 result=gh('graphql','-f','query=query{search(type:REPOSITORY,first:55,query:'+json.dumps(q)+'){nodes{...on Repository{'+fields+'}}}}')['data']['search']['nodes']
 good=[r for r in result if r and r.get('pullRequests') and r['pullRequests']['totalCount']>=20]
 dump(f,dict(q=q,total=len(result),rows=good))
 print(k,len(result),len(good),[(r['nameWithOwner'],r['pullRequests']['totalCount']) for r in sorted(good,key=lambda r:-r['pullRequests']['totalCount'])[:5]],flush=True)
if __name__=='__main__':
 for k in range(len(queries)):
  try:search(k)
  except Exception as e:print(k,str(e)[:100])
  time.sleep(.6)
