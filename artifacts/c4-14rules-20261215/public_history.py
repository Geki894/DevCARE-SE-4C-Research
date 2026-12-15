from verify import *
def main():
 rows=readcsv('public.csv')
 urls=list(dict.fromkeys(x['url'] for x in rows if int(x['head'])))
 out=[]
 for i in range(0,len(urls),5):
  q=[]
  for j,url in enumerate(urls[i:i+5]):
   _,_,_,own,name,_,n=url.split('/')
   assert re.fullmatch(r'[\w.-]+',own) and re.fullmatch(r'[\w.-]+',name) and n.isnumeric()
   q.append('p%d:repository(owner:"%s",name:"%s"){pullRequest(number:%s){'%(j,own,name,n)+basic+''' files(first:100){totalCount nodes{path changeType}} commits(last:1){nodes{commit{checkSuites(first:8){nodes{checkRuns(first:15){nodes{name conclusion}}}}}}}}}''')
  resp=gh('graphql','-f','query=query {'+' '.join(q)+'}')['data']
  for j,url in enumerate(urls[i:i+5]):
   p=reducePR(resp['p'+str(j)]['pullRequest'])
   fs=p['files']['nodes']
   checknames=[r['name'] for c in p['commits']['nodes'] for suite in c['commit']['checkSuites']['nodes'] for r in suite['checkRuns']['nodes']]
   scope=[f for f in fs if f['changeType']!='DELETED' and re.search(r'\.(js|jsx|ts|tsx|mjs|cjs)$',f['path'],re.I)]
   out.append(dict(url=url,repo=url.split('/pull/')[0],uid=p['uid'],created=p['createdAt'],merged=p['mergedAt'],head=p['headRefOid'],changed=len(scope),modified=sum(x['changeType']=='MODIFIED' for x in scope),allfiles=len(fs)==p['files']['totalCount'],lintcheck=any(re.search(r'lint',n,re.I) for n in checknames)))
 for r in out:
  r['prior_in_sample']=sum(t['repo']==r['repo'] and r['uid'] and r['uid']==t['uid'] and bool(t['merged']) and t['merged']<r['created'] for t in out)
 csvout('anchored.csv',out)
 print(len(out),sum(bool(x['prior_in_sample']) for x in out))
if __name__=='__main__':main()
