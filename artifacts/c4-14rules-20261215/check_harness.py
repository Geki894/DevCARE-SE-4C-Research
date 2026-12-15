from crosscheck import *
import ast
def control():
 code=Path('../convention-scope-20261215/check.cjs').read_text(encoding='utf8')
 fixtures=ast.literal_eval('['+code.split('const positives=[',1)[1].split('];',1)[0]+']')
 paths=['src/p'+str(i)+'.ts' for i in range(len(fixtures)+2)]
 fixtures=[('export {};',x) for x in fixtures]
 def wrap(body):return 'async function get(){return false;} export async function check(){'+body+'return 0;}'
 for b,h in [('if(await get())return 1;','if(get())return 1;'),('await get();','get();')]:
  fixtures.append((wrap(b),wrap(h)))
 assert len(fixtures)==14
 for typed in (False,True):
  out=Path('control'+('-typed' if typed else '')+'.jsonl')
  if not out.exists():
   env=dict(os.environ);env['STUDY_TYPED']='1' if typed else ''
   samples=[]
   for mode in ['new','existing','fixed']:
    files=[dict(path=p,before=b if mode=='new' else h,after=h if mode!='fixed' else b,status='MODIFIED',changedLines=[1]) for p,(b,h) in zip(paths,fixtures)]
    ctx=[{p:p for p in paths}]*2
    samples.append(json.dumps(dict(pr=mode,base='base',head='head',files=files,ctx=ctx)))
   subprocess.run(['node',str(Path('scan.cjs').resolve()),'control'],input=('\n'.join(samples)+'\n').encode(),cwd=folders['S01'],env=env,check=True)
  positive,existing,fixed=[json.loads(l) for l in out.read_text(encoding='utf8').splitlines()]
  assert {x[0] for x in positive['hits']}=={i for i in rules.values() if i.startswith('ASYNC' if typed else 'CONV')}
  assert not existing['hits'] and not fixed['hits']
  print(out,'pass',len(positive['hits']))
if __name__=='__main__':control()
