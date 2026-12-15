// TypeScript Compiler API only. No application project, typecheck, plugins or lint configuration.
const ts=require(process.env.TS_REFERENCE || '../../DevCare-BE/node_modules/typescript');
const crypto=require('node:crypto'),rl=require('node:readline');
const digest=s=>crypto.createHash('sha256').update(s).digest('hex').slice(0,24);
function inspect(name,src){
 const kind=/\.tsx$/i.test(name)?ts.ScriptKind.TSX:/\.ts$/i.test(name)?ts.ScriptKind.TS:ts.ScriptKind.JSX;
 const file=ts.createSourceFile(name,src,ts.ScriptTarget.Latest,true,kind);
 if(file.parseDiagnostics.length)return {errors:file.parseDiagnostics.map(d=>[d.code,1+file.getLineAndCharacterOfPosition(d.start||0).line])};
 const hits=[];
 const unwrap=n=>{while(ts.isParenthesizedExpression(n))n=n.expression;return n};
 function add(rule,node,signature=node){
  const at=file.getLineAndCharacterOfPosition(node.getStart(file));
  const end=file.getLineAndCharacterOfPosition(node.end);
  const raw=signature.getText(file);
  hits.push([rule,at.line+1,at.character+1,end.line+1,digest(raw.replace(/\s+/gu,''))])
 }
 function body(n){if(n&&!ts.isBlock(n))add(0,n)}
 function visit(n){
  if(ts.isIfStatement(n)){
   body(n.thenStatement);
   if(n.elseStatement&&!ts.isIfStatement(n.elseStatement))body(n.elseStatement)
  }else if(ts.isForStatement(n)||ts.isForInStatement(n)||ts.isForOfStatement(n)||ts.isWhileStatement(n)||ts.isDoStatement(n)){
   body(n.statement);
  }else if(ts.isConditionalExpression(n)){
   if([n.whenTrue,n.whenFalse].some(z=>ts.isConditionalExpression(unwrap(z))))add(1,n);
  }else if(ts.isPropertyAssignment(n)&&ts.isObjectLiteralExpression(n.parent)){
   let obj=n.parent;let top=obj;
   while(ts.isParenthesizedExpression(top.parent)||ts.isArrayLiteralExpression(top.parent)||ts.isPropertyAssignment(top.parent)||ts.isObjectLiteralExpression(top.parent)||ts.isSpreadAssignment(top.parent))top=top.parent;
   const par=top.parent;
   if((ts.isBinaryExpression(par)&&par.left===top&&par.operatorToken.kind===ts.SyntaxKind.EqualsToken)||((ts.isForOfStatement(par)||ts.isForInStatement(par))&&par.initializer===top))return;
   const val=unwrap(n.initializer);
   if((ts.isIdentifier(n.name)||ts.isStringLiteral(n.name))&&ts.isIdentifier(val)&&n.name.text===val.text)add(2,n)
  }
  ts.forEachChild(n,visit)
 }
 visit(file);
 return {hits}
}
(async()=>{for await(const l of rl.createInterface({input:process.stdin,crlfDelay:Infinity})){
 const {name,code}=JSON.parse(l);
 try{process.stdout.write(JSON.stringify(inspect(name,code))+'\n')}catch(e){process.stdout.write(JSON.stringify({errors:[e.name]})+'\n')}
}})()
