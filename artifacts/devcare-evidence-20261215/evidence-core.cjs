'use strict'
// Research core. Only file churn is used to prioritize PRs. Higher comes first.
function count(n) {
  if (!Number.isSafeInteger(n) || n < 0) throw new Error('Invalid count')
  return n
}
function total(arr, key) { return arr.reduce((s,x)=>s+count(x[key]),0) }
function mid(value,reference) {
  if (value==null||!reference?.length) return null
  count(value)
  const less=reference.filter(x=>count(x)<value).length
  const equal=reference.filter(x=>x===value).length
  return {less,equal,n:reference.length,percent:100*(less+equal/2)/reference.length}
}
function assess(pr,benchmark) {
  const files=pr.files?.length && pr.completeScope ? pr.files:null
  const plus=files?total(files,'plus'):null, minus=files?total(files,'minus'):null
  const churn=files?plus+minus:null
  const cc=Array.isArray(pr.functions)?total(pr.functions,'cc'):null
  const rules=['curly','no-nested-ternary','object-shorthand']
  const findings=[]
  let measured=!!files
  for (const f of files||[]) for (const rule of rules) {
    const r=f.rules?.[rule]
    if (!r || r.base==null || r.head==null || !Array.isArray(r.addedLines)) { measured=false;continue }
    if (count(r.head)>count(r.base) && r.addedLines.length)
      findings.push({path:f.path,rule,base:r.base,head:r.head,lines:r.addedLines.map(count)})
  }
  const history=pr.history||[]
  const seen=new Set()
  for (const h of history) {
    if (h.id===pr.id || !h.id || seen.has(h.id) || h.repo!==pr.repo || h.uid!==pr.uid ||
        !(Date.parse(h.merged)<Date.parse(pr.opened)) || ![0,1].includes(h.y)) throw Error('Invalid prior PR')
    seen.add(h.id)
  }
  return {
    version:'review-evidence-v2-research',priorityLines:churn,
    c1:{plus,minus,churn,position:mid(churn,benchmark?.churn)},
    c2:{cc,functions:pr.functions?.length??null,position:mid(cc,benchmark?.cc)},
    c3:{flag:measured?Number(findings.length>0):null,findings},
    c4:history.length?{prior:history.length,positive:total(history,'y')}:null
  }
}
function compare(a,b) {
  if (a.priorityLines==null || b.priorityLines==null) throw Error('Separate unscored PRs before ranking')
  return b.priorityLines-a.priorityLines || Date.parse(a.opened)-Date.parse(b.opened) || a.pr-b.pr
}
if(typeof module!=='undefined')module.exports={assess,compare,mid}
