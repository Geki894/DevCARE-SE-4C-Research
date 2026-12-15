from pathlib import Path
import sys,collections,statistics as st,math,itertools,bisect
import numpy as np
ref=Path('../c4-reference-20261215');prev=Path('../devcare-c4-context-20261215')
sys.path.insert(0,str(ref.resolve()))
from common import read,save,write,load,sha,root,rules
for name,h in load(prev/'manifest.json').items():assert sha((prev/name).read_bytes())==h
people={r['head']:r for r in read(root/'sample.csv')}
meta={x['case']:x for x in read('metadata.csv')}
uid={i:people[x['head']]['uid'] for i,x in meta.items()}
fs=collections.defaultdict(list)
refs=collections.defaultdict(lambda:collections.defaultdict(list))
for f in load('files.json'):
    i=f['case']
    f['sites']=[tuple(h) for h in f['sites']]
    f['hits']=set(tuple(h) for h in f['hits'])
    f['warnings']=[tuple(h) for h in f['warnings']]
    for j,l,c in f['hits']:refs[i][j].append((f['path'],l,c))
    fs[i].append(f)
assert len(meta)==len(fs)==813
past=collections.defaultdict(list)
for i,x in meta.items():
    assert x['opened']<=x['merged']
    for j in refs[i]:past[x['repo'],uid[i],j].append((x['merged'],i))
for key in past:past[key].sort()
rates={(r['case'],rules.index(r['rule'])):r for r in read(prev/'history.csv')}
sets=collections.defaultdict(list)
decisions={}
for x in read(prev/'decision.csv'):
    i=x['case'];sets[x['split']].append(i)
    if x['split']!='time':
        decisions[i]=x
        if x['split']=='repo' and int(x['rank'])<=int(x['K10']):sets['top10'].append(i)
assert [len(sets[k]) for k in ('repo','time','extra','top10')]==[629,189,105,69]
assert set(sets['time'])<=set(sets['repo']) and not set(sets['repo'])&set(sets['extra'])
prev_inputs={x['case']:x for x in read(prev/'inputs.csv')}
links=collections.defaultdict(set)
for r in read(ref/'links.csv'):links[r['case']].add(r['past_case'])
def pos(h):return (h[1],h[2],h[0])
def ordered(files,tag,qa,qp,warning=False):
    def key(f):
        if tag=='path':return (f['path'],)
        score=0
        if tag in ['author','pool']:
            q=qa if tag=='author' else qp
            score=math.fsum(sum(h[0]==j for h in f['sites'])*q[j] for j in range(3))
        if tag=='count':score=len(f['sites'])
        return (-score,-f['churn'],f['path'])
    return sorted((f for f in files if f['warnings' if warning else 'sites']),key=key)
def walk(files,tag,qa,qp,rerank=False,lint=False):
    visited=0;opened=0;winner='';line='';first_file='';first_pos=''
    for f in ordered(files,tag,qa,qp,lint):
        opened+=1
        if not first_file:first_file=f['path']
        q=qa if tag=='author' else qp
        nodes=sorted(f['warnings' if lint else 'sites'],key=lambda h:(-q[h[0]] if rerank else 0,*pos(h)))
        for h in nodes:
            visited+=1
            if (h in f['hits'] if not lint else any(h[:2]==z[:2] for z in f['hits'])):
                winner=f['path'];line=h[1];first_pos=visited;break
        if winner:break
    return dict(opened=opened,inspected=visited,reached=int(bool(winner)),first_file=first_file,hit_file=winner,hit_line=line,first_hit=first_pos,hit5=int(bool(winner) and visited<=5))
traces=[];steps={};info={};lookup=[];lintstats=[]
for i,d in decisions.items():
    x=meta[i];r=x['repo'];u=uid[i]
    y=int(d['label']);assert int(bool(refs[i]))==y
    history=sorted([p for p,m in meta.items() if uid[p]==u and m['repo']==r and m['merged']<x['opened']],key=lambda p:(meta[p]['merged'],p),reverse=True)
    if i in links:assert set(history)==links[i]
    assert len(history)==int(prev_inputs[i]['prior'])
    qa=[];qp=[]
    for j in range(3):
        pr=rates[i,j]
        a=sum(len(refs[p].get(j,[])) for p in history)
        n=sum(sum(h[0]==j for h in f['sites']) for p in history for f in fs[p])
        assert a==int(pr['past_positive']) and n==int(pr['past_sites'])
        qa.append((a+1)/(n+2));qp.append(float(pr['pooled']))
        if j not in refs[i]:continue
        prior=next((p for p in history if j in refs[p]),'')
        keys=past[r,u,j]
        ix=bisect.bisect_left(keys,(x['opened'],''))
        assert (keys[ix-1][1] if ix else '')==prior
        current_path,cur_line,cur_col=min(refs[i][j])
        before_path,before_line,before_col=min(refs[prior][j]) if prior else ('','','')
        lookup.append(dict(case=i,repo=r,pr=x['pr'],rule=rules[j],path=current_path,line=cur_line,opened=x['opened'],k=a,n=n,
            prior_case=prior,prior_pr=meta[prior]['pr'] if prior else '',prior_merged=meta[prior]['merged'] if prior else '',prior_path=before_path,prior_line=before_line,
            record_count=len(history),sequential=history.index(prior)+1 if prior else len(history),direct=int(bool(prior))))
    sites=sum(len(f['sites']) for f in fs[i]);files=sum(bool(f['sites']) for f in fs[i])
    assert sites==int(prev_inputs[i]['sites']) and files==int(prev_inputs[i]['eligible_files'])
    L=sum(int(rates[i,j]['sites'])*qa[j] for j in range(3))
    assert abs(L/(1+L)-float(d['C4']))<1e-12
    assert abs(.32*float(d['C1'])+.24*float(d['C2'])+.18*float(d['C3'])+.26*L/(1+L)-float(d['score']))<=.000000501
    info[i]=dict(case=i,repo=r,pr=x['pr'],y=y,sites=sites,files=files,warnings=sum(len(f['warnings']) for f in fs[i]))
    for method in ['author','pool','churn','count','path','author_rule','pool_rule','lint_path','lint_author','lint_pool']:
        warn=method.startswith('lint_');rerank=method.endswith('_rule') or (warn and method!='lint_path')
        key=method.replace('lint_','').replace('_rule','')
        res=walk(fs[i],key,qa,qp,rerank,warn)
        if not warn:assert res['reached']==y
        if not y and not warn:assert res['inspected']==sites and res['opened']==files
        if method in ['author','pool'] and files:
            assert int(res['opened']==1 and y)==int(prev_inputs[i]['first_'+method])
        traces.append(dict(**info[i],method=method,**res))
        steps[i,method]=res
    hits={(f['path'],j,l) for f in fs[i] for j,l,c in f['hits']}
    warnings={(f['path'],j,l) for f in fs[i] for j,l,c in f['warnings']}
    lintstats.append(dict(case=i,truth=len(hits),warnings=len(warnings),missed=len(hits-warnings),other=len(warnings-hits)))
save('walk.csv',traces);save('previous.csv',lookup);save('lint.csv',lintstats)
save('samples.csv',[dict(split=tag,**info[i]) for tag,ids in sets.items() for i in ids])
rng=np.random.default_rng(20261215)
diff=[];sensitivity=[];summ=[];repeats=[];out=[]
for tag,ids in sets.items():
    subset=[x for x in lookup if x['case'] in ids];known=[x for x in subset if x['prior_case']]
    pos=[i for i in ids if info[i]['y']]
    logs=[x for x in lintstats if x['case'] in ids]
    def total(data,k):return sum(x[k] for x in data)
    recs=dict(split=tag,n=len(ids),positive=len(pos),pairs=len(subset),linked=len(known),pr_linked=len(set(x['case'] for x in known)),pairs_skip_older=sum(x['sequential']>=2 for x in known),seq_known=total(known,'sequential'),seq_all=total(subset,'sequential'),seq_direct=len(known),median_known=st.median(x['sequential'] for x in known) if known else 0,
      lint_lines=total(logs,'warnings'),v1_lines=total(logs,'truth'),missed=total(logs,'missed'),other=total(logs,'other'),flagged_negative=sum(bool(info[i]['warnings']) and not info[i]['y'] for i in ids))
    repeats.append(recs)
    print(recs)
    for sample,block in [('multi',[i for i in pos if info[i]['files']>=2]),('positive',pos),('all',ids),('negative',[i for i in ids if not info[i]['y']]),('lint_choice',[i for i in pos if info[i]['warnings']>=2])]:
        if not block:continue
        groups=sorted({info[i]['repo'] for i in block})
        indices=[[z for z,i in enumerate(block) if info[i]['repo']==g] for g in groups]
        idx=rng.integers(0,len(groups),(20000,len(groups)))
        count=np.array(list(map(len,indices)))[idx].sum(axis=1)
        for method in ['author','pool','churn','count','path','author_rule','pool_rule','lint_path','lint_author','lint_pool']:
            a=[steps[i,method] for i in block]
            summ.append(dict(split=tag,sample=sample,method=method,n=len(a),groups=len(groups),files=total(a,'opened'),mean_files=st.mean(x['opened'] for x in a),median_files=st.median(x['opened'] for x in a),positions=total(a,'inspected'),mean_positions=st.mean(x['inspected'] for x in a),median_positions=st.median(x['inspected'] for x in a),file1=sum(x['opened']==1 and x['reached'] for x in a),hit5=total(a,'hit5'),reached=total(a,'reached')))
        for method,control in [('author','pool'),('author','churn'),('author','count'),('author','path'),('author_rule','pool_rule'),('author_rule','author'),('pool_rule','pool'),('lint_author','lint_path'),('lint_author','lint_pool')]:
            for endpoint in ['opened','inspected','hit5']:
                sign=-1 if endpoint=='hit5' else 1
                d=np.array([(steps[i,control][endpoint]-steps[i,method][endpoint])*sign for i in block])
                bygroup=np.array([d[a].sum() for a in indices]);sim=bygroup[idx].sum(1)/count
                lo,hi=np.quantile(sim,[.025,.975]) if len(groups)>2 else ('','')
                diff.append(dict(split=tag,sample=sample,method=method,control=control,endpoint=endpoint,n=len(block),win=int((d>0).sum()),tie=int((d==0).sum()),loss=int((d<0).sum()),net=int(d.sum()),average=d.mean(),median=st.median(d.tolist()),lo=lo,hi=hi))
                if sample=='multi' and method=='author' and control in ['pool','churn'] and endpoint!='hit5':
                    for g,b in zip(groups,indices):
                        sensitivity.append(dict(split=tag,repo=g,control=control,endpoint=endpoint,n=len(b),net=int(d[b].sum()),without_repo=int(d.sum()-d[b].sum())))
                    print(tag,control,endpoint,len(block),d.sum(),d.mean(),lo,hi)
save('summary.csv',summ);save('paired.csv',diff);save('groups.csv',sensitivity);save('history-summary.csv',repeats)
