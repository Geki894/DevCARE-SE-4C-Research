const fs = require('fs'), path = require('path'), readline = require('readline')
const root=path.resolve('../../DevCare-BE')
const ts=require('module').createRequire(path.join(root,'package.json'))('typescript')
const src=file=>fs.readFileSync(path.join(root,'src',file+'.ts'),'utf8')
function compile(text,extra={}){
  const out=ts.transpileModule(text,{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.CommonJS,esModuleInterop:true}}).outputText
  const result={}
  const limitedRequire=name=>{if(name==='typescript')return ts; throw Error(name)}
  new Function('exports','require',...Object.keys(extra),out)(result,limitedRequire,...Object.values(extra))
  return result
}
const {functionBaseline}=compile(src('common/function-baseline'))
const {measureFunctionComplexity}=compile(src('common/ast-complexity'))
const worker=src('worker-runtime/socket-worker-client')
const start=worker.indexOf('type FunctionMetric = '), end=worker.indexOf('export function parsePatchChangedLines')
if(start<0||end<start)throw Error('BE source changed')
const {functionMetrics}=compile(worker.slice(start,end)+'\nexport {functionMetrics}',{ts,measureFunctionComplexity})
const patterns=src('modules/analysis/contracts/analysis-contracts').match(/testPatterns: \[(.*?)\]/)[1].split(',').map(s=>s.trim().replaceAll("'",""))
function analyze(files){
  const rows=[]
  let errors=0
  for(const {p,a,b,spans} of files){
    function metrics(text){
      const t=ts.createSourceFile(p,text,ts.ScriptTarget.Latest,true)
      errors+=t.parseDiagnostics.length
      return functionMetrics(t,p)
    }
    const h=metrics(b), base=metrics(a)
    const test=patterns.some(x=>p.toLowerCase().includes(x))
    for(const f of h){
      if(!spans.some(([,,s,n])=>n && f.lineStart<s+n && f.lineEnd>=s))continue
      const match=functionBaseline(f,h,base)
      rows.push({p,start:f.lineStart,end:f.lineEnd,cc:f.cyclomaticComplexity,test,amb:match.ambiguous,d:Math.max(0,f.complexity-(match.value?.complexity??0))})
    }
  }
  const pp=rows.filter(i=>!i.test), sub=pp.length?pp:rows, ambiguous=sub.filter(i=>i.amb).length
  return {cc:errors?null:sub.reduce((s,f)=>s+f.cc,0),detail:sub.map(({p,start,end,cc})=>[p,start,end,cc]),symbols:sub.length,ambiguous,errors,delta:errors||ambiguous?'':sub.reduce((s,i)=>s+i.d,0)}
}
console.error('TypeScript',ts.version,patterns)
readline.createInterface({input:process.stdin}).on('line',line=>console.log(JSON.stringify(analyze(JSON.parse(line)))))


