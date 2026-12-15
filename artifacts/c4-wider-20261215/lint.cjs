const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),be=require('node:module').createRequire(path.resolve('package.json'));
const {Linter}=be('eslint'),js=be('@eslint/js'),ts=be('typescript-eslint'),hooks=be('eslint-plugin-react-hooks'),gl=be('globals');
const lint=new Linter({cwd:process.cwd()}), out=path.join(__dirname,process.argv[2]+'.jsonl');
const extra={curly:['error','all'],eqeqeq:['error','always', {null:'ignore'}],'prefer-const':'error','no-var':'error','no-console':'warn','react-hooks/exhaustive-deps':'warn','react-hooks/rules-of-hooks':'error','array-callback-return':'error'};
const config=[
 {files:['**/*.{js,cjs,mjs,jsx,ts,tsx}'],plugins:{'react-hooks':hooks},languageOptions:{ecmaVersion:'latest',sourceType:'module',globals:{...gl.browser,...gl.node,...gl.jest},parserOptions:{ecmaFeatures:{jsx:true}}},rules:{...js.configs.recommended.rules,...extra}},
 {files:['**/*.cjs'],languageOptions:{sourceType:'commonjs'}},
 {files:['**/*.{ts,tsx}'],plugins:{'@typescript-eslint':ts.plugin},languageOptions:{parser:ts.parser},rules:{...Object.assign({},...ts.configs.recommended.map(c=>c.rules||{})),'@typescript-eslint/no-non-null-assertion':'warn','@typescript-eslint/no-inferrable-types':'warn'}}
];
const cache=new Map(),admit=p=>!/(^|\/)(node_modules|\.git|dist|build|coverage|generated|vendor|fixtures|__fixtures__)\//i.test(p)&&!/\.(min\.js|d\.ts|generated\.[^.]+)$/i.test(p);
function scan(p,src){
 let k=crypto.createHash('sha256').update(p+'\0'+src).digest('hex');
 if(cache.has(k))return cache.get(k);
 let r=lint.verify(src,config,{filename:p,allowInlineConfig:false});
 let q=r.some(m=>m.fatal||!m.ruleId)?null:r.map(m=>[m.ruleId,m.line,m.column,m.messageId||'']);
 cache.set(k,q);return q
}
function check(row){
 const {files,...res}=row;res.files=0;res.failed=[];res.hits=[];res.directive=0;
 for(const f of files){
  const p=f.path;if(!admit(p))continue;
  res.files++;
  if(/\beslint-(?:disable|enable)/.test(f.after))res.directive++;
  let b=f.status==='ADDED'?[]:scan(p,f.before),h=scan(p,f.after);
  if(!b||!h){res.failed.push(p);continue}
  let lines=new Set(f.changedLines),isTest=/(^|\/)(__tests__|tests?|specs?|__mocks__)(\/|$)|\.(test|spec)\./i.test(p);
  let ids=new Set(h.map(x=>x[0]));
  for(let id of ids){
   let all=h.filter(x=>x[0]===id),c=all.filter(x=>lines.has(x[1])),n=b.filter(x=>x[0]===id).length;
   if(c.length&&all.length>n)res.hits.push({rule:id,p,test:isTest,loc:c.map(x=>[x[1],x[2]]),delta:all.length-n,base:n});
  }
 }
 return res
}
(async()=>{let n=0;for await(let line of require('node:readline').createInterface({input:process.stdin,crlfDelay:Infinity})){
 const row=JSON.parse(line);fs.appendFileSync(out,JSON.stringify(check(row))+'\n'); if(++n%50===0)console.log(process.argv[2],n)
}})().catch(e=>{console.error(e);process.exitCode=1})
