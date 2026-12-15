const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),be=require('node:module').createRequire(path.resolve('package.json'));
be('ts-node/register/transpile-only');
const {analyzeEslintComparison}=be('./src/worker-runtime/eslint-comparison');
const {isEslintAdvisoryPath}=be('./src/modules/analysis/analyzers/eslint-static-analyzer.service');
const {evaluateTypedPromises}=be('./src/worker-runtime/typed-promises-engine');
const {collectTypedContext}=be('./src/worker-runtime/typed-promises-context');
const rules=new Map(be('./config/review-priority-policy.json').rules.filter(x=>/^(CONV|ASYNC)/.test(x.id)).map(x=>[x.ruleId,x.id]));
const repo=process.argv[2],typed=!!process.env.STUDY_TYPED;
const output=path.join(__dirname,repo+(typed?'-typed':'')+'.jsonl');
const tmp=fs.realpathSync(os.tmpdir());
const blobs=new Map();
async function run(data){
 const {files,ctx,extra,...out}=data;
 if(extra)for(const [k,v] of Object.entries(extra))blobs.set(k,v);
 const list=files.filter(x=>isEslintAdvisoryPath(x.path));
 out.files=list.length;out.hits=[];
 if(!list.length)return out;
 const baseSources=new Map(),headSources=new Map(),changedLines=new Map(),items=[];
 for(const x of list){
  if(x.status!=='ADDED')baseSources.set(x.path,x.before);
  headSources.set(x.path,x.after);changedLines.set(x.path,new Set(x.changedLines));
  items.push({path:x.path,status:x.status,changedLines:x.changedLines})
 }
 const inputs={baseSha:data.base,headSha:data.head,files:items};
 if(typed){
  const getContext=(sha,sources,tree)=>collectTypedContext({
   listRepositoryTree:async()=>({files:Object.keys(tree).map(path=>({path})),truncated:false}),
   getRepositoryFile:async(o,r,p)=>typeof blobs.get(tree[p])==='string'?{content:blobs.get(tree[p])}:null
  },{owner:'local',repo,sha,sources,installationId:'local'});
  const base=await getContext(data.base,baseSources,ctx[0]),head=await getContext(data.head,headSources,ctx[1]);
  const t=await evaluateTypedPromises({...inputs,base,head});
  out.status=t.status;out.context=t.context;out.complete=t.fileCoverage.filter(f=>f.status==='SCANNED_LOCAL_TYPES').length;
  out.imports=t.fileCoverage.reduce((n,f)=>n+f.headUnresolvedImports+f.baseUnresolvedImports,0);
  out.hits=t.findings.filter(f=>rules.has(f.ruleId)&&f.verified).map(f=>[rules.get(f.ruleId),f.path,f.line,f.newness]);
  return out
 }
 const root=fs.mkdtempSync(path.join(tmp,'c4study-'));
 try{
  function write(name,sources){
   const d=path.join(root,name);fs.mkdirSync(d);
   for(const [p,src] of sources){
    const dst=path.resolve(d,p);
    if(!dst.startsWith(d+path.sep))throw Error('path');
    fs.mkdirSync(path.dirname(dst),{recursive:true});fs.writeFileSync(dst,src)
   }return d
  }
  const r=await analyzeEslintComparison({...inputs,repositoryId:repo,baseSources,headSources,changedLines,baseDirectory:write('base',baseSources),sourceDirectory:write('head',headSources)});
  out.status=r.status;out.complete=r.fileCoverage.filter(f=>f.status==='COMPLETE').length;
  out.hits=r.findings.filter(f=>rules.has(f.ruleId)&&f.reviewDisposition==='REVIEW_CANDIDATE'&&f.isNewComparedWithBase).map(f=>[rules.get(f.ruleId),f.path,f.lineStart,f.newness]);
  return out;
 }finally{
  if(path.dirname(root)===tmp && /^c4study-[a-zA-Z0-9]{6}$/.test(path.basename(root)))fs.rmSync(root,{recursive:true,force:true,maxRetries:3})
 }
}
(async()=>{let n=0;
for await(const line of require('readline').createInterface({input:process.stdin,crlfDelay:Infinity})){
 const data=JSON.parse(line);
 const out=await run(data);
 fs.appendFileSync(output,JSON.stringify(out)+'\n');
 if(++n%50===0||out.hits.length) console.log(repo,n,out.pr,out.hits.map(x=>x[0]).join(','))
}})().catch(err=>{console.error(err);process.exitCode=1})
