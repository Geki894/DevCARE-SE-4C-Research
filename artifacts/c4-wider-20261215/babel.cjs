const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),be=require('node:module').createRequire(path.resolve('package.json'));
const parser=be('@babel/parser'),out=path.join(__dirname,process.argv[2]+'.ast.jsonl');
const memo=new Map();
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
 const {files,...res}=row;res.trace=[];res.failed=[];res.hits=[];
 for(const f of files){
  const p=f.path;if(/(^|\/)(node_modules|\.git|dist|build|coverage|generated|vendor|fixtures|__fixtures__)\//i.test(p)||/\.(min\.js|d\.ts|generated\.[^.]+)$/i.test(p))continue;
  const test=/(^|\/)(__tests?__|tests?|specs?|__mocks__)(\/|$)|\.(test|spec)\./i.test(p);
  res.trace.push([p,f.status,f.oldPath,f.w,test]);
  let b=f.status==='ADDED'?{}:inspect(p,f.before),h=inspect(p,f.after);
  if(!b||!h){res.failed.push(p);continue}
  let lines=new Set(f.changedLines);
  for(const [rule,all] of Object.entries(h)){
   let loc=all.filter(x=>lines.has(x[0])),base=b[rule]?.length||0;
   if(loc.length&&all.length>base)res.hits.push({rule,p,test,loc,delta:all.length-base,base})
  }
 }
 return res
}
(async()=>{let n=0;for await(let line of require('node:readline').createInterface({input:process.stdin,crlfDelay:Infinity})){
 const row=JSON.parse(line);fs.appendFileSync(out,JSON.stringify(check(row))+'\n'); if(++n%50===0)console.log(process.argv[2],n)
}})().catch(e=>{console.error(e);process.exitCode=1})
