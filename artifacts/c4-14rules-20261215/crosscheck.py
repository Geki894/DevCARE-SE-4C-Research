from pairs import *
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
rules={r['ruleId']:r['id'] for r in load('../../DevCare-BE/config/review-priority-policy.json')['rules'] if r['id'].startswith(('CONV','ASYNC'))}
assert len(rules)==14
be=readcsv(old/'ci-trial.csv')
def check(r):
 base=r['base'];head=r['sha']
 ci=load(old/'data'/('S01-lint-'+r['run']+'.json'))
 fs=load(old/'data'/('S01-pair-'+r['run']+'.json'))
 assert fs['parents']==[base,head] and ci['pr_ref']==r['pr'] and ci['checkout']==r['checkout']
 try:mb=git('S01','merge-base',base,head).strip()
 except subprocess.CalledProcessError:mb=''
 return dict(pr=r['pr'],run=r['run'],base=base,head=head,mb=mb,aligned=int(base==mb),CI_rules='|'.join(sorted(set(rules[z['rule']] for z in ci['diagnostics'] if z['rule'] in rules))),abc=int(all(r[k] for k in ['A','B','C'])),uid=r['uid'],when=r['when'],completed=r['completed'])
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:obs=list(pool.map(check,[r for r in be if r['verified_pair']=='1']))
 for r in obs:
  r['older_in_pool']=sum(t['uid']==r['uid'] and t['pr']!=r['pr'] and t['aligned'] and t['abc'] and t['completed']!='' and t['completed']<r['when'] for t in obs)
 csvout('be-pairs.csv',obs)
 print(Counter((x['aligned'],x['abc'],bool(x['older_in_pool'])) for x in obs),len(set(x['uid'] for x in obs)))
 checks=Counter(z['rule'] for p in (old/'data').glob('S01-lint-*.json') for z in load(p)['diagnostics'])
 fe=[q for p in Path('data').glob('quality-*.json') for q in load(p)]
 meta=dict(BE_logs=len(list((old/'data').glob('S01-lint-*.json'))),BE_diagnostics=checks,BE_overlap=sorted(set(checks)&set(rules)),FE_runs=load('fe-runs.json')['total'],FE_read=sum(x['read'] for x in fe),FE_rule_mention=sum(bool(x['mentions']) for x in fe),FE_lints=Counter(x['lint'] for x in fe))
 dump('ci-evidence.json',meta);print(meta)
