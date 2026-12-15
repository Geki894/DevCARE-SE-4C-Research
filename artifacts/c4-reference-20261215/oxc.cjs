const lib=process.env.ROLLDOWN_REFERENCE||'../../DevCare_FE/node_modules/rolldown/package.json';
const {parseSync}=require('node:module').createRequire(require.resolve(lib))('rolldown/utils');
const hash=require('node:crypto');
function inspect(name,code){
 const mode=/\.(mjs|cjs|js)$/i.test(name)?name+'.jsx':name;
 const {program,errors}=parseSync(mode,code,{sourceType:'unambiguous'});
 if(errors.length)return {errors:errors.map(e=>[e.code||'parse',e.labels?.[0]?.start||0])};
 const hits=[],starts=[0];
 for(let p=0;p<code.length;p++)if(code[p]==='\n')starts.push(p+1);
 function pos(n){
  let a=0,b=starts.length;while(a+1<b){const m=(a+b)>>1;if(starts[m]<=n)a=m;else b=m}return [a+1,n-starts[a]+1]
 }
 function record(id,n){
  hits.push([id,...pos(n.start),pos(n.end)[0],hash.createHash('sha256').update(code.slice(n.start,n.end).replace(/\s+/gu,'')).digest('hex').slice(0,24)])
 }
 function checkBody(s){if(s&&s.type!=='BlockStatement')record(0,s)}
 const unwrap=z=>z.type==='ParenthesizedExpression'?unwrap(z.expression):z;
 const queue=[program];
 while(queue.length){
  const n=queue.pop();
  if(n.type==='ObjectExpression'){
   for(const p of n.properties){
    if(p.type!=='Property'||p.shorthand||p.computed||p.method||p.kind!=='init')continue;
    const key=p.key.type==='Identifier'?p.key.name:p.key.value, value=unwrap(p.value);
    if(value.type==='Identifier'&&value.name===key)record(2,p);
   }
  }else if(n.type==='ConditionalExpression'){
   if([n.consequent,n.alternate].some(z=>unwrap(z).type==='ConditionalExpression'))record(1,n)
  }else if(n.type==='IfStatement'){
   checkBody(n.consequent);if(n.alternate?.type!=='IfStatement')checkBody(n.alternate)
  }else if(['WhileStatement','DoWhileStatement','ForStatement','ForInStatement','ForOfStatement'].includes(n.type))checkBody(n.body);
  for(const p of Object.values(n)){
   if(!p||typeof p!=='object')continue;
   if(Array.isArray(p)){for(const k of p)if(k&&k.type)queue.push(k)}
   else if(p.type)queue.push(p);
  }
 }
 return {hits}
}
(async()=>{for await(const line of require('node:readline').createInterface({input:process.stdin,crlfDelay:Infinity})){
 const {name,code}=JSON.parse(line);
 try{process.stdout.write(JSON.stringify(inspect(name,code))+'\n')}catch(e){process.stdout.write(JSON.stringify({errors:[e.message.slice(0,100)]})+'\n')}
}})()
