const path=require('node:path')
const be=require('node:module').createRequire(path.resolve('../../DevCare-BE/package.json'))
const {Linter}=be('eslint'),ts=be('typescript-eslint')
const lint=new Linter({cwd:__dirname})
const names=['curly','no-nested-ternary','object-shorthand']
const rules={'no-nested-ternary':'error','object-shorthand':['error','properties'],curly:['error','all']}
const config=[{files:['**/*.{js,cjs,mjs,jsx,ts,tsx}'],languageOptions:{ecmaVersion:'latest',sourceType:'module',parserOptions:{ecmaFeatures:{jsx:true}}},rules},{files:['**/*.cjs'],languageOptions:{sourceType:'commonjs'}},{files:['**/*.{ts,tsx}'],languageOptions:{parser:ts.parser}}]
console.error('ESLint',Linter.version)
const rl=require('node:readline').createInterface({input:process.stdin})
rl.on('line',s=>{
 const {file,code}=JSON.parse(s)
 const r=lint.verify(code,config,{filename:file,allowInlineConfig:false})
 if(r.some(x=>x.fatal||!names.includes(x.ruleId)))throw Error('Parse or configuration failure')
 console.log(JSON.stringify(r.map(x=>[names.indexOf(x.ruleId),x.line,x.column])))
})
