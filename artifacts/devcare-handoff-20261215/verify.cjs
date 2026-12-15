// Standalone oracle for the research bundle. Run locally with Node from this folder.
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const get=f=>JSON.parse(fs.readFileSync(f,'utf8'))
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const P=get('policy.json'),R=get('reference.json')
assert.equal(hash('reference.json'),P.referenceSHA256)
assert.equal(P.version,R.version)
assert.deepEqual(P.weights,get('expert_mean_weights.json').mean_weights)
const budgets=get('review-budget.json').fractions
assert.deepEqual(P.percentiles,[50,100*(1-budgets.TOP_20),100*(1-budgets.TOP_10)])
const ordered=fs.readFileSync('ordered.csv','utf8').trim().split(/\r?\n/).slice(1)
assert.equal(ordered.length,R.n)
assert.deepEqual(P.ranks.map(rank=>Number(ordered[rank-1].split(',')[2])),P.inclusiveMinimums)
const bands=P.bands
function band(s,b=P.inclusiveMinimums){return bands[b.filter(t=>s>=t).length]}
function calculate(raw,m,author,ref){
  const count=x=>Number.isSafeInteger(x)&&x>=0
  assert(raw.length===3&&m.length===3&&author.length===3&&[...raw,...m].every(count))
  assert.equal(m.reduce((a,b)=>a+b),raw[2])
  const parts=['churn','branches','sites'].map((metric,j)=>{
    const hist=ref.histograms[metric],N=ref.n,x=raw[j]
    assert(N>0&&hist.reduce((s,[v,n])=>s+n,0)===N)
    const less=hist.reduce((s,[v,n])=>s+(v<x?n:0),0),equal=hist.find(([v])=>v===x)?.[1]??0
    const value=x===0?0:(less+equal/2)/N,weight=P.weights[j]
    return {metric,raw:x,less,equal,N,value,weight,term:value*weight}
  })
  const rules=P.ruleOrder.map((rule,j)=>{
    let [k,n]=author[j]
    assert(count(k)&&count(n)&&k<=n)
    const source=n?'AUTHOR':'REFERENCE'
    if(!n)[k,n]=ref.ruleCounts[rule]
    assert(count(k)&&count(n)&&k<=n&&n>0)
    const q=(k+1)/(n+2)
    return {rule,m:m[j],k,n,source,q,mq:m[j]*q}
  })
  const L=rules.reduce((s,r)=>s+r.mq,0),value=L/(1+L),weight=P.weights[3]
  const c4={rules,L,value,weight,term:value*weight}
  return {parts,c4,score:Number((parts.reduce((t,p)=>t+p.term,0)+c4.term).toFixed(6))}
}
const vectors=get('vectors.json')
for(const d of vectors){
  const a=calculate(d.raw,d.m,d.author,R)
  assert.equal(a.score,d.score);assert.equal(band(a.score),d.level)
}
for(const f of ['F04-32','F21-44']){
  const t=get('examples/'+f+'.json'),x=t.convention,ref='examples/'+x.referenceId+'.json'
  assert.equal(hash(ref),x.referenceSHA256)
  const files=x.evidence.files
  const loc=[0,1,2,3].map(i=>files.reduce((s,p)=>s+p.locations[i].length,0))
  const raw=[files.flatMap(f=>f.spans).reduce((s,z)=>s+z[1]+z[3],0),loc[3],loc[0]+loc[1]+loc[2]]
  assert.equal(x.priorPRs,x.priorEvidence.length)
  assert(x.priorEvidence.every(p=>p.merged<x.asOf))
  const history=[0,1,2].map(j=>[0,1].map(i=>x.priorEvidence.reduce((s,r)=>s+r.counts[j][i],0)))
  const a=calculate(raw,loc.slice(0,3),history,get(ref))
  for(const k of ['parts','c4','score'])assert.deepEqual(a[k],x[k])
  assert.equal(t.score,a.score);assert.equal(t.level,band(t.score,x.inclusiveMinimums))
  assert.equal(x.conventionLevel,t.level)
  assert.equal(t.confidence,null)
}
for(const [j,x] of P.inclusiveMinimums.entries()){
  assert.equal(band(x-.000001),bands[j]);assert.equal(band(x),bands[j+1]);assert.equal(band(x+.000001),bands[j+1])
}
const empty=[[0,0],[0,0],[0,0]]
assert.equal(calculate([0,0,0],[0,0,0],empty,R).score,0)
assert.throws(()=>calculate([1,null,0],[0,0,0],empty,R))
assert.throws(()=>calculate([1,1,0],[0,0,0],[[2,1],[0,0],[0,0]],R))
const mixed=calculate([1,1,2],[1,0,1],[[0,1],[0,0],[0,0]],R)
assert.equal(mixed.c4.rules[0].source,'AUTHOR')
assert.equal(mixed.c4.rules[2].source,'REFERENCE')
const samples={
 'missing':{status:'UNDETERMINED',score:null,level:null,confidence:null,reasonCodes:['HISTORY_UNAVAILABLE'],convention:null},
 'incident':{status:'UNDETERMINED',score:null,level:'CRITICAL',confidence:null,reasonCodes:['INDICATOR_DATA_MISSING','VERIFIED_SECRET_EXPOSURE'],convention:null},
 'student':{status:'COMPLETE',score:null,level:'MEDIUM',confidence:null,reasonCodes:[],convention:null},
 'floor':{status:'COMPLETE',score:0,level:'MEDIUM',confidence:null,reasonCodes:['POLICY_RISK_FLOOR','SECURITY_BOUNDARY_CHANGED'],convention:null}
}
// Control fixtures are synthetic. The floor example below has an empty JS file added.
samples.floor.convention={version:P.version,referenceId:R.version,referenceSHA256:P.referenceSHA256,inclusiveMinimums:P.inclusiveMinimums,
 asOf:'2026-12-16T00:00:00Z',priorPRs:0,history:'NO_SITES',...calculate([0,0,0],[0,0,0],empty,R),conventionLevel:'LOW',priorEvidence:[],
 evidence:{baseSha:'a'.repeat(40),headSha:'b'.repeat(40),files:[{path:'empty.js',previous:'empty.js',spans:[],locations:[[],[],[],[]]}],findings:[]}}
for(const [key,obj] of Object.entries(samples))fs.writeFileSync('examples/synthetic-'+key+'.json',JSON.stringify(obj,null,2)+'\n')
console.log('OK:',vectors.length,'scores and bands; 2 evidence replays; 9 boundary checks; zero, mixed and invalid inputs.')

