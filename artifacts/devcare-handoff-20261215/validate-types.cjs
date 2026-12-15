// Optional TypeScript check, run inside the workspace or with a local TypeScript installation.
const fs=require('node:fs'),path=require('node:path')
const ts=require(require.resolve('typescript',{paths:[process.cwd(),path.resolve('../../DevCare-BE')]}))
const files=fs.readdirSync('examples').filter(x=>x.endsWith('.json')&&!x.startsWith('research-'))
const code=fs.readFileSync('contract.d.ts','utf8')+'\n'+files.map((n,j)=>'const x'+j+':ConventionAssessment='+fs.readFileSync('examples/'+n,'utf8')).join('\n')
const name=path.resolve('virtual.ts')
const opts={strict:true,target:ts.ScriptTarget.ES2022,types:[],noEmit:true}
const host=ts.createCompilerHost(opts),read=host.readFile
host.readFile=p=>path.resolve(p)===name?code:read(p)
const program=ts.createProgram([name],opts,host)
const errors=ts.getPreEmitDiagnostics(program)
if(errors.length)throw Error(errors.map(e=>ts.flattenDiagnosticMessageText(e.messageText,'\n')).join('\n'))
console.log('TypeScript',ts.version,files.length,'examples OK')

