// Run from DevCare-BE with node ../artifacts/convention-scope-20261215/check.cjs
const fs=require('node:fs'),path=require('node:path'), fromBE=require('node:module').createRequire(path.resolve('package.json'));
fromBE('ts-node/register/transpile-only');
const {analyzeEslintComparison}=fromBE('./src/worker-runtime/eslint-comparison');
const {evaluateTypedPromises}=fromBE('./src/worker-runtime/typed-promises-engine');
const {evaluateReviewPriority,loadReviewPriorityPolicy}=fromBE('./src/modules/risk/review-priority');
const rules=loadReviewPriorityPolicy().rules;
const {ESLint}=fromBE('eslint');
const base=path.join(__dirname,'base'),head=path.join(__dirname,'head');
for(const d of [base,head]) fs.mkdirSync(path.join(d,'src'),{recursive:true});
const profiles={};
const old=ESLint.prototype.lintText;
ESLint.prototype.lintText=async function(code,opt){
 const ext=path.extname(opt.filePath);
 if(this===undefined) return;
 if(opt.filePath.startsWith(head)&& !profiles[ext]){
 const c=await this.calculateConfigForFile(opt.filePath);
 profiles[ext]=Object.keys(c.rules).filter(k=>c.rules[k][0]>0).sort();
 }
 return old.call(this,code,opt)
}
const positives=[
'[1].map(x=>{ if(x) return x; });',
'function f(){return 1; f();}',
'function f(){try{return 1}finally{return 2}}',
'function f(o){return (o?.foo).x}',
'function f(o){return o === []}',
'function f(x){if(x===1)return 4;else if(x===1)return 5}',
'function f(x){return typeof x === "str"}',
'function f(x){return x === NaN}',
'class B extends A{constructor(){}}',
'class B extends A{constructor(){this.b=1;super()}}',
'new Promise(async resolve=>resolve(1));',
'import {useState} from "react"; export function Panel({open}){if(!open)return null;const [n]=useState(0);return n;}'
];
const ex={'unused':'export function f(){const x=1;return 1;}','type':'export function f(x:any){const foo=x.bar;return foo();}','style':'export function f(x){if(x==1) console.log(1);return x;}','debug':'debugger;'};
async function check(ext,mode){
 const input={baseSha:'base',headSha:'head',repositoryId:'test',sourceDirectory:head,baseDirectory:base,files:[],baseSources:new Map(),headSources:new Map(),changedLines:new Map()};
 for(const [key,fixture] of Object.entries({...positives,...ex})){
 if(ext==='cjs'&&key==='11')continue;
 let text=['ts','tsx'].includes(ext)?fixture:fixture.replace('x:any','x');
 if(ext==='cjs')text=text.replace('export ','');
 const p='src/P'+key+'.'+ext;
 const clean=ext==='cjs'?'module.exports = {};':'export {};';
 const before=mode==='old'||mode==='fixed'?text:clean;
 const after=mode==='fixed'?clean:text;
 fs.writeFileSync(path.join(base,p),before);fs.writeFileSync(path.join(head,p),after)
 input.baseSources.set(p,before);input.headSources.set(p,after);
 input.files.push({path:p,status:'MODIFIED'});input.changedLines.set(p,new Set([1]))
 }
 const r=await analyzeEslintComparison(input);
 let candidates=r.findings.map(x=>({tool:'eslint',ruleId:x.ruleId,newness:x.newness,verified:r.fileCoverage.some(y=>y.path===x.path&&y.status==='COMPLETE'),line:x.lineStart,path:x.path,disposition:x.reviewDisposition}));
 const dec=evaluateReviewPriority({baseSha:'base',headSha:'head',score:.1,level:'LOW',coverage:[],candidates});
 return {ext,mode,status:r.status,policies:dec.appliedPolicies.map(x=>x.id),findings:candidates}
}
(async()=>{
 let result=[];
 for (const ext of ['js','ts','jsx','tsx','cjs','mjs']) for(const mode of ['new','old','fixed'])result.push(await check(ext,mode));
 const typed=[];
 for(const [kind,b,h] of [['condition','if(await get())return 1;','if(get())return 1;'],['await','await get();','get();']]){
 for(const mode of ['new','old','fixed']){
 const p='src/check.ts', part=body=>({sources:[{path:p,content:'async function get(){return false;} export async function check(){'+body+'return 0;}'}],missing:[],limited:false,requests:0});
 const r=await evaluateTypedPromises({baseSha:'base',headSha:'head',base:part(mode==='new'?b:h),head:part(mode==='fixed'?b:h),files:[{path:p,status:'MODIFIED',changedLines:[1]}]});
 typed.push({kind,mode,status:r.status,verified:r.findings.filter(x=>x.verified).map(x=>x.ruleId)})
 }}
 const versions=Object.fromEntries(['eslint','typescript-eslint','eslint-plugin-react-hooks','typescript'].map(n=>[n,fromBE('./node_modules/'+n+'/package.json').version]))
 fs.writeFileSync(path.join(__dirname,'check.json'),JSON.stringify({versions,profiles,result,typed},null,2));
 console.log(result.map(x=>[x.ext,x.mode,x.status,x.policies.length].join(' ')).join('\n'),typed);
 console.log(result.find(x=>x.ext==='ts'&&x.mode==='new').findings.filter(x=>!x.path.match(/[0-9]/)));
 console.log(Object.entries(profiles).map(([k,v])=>[k,v.length,v.filter(x=>['eqeqeq','no-var','prefer-const','curly','no-console','no-unused-vars','@typescript-eslint/no-unused-vars','@typescript-eslint/no-explicit-any','@typescript-eslint/no-unsafe-assignment','@typescript-eslint/no-unsafe-call','@typescript-eslint/no-unsafe-member-access','@typescript-eslint/unbound-method'].includes(x))]))
})().catch(e=>{console.error(e);process.exitCode=1})

