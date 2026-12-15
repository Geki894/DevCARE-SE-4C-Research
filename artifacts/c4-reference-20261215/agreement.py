from common import *
def score(pairs):
 n=len(pairs)
 if not n:return dict(n=0,agreement=None,kappa=None)
 hits=sum(a==b for a,b in pairs)
 pa=Counter(a for a,b in pairs);pb=Counter(b for a,b in pairs)
 chance=sum(pa[c]*pb[c] for c in ('0','1'))
 return dict(n=n,agreement=hits/n,kappa=(hits*n-chance)/(n*n-chance) if n*n!=chance else None)
def main(a,b):
 fields=['curly','no_nested_ternary','object_shorthand','decision']
 def parse(path):
  rows=read(path);D={x['case']:x for x in rows};assert len(D)==len(rows)
  for row in rows:
   assert row['coverage'] in ('FULL','PARTIAL') and row['evidence'].strip() and row['reviewed_utc']
   v=[row[k] for k in fields[:3]]
   assert set(v)<=set('01?')
   y='UNKNOWN' if row['coverage']!='FULL' or '?' in v else str(int('1' in v))
   assert y==row['decision']
  return D
 assert Path(a).resolve()!=Path(b).resolve()
 first,second=parse(a),parse(b)
 assert first.keys()==second.keys() and set(first) in [{x['case'] for x in read(p)} for p in ('reference.csv','review-A.csv')]
 assert first!=second,'The submissions are identical, including timestamps. Verify independent work.'
 reference={x['case']:x for x in read('reference.csv')}
 results={};pending=[]
 for k in fields:
  pairs=[(first[c][k],second[c][k]) for c in first if first[c]['coverage']==second[c]['coverage']=='FULL' and {first[c][k],second[c][k]}<={'0','1'}]
  results[k]=score(pairs)
 for c in first:
  x,y,t=first[c],second[c],reference[c]
  for k,j in zip(fields,rules+['label']):
   if x[k]!=y[k] or x[k]!=t[j] or x['coverage']!='FULL' or y['coverage']!='FULL':
    pending.append(dict(case=c,field=k,A=x[k],B=y[k],reference=t[j],resolved='',reason=''))
 results['cases_total']=len(first);results['requiring_adjudication']=len({p['case'] for p in pending})
 save('adjudicate.csv',pending,['case','field','A','B','reference','resolved','reason'])
 write('agreement.json',results);print(results)
if __name__=='__main__':main(*sys.argv[1:])
