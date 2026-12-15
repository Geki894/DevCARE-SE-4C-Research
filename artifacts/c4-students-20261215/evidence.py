from getdata import *
codes=['curly','no-nested-ternary','object-shorthand']
def inspect(r):
 ids=[x['number'] for x in load(data/(r+'-history.json')) if x['type']=='User' and x['mergedAt']]
 def process(ids):
  query='''timelineItems(first:10,itemTypes:[READY_FOR_REVIEW_EVENT,CONVERT_TO_DRAFT_EVENT,HEAD_REF_FORCE_PUSHED_EVENT,BASE_REF_CHANGED_EVENT]){nodes{__typename}}
 comments(first:12){totalCount nodes{body}}
 reviews(first:12){totalCount nodes{body}}
 reviewThreads(first:12){totalCount nodes{comments(first:2){nodes{body}}}}
 commits(last:1){nodes{commit{oid status{contexts{context state}} checkSuites(first:6){totalCount nodes{checkRuns(first:8){totalCount nodes{name conclusion annotations{totalCount}}}}}}}}'''
  try:
   obj=gql(r,' '.join('p%d:pullRequest(number:%d){%s}'%(v,v,query) for v in ids))
   out=[]
   for n in ids:
    d=obj['p'+str(n)]
    items=[i['body'] for k in ('comments','reviews') for i in d[k]['nodes']]+[i['body'] for th in d['reviewThreads']['nodes'] for i in th['comments']['nodes']]
    c=d['commits']['nodes'][0]['commit']
    runs=[j for s in c['checkSuites']['nodes'] for j in s['checkRuns']['nodes']]
    names=[x['name'] for x in runs]+[x['context'] for x in (c['status'] or {}).get('contexts',[])]
    out.append(dict(pr=n,head=c['oid'],events=[x['__typename'] for x in d['timelineItems']['nodes']],checked=len(items),truncated=any(d[k]['totalCount']>12 for k in ['comments','reviews','reviewThreads']),lint=sum(bool(re.search(r'\blint|eslint|prettier|styleguide|convention',x,re.I)) for x in items),codes=[z for z in codes if any(z in x.lower() for x in items)],checks=names,annotations=sum(x['annotations']['totalCount'] for x in runs)))
   return out
  except Exception as e:
   if len(ids)<2:print('miss',r,ids[0],str(e)[:90]);return []
   cut=len(ids)//2
   return process(ids[:cut])+process(ids[cut:])
 for n in range(0,len(ids),25):
  f=data/(r+'-signals-'+str(n)+'.json')
  if not f.exists():dump(f,process(ids[n:n+25]))
 print(r,'done',len(ids),flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(inspect,sys.argv[1:] or projects))
