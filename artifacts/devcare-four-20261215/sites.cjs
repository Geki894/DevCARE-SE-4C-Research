const ts=require('../../DevCare-BE/node_modules/typescript')
const rl=require('node:readline').createInterface({input:process.stdin})
function analyze({path,text,spans}){
 const kind=/\.tsx$/i.test(path)?ts.ScriptKind.TSX:/\.ts$/i.test(path)?ts.ScriptKind.TS:ts.ScriptKind.JSX
 const tree=ts.createSourceFile(path,text,ts.ScriptTarget.Latest,true,kind)
 if(tree.parseDiagnostics.length)throw Error('Parse failure')
 const added=new Set()
 for(const [,,s,n] of spans) for(let i=s;i<s+n;i++)added.add(i)
 const positions=[[],[],[],[]]
 function record(index,n){
   const at=tree.getLineAndCharacterOfPosition(n.getStart(tree))
   if(added.has(at.line+1))positions[index].push([at.line+1,at.character+1])
 }
 function visit(n){
   const loop=ts.isForStatement(n)||ts.isForInStatement(n)||ts.isForOfStatement(n)||ts.isWhileStatement(n)||ts.isDoStatement(n)
   if(ts.isIfStatement(n)){
     record(0,n.thenStatement)
     if(n.elseStatement&&!ts.isIfStatement(n.elseStatement))record(0,n.elseStatement)
   }
   if(loop)record(0,n.statement)
   if(ts.isConditionalExpression(n))record(1,n)
   if((ts.isPropertyAssignment(n)||ts.isShorthandPropertyAssignment(n))&&ts.isObjectLiteralExpression(n.parent))record(2,n)
   if(ts.isIfStatement(n)||loop||ts.isConditionalExpression(n)||ts.isCatchClause(n)||ts.isSwitchStatement(n)||ts.isCaseClause(n))record(3,n)
   if(ts.isBinaryExpression(n)&&[ts.SyntaxKind.AmpersandAmpersandToken,ts.SyntaxKind.BarBarToken].includes(n.operatorToken.kind))record(3,n.operatorToken)
   ts.forEachChild(n,visit)
 }
 visit(tree)
 return positions
}
rl.on('line',l=>console.log(JSON.stringify(analyze(JSON.parse(l)))))
