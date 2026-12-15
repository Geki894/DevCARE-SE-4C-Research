from assess import *
codes=['curly','no-nested-ternary','object-shorthand']
def collect(r):
 rows=[x for f in data.glob(r+'-signals-*.json') for x in load(f) if x['truncated'] or x['annotations']]
 results=[]
 for off in range(0,len(rows),5):
  take=rows[off:off+5]
  def query(x):
   fields=''
   if x['truncated']:
    fields+=' comments(first:100){totalCount nodes{body}} reviews(first:100){totalCount nodes{body}} reviewThreads(first:80){totalCount nodes{comments(first:12){nodes{body}}}}'
   if x['annotations']:
    fields+=' commits(last:1){nodes{commit{checkSuites(first:10){nodes{checkRuns(first:12){nodes{annotations(first:30){totalCount nodes{message}}}}}}}}}'
   return 'p%d:pullRequest(number:%d){%s}'%(x['pr'],x['pr'],fields)
  obj=gql(r,' '.join(query(x) for x in take))
  for x in take:
   v=obj['p'+str(x['pr'])];items=[];ann=[];trunc=False
   if x['truncated']:
    items=[i['body'] for k in ['comments','reviews'] for i in v[k]['nodes']]+[j['body'] for t in v['reviewThreads']['nodes'] for j in t['comments']['nodes']]
    trunc=any(v[k]['totalCount']>len(v[k]['nodes']) for k in ['comments','reviews','reviewThreads'])
   if x['annotations']:
    anns=[j['annotations'] for suite in v['commits']['nodes'][0]['commit']['checkSuites']['nodes'] for j in suite['checkRuns']['nodes']]
    ann=[a['message'] for z in anns for a in z['nodes']]
    trunc=trunc or any(z['totalCount']>len(z['nodes']) for z in anns)
   results.append(dict(pr=x['pr'],comments=len(items),annotations=len(ann),limited=trunc,codes=[c for c in codes if any(c in t.lower() for t in items+ann)]))
 dump(data/(r+'-expanded.json'),results);print(r,len(results),sum(x['annotations'] for x in results),sum(x['limited'] for x in results),sum(bool(x['codes']) for x in results),flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(collect,['F04','F06','F08','W01']))
