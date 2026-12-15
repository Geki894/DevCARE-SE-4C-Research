from probe import *
# Every example is derived in RAM from a frozen HEAD file and is never a ground truth observation.
class Engine:
 def __init__(self,n):
  self.k=n
  self.p=subprocess.Popen(['node',n+'.cjs'],cwd=v1,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 def inspect(self,path,src):
  self.p.stdin.write(json.dumps(dict(name=path,code=src.decode('utf8'))).encode()+b'\n');self.p.stdin.flush()
  data=json.loads(self.p.stdout.readline());assert 'hits' in data,(self.k,path)
  return [[h[1:4] for h in data['hits'] if h[0]==j] for j in range(3)]
 def close(self):
  self.p.stdin.close();assert self.p.wait()==0
def main():
 sample={c['case'] for c in read('audit113.csv')}
 io=Reader();ts=Engine('reference');ox=Engine('oxc')
 probes=[('if (v) return 1;', 'if (v) { return 1; }'),
         ('return v ? 2 : v === 0 ? 3 : 4;','if (v) { return 2; } return v === 0 ? 3 : 4;'),
         ('return { v: v };','return { v };')]
 records=[]
 try:
  for x in load('diffs.json'):
   if x['case'] not in sample:continue
   p=sorted(x['files'])[0];src=io.get(x['folder'],x['head'],p)
   stem='__check_'+x['case'];assert stem.encode() not in src
   prefix=src+b'\n;\n';line=prefix.count(b'\n')+1
   def triplet(s):
    a=io.inspect(p.rsplit('.',1)[1],s);b=ts.inspect(p,s);c=ox.inspect(p,s)
    assert all(sorted(i)==sorted(j)==sorted(k) for i,j,k in zip(a,b,c,strict=True)),(x['case'],p)
    return a
   raw=triplet(src)
   for i,(fault,fix) in enumerate(probes):
    def inject(body):return triplet(prefix+('function '+stem+'(v) { '+body+' }\n').encode())
    added=inject(fault);clean=inject(fix)
    delta=[len(added[j])-len(raw[j]) for j in range(3)]
    assert delta==[int(i==j) for j in range(3)]
    assert sorted(added[i])[-1][0]==line and [len(z) for z in clean]==[len(z) for z in raw]
    records.append(dict(case=x['case'],file=p,rule=rules[i],line=line,added_delta=delta[i],fixed_delta=len(clean[i])-len(raw[i]),parsers=3))
 finally:
  io.close();ts.close();ox.close()
 save('controls.csv',records);print(len(records),'pairs')
if __name__=='__main__':main()
