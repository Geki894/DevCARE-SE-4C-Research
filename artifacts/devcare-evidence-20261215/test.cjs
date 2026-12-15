const {JSDOM}=require('../../DevCare_FE/node_modules/jsdom'),fs=require('node:fs'),assert=require('node:assert/strict')
const {assess,compare,mid}=require('./evidence-core.cjs')
assert.equal(assess({}).priorityLines,null)
assert.equal(assess({}).c3.flag,null)
assert.equal(assess({}).c4,null)
assert.equal(assess({files:[{plus:0,minus:0}],completeScope:true}).c3.flag,null)
assert.throws(()=>assess({history:[{id:'x',merged:'2024-01-02',y:1}],opened:'2024-01-01'}))
assert.throws(()=>assess({files:[{plus:-1,minus:0}],completeScope:true}))
assert.equal(mid(2,[1,2,2,3]).percent,50)
assert.equal(mid(2,[]),null)
assert.throws(()=>compare({priorityLines:null},{priorityLines:0}))
const dom=new JSDOM(fs.readFileSync('review.html','utf8'),{runScripts:'dangerously'})
const doc=dom.window.document,form=doc.querySelector('#item'),group=doc.querySelector('#group'),content=doc.querySelector('#content')
assert.equal(form.value,'5ae60ce20dd3c67')
for (const t of ['178 dòng thêm','23 dòng xóa','58,73%','61,26%','82 điểm / 15 hàm','dòng 73','2 / 3 PR','Hạng 7 / 16'])assert(content.textContent.includes(t),t)
let all=0,k=0,hits=0,positive=0
for(const g of group.options){
  group.value=g.value;group.onchange()
  let r=0
  for(const p of form.options){
    ++all;r++;form.value=p.value;form.onchange()
    assert(content.textContent.includes('Hạng '+r+' / '+form.options.length))
    assert(!/undefined|NaN/.test(content.textContent))
    assert.equal(content.querySelectorAll('article').length,4)
    let y=Number(content.querySelectorAll('article')[2].textContent.includes('cặp file và rule'))
    positive+=y
    if(r<=Math.ceil(form.options.length/10)){k++;hits+=y}
  }
}
assert.deepEqual([all,k,hits,positive],[629,69,59,269])
console.log('OK',all,k,hits,positive)
dom.window.close()
