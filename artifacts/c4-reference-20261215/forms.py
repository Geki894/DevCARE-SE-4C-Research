from common import *
def make():
 idx=load('index.json');mapping={x['case']:x for x in idx}
 for tag in 'AB':
  rows=[]
  for q in read('full-'+tag+'.csv'):
   x=mapping[q['case']]
   files=[[f['path'],f['previous'] if f['kind']!='A' else '',', '.join(str(l)+'+'+str(n) for _,_,l,n in f['spans'] if n)] for f in x['files']]
   rows.append([q['case'],q['repo'],q['base'],q['head'],files])
  count=len(read('review-'+tag+'.csv'))
  safe=json.dumps(rows,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
  page=Path('review.template').read_text(encoding='utf8').replace('__TAG__',tag).replace('__N__',str(count)).replace('__DATA__',safe)
  Path('Reviewer-'+tag+'.html').write_text(page,encoding='utf8')
if __name__=='__main__':make()
