from probe import *
def pairs():
 loc=load('locations.json');cases={x['case']:x for x in load('diffs.json')};rows={x['case']:x for x in read('audit113.csv')}
 io=Reader()
 def get(x,p,side,rule):
  f=x['files'][p]
  raw=io.get(x['folder'],x['head'] if side else x['base'],p if side else f['old'])
  src=raw.decode('utf-8-sig').split('\n')
  out=[]
  for j,k,end in loc[x['case']][p][side][rules.index(rule)]:
   first=src[j-1].encode('utf-16-le')[(k-1)*2:].decode('utf-16-le')
   out.append([j,' '.join((' '.join([first]+src[j:end])).split()),src[j-1].strip()])
  return out
 try:
  for i,v in enumerate(read(v1/'flags.csv')):
   key,p,r=v['case'],v['path'],v['rule'];x=cases[key];z=rows[key]
   left=get(x,p,0,r);right=get(x,p,1,r)
   def diff(a,b):
    remaining=Counter(re.sub(r'\s+','',s) for _,s,_ in a);new=[]
    for n,s,ln in b:
     val=re.sub(r'\s+','',s)
     if remaining[val]>0:remaining[val]-=1
     else:new.append([n,s,ln])
    return new
   yield dict(num=i+1,case=key,repo=z['repo'],pr=z['pr'],reference=z['reference_PR'],path=p,rule=r,reason=v['reason'],before=len(left),after=len(right),old=diff(right,left),new=diff(left,right))
 finally:io.close()
if __name__=='__main__':
 allcases=list(pairs())
 for row in allcases:
  if (row['reference'] not in sys.argv[1:3]):continue
  def brief(nodes):
   return ', '.join(str(n)+':'+l[:78] for n,s,l in nodes[:2])
  print(row['num'],row['rule'][:1],str(row['before'])+'>'+str(row['after']),len(row['old']),len(row['new']),brief(row['old']),' -> ',brief(row['new']))

