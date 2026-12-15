const {parseSync}=require('@swc/wasm'),io=require('node:readline');
function scan(path,code){
 // An initial empty statement anchors SWC's process-global byte offsets.
 let text=code.replace(/^\uFEFF/,'').replace(/^#!/,'//');
 let ts=/\.tsx?$/i.test(path);
 let options=ts?{syntax:'typescript',tsx:/\.tsx$/i.test(path),decorators:true}:{syntax:'ecmascript',jsx:/\.jsx?$/i.test(path),decorators:true,decoratorsBeforeExport:true,importAttributes:true};
 options.target='es2022';
 let ast=parseSync(';\n'+text,options);
 if(ast.body[0]?.type!=='EmptyStatement')throw Error('offset');
 const start=ast.body[0].span.start+2,bytes=Buffer.from(text),lines=[0];
 for(let j=0;j<bytes.length;j++)if(bytes[j]===10)lines.push(j+1);
 const pos=n=>{
  let offset=n-start,lo=0,hi=lines.length;
  if(offset<0||offset>bytes.length)throw Error('bounds');
  while(hi-lo>1){let m=(hi+lo)>>1;if(lines[m]<=offset)lo=m;else hi=m}
  return [lo+1,bytes.toString('utf8',lines[lo],offset).length+1]
 };
 const found=[[],[],[]];
 function add(i,n){found[i].push([...pos(n.span.start),pos(n.span.end)[0]])}
 function body(x){if(x&&x.type!=='BlockStatement')add(0,x)}
 function expr(x){while(x.type==='ParenthesisExpression')x=x.expression;return x}
 let stack=[ast];
 while(stack.length){
  let n=stack.pop();
  if(!n||typeof n!=='object')continue;
  switch(n.type){
   case 'IfStatement':body(n.consequent);if(n.alternate?.type!=='IfStatement')body(n.alternate);break;
   case 'WhileStatement':case 'DoWhileStatement':case 'ForOfStatement':case 'ForInStatement':case 'ForStatement':body(n.body);break;
   case 'ConditionalExpression':if([n.consequent,n.alternate].some(m=>expr(m).type==='ConditionalExpression'))add(1,n);break;
   case 'ObjectExpression':
    for(let p of n.properties)if(p.type==='KeyValueProperty'&&['Identifier','StringLiteral'].includes(p.key.type)&&expr(p.value).type==='Identifier'&&p.key.value===expr(p.value).value)add(2,p.key);
  }
  for(let v of Object.values(n))if(v&&typeof v==='object')stack.push(v);
 }
 return found.map(h=>h.sort((a,b)=>a[0]-b[0]||a[1]-b[1]));
}
if(require.main===module)(async()=>{for await(const l of io.createInterface({input:process.stdin,crlfDelay:Infinity})){
 const [path,src]=JSON.parse(l);
 try{process.stdout.write(JSON.stringify(scan(path,src))+'\n')}catch(e){process.stdout.write(JSON.stringify({error:String(e.message||e).split('\n')[0].slice(0,100)})+'\n')}
}})();
module.exports=scan;
