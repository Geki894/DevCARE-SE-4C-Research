const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),be=require('node:module').createRequire(path.resolve('package.json'));
const {Linter}=be('eslint'),js=be('@eslint/js'),ts=be('typescript-eslint'),hooks=be('eslint-plugin-react-hooks'),gl=be('globals');
const lint=new Linter({cwd:process.cwd()}), out=path.join(__dirname,process.argv[2]+'.more.jsonl');
const rules={'no-else-return':['error',{allowElseIf:false}],'no-nested-ternary':'error','no-unneeded-ternary':'error','no-plusplus':'error','object-shorthand':['error','properties'],'prefer-template':'error','no-param-reassign':'error','no-multi-assign':'error','no-lonely-if':'error','no-unneeded-ternary':'error',curly:['error','all'],eqeqeq:['error','always',{null:'ignore'}]};
const config=[{files:['**/*.{js,cjs,mjs,jsx,ts,tsx}'],languageOptions:{ecmaVersion:'latest',sourceType:'module',parserOptions:{ecmaFeatures:{jsx:true}}},rules},{files:['**/*.cjs'],languageOptions:{sourceType:'commonjs'}},{files:['**/*.{ts,tsx}'],languageOptions:{parser:ts.parser}}];
const cache=new Map(),admit=p=>!/(^|\/)(node_modules|\.git|dist|build|coverage|generated|vendor|fixtures|__fixtures__)\//i.test(p)&&!/\.(min\.js|d\.ts|generated\.[^.]+)$/i.test(p);
function scan(p,src){
 let k=crypto.createHash('sha256').update(p+'\0'+src).digest('hex');
 if(cache.has(k))return cache.get(k);
 let r=lint.verify(src,config,{filename:p,allowInlineConfig:false});
 let q=r.some(m=>m.fatal||!m.ruleId)?null:r.map(m=>[m.ruleId,m.line,m.column,m.messageId||'']);
 cache.set(k,q);return q
}
const parser=be("@babel/parser"),memo=new Map();
function inspect(p,src){
 const key=crypto.createHash('sha256').update(p+'\0'+src).digest('hex');
 if(memo.has(key))return memo.get(key);
 const ts=/\.tsx?$/i.test(p), jsx=/\.(jsx?|tsx)$/i.test(p);
 const plugins=['decorators-legacy','importAttributes',...(ts?['typescript']:[]),...(jsx?['jsx']:[])];
 let ast;
 try{ast=parser.parse(src,{sourceType:'unambiguous',plugins,attachComment:false})}catch(e){return null}
 const findings={};
 function add(rule,n){(findings[rule]??=[]).push([n.loc.start.line,n.loc.start.column+1])}
 function body(n){if(n&&n.type!=='BlockStatement')add('curly',n)}
 function visit(n){
  if(!n||!n.type)return;
  switch(n.type){
   case 'ConditionalExpression':
    if(n.consequent.type==='ConditionalExpression'||n.alternate.type==='ConditionalExpression')add('no-nested-ternary',n);
    if(n.consequent.type==='BooleanLiteral'&&n.alternate.type==='BooleanLiteral')add('no-unneeded-ternary',n);
    break;
   case 'UpdateExpression':add('no-plusplus',n);break;
   case 'ObjectExpression':
    for(const a of n.properties)if(a.type==='ObjectProperty'&&!a.computed&&!a.shorthand&&a.key.type==='Identifier'&&a.value.type==='Identifier'&&a.key.name===a.value.name)add('object-shorthand',a);
    break;
   case 'IfStatement':body(n.consequent);if(n.alternate?.type!=='IfStatement')body(n.alternate);break;
   case 'WhileStatement':case 'DoWhileStatement':case 'ForStatement':case 'ForInStatement':case 'ForOfStatement':body(n.body);break;
   case 'BinaryExpression':if(['==','!='].includes(n.operator)&&n.left.type!=='NullLiteral'&&n.right.type!=='NullLiteral')add('eqeqeq',n);break;
   case 'TSAnyKeyword':add('@typescript-eslint/no-explicit-any',n);break;
   case 'TSNonNullExpression':add('@typescript-eslint/no-non-null-assertion',n);break;
   case 'VariableDeclaration':if(n.kind==='var')add('no-var',n);break;
   case 'DebuggerStatement':add('no-debugger',n);break;
  }
  for(const k of Object.keys(n)){
   const child=n[k];if(!child||typeof child!=='object'||['loc','extra','tokens','comments'].includes(k))continue;
   if(Array.isArray(child))child.forEach(visit);else if(child.type)visit(child)
  }
 }
 visit(ast.program);memo.set(key,findings);return findings;
}
function check(row){
 const {files,...res}=row;res.files=0;res.failed=[];res.hits=[];res.ind=[];res.directive=0;
 for(const f of files){
  const p=f.path;if(!admit(p))continue;
  res.files++;
  if(/\beslint-(?:disable|enable)/.test(f.after))res.directive++;
  let b=f.status==='ADDED'?[]:scan(p,f.before),h=scan(p,f.after);
  if(!b||!h){res.failed.push(p);continue}
  let lines=new Set(f.changedLines),isTest=/(^|\/)(__tests__|tests?|specs?|__mocks__)(\/|$)|\.(test|spec)\./i.test(p);
  const bySyntax=inspect(p,f.after),prev=f.status==='ADDED'?{}:inspect(p,f.before);
  if(!prev||!bySyntax){res.failed.push(p);continue}
  for(let id in bySyntax){
   let added=bySyntax[id].filter(a=>lines.has(a[0])),n=prev[id]?.length||0;
   if(added.length&&bySyntax[id].length>n)res.ind.push({rule:id,p,test:isTest,loc:added,delta:bySyntax[id].length-n,base:n});
  }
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


