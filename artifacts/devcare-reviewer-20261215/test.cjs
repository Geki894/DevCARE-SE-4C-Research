const {JSDOM}=require('../../DevCare_FE/node_modules/jsdom'),fs=require('node:fs'),assert=require('node:assert/strict')
const dom=new JSDOM(fs.readFileSync('reviewer.html','utf8'),{runScripts:'dangerously'})
const $=id=>dom.window.document.getElementById(id),g=$('repo'),pr=$('pr'),f=$('filter'),o=$('out')
assert.equal(pr.value,'7dd5e22beac6cc3')
for(const s of ['#190','#188','#164','hồ sơ thứ 7','0,725320','Tra theo chỉ mục cần mở 2'])assert(o.textContent.includes(s),s)
let n=0,p=0,h=0,links=0,c=0
const groups={all:0,prev:0,missing:0,neg:0}
for(const r of g.options){
 g.value=r.value
 for(const q of f.options){
  f.value=q.value;f.onchange()
  groups[q.value]+=pr.options.length
  if(q.value!='all')continue
  for(const v of pr.options){
   pr.value=v.value;pr.onchange();n++
   assert(!/undefined|NaN/.test(o.textContent))
   assert(o.querySelectorAll('table').length==2)
   const rows=o.querySelectorAll('article')
   if(rows.length)p++
   const count=o.querySelectorAll('a').length-rows.length
   if(count)h++
   links+=count;c+=rows.length
   for(const a of o.querySelectorAll('a'))assert(/^https:\/\/github\.com\/[^/]+\/[^/]+\/blob\/[a-f0-9]{40}\/.+#L\d+$/.test(a.href))
  }
 }
}
assert.deepEqual([n,p,h,c,links],[629,269,250,367,330])
assert.deepEqual(groups,{all:629,prev:250,missing:34,neg:360})
console.log('OK',groups,c,links)
dom.window.close()
