const {assess,compare}=require('./evidence-core.cjs')
const rows=JSON.parse(require('fs').readFileSync(0,'utf8'))
const pass=rows.map(pr=>assess(pr))
const out=rows.map((pr,j)=>{
  const ref=pass.filter((_,i)=>rows[i].repo!==pr.repo)
  const benchmark={churn:ref.map(x=>x.c1.churn),cc:ref.map(x=>x.c2.cc)}
  return {id:pr.id,repo:pr.repo,pr:pr.pr,opened:pr.opened,...assess(pr,benchmark)}
})
for (const repo of new Set(rows.map(r=>r.repo))) {
  const group=out.filter(p=>p.repo===repo).sort(compare)
  group.forEach((p,i)=>{p.rank=i+1;p.size=group.length})
}
process.stdout.write(JSON.stringify(out))
